"""DT160 3.1. Check public policy links. --download saves candidate copies only."""
import csv, json, time, hashlib, sys, ssl
from pathlib import Path
from datetime import datetime, timezone
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
from collections import Counter

ROOT=Path(__file__).resolve().parents[2]
def now():
    return datetime.now(timezone.utc).isoformat(timespec='seconds')

def check(row, download):
    url=row['source_url']
    result=dict(source_id=row['source_id'],platform=row['platform_name'],source_url=url,
                checked_utc=now(),http_status='',final_url='',status='ERROR',content_verified=False,
                file='',sha256='',error='')
    try:
        req=Request(url,headers={'User-Agent':'DT160-Research/1.0 (public policy document review)'})
        with urlopen(req, timeout=20) as response:
            result.update(http_status=response.status,final_url=response.url)
            if response.status!=200:
                result['status']='REVIEW'
                return result
            result['status']='ACCESSIBLE' if response.url==url else 'REDIRECTED'
            if download:
                ext={'text/html':'html','application/pdf':'pdf','text/plain':'txt'}.get(response.headers.get_content_type())
                if not ext:
                    raise ValueError('Unsupported content type')
                body=response.read(12000001)
                if not 0<len(body)<=12000000:
                    raise ValueError('Empty or larger than 12 MB')
                digest=hashlib.sha256(body).hexdigest()
                dest=ROOT/'dt160/work/files'/f"{row['source_id']}_{digest[:12]}.{ext}"
                dest.parent.mkdir(parents=True,exist_ok=True)
                if not dest.exists():
                    dest.write_bytes(body)
                if hashlib.sha256(dest.read_bytes()).hexdigest()!=digest:
                    raise ValueError('Local copy changed')
                result.update(file=dest.name,sha256=digest)
    except HTTPError as e:
        result.update(status='HTTP_ERROR',http_status=e.code,error=str(e),final_url=e.url)
        e.close()
    except (OSError,URLError,ValueError,ssl.SSLError) as e:
        result.update(status='ERROR',error=str(e))
    return result

def main():
    stage=json.loads((ROOT/'results/metrics/stage2_final_validation.json').read_text('utf-8-sig'))
    if stage['status']!='SUCCESS' or not stage['ready_for_stage3']:
        sys.exit('Check Stage 2')
    src=ROOT/'data/reference/source_registry.csv'
    with src.open(encoding='utf-8-sig') as f:
        rows=list(csv.DictReader(f))
    if len(rows)!=19 or {r['source_id'] for r in rows}!={f'SRC{i:03}' for i in range(1,20)}:
        sys.exit('Invalid registry')
    if not all(r['source_url'].startswith('https://') for r in rows):
        sys.exit('Check HTTPS links')
    out=[]
    for r in rows:
        if out: time.sleep(2)
        item=check(r,'--download' in sys.argv)
        out.append(item)
        print(item['source_id'],item['status'],item['http_status'],item['file'],flush=True)
    summary=dict(checked_utc=now(),total=len(out),counts=dict(Counter(x['status'] for x in out)),
                 content_verified=False,results=out)
    dest=ROOT/'data/manifest/source_url_verification.csv'
    with dest.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    (ROOT/'results/metrics/source_url_verification.json').write_text(json.dumps(summary,indent=2),encoding='utf8')
    (ROOT/'logs').mkdir(exist_ok=True)
    with (ROOT/'logs/source_url_verification.log').open('a',encoding='utf8') as f:
        print(json.dumps(summary),file=f)
    print(summary['counts'],dest)
    print('CONTENT REVIEW REQUIRED')
if __name__=='__main__':
    main()
