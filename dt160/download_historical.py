"""DT160 3.6.4. Stage exact Wayback captures. No edits to Sources or current data."""
import argparse, csv, hashlib, json, os, re, sys, time
from collections import Counter
from datetime import date, datetime, timezone
from email.utils import parsedate_to_datetime
from http.client import HTTPException
from pathlib import Path
from urllib.request import build_opener, Request, HTTPRedirectHandler
from urllib.error import HTTPError
from urllib.parse import urlsplit
import find_historical as lookup
from codec_http import decode

ROOT = Path(__file__).resolve().parent
DEST = ROOT / 'work' / 'historical_downloads'
MAX = 80 * 1024 * 1024
UTC = timezone.utc

def sha(data):
    return hashlib.sha256(data).hexdigest()

def utc():
    return datetime.now(UTC).isoformat(timespec='seconds')

def read(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))

def exact(url, stamp, original):
    return url in ('https://web.archive.org/web/'+stamp+'id_/'+original,
                   'https://web.archive.org/web/'+stamp+'/'+original)

class ExactRedirect(HTTPRedirectHandler):
    def __init__(self, stamp, original):
        self.stamp, self.original = stamp, original
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not exact(newurl,self.stamp,self.original):
            raise ValueError('Redirect requires review: '+newurl)
        return super().redirect_request(req,fp,code,msg,headers,newurl)

def plan(item, ref):
    k=item['source_id']
    r=dict(source_id=k,lookup_status=item['status'],status='HOLD',target_date=ref['table_access_date'],
           capture_utc=item['capture_utc'],days_before='',source_url=ref['source_url'],
           indexed_url=item['indexed_url'],archive_url=item['archive_url'],request_url='',
           response_url='',http_status='',memento_datetime='',access_utc='',file='',size_bytes='',
           sha256='',duplicate_of='',reviewed='NO',encoding='',wire_sha256='',note='')
    if item['source_url']!=r['source_url'] or item['target_date']!=r['target_date']:
        r['note']='Registry mismatch'
        return r
    if not r['capture_utc']:
        r['note']='Missing capture'
        return r
    dt=datetime.fromisoformat(r['capture_utc'])
    if dt.tzinfo is None: raise ValueError(k+' timestamp has no timezone')
    dt=dt.astimezone(UTC)
    stamp=dt.strftime('%Y%m%d%H%M%S')
    gap=(date.fromisoformat(r['target_date'])-dt.date()).days
    r['days_before']=gap
    if gap<0:
        r['note']='After target by '+str(-gap)+' days'
    elif r['indexed_url']!=r['source_url']:
        a,b=urlsplit(r['source_url']),urlsplit(r['indexed_url'])
        differences=[key for key in ('scheme','netloc','path','query','fragment') if getattr(a,key)!=getattr(b,key)]
        r['note']='URL differs: '+', '.join(differences)
    elif item['status']!='CANDIDATE' or not exact(r['archive_url'],stamp,r['source_url']):
        r['note']='Check lookup status or replay URL'
    else:
        r.update(status='READY',request_url='https://web.archive.org/web/'+stamp+'id_/'+r['source_url'])
    return r

def retrieve(r,folder):
    dt=datetime.fromisoformat(r['capture_utc']).astimezone(UTC)
    stamp=dt.strftime('%Y%m%d%H%M%S')
    url=r['source_url']
    receipt=folder/(r['source_id']+'.json')
    if receipt.exists():
        old=json.loads(receipt.read_text(encoding='utf8'))
        file=folder/old['file']
        if (file.resolve().parent!=folder.resolve() or old['request_url']!=r['request_url']
                or not file.is_file() or sha(file.read_bytes())!=old['sha256']):
            raise ValueError('Local file or receipt changed. Review before retrying.')
        r.update(old)
        r['status']='CACHED'
        return
    req=Request(r['request_url'],headers={'User-Agent':'DT160-Research/1.0 (archived public policy review)','Accept-Encoding':'identity'})
    with build_opener(ExactRedirect(stamp,url)).open(req,timeout=45) as response:
        r.update(http_status=response.status,response_url=response.url,access_utc=utc(),
                 memento_datetime=response.headers.get('Memento-Datetime',''))
        if response.status!=200 or not exact(response.url,stamp,url):
            raise ValueError('Status or replay URL mismatch')
        if r['memento_datetime']:
            ts=parsedate_to_datetime(r['memento_datetime'])
            if ts.tzinfo is None or ts.astimezone(UTC)!=dt:
                raise ValueError('Memento timestamp mismatch')
        encoding=response.headers.get('Content-Encoding','identity')
        body=response.read(MAX+1)
        if not 0<len(body)<=MAX:
            raise ValueError('Empty response or larger than 80 MiB')
        length=response.headers.get('Content-Length')
        if length and int(length)!=len(body):raise ValueError('Incomplete response')
        mime=response.headers.get_content_type()
        r.update(encoding=encoding,wire_sha256=sha(body))
        body=decode(body,encoding,MAX)
    if body.startswith(b'%PDF-') and b'%%EOF' in body[-4096:]:
        ext='pdf'
    elif mime in ('text/html','application/xhtml+xml') and re.search(b'<(?:html|body|main|article|!doctype html)',body[:200000],re.I):
        ext='html'
        if re.search(b'<title[^>]*>[^<]*(?:access denied|page not found|just a moment|wayback machine|403 forbidden|captcha)',body[:200000],re.I):
            raise ValueError('Possible error page')
    else:raise ValueError('Unexpected content: '+mime)
    digest=sha(body)
    path=folder/(r['source_id']+'_'+stamp+'_'+digest[:12]+'.'+ext)
    if not path.exists():
        tmp=path.with_suffix('.part')
        tmp.write_bytes(body)
        os.replace(tmp,path)
    if sha(path.read_bytes())!=digest:raise ValueError('Checksum mismatch')
    r.update(file=path.name,sha256=digest,size_bytes=len(body),status='SAVED',
             note='Manual content review required' if r['memento_datetime'] else 'Exact replay URL only. No Memento header. Review capture.')
    temp=receipt.with_suffix('.tmp')
    temp.write_text(json.dumps(r,indent=2),encoding='utf8')
    temp.replace(receipt)

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--lookup',type=Path,required=True,help='Path to historical_lookup.csv')
    p.add_argument('--download',action='store_true')
    p.add_argument('--only',nargs='+')
    args=p.parse_args()
    refs={r['source_id']:r for r in lookup.inputs()}
    items=read(args.lookup)
    keys={i['source_id'] for i in items}
    if len(keys)!=len(items) or not keys or not keys<=refs.keys():sys.exit('Check source IDs')
    wanted=set(args.only or keys)
    if not wanted<=keys:sys.exit('Unknown source ID')
    rows=[plan(i,refs[i['source_id']]) for i in items if i['source_id'] in wanted]
    folder=DEST/sha(args.lookup.read_bytes())[:16]
    folder.mkdir(parents=True,exist_ok=True)
    name=('download_' if args.download else 'plan_')+datetime.now(UTC).strftime('%Y%m%d_%H%M%S_%f')
    report=folder/(name+'.csv')
    print('REPORT:',report,flush=True)
    seen={}
    stopped=False
    lookup.save(report,rows)
    for r in rows:
        k=r['source_id']
        if args.download and r['status']=='READY':
            if stopped:
                r.update(status='NOT_RUN',note='Wait before resuming')
            else:
                try:
                    retrieve(r,folder)
                except HTTPError as e:
                    r.update(status='HTTP_ERROR',http_status=e.code,note=str(e),response_url=e.url)
                    if e.code in (429,503):
                        stopped=True
                        r.update(status='PAUSED',note='Retry-After: '+str(e.headers.get('Retry-After','not provided')))
                    e.close()
                except (OSError,ValueError,HTTPException,KeyError,TypeError) as e:
                    r.update(status='CHECK',note=str(e)[:400])
                if r['sha256']:
                    r['duplicate_of']=seen.setdefault(r['sha256'],k)
                    if r['duplicate_of']==k:r['duplicate_of']=''
                lookup.save(report,rows)
                if not stopped and r['status']!='CACHED':time.sleep(3)
        print(k,r['status'],'GAP',r['days_before'],r['note'],flush=True)
        if r['lookup_status']=='URL_REVIEW':
            print(' ORIGINAL:',r['source_url'],'\n INDEXED:',r['indexed_url'])
    lookup.save(report,rows)
    counts=dict(Counter(r['status'] for r in rows))
    report.with_suffix('.json').write_text(json.dumps(dict(counts=counts,verified=0,rows=rows),indent=2),encoding='utf8')
    print('TOTAL:',len(rows),'STATUS:',counts)
    print('VERIFIED BY SCRIPT: 0 | CONTENT REVIEW REQUIRED')
    print('REPORT:',report)
if __name__=='__main__':
    try:main()
    except (OSError,ValueError,KeyError) as e:sys.exit('CHECK: '+str(e))
