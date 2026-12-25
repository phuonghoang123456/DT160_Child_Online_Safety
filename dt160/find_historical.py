"""DT160 3.6.1: public Wayback metadata lookup only. Python 3.12, standard library."""
import argparse, csv, json, time, sys
from pathlib import Path
from datetime import date, datetime, timezone
from collections import Counter
from urllib.parse import urlencode, urlsplit
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from http.client import HTTPException

BASE = Path(__file__).resolve().parent
REGISTRY = BASE.parent / 'data/reference/source_registry.csv'
OUT = BASE / 'work/historical'
CDX = 'https://web.archive.org/cdx/search/cdx'
AVAIL = 'https://archive.org/wayback/available'

def now():
    return datetime.now(timezone.utc)

def inputs():
    with REGISTRY.open(encoding='utf-8-sig',newline='') as f:
        rows = list(csv.DictReader(f))
    if len(rows)!=19 or {r['source_id'] for r in rows}!={f'SRC{i:03}' for i in range(1,20)}:
        raise ValueError('Expected SRC001 to SRC019')
    for r in rows:
        date.fromisoformat(r['table_access_date'])
        if not r['source_url'].startswith('https://'):
            raise ValueError('Check source_url')
    return rows

def planned(r):
    url=r['source_url']
    t=r['table_access_date']
    return dict(source_id=r['source_id'],platform=r['platform_name'],title=r['document_title'],
                reference=r['reference_number'],target_date=t,source_url=url,
                calendar_url='https://web.archive.org/web/'+t[:4]+'*/'+url,
                status='NOT_CHECKED',method='',capture_utc='',days_before='',archive_url='',
                indexed_url='',checked_utc='',notes='')

def save(path,rows):
    tmp=path.with_suffix('.part')
    with tmp.open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader()
        for row in rows:
            writer.writerow({k:("'"+v if isinstance(v,str) and v.lstrip().startswith(('=','+','-','@')) else v)
                             for k,v in row.items()})
    tmp.replace(path)

class StopLookup(Exception): pass

def fetch(endpoint,params,log):
    url=endpoint+'?'+urlencode(params)
    request=Request(url,headers={'User-Agent':'DT160-Document-Research/1.0','Accept':'application/json'})
    try:
        with urlopen(request,timeout=20) as res:
            raw=res.read(1000001)
    except HTTPError as exc:
        if exc.code==429:
            raise StopLookup('HTTP 429. Stop and retry later. Retry-After '+str(exc.headers.get('Retry-After','unspecified'))) from exc
        raise
    if len(raw)>1000000: raise ValueError('Unexpected response size')
    data=json.loads(raw)
    log.write_text(json.dumps({'utc':now().isoformat(),'request':url,'response':data},indent=2),encoding='utf8')
    return data

def parse_cdx(data):
    if not isinstance(data,list): raise ValueError('Invalid CDX response')
    if not data:return None
    if not isinstance(data[0],list) or not {'timestamp','original','statuscode'}<=set(data[0]):
        raise ValueError('Invalid CDX header')
    if len(data)==1:return None
    row=dict(zip(data[0],data[-1],strict=True))
    if str(row['statuscode'])!='200': raise ValueError('Check capture status')
    return row['timestamp'],row['original']

def parse_avail(data,original):
    if not isinstance(data,dict) or not isinstance(data.get('archived_snapshots'),dict):
        raise ValueError('Invalid availability response')
    item=data['archived_snapshots'].get('closest')
    if not item:return None
    if not isinstance(item,dict) or item.get('available') is not True or str(item.get('status'))!='200':
        raise ValueError('No usable response')
    ts=item['timestamp']
    link=urlsplit(item['url'])
    prefix='/web/'+ts+'/'
    if link.hostname!='web.archive.org' or not link.path.startswith(prefix):
        raise ValueError('Unexpected replay link')
    return ts,link.path[len(prefix):]+(('?'+link.query) if link.query else '')

def classify(r,hit):
    if not hit:
        r['status']='NO_MATCH'
        return
    ts,url=hit
    if not isinstance(ts,str) or len(ts)!=14 or not ts.isdigit() or urlsplit(url).scheme not in ('https','http'):
        raise ValueError('Unexpected timestamp or original URL')
    capture=datetime.strptime(ts,'%Y%m%d%H%M%S').replace(tzinfo=timezone.utc)
    days=(date.fromisoformat(r['target_date'])-capture.date()).days
    r.update(capture_utc=capture.isoformat(),days_before=days,indexed_url=url,
             archive_url='https://web.archive.org/web/'+ts+'/'+url)
    if days<0:r['status']='AFTER_TARGET'
    elif url!=r['source_url']:r['status']='URL_REVIEW'
    else:r['status']='CANDIDATE'

def lookup(r,folder):
    url=r['source_url']
    limit=r['target_date'].replace('-','')+'235959'
    r['checked_utc']=now().isoformat(timespec='seconds')
    errors=[]
    for method in ('CDX','AVAILABLE'):
        r['method']=method
        log=folder/(r['source_id']+'_'+method+'.json')
        try:
            if method=='CDX':
                data=fetch(CDX,dict(url=url,matchType='exact',to=limit,filter='statuscode:200',
                                    fl='timestamp,original,statuscode',limit=-1,output='json'),log)
                hit=parse_cdx(data)
            else:
                data=fetch(AVAIL,dict(url=url,timestamp=limit),log)
                hit=parse_avail(data,url)
            classify(r,hit)
            if hit or method=='AVAILABLE': break
            errors.append('CDX: no matching row')
        except StopLookup as exc:
            r.update(status='RATE_LIMIT',notes=str(exc))
            return
        except (OSError,HTTPException,KeyError,ValueError,TypeError,AttributeError) as exc:
            errors.append(method+': '+str(exc)[:180])
            r['status']='ERROR'
        if method=='CDX':time.sleep(2)
    r['notes']=' / '.join(errors)

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--online',action='store_true')
    parser.add_argument('--only',nargs='+',help='Example: --only SRC001 SRC008')
    args=parser.parse_args()
    rows=[planned(r) for r in inputs()]
    if args.only:
        ids={k.upper() for k in args.only}
        rows=[r for r in rows if r['source_id'] in ids]
        if len(rows)!=len(ids):parser.error('Check source IDs')
    folder=OUT/now().strftime('%Y%m%d_%H%M%S_%f')
    folder.mkdir(parents=True)
    csvfile=folder/'historical_lookup.csv'
    save(csvfile,rows)
    print('REPORT:',csvfile,flush=True)
    if args.online:
        for i,r in enumerate(rows):
            if i:time.sleep(2)
            lookup(r,folder)
            save(csvfile,rows)
            print(r['source_id'],r['status'],r['target_date'],r['capture_utc'],r['notes'],flush=True)
            if r['status']=='RATE_LIMIT':break
    counts=dict(Counter(r['status'] for r in rows))
    (folder/'summary.json').write_text(json.dumps(dict(counts=counts,verified=0,results=rows),indent=2),encoding='utf8')
    print('TOTAL:',len(rows),'STATUS:',counts)
    print('VERIFIED BY THIS SCRIPT: 0 | MANUAL REVIEW REQUIRED')
    print('REPORT:',csvfile)
if __name__=='__main__':
    try:main()
    except (OSError,ValueError,KeyError) as exc:sys.exit('CHECK: '+str(exc))
