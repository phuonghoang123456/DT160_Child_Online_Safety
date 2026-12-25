"""Historical staging. Only explicit --sync makes network requests."""
from pathlib import Path
import csv, json, sys, hashlib, re, time, shutil, os, io
from datetime import datetime,date,timezone
from html.parser import HTMLParser
from urllib.error import HTTPError
from http.client import HTTPException
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'dt160'))
import find_historical as find, download_historical as dl, audit_current as audit

def clean(s):return ' '.join(s.split())
def normalized(s):return hashlib.sha256(clean(s).casefold().encode()).hexdigest()

def proposed(ref,raw):
    stamp=raw['redirect_utc'] or raw['lookup_utc']
    origin=ref['source_url']
    if raw['status']=='HOLD_PATH':
        if ref['source_id']!='SRC015':raise ValueError('unexpected URL change')
        origin=origin.rstrip('/')+'/'
    dt=datetime.strptime(stamp,'%Y%m%d%H%M%S').replace(tzinfo=timezone.utc)
    gap=(date.fromisoformat(ref['table_access_date'])-dt.date()).days
    item=find.planned(ref)
    find.classify(item,(stamp,origin))
    r=dl.plan(item,ref)
    if gap>=0 and origin==ref['source_url']+'/':
        r.update(status='READY',note='Trailing slash, manual review',request_url='https://web.archive.org/web/'+stamp+'id_/'+origin)
    # The redirect has to match the actual indexed URL on replay.
    r['source_url']=origin
    return r

def locate(base):
    choices=[base/'dt160/work/historical_downloads/7f02af7b115d5c37',base/'7f02af7b115d5c37',base]
    roots=[p for p in choices if any(p.glob('SRC???.json'))]
    if not roots:
        roots=[p for p in (base/'dt160/work/historical_downloads').glob('*') if any(p.glob('SRC???.json'))]
    return roots

def original(r,paths):
    for folder in paths:
        receipt=folder/(r['source_id']+'.json')
        if not receipt.is_file():continue
        prev=json.loads(receipt.read_text('utf-8-sig'))
        if prev.get('request_url')!=r['request_url']:continue
        if prev.get('http_status')!=200 or prev.get('source_id')!=r['source_id'] or prev.get('capture_utc')!=r['capture_utc']:
            raise ValueError('Unexpected receipt metadata')
        stamp=datetime.fromisoformat(r['capture_utc']).strftime('%Y%m%d%H%M%S')
        if not dl.exact(prev['response_url'],stamp,r['source_url']):raise ValueError('Replay mismatch')
        if prev.get('memento_datetime') and dl.parsedate_to_datetime(prev['memento_datetime'])!=datetime.fromisoformat(r['capture_utc']):
            raise ValueError('Unexpected Memento')
        file=folder/prev['file']
        if file.resolve().parent!=folder.resolve() or file.is_symlink() or file.stat().st_size>dl.MAX:
            raise ValueError('Check path or size')
        if dl.sha(file.read_bytes())!=prev['sha256']:raise ValueError('Archive checksum mismatch')
        return file,prev
    return None

def collect(workspace,out,texts,sync=False):
    refs={r['source_id']:r for r in find.inputs()}
    plan=dl.read(ROOT/'study/inputs/history_log.csv')
    assert len(plan)==len(refs)==19 and {x['id'] for x in plan}==refs.keys()
    dest=ROOT/'study/archive_cache'
    dest.mkdir(exist_ok=True)
    search=[dest,*locate(workspace)]
    matches={normalized(t):k for k,t in texts.items()}
    result=[]; old={}; stop=False
    for raw in plan:
        k=raw['id'];ref=refs[k]
        r=proposed(ref,raw)
        entry={**raw,'capture_utc':r['capture_utc'],'days_before':r['days_before'],'url':r['archive_url'],
               'state':'NO_LOCAL_FILE','access_utc':'','file':'','sha256':'','word_count':None,'note':'','reviewed':'NO'}
        result.append(entry)
        if r['status']!='READY':
            entry.update(state='EXCLUDED_AFTER_TARGET',note=r['note'])
            continue
        try:
            got=original(r,search)
            if not got and sync and not stop:
                print('Archive:',k,flush=True)
                try:dl.retrieve(r,dest)
                except HTTPError as err:
                    if err.code in (429,503):stop=True
                    entry.update(state='PAUSE' if stop else 'HTTP_ERROR',note=str(err))
                    err.close()
                    continue
                finally:time.sleep(3)
                got=original(r,[dest])
            if not got:
                if stop:entry['state']='DEFERRED'
                continue
            file,info=got
            if file.parent!=dest:
                cache=dest/file.name
                if cache.exists() and dl.sha(cache.read_bytes())!=info['sha256']:raise ValueError('Cache conflict')
                if not cache.exists():shutil.copyfile(file,cache)
                (dest/(k+'.json')).write_text(json.dumps(info,indent=2),encoding='utf8')
            entry.update(file=file.name,sha256=info['sha256'],access_utc=info['access_utc'])
            title,body,count=audit.extract(file.read_bytes(),file.suffix.lower())
            entry['word_count']=len(body.split())
            if len(body.split())<80 or re.search('access denied|captcha|just a moment|page not found|verify you are human|enable javascript',title+body[:400],re.I):
                entry.update(state='REVIEW_CONTENT',note='Short, blocked or dynamic page')
                continue
            h=normalized(body)
            if h in matches:
                entry.update(state='IDENTICAL_TEXT',note=matches[h])
                continue
            matches[h]=k
            old[k]=body
            entry.update(state='TEXT_PENDING',note=title[:140])
            (dest/(k+'.txt')).write_text(body,encoding='utf8')
        except (ImportError,ValueError,KeyError,TypeError,RuntimeError,OSError,HTTPException) as err:
            entry.update(state='CHECK',note=str(err)[:200])
    find.save(out/'archive_receipts.csv',result)
    return result,old
