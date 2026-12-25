"""DT160 one-command runner. Inputs in the parent project are read-only."""
import argparse, sys, json, csv
from pathlib import Path
from datetime import datetime, timezone
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'study'))
from experiment import run_experiment,core,write,I,js
from openpyxl import load_workbook
from openpyxl.chart import BarChart,Reference

def current(base,out):
    rows=[]
    folder=base/'dt160/work/files'
    for m in js(I/'quality.json')['results']:
        p=folder/m['file']
        if p.resolve().parent!=folder.resolve():raise ValueError('Unsafe location')
        digest=core.sha(p) if p.is_file() else ''
        rows.append([m['id'],m['file'],digest,'MATCH' if digest==m['sha256'] else 'MISMATCH' if digest else 'TEXT_ONLY'])
    with (out/'local_files.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(['Source','File','Local SHA256','Status'])
        writer.writerows(rows)
    return {k:sum(r[-1]==k for r in rows) for k in ('MATCH','MISMATCH','TEXT_ONLY')}

def chart(out):
    path=out/'DT160_results.xlsx'
    book=load_workbook(path)
    for name,col,n,title,limit,position in [
        ('Dimensions',7,5,'Số ô có bằng chứng trực tiếp theo nhóm',15,'A9'),
        ('Search',6,2,'Đối chiếu với nhãn AI trên cùng tập dữ liệu',1,'A6')]:
        sheet=book[name]
        ch=BarChart()
        ch.type='col'
        ch.width=22
        ch.height=10
        ch.y_axis.scaling.min=0
        ch.y_axis.scaling.max=limit
        ch.title=title
        ch.add_data(Reference(sheet,min_col=col,max_col=col+(2 if limit==1 else 0),min_row=1,max_row=n+1),titles_from_data=True)
        ch.set_categories(Reference(sheet,min_col=1,min_row=2,max_row=n+1))
        if limit==15:ch.legend=None
        sheet.add_chart(ch,position)
    book.save(path)
    book.close()

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sync',action='store_true',help='Retry eligible public archive captures')
    parser.add_argument('--workspace',type=Path,default=ROOT.parent)
    args=parser.parse_args()
    base=args.workspace.resolve()
    out=ROOT/'runs'/datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S_%f')
    out.mkdir(parents=True)
    print('Output:',out,flush=True)
    stats=current(base,out)
    print('Local originals:',stats,flush=True)
    m=run_experiment(base,args.sync,out)
    chart(out)
    parent=base/'dt160/work'
    if (parent/'sources.xlsx').is_file():core.W=parent
    core.OUT=out/'human'
    m['local_files']=stats
    m.pop('human_kappa',None)
    m['human_input']='bundled' if core.W==ROOT/'dt160/work' else 'external'
    try:
        core.load()
        core.analyze()
        human=js(core.OUT/'metrics.json')
        m['human']={k:human[k] for k in ['ratings','expected','verified_documents','paired_changes']}
    except Exception as exc:
        m['human']={'error':str(exc)}
        print('Check human inputs:',exc)
    write(out/'metrics.json',m)
    write(out/'sha256.json',{p.relative_to(out).as_posix():core.sha(p) for p in sorted(out.rglob('*')) if p.is_file()})
    print('OPEN:',out/'DT160_results.xlsx')
    if stats['MISMATCH'] or 'error' in m['human']:
        sys.exit('Review local_files.csv or metrics.json. Snapshot analysis kept separate.')
if __name__=='__main__':main()
