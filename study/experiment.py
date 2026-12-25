"""Scoring and retrieval benchmark, with separate provenance for each measure."""
import csv,json,random,time,platform,re,statistics,sys,hashlib,shutil,tracemalloc
from collections import Counter,defaultdict
from datetime import datetime,timezone
from pathlib import Path
from history import ROOT,clean,normalized,collect
import run as core
import openpyxl
HERE=Path(__file__).resolve().parent
I=HERE/'inputs'
PL=['RB','MC','FN','PS','XB']
SCP=['02','02','02','06','01','06','02','02','06','02','10','10','02','17','09','10','21','21','21','16','22']
def require(cond,msg):
    if not cond:raise ValueError(msg)
def js(p):return json.loads(p.read_text('utf-8-sig'))
def write(p,data):
    p.write_text(json.dumps(data,indent=2,ensure_ascii=False),encoding='utf8')
def groups(p):
    block={}
    for s in p.read_text('utf8').splitlines():
        if s in PL:key=s;block[key]=[]
        else:block[key].append(s)
    return block

def locate(text,phrase):
    m=re.search(r'\s+'.join(map(re.escape,phrase.split())),text,re.I)
    require(m is not None,'Cannot locate '+phrase)
    before=text[:m.start()]
    return 'page '+str(1+before.count('\f')) if '\f' in text else 'line '+str(1+before.count('\n'))

def inputs():
    core.load()
    meta=js(I/'quality.json')['results']
    texts={};inventory=[]
    sources={r[0]:r for r in core.rows(core.W/'sources.xlsx','Sources',13) if r[1]=='current'}
    for m in meta:
        sid=m['id']
        t=(I/'txt'/(sid+'.txt')).read_text('utf8')
        require(normalized(t)==m['text_hash'] and len(t.split())==m['words'],sid+' bad text')
        s=sources[sid]
        require(s[12]==m['sha256'] and s[6]==m['file'],sid+' manifest mismatch')
        inventory.append([sid,s[2],s[3],s[7],s[8],s[9] or ('2024-05' if sid=='SRC019' else ''),s[10] or 'PENDING',s[12],m['text_hash'],len(t.split()),m['pages']])
        texts[sid]=t
    require(set(texts)==set(core.sources) and len(set(map(normalized,texts.values())))==19,'Missing or duplicate')
    return texts,inventory

def review(texts):
    refs=groups(I/'anchors.txt');levels=js(I/'levels.json')
    ext=groups(I/'x_review.txt'); findings=[]
    for p in PL:
        require(len(refs[p])==len(levels[p])==21 and len(ext[p])==15,p)
        for prefix,lines in [('EC',refs[p]),('X',ext[p])]:
            for i,line in enumerate(lines,1):
                code=f'{prefix}{i:02}'
                group,question,rule=core.criteria[code]
                sid=location=phrase=note=''
                score=None;kind='UNLOCATED'
                if line!='-':
                    if prefix=='EC':
                        anchor,_,note=line.partition('|')
                        number,phrase=anchor.split(' ',1)
                        score=levels[p][i-1]
                        require((score is None)==bool(note),p+code)
                    else:
                        v,number,phrase,note=line.split('|')
                        score=int(v)
                    sid=f'SRC{int(number):03}'
                    require(core.sources[sid]['platform_id']==p,'Platform mismatch')
                    location=locate(texts[sid],phrase)
                    kind='DIRECT' if score is not None else 'INDIRECT'
                if prefix=='EC' and line=='-':require(levels[p][i-1] is None,code)
                require(score in (None,1,2),'Invalid provisional level')
                if score is None:
                    action='Rà soát thêm. '+rule
                elif score==1:
                    action='Làm rõ trong tài liệu. '+rule
                else:action='Kiểm tra lại phạm vi áp dụng trước khi kết luận.'
                findings.append([p,code,group,question,kind,score,sid,location,phrase,note,action,'AI_PROVISIONAL'])
    return findings

def classify(pred,truth):
    n=len(truth)
    tp=sum(x and y for x,y in zip(pred,truth))
    fp=sum(pred)-tp;fn=sum(truth)-tp;tn=n-tp-fp-fn
    def div(a,b):return a/b if b else None
    po=(tp+tn)/n
    pe=((tp+fp)*(tp+fn)+(tn+fn)*(tn+fp))/n**2
    return [tp,fp,fn,tn,div(tp,tp+fp),div(tp,tp+fn),div(2*tp,2*tp+fp+fn),po,div(po-pe,1-pe)]

def run_experiment(base,sync,out):
    out.mkdir(exist_ok=True,parents=True)
    start=time.perf_counter()
    texts,inventory=inputs()
    findings=review(texts)
    ec=[r for r in findings if r[1].startswith('EC')]
    xx=[r for r in findings if r[1].startswith('X')]
    patterns=(I/'patterns.txt').read_text('utf8').splitlines()
    require(len(patterns)==21,'Expected 21 patterns')
    oldrows,archived=collect(base,out,texts,sync)
    tables={}
    def table(name,header,rows):
        tables[name]=(header.split('|'),rows)
        with (out/(name+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
            w=csv.writer(f);w.writerow(header.split('|'))
            for row in rows:
                require(len(row)==len(header.split('|')),name)
                w.writerow(["'"+x if isinstance(x,str) and x.lstrip().startswith(('=','+','-','@')) else x for x in row])
    aggregates=[]
    for name,items in [('EC',ec),('X',xx)]:
        for p in PL+['ALL']:
            a=[r for r in items if p=='ALL' or p==r[0]]
            vs=[r[5] for r in a if r[5] is not None]
            owners={r[6] for r in a if r[5] is not None}
            aggregates.append([name,p,len(a),len(vs),len(vs)/len(a),vs.count(1),vs.count(2),sum(vs),sum(vs)/(2*len(vs)) if vs else None,len(owners),sum(r[5]!=None and r[6]!='SRC002' for r in a)])
    table('Provisional','Scale|Platform|Total|Located|Located ratio|Level 1|Level 2|Sum|Sum over 2N located|Sources|Located without SRC002',aggregates)
    dims=[]
    for group in dict.fromkeys(r[2] for r in xx):
        g=[r for r in xx if r[2]==group]
        dims.append([group,*[sum(a[5]!=None for a in g if a[0]==p) for p in PL],sum(r[5]!=None for r in g),len(g),sum(r[5]==1 for r in g),sum(r[5]==2 for r in g)])
    table('Dimensions','Dimension|RB of 3|MC of 3|FN of 3|PS of 3|XB of 3|Located|Total|Level 1|Level 2',dims)
    head='Platform|Code|Group|Question|Relation|AI level|Source|Location|Anchor|Scope|Next check|Origin'
    table('EC_current',head,ec);table('X_current',head,xx)
    table('Action','Platform|Code|Dimension|Source|Location|Issue|Recommendation',[[r[0],r[1],r[2],r[6],r[7],r[9],r[10]] for r in xx if r[5]==1])
    table('Inventory','ID|Platform|Source|URL|Access UTC|Version|Terms|Original SHA256 from manifest|Normalized text SHA256|Words|Pages',inventory)
    threats=core.read(I/'threats.csv')
    table('Threats','Dimension|Asset|Boundary|Risk|Control|Check',[list(r.values()) for r in threats])
    tech={r['technique_id']:r['technique_name'] for r in core.read(ROOT/'data/reference/scp_techniques.csv')}
    table('SCP','EC|Criterion|Proposed SCP|Technique|Cited current sources|Status',[[f'EC{i:02}',core.criteria[f'EC{i:02}'][1],'SCP'+k,tech['SCP'+k],', '.join(r[6] for r in ec if r[1]==f'EC{i:02}' and r[5]),'PROPOSED'] for i,k in enumerate(SCP,1)])
    refmeta={(m['platform_id'],m['criterion_id']):m for m in core.metadata}
    comparisons=[]
    for p,c,_,q,relation,v,sid,loc,*_ in ec:
        old=core.ref[p,c]
        m=refmeta[p,c]
        comparisons.append([p,c,m['reference_table'],m['pdf_page'],old,v,v-old if v is not None else None,sid,loc,relation])
    table('Paper_crosswalk','Platform|Code|Table|Page|Published|AI current|Difference on observed|Source|Location|Relation',comparisons)
    table('History','ID|Target|Lookup UTC|First status|Redirect|Candidate UTC|Days before|Archive URL|Local state|Access UTC|File|SHA256|Words|Note|Reviewed',[list(r.values()) for r in oldrows])
    # Build two searching methods without feeding them the reference scores.
    compact={k:clean(v) for k,v in texts.items()}
    doc_hits={}; paired=[]
    for i,line in enumerate(patterns,1):
        c=f'EC{i:02}'
        for k,t in compact.items():
            literal=re.search(r'(?<!\w)(?:'+line.split('|')[0]+r')(?!\w)',t,re.I)
            expanded=re.search(r'(?<!\w)(?:'+line+r')(?!\w)',t,re.I)
            doc_hits[k,c]=(bool(literal),bool(expanded),expanded.group() if expanded else '')
            if k in archived:
                prev=bool(re.search(r'(?<!\w)(?:'+line+r')(?!\w)',clean(archived[k]),re.I))
                paired.append([k,c,int(prev),int(bool(expanded)),int(bool(expanded))-int(prev),'LEXICAL_ONLY'])
    table('Temporal','ID|Code|Archive hit|Current hit|Delta|Scope',paired)
    truth=[r[4]=='DIRECT' for r in ec]
    both=[];allpred=[];errors=[]
    for model,j in [('base',0),('expanded',1)]:
        pred=[]
        for row,direct in zip(ec,truth):
            p,c=row[:2]
            ids=[k for k in texts if core.sources[k]['platform_id']==p and doc_hits[k,c][j]]
            pred.append(bool(ids))
            if direct!=pred[-1]:
                errors.append([model,p,c,'FP' if pred[-1] else 'FN',','.join(ids),row[4],row[6],row[9] or row[3]])
        allpred.append(pred)
        both.append([model,*classify(pred,truth)])
    table('Search','Method|TP|FP|FN|TN|Precision|Recall|F1|Exact|Model vs AI kappa',both)
    table('Errors','Method|Platform|Code|Type|Matched sources|AI category|AI source|Check',errors)
    table('Search_raw','Source|Code|Base hit|Expanded hit|Matched text',[[k,c,int(x),int(y),z] for (k,c),(x,y,z) in doc_hits.items()])
    # Ablation: keep labels fixed and suppress one whole document each time.
    ablation=[]
    for omit in sorted(texts):
        remaining=[any(k!=omit and core.sources[k]['platform_id']==r[0] and doc_hits[k,r[1]][1] for k in texts) for r in ec]
        metric=classify(remaining,truth)
        ablation.append([omit,core.sources[omit]['platform_id'],sum(allpred[1])-sum(remaining),*metric[:7],metric[6]-both[1][7]])
    table('Ablation','Removed|Platform|Lost hits|TP|FP|FN|TN|Precision|Recall|F1|Delta vs expanded',ablation)
    notes=(I/'source_notes.txt').read_text('utf8').splitlines()
    require(len(notes)==19,'Source notes')
    table('Source_scope','ID|Actual scope|Review note',[[f'SRC{i:03}',*note.split('|',1)] for i,note in enumerate(notes,1)])
    temporal=[]
    for k,body in sorted(archived.items()):
        for i,line in enumerate(patterns,1):
            x=re.search(r'(?<!\w)(?:'+line+r')(?!\w)',clean(body),re.I)
            if x:
                temporal.append([k,f'EC{i:02}',locate(body,x.group()),x.group(),clean(body)[max(0,x.start()-85):x.end()+85],'PENDING'])
    table('Archive_hits','ID|Code|Location|Anchor|Context|Review',temporal)
    table('Archive_window','Maximum gap days|Eligible captures|Readable pairs|Total sources',[[n,sum(0<=int(r['days_before'])<=n for r in oldrows),sum(0<=int(r['days_before'])<=n and r['id'] in archived for r in oldrows),19] for n in (0,7,14,30,60,90,180)])
    # Paired bootstrap clustered on criterion (same EC for all platforms).
    rounds=[];rawdraws=[]
    for seed in core.SEEDS:
        rng=random.Random(seed)
        tick=time.perf_counter()
        tracemalloc.start()
        deltas=[]
        for b in range(2000):
            picks=rng.choices(range(21),k=21)
            ids=[i+21*j for i in picks for j in range(5)]
            f1=[classify([v[i] for i in ids],[truth[i] for i in ids])[6] for v in allpred]
            if None in f1:continue
            delta=f1[1]-f1[0];deltas.append(delta)
            rawdraws.append([seed,b+1,*f1,delta])
        elapsed=time.perf_counter()-tick;peak=tracemalloc.get_traced_memory()[1];tracemalloc.stop()
        deltas.sort()
        rounds.append([seed,len(deltas),statistics.mean(deltas),deltas[int(len(deltas)*.025)-1],deltas[int(len(deltas)*.975)-1],elapsed,peak])
    with (out/'raw_bootstrap.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['seed','sample','base_F1','expanded_F1','difference']);w.writerows(rawdraws)
    table('Rounds','Seed|N|Mean delta F1|P2.5|P97.5|Seconds|Peak Python bytes',rounds)
    # Publication table is a separate source. Do not interpret change as effectiveness.
    observed={(r[0],r[1]):r[5] for r in ec if r[5] is not None}
    comparison=core.compare(observed,core.ref)
    table('Interpretation','Measure|Scope',[
      ['AI levels','Provisional. Empty = insufficient evidence. Never copied into human sheets.'],
      ['Agreement','Search compares lexical hits with AI direct labels on this corpus. Not inter-rater agreement.'],
      ['Paper','Current and published values differ in scope, dates and coding.'],
      ['Temporal','Keyword differences only. History not verified. Empty if no paired documents.'],
      ['Privacy','Deletion of an account alone does not establish erasure of personal data.'],
      ['Missing','Coverage here means located/expected. No safety ranking.']])
    from longitudinal import build
    longitudinal=build(table,archived,oldrows,texts,findings,core,I,locate)
    wb=core.book()
    for name,(headers,rows) in tables.items():
        widths=[min(55,max(14,len(h)+3,max((len(str(row[j])) for row in rows),default=0)+1)) for j,h in enumerate(headers)]
        sheet=core.table(wb,name,headers,rows,widths)
        for i,row in enumerate(rows,2):
            sheet.row_dimensions[i].height=max(28,16*max(1+len(str(x))//max(int(w*.84),1) for x,w in zip(row,widths)))
            for j,value in enumerate(row,1):
                if isinstance(value,float):sheet.cell(i,j).number_format='0.0000'
    wb.active=wb['Matched']
    wb.save(out/'DT160_results.xlsx')
    metrics=dict(longitudinal=longitudinal,created=datetime.now(timezone.utc).isoformat(),python=sys.version.split()[0],openpyxl=openpyxl.__version__,system=platform.system(),machine=platform.machine(),seconds=time.perf_counter()-start,
        texts=len(texts),words=sum(len(t.split()) for t in texts.values()),
        paper_sum=sum(core.ref.values()),paper_vs_ai_observed_only=comparison,provisional=aggregates,dimensions=dims,models=both,rounds=rounds,
        history_states=dict(Counter(r['state'] for r in oldrows)),paired_documents=len(archived),
        input_sha256={str(p.relative_to(ROOT)):core.sha(p) for p in [*I.glob('*.*'),*I.glob('txt/*.txt'),*HERE.glob('*.py'),ROOT/'dt160/rubric.txt',ROOT/'run_all.py',*sorted((ROOT/'dt160').glob('*.py'))]})
    write(out/'metrics.json',metrics)
    print('CURRENT',len(texts),'WORDS',metrics['words'],'HISTORY',metrics['history_states'])
    for row in aggregates:
        if row[1]=='ALL':print(row[0], 'PROVISIONAL',row[3],'/',row[2])
    print('F1 in-sample:',[round(r[7],4) for r in both])
    return metrics
