"""DT160. Local document study, no account or personal data required."""
import csv,json,hashlib,random,sys,time,platform,statistics,tracemalloc
from pathlib import Path
from collections import Counter,defaultdict
from datetime import date,datetime,timezone
import openpyxl as xl
from openpyxl.styles import Font,PatternFill,Alignment
from openpyxl.worksheet.datavalidation import DataValidation

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
W=HERE/'work'
OUT=W/'results'
SEEDS=[42,43,44]
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):
    with p.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))
def save(p,data):
    p.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
def ensure(ok,msg):
    if not ok: raise ValueError(msg)
def table(book,title,headers,rows,widths):
    s=book.create_sheet(title)
    s.append(headers)
    for row in rows: s.append(row)
    for i,width in enumerate(widths,1): s.column_dimensions[xl.utils.get_column_letter(i)].width=width
    for row in s:
        s.row_dimensions[row[0].row].height=38
        for c in row:
            c.alignment=Alignment(wrap_text=True,vertical='center')
            if c.row==1:
                c.fill=PatternFill('solid',fgColor='123452')
                c.font=Font(color='FFFFFF',bold=True)
            elif c.data_type=='f': c.data_type='s'
            elif c.row%2==0: c.fill=PatternFill('solid',fgColor='E2F2F3')
    s.freeze_panes='C2'
    s.auto_filter.ref=s.dimensions
    return s
def book():
    b=xl.Workbook()
    b.remove(b.active)
    return b
def load():
    global sources,labels,ref,criteria,units,metadata
    report=json.loads((ROOT/'results/metrics/stage2_final_validation.json').read_text('utf-8-sig'))
    ensure(report['status']=='SUCCESS' and report['ready_for_stage3'],'Stage 2')
    for item in json.loads((ROOT/'data/manifest/reference_integrity_manifest.json').read_text('utf-8-sig'))['files']:
        ensure(sha(ROOT/item['file_path'])==item['sha256'],item['file_path'])
    sources={r['source_id']:r for r in read(ROOT/'data/reference/source_registry.csv')}
    labels={r['platform_id']:r['platform_name'] for r in sources.values()}
    metadata=read(ROOT/'data/reference/original_reference_results.csv')
    ref={(r['platform_id'],r['criterion_id']):int(r['reference_score']) for r in metadata}
    ensure(len(ref)==105 and sum(ref.values())==101 and len(sources)==19,'Input mismatch')
    criteria={r['criterion_id']:(r['theme_id'],r['criterion_name'],'Mô tả rõ công cụ hoặc quy trình cụ thể') for r in metadata}
    for i,line in enumerate((HERE/'rubric.txt').read_text('utf8').splitlines(),1):
        criteria[f'X{i:02}']=line.split('|')
    ensure(len(criteria)==36,'Rubric')
    units=[(period,p,c) for period in ('historical','current') for p in labels for c in criteria]
    (W/'files').mkdir(parents=True,exist_ok=True)
    OUT.mkdir(exist_ok=True)
def init():
    path=W/'sources.xlsx'
    if not path.exists():
        b=book()
        rows=[[k,t,r['platform_id'],r['document_title'],r['table_access_date'],r['source_url']]
              for k,r in sources.items() for t in ['historical','current']]
        table(b,'Sources',['ID','Period','Platform','Title','Target','Candidate','File','Actual URL','Access UTC date','Version date','Terms','Reviewed','SHA256'],rows,
              [13,14,12,38,15,38,29,38,18,16,30,14,32])
        b.save(path)
    for i,seed in enumerate(SEEDS,1):
        for j in 'AB':
            path=W/f'R{i}_{j}.xlsx'
            if path.exists(): continue
            rows=[[*u,*criteria[u[2]]] for u in units]
            random.Random(seed+(j=='B')*1000).shuffle(rows)
            b=book()
            s=table(b,'Scores',['Period','Platform','Code','Group','Criterion','Level 2','Score','Sources','Location','Reason'],rows,
                    [15,12,10,22,36,42,10,24,29,44])
            dv=DataValidation(type='list',formula1='"0,1,2"',allow_blank=True,showErrorMessage=True)
            s.add_data_validation(dv)
            dv.add('G2:G361')
            b.save(path)
    print('Ready:',W)
def rows(path,title,width):
    b=xl.load_workbook(path,read_only=True)
    try:
        for row in b[title].iter_rows(min_row=2,max_col=width,values_only=True):
            ensure(not any(str(x).startswith('=') for x in row),'Formula in '+path.name)
            yield tuple(str(x if x is not None else '').strip() for x in row)
    finally: b.close()
def evidence():
    seen=set()
    docs={}
    hashes={}
    for k,t,p,title,target,url,name,actual,access,version,terms,ok,digest in rows(W/'sources.xlsx','Sources',13):
        ensure(k in sources and sources[k]['platform_id']==p and t in ['historical','current'] and (k,t) not in seen,k)
        seen.add((k,t))
        if ok!='YES': continue
        path=W/'files'/name
        ensure(path.resolve().parent==(W/'files').resolve() and path.is_file() and path.stat().st_size>0,k+' file')
        ensure(actual.startswith('https://') and terms and sha(path)==digest.lower(),k+' URL / terms / SHA256')
        accessed=date.fromisoformat(access[:10])
        ensure(accessed<=datetime.now(timezone.utc).date(),k+' future')
        if t=='historical':
            ensure(date.fromisoformat(version[:10])<=date.fromisoformat(sources[k]['table_access_date'])<=accessed,k+' historical date')
        elif version: ensure(date.fromisoformat(version[:10])<=accessed,k+' version')
        ensure(digest.lower() not in hashes,k+' duplicate '+str(hashes.get(digest.lower())))
        hashes[digest.lower()]=[k,t]
        docs[k,t]=[name,actual,access,version,terms,digest]
    ensure(len(seen)==38,'Sources rows')
    return docs
def ratings(path,docs):
    result={}
    seen=set()
    for t,p,c,g,q,rule,v,ids,loc,note in rows(path,'Scores',10):
        u=(t,p,c)
        ensure(u in units and u not in seen and [g,q,rule]==list(criteria[c]),str(u)+' invalid row')
        seen.add(u)
        if not v: continue
        keys={k.strip() for k in ids.split(',')}
        ensure(v in ['0','1','2'] and loc and note and all((k,t) in docs and sources[k]['platform_id']==p for k in keys),f'{path.name} {u} evidence')
        if v=='0':
            ensure(keys=={k for k,r in sources.items() if r['platform_id']==p},str(u)+' zero needs full review')
        result[u]=int(v)
    ensure(len(seen)==len(units),path.name+' rows missing')
    return result
def compare(a,b):
    keys=sorted(a.keys()&b.keys())
    n=len(keys)
    if not n: return [0,None,None,None]
    agree=sum(a[k]==b[k] for k in keys)/n
    ca,cb=Counter(a[k] for k in keys),Counter(b[k] for k in keys)
    expected=sum(ca[i]*cb[i] for i in range(3))/n**2
    return [n,agree,(agree-expected)/(1-expected) if expected<1 else None,sum(abs(a[k]-b[k]) for k in keys)/n]
def metrics(values,total):
    n=len(values)
    return [n,total,n/total, sum(x>0 for x in values)/n if n else None,values.count(2)/n if n else None,sum(values)/(2*n) if n else None]
def experiment(seed):
    # Paired criterion resampling, all five platforms stay together.
    rng=random.Random(seed)
    cs=sorted({c for p,c in ref})
    diffs=[sum(int(ref[p,c]>0)-ref[p,c]/2 for p in labels)/len(labels) for c in cs]
    samples=sorted(sum(rng.choices(diffs,k=len(cs)))/len(cs) for _ in range(2000))
    return samples
def analyze():
    start=time.perf_counter()
    docs=evidence()
    scores={(i,j):ratings(W/f'R{i}_{j}.xlsx',docs) for i in range(1,4) for j in 'AB'}
    b=book()
    summary=[]; pairs=[]; gaps=[]; errors=[]; trends=[]; groups=[]
    for p,name in labels.items():
        vals=[v for (x,c),v in ref.items() if x==p]
        summary.append(['Published','historical','EC',name,*metrics(vals,21)])
    for t in ['historical','current']:
        for kind in ['EC','X']:
            sets={}
            for (i,j),s in scores.items():
                a={(p,c):v for (period,p,c),v in s.items() if period==t and c.startswith(kind)}
                sets[i,j]=a
                for p,name in labels.items():
                    vals=[v for (x,c),v in a.items() if x==p]
                    summary.append([f'R{i}_{j}',t,kind,name,*metrics(vals,21 if kind=='EC' else 15)])
                    for group in sorted({g for c,(g,q,m) in criteria.items() if c.startswith(kind)}):
                        codes=[c for c,m in criteria.items() if m[0]==group]
                        groups.append([i,j,t,name,group,*metrics([a[p,c] for c in codes if (p,c) in a],len(codes))])
                if kind=='EC' and t=='historical':
                    pairs.append([t,kind,f'R{i}_{j} vs paper',*compare(a,ref)])
                    for key in a:
                        if a[key]!=ref[key]: errors.append([t,i,*key,j,'Paper',a[key],ref[key]])
            for i in range(1,4):
                a,d=sets[i,'A'],sets[i,'B']
                pairs.append([t,kind,f'R{i} A vs B',*compare(a,d)])
                for key in sorted(a.keys()&d.keys()):
                    p,c=key
                    if a[key]!=d[key]:
                        errors.append([t,i,p,c,'A','B',a[key],d[key]])
                    elif a[key]<2:
                        g,q,m=criteria[c]
                        gaps.append([t,i,p,c,g,a[key],q,('Kiểm tra phạm vi, đề xuất bổ sung. ' if a[key]==0 else 'Đề xuất làm rõ. ')+m])
            for j in 'AB':
                for i,h in [(1,2),(1,3),(2,3)]:
                    pairs.append([t,kind,f'{j} R{i} vs R{h}',*compare(sets[i,j],sets[h,j])])
    for (i,j),s in scores.items():
        for p,c in sorted((p,c) for t,p,c in s if t=='current' and ('historical',p,c) in s):
            old,new=s['historical',p,c],s['current',p,c]
            trends.append([i,j,p,c,old,new,new-old])
    table(b,'Coverage',['Rater','Period','Scale','Platform','N','Total','Completeness','Coverage','Specific','Normalized'],summary,[16]*10)
    table(b,'Groups',['Round','Rater','Period','Platform','Group','N','Total','Completeness','Coverage','Specific','Normalized'],groups,[12,12,16,16,24]+[16]*6)
    table(b,'Agreement',['Period','Scale','Comparison','Pairs','Exact','Kappa','MAE'],pairs,[18,12,26,12,14,14,14])
    table(b,'Differences',['Period','Round','Platform','Code','Left','Right','Score L','Score R'],errors,[16]*8)
    table(b,'Gaps',['Period','Round','Platform','Code','Group','Score','Question','Recommendation'],gaps,[16,12,14,12,22,10,40,54])
    table(b,'Changes',['Round','Rater','Platform','Code','Historical','Current','Delta'],trends,[15]*7)
    table(b,'Evidence',['Source','Period','File','URL','Access','Version','Terms','SHA256'],[[*k,*v] for k,v in docs.items()],[14,14,30,45,17,17,30,40])
    table(b,'Paper',['Table','Page','Platform','Code','Item','Score','Evidence'],[[r[k] for k in ('reference_table','pdf_page','platform_name','criterion_id','criterion_name','reference_score','evidence_file')] for r in metadata],[10,10,16,12,48,10,46])
    runs=[]
    for seed in SEEDS:
        tracemalloc.start()
        tick=time.perf_counter()
        samples=experiment(seed)
        seconds=time.perf_counter()-tick
        peak=tracemalloc.get_traced_memory()[1]
        tracemalloc.stop()
        runs.append([seed,statistics.mean(samples),samples[49],samples[1949],seconds,peak])
        save(OUT/f'bootstrap_{seed}.json',dict(seed=seed,sorted_deltas=samples))
    table(b,'Sensitivity',['Seed','Mean delta','P2.5','P97.5','Seconds','Peak Python bytes'],runs,[22]*6)
    for s in b:
        for row in s.iter_rows(min_row=2):
            for c in row:
                if isinstance(c.value,float): c.number_format='0.0000'
    b.save(OUT/'DT160.xlsx')
    counts=Counter(ref.values())
    record=dict(utc=datetime.now(timezone.utc).isoformat(),python=sys.version,system=platform.system(),
                machine=platform.machine(),processor=platform.machine(),openpyxl=xl.__version__,seeds=SEEDS,
                elapsed_seconds=time.perf_counter()-start,bootstrap_runs=runs,bootstrap_n=2000,
                inputs={p.name:sha(p) for p in [*W.glob('*.xlsx'),HERE/'rubric.txt',HERE/'run.py',ROOT/'data/reference/original_reference_results.csv']},
                reference_counts=counts,verified_documents=len(docs),ratings=sum(map(len,scores.values())),
                expected=2160,agreed_gap_rows=len(gaps),differences=len(errors),paired_changes=len(trends))
    save(OUT/'metrics.json',record)
    with (OUT/'runs.log').open('a',encoding='utf8') as f: print(json.dumps(record),file=f)
    print('PAPER: 105 | SCORE: 101/210 | COVERAGE: 95/105')
    print('VERIFIED DOCUMENTS:',len(docs),'/ 38')
    print('INDEPENDENT SCORES:',record['ratings'],'/ 2160')
    print('RESULTS:',OUT/'DT160.xlsx')
    if record['ratings']<2160: print('PARTIAL STUDY - missing scores excluded')
if __name__=='__main__':
    try:
        load()
        cmd=sys.argv[1] if len(sys.argv)>1 else 'init'
        if cmd=='init': init()
        elif cmd=='analyze': analyze()
        elif cmd=='hash':
            for path in sorted((W/'files').iterdir()):
                if path.is_file(): print(path.name,sha(path))
        else: sys.exit('Use init | analyze | hash')
    except (OSError,ValueError,KeyError) as exc:
        sys.exit('CHECK: '+str(exc))
