"""DT160 - local English OCR fallback for the current document audit."""
import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
import audit_current as audit
import pymupdf

WORK = audit.WORK
TARGETS = ['SRC001', 'SRC008', 'SRC009']
ROOT = WORK/'ocr'
native = audit.extract

def engine():
    choices = [shutil.which('tesseract')]
    for key in ('ProgramFiles','ProgramFiles(x86)','LOCALAPPDATA'):
        if os.getenv(key):
            for sub in ('','Programs'):
                choices.append(Path(os.environ[key])/sub/'Tesseract-OCR'/'tesseract.exe')
    for exe in choices:
        if exe and Path(exe).is_file():
            langs = subprocess.check_output([str(exe),'--list-langs'],timeout=20).decode(errors='replace')
            if 'eng' not in langs.splitlines():
                sys.exit('Missing English data (eng.traineddata). Check Tesseract installation.')
            return str(exe)
    sys.exit('Tesseract missing. Run: winget install --id tesseract-ocr.tesseract -e')

def page_text(page, exe, dpi, path, refresh):
    if path.exists() and not refresh:
        return path.read_text(encoding='utf8')
    pix = page.get_pixmap(dpi=dpi,colorspace=pymupdf.csGRAY,alpha=False)
    proc = subprocess.run([exe,'stdin','stdout','-l','eng','--dpi',str(dpi)],
                          input=pix.tobytes('png'),capture_output=True,timeout=300)
    if proc.returncode:
        raise RuntimeError(proc.stderr.decode(errors='replace')[:500])
    value=proc.stdout.decode('utf8').strip()
    tmp=path.with_suffix('.tmp')
    tmp.write_text(value,encoding='utf8')
    tmp.replace(path)
    return value

def run(args):
    exe=engine()
    version=subprocess.check_output([exe,'--version'],stderr=subprocess.STDOUT).decode(errors='replace').splitlines()[0]
    print(version,flush=True)
    ROOT.mkdir(exist_ok=True)
    cache={}
    reports=[]
    previews=[]
    for k in TARGETS:
        path=WORK/'files'/f'{k}_current.pdf'
        key=audit.digest(path.read_bytes())
        folder=ROOT/f'{k}_{key[:16]}_{args.dpi}'
        folder.mkdir(exist_ok=True)
        pages=[]
        with pymupdf.open(path) as doc:
            if not len(doc) or doc.needs_pass:
                raise ValueError(str(path))
            for i in range(1 if args.preview else len(doc)):
                page=doc[i]
                text=page.get_text().strip()
                method='native'
                if not text:
                    method='ocr'
                    text=page_text(page,exe,args.dpi,folder/f'p{i+1:03}.txt',args.refresh)
                pages.append(text)
                n=len(text.split())
                print(f'{k} {i+1}/{len(doc)} {method} {n} words', 'REVIEW' if n<20 else '',flush=True)
                reports.append(dict(id=k,sha256=key,page=i+1,words=n,method=method,review_short=n<20))
            if args.preview:
                previews.append(k+'\n'+(pages[0] or '[NO TEXT]'))
            else:
                cache[key]=(doc.metadata.get('title') or '', '\n\f\n'.join(pages),len(doc))
    prefix='preview' if args.preview else 'full'
    (ROOT/(prefix+'.json')).write_text(json.dumps(dict(engine=version,dpi=args.dpi,pages=reports),indent=2),encoding='utf8')
    if args.preview:
        (ROOT/'preview.txt').write_text('\n\n'.join(previews),encoding='utf-8-sig')
        print('OPEN:', ROOT/'preview.txt')
        return
    def enhanced(raw,ext):
        if ext=='.pdf':
            key=audit.digest(raw)
            if key in cache:
                return cache[key]
        return native(raw,ext)
    audit.extract=enhanced
    try:
        audit.main(args.apply)
    finally:
        audit.extract=native
    print('SHORT PAGES TO REVIEW:',[(r['id'],r['page']) for r in reports if r['review_short']])
    print('PAGE REPORT:', ROOT/'full.json')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    mode=p.add_mutually_exclusive_group()
    mode.add_argument('--preview',action='store_true')
    mode.add_argument('--apply',action='store_true',help='Fill eligible empty technical cells using audit_current')
    p.add_argument('--dpi',type=int,choices=[150,200,250,300],default=200)
    p.add_argument('--refresh',action='store_true',help='Reprocess cached pages')
    try:
        run(p.parse_args())
    except (OSError,ValueError,RuntimeError,subprocess.SubprocessError) as err:
        sys.exit('CHECK: '+str(err))
