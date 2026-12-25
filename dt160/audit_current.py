"""DT160: python dt160/audit_current.py [--apply]. Offline, never marks a source reviewed."""
import argparse, csv, hashlib, json, os, re, shutil, sys, tempfile
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path

import openpyxl

WORK = Path(__file__).resolve().parent / 'work'
EXPECTED = {f'SRC{i:03}' for i in range(1,20)}
SKIP = {'style','script','noscript','template','svg','iframe','head','nav','footer'}
SUGGEST = {'SRC001':'https://about.roblox.com/community-standards',
           'SRC002':'https://cdn.buttercms.com/PndQirxRSeG82Wc2kdnV',
           'SRC008':'https://legal.epicgames.com/epicgames/tos',
           'SRC009':'https://legal.epicgames.com/fortnite/developer-rules'}

class Extract(HTMLParser):
    def __init__(self):
        super().__init__()
        self.skip=[]
        self.title=False
        self.heading=[]
        self.parts=[]
        self.tags=set()
    def handle_starttag(self,tag,attrs):
        self.tags.add(tag)
        if tag in SKIP: self.skip.append(tag)
        if tag=='title': self.title=True
        if not self.skip and tag in ('p','li','h1','h2','h3','div','br','section','tr'):
            self.parts.append('\n')
    def handle_endtag(self,tag):
        if tag=='title': self.title=False
        if tag in self.skip: self.skip=self.skip[:self.skip.index(tag)]
    def handle_data(self,data):
        if self.title: self.heading.append(data.strip())
        elif not self.skip and data.strip(): self.parts.append(data.strip()+' ')

def digest(data):
    return hashlib.sha256(data).hexdigest()

def extract(raw,ext):
    if ext=='.pdf':
        if b'%PDF-' not in raw[:1024]: raise ValueError('PDF_HEADER')
        import pymupdf
        with pymupdf.open(stream=raw,filetype='pdf') as doc:
            if doc.needs_pass or not doc.page_count: raise ValueError('LOCKED_OR_EMPTY')
            pages=[p.get_text() for p in doc]
            return doc.metadata.get('title') or '', '\n\f\n'.join(pages), len(pages)
    if ext not in ('.html','.htm'): raise ValueError('UNSUPPORTED_TYPE')
    parser=Extract()
    parser.feed(raw.decode('utf-8-sig',errors='replace'))
    parser.close()
    if not parser.tags.intersection({'html','body','article','main','p','div'}):
        raise ValueError('HTML_STRUCTURE')
    return ' '.join(parser.heading),'\n'.join(' '.join(s.split()) for s in ''.join(parser.parts).splitlines() if s.strip()),''

def safe(x):
    x=str(x)
    return "'"+x if x.lstrip().startswith(('=','+','-','@')) else x

def main(apply):
    src=WORK/'sources.xlsx'
    initial=digest(src.read_bytes())
    wb=openpyxl.load_workbook(src)
    sheet=wb['Sources']
    headers=[c.value for c in sheet[1]][:13]
    if headers!=['ID','Period','Platform','Title','Target','Candidate','File','Actual URL','Access UTC date','Version date','Terms','Reviewed','SHA256']:
        raise ValueError('Unexpected headers in Sources')
    index={}; historical=set()
    for i in range(2,sheet.max_row+1):
        k,t=sheet.cell(i,1).value,sheet.cell(i,2).value
        if t=='current': index[k]=i
        elif t=='historical': historical.add(k)
    if set(index)!=EXPECTED or historical!=EXPECTED or sheet.max_row!=39:
        raise ValueError('Expected 19 current + 19 historical rows')
    manifest=WORK.parents[1]/'data/manifest/source_url_verification.csv'
    records=[]
    if manifest.is_file():
        with manifest.open(encoding='utf-8-sig',newline='') as f: records=list(csv.DictReader(f))
    stamp=datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S_%f')
    folder=WORK/'audit'/stamp
    folder.mkdir(parents=True)
    files=[p for p in (WORK/'files').iterdir() if p.is_file()]
    rows=[]; seen={}
    for k,i in sorted(index.items()):
        paths=[p for p in files if p.name.upper().startswith(k+'_')]
        r=dict(id=k,expected_title=sheet.cell(i,4).value,flags=[],file='',size_bytes='',pages='',words='',title='',sha256='',text_hash='',url='',access_utc='',suggested_url=SUGGEST.get(k,''),preview='',action='SKIP')
        rows.append(r)
        if len(paths)!=1:
            r['flags'].append('MISSING' if not paths else 'MULTIPLE_FILES')
            continue
        p=paths[0]
        r['file']=p.name
        try:
            if p.is_symlink() or not re.fullmatch(r'[a-zA-Z0-9_.-]+',p.name): raise ValueError('CHECK_FILENAME')
            raw=p.read_bytes()
            r.update(size_bytes=len(raw),sha256=digest(raw))
            if not raw: raise ValueError('EMPTY')
            title,body,count=extract(raw,p.suffix.lower())
            cleaned=' '.join(body.split())
            r.update(title=title,pages=count,words=len(cleaned.split()),preview=cleaned[:300],
                     text_hash=digest(cleaned.casefold().encode()) if cleaned else '')
            (folder/(k+'.txt')).write_text(body,encoding='utf8')
            if r['words']<80: r['flags'].append('SHORT_OR_IMAGE_ONLY')
            if '\ufffd' in body: r['flags'].append('CHECK_ENCODING')
            if re.search(r'access denied|just a moment|verify you are human|checking your browser|page not found|403 forbidden|sign in to continue|log in to continue|enable javascript|captcha',title+' '+cleaned[:600],re.I):
                r['flags'].append('POSSIBLE_BLOCK_OR_LOGIN')
            matches=[item for item in records if item.get('source_id')==k and item.get('file')==p.name]
            if matches:
                if len(matches)!=1 or matches[0].get('sha256')!=r['sha256']:
                    r['flags'].append('HASH_MISMATCH')
                else:
                    item=matches[0]
                    if item.get('final_url','').startswith('https://') and item.get('http_status')=='200':
                        dt=datetime.fromisoformat(item['checked_utc'])
                        if dt.tzinfo:
                            r.update(url=item['final_url'],access_utc=dt.astimezone(timezone.utc).date().isoformat())
            if not r['url'] and p.suffix.lower()!='.pdf': r['flags'].append('CHECK_DOWNLOAD_LOG')
            for key in ['sha256','text_hash']:
                pair=(key,r[key])
                if not r[key]: continue
                if pair in seen:
                    prev=seen[pair]
                    prev['flags'].append('DUPLICATE_'+k)
                    r['flags'].append('DUPLICATE_'+prev['id'])
                else: seen[pair]=r
        except Exception as e:
            r['flags'].append('READ_ERROR '+str(e)[:120])
    changed=0
    for r in rows:
        k=r['id']; i=index[k]
        vals={7:r['file'],13:r['sha256']}
        if r['url']: vals.update({8:r['url'],9:r['access_utc']})
        if sheet.cell(i,12).value: r['flags'].append('REVIEW_FIELD_SET')
        if any(sheet.cell(i,j).value not in (None,'',v) for j,v in vals.items()):
            r['flags'].append('EXISTING_VALUE_CONFLICT')
        if not r['flags']:
            missing=[j for j in vals if sheet.cell(i,j).value in (None,'')]
            r['action']=('FILLED' if apply else 'READY') if missing else 'UNCHANGED'
            if apply and missing:
                for j in missing: sheet.cell(i,j).value=vals[j]
                changed+=1
        r['flags']=' | '.join(dict.fromkeys(r['flags'])) or ('MANUAL_URL_DATE' if not r['url'] else 'CHECK_CONTENT')
        print(k,r['action'],r['words'],'words',r['flags'])
    if changed:
        with tempfile.TemporaryDirectory(dir=WORK) as tmp:
            path=Path(tmp)/'sources.xlsx'
            wb.save(path)
            check=openpyxl.load_workbook(path,read_only=True)
            check.close()
            if digest(src.read_bytes())!=initial: raise ValueError('Workbook changed, rerun')
            shutil.copy2(src,folder/'sources_before.xlsx')
            os.replace(path,src)
    with (folder/'quality.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(rows[0].keys())
        for row in rows: writer.writerow([safe(v) for v in row.values()])
    summary=dict(sources=len(rows),skipped=sum(r['action']=='SKIP' for r in rows),updated_rows=changed,
                 mode='apply' if apply else 'preview',content_approval='MANUAL',results=rows)
    (folder/'quality.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf8')
    print('TOTAL: 19 | SKIPPED:',summary['skipped'],'| UPDATED:',changed)
    print('REPORT:',folder/'quality.csv')
    print('CONTENT REVIEW REQUIRED')
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--apply',action='store_true',help='Back up and fill empty technical cells for eligible current rows')
    try: main(parser.parse_args().apply)
    except PermissionError: sys.exit('Close Excel and retry. Check folder permissions.')
    except (OSError,ValueError,KeyError) as exc: sys.exit('CHECK: '+str(exc))
