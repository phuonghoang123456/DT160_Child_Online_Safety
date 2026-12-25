"""AI-assisted evidence, kept apart from human ratings."""
import re,json,csv
from collections import Counter
from pathlib import Path
from history import clean,ROOT

def build(table,archived,history,texts,findings,core,I,locate):
    hashes=json.loads((I/'expected_archives.json').read_text())
    byid={r['id']:r for r in history}
    approved={k:t for k,t in archived.items() if hashes.get(k)==byid[k]['sha256']}
    extra={}
    for line in (I/'historical_review.psv').read_text('utf8').splitlines():
        p,c,v,k,a,n=line.split('|')
        assert (p,c) not in extra
        extra[p,c]=(int(v),f'SRC{int(k):03}',a,n)
    evidence=[];cross=[];gaps=[];scp=[]
    def snippet(body,anchor):
        if not anchor:return ''
        t=clean(body)
        m=re.search(re.escape(clean(anchor)),t,re.I)
        return t[max(0,m.start()-105):m.end()+135] if m else ''
    for p,c,g,q,relation,now,sid,loc,anchor,note,action,_ in findings:
        rule=core.criteria[c][2]
        old,k,a,n=extra.get((p,c),(None,'','',''))
        why='Khác nguồn' if k!=sid else 'Cùng nguồn'
        if k and core.sources[k]['platform_id']!=p:raise ValueError(k+c)
        context=snippet(approved.get(k,''),a)
        if not context or old is None:
            old=None
            n='Thiếu văn bản đúng phiên bản.' if k and k not in approved else 'Chưa đủ căn cứ. '+rule
        if not context:k=a=''
        pos=locate(approved[k],a) if context else ''
        same=old is not None and now is not None and sid==k
        delta=now-old if same else None
        why=why if now and old else 'Thiếu ít nhất một kỳ'
        paper=core.ref.get((p,c))
        evidence.append([p,c,q,old,k,pos,a,context,n,now,sid,loc,snippet(texts.get(sid,''),anchor),why,delta,'AI_PENDING'])
        cross.append([p,c,g,paper,old,now,k,sid,delta,old-paper if old and paper is not None else None])
        if c.startswith('X') and (not now or now==1):gaps.append([p,c,g,'Cần tìm thêm' if not now else 'Chưa rõ quy trình',q,rule,sid,loc])
    assert len(cross)==len(set((x[0],x[1]) for x in cross))==180
    table('Full_evidence','Platform|Code|Question|Old AI|Old ID|Position|Anchor|Historical context|Note|Current AI|Current ID|Position now|Current context|Pair|Delta same ID|Status',evidence)
    table('Two_periods','Platform|Code|Group|Paper|Historical AI|Current AI|Old ID|Current ID|Delta same ID|Old minus reference',cross)
    table('Review_queue','Platform|Code|Group|Issue|Question|Check|Current ID|Position',gaps)
    totals=[];sensitivity=[]
    for prefix in ['EC','X']:
        for p in ['ALL',*core.labels]:
            group=[r for r in cross if r[1].startswith(prefix) and p in ['ALL',r[0]]]
            delta=Counter(r[8] for r in group)
            valid=[r for r in group if r[4] and r[5]]
            totals.append([prefix,p,len(group),sum(bool(r[4]) for r in group),sum(bool(r[5]) for r in group),len(valid),len(group)-delta[None],delta[-1],delta[0],delta[1]])
            if p=='ALL':
                for limit in (0,7,14,30,60,90,180):
                    subset=[r for r in group if r[4] and int(byid[r[6]]['days_before'])<=limit]
                    sensitivity.append([prefix,limit,len(subset),sum(r[8]!=None for r in subset),sum(r[8]==0 for r in subset)])
    table('Matched','Scale|Platform|Expected|Old AI|Current AI|Both periods|Same source|Lower|Equal|Higher',totals)
    table('Lag_sensitivity','Scale|Maximum days|Old observations|Same source pairs|Equal',sensitivity)
    tech={x['technique_id']:x['technique_name'] for x in core.read(ROOT/'data/reference/scp_techniques.csv')}
    threats=core.read(I/'threats.csv')
    for r in threats:
        cells=[x for x in cross if x[2]==r['dimension']]
        for j in {'Chat':[2,17],'Reporting':[6,10],'Privacy':[11,12],'Moderation':[9,10],'Parental Controls':[1,6]}[r['dimension']]:
            code=f'SCP{j:02}'
            scp.append([r['dimension'],r['risk'],r['control'],code,tech[code],sum(bool(x[4]) for x in cells),sum(bool(x[5]) for x in cells),len(cells),r['review'],'PROPOSED'])
    table('Risk_controls','Dimension|Risk|Control|SCP|Technique|Old AI|Current AI|Expected|Check|Status',scp)
    distance=[]
    def shingles(t):
        words=re.findall(r"\w+",t.casefold())
        return set(zip(*(words[j:] for j in range(5))))
    for k,t in sorted(approved.items()):
        past=shingles(t);present=shingles(texts[k]);inter=len(past&present)
        distance.append([k,core.sources[k]['platform_id'],len(t.split()),len(texts[k].split()),len(past),len(present),inter,inter/len(past|present) if past or present else None])
    table('Text_overlap','ID|Platform|Historical words|Current words|Old 5-grams|Current 5-grams|Shared|Jaccard',distance)
    diagnostics=[]
    for k,r in byid.items():
        status=r['state']
        note='Đối chiếu được mã băm. Chưa xác minh thủ công.' if k in approved else 'Cần xem lại phiên bản.'
        if k=='SRC002' and status=='EXCLUDED_AFTER_TARGET':note='Lưu sau mốc 90 ngày. Loại khỏi phân tích.'
        if k=='SRC008' and r['sha256']==hashes[k] and r['file']:
            raw=(ROOT/'study/archive_cache'/r['file']).read_text('utf8')
            state=json.loads(json.JSONDecoder().raw_decode(raw.split('window.__epic_fortnite_state = ')[1])[0])
            note='HTML động. EulaStore có '+str(len(state['EulaStore']['availableEulas']))+' mục lựa chọn. Mẫu trang '+state['CmsStore']['pages']['eula']['data']['_templateName']+'. Không đủ nội dung điều khoản.'
        diagnostics.append([k,status,r['days_before'],r['word_count'],r['sha256']==hashes.get(k) if r['sha256'] else None,note])
    table('Archive_audit','ID|Status|Lag days|Words|Matches supplied digest|Note',diagnostics)
    table('Read_me','Sheet|Meaning',[
        ['Text_overlap','Jaccard trên tập cụm 5 từ liên tiếp. Độ trùng văn bản có thể chịu ảnh hưởng của menu, OCR và thay đổi cấu trúc.'],
        ['Matched','Điểm AI thăm dò. Trống là chưa đủ căn cứ. Không thay cho đánh giá độc lập.'],
        ['Full_evidence','Tìm trong toàn văn bằng cụm từ hiện tại và danh sách bổ sung. Mức 1 cho mô tả chung, 2 cho chi tiết theo tiêu chí. Các nhãn lịch sử được lưu riêng, có tham khảo cụm từ hiện tại nên không độc lập.'],
        ['Two_periods','Chỉ so chênh lệch cùng mã nguồn và đủ hai mức. Tài liệu có thể đổi phạm vi. Không đo thay đổi an toàn thực tế.'],
        ['Lag_sensitivity','Giữ lại bản lưu trước mốc trong số ngày đã chọn.'],
        ['Risk_controls','Ánh xạ đề xuất theo nhóm. Không chứng minh kỹ thuật đã triển khai.'],
        ['Review_queue','Phân biệt thiếu bằng chứng với hướng dẫn còn chung chung. Không quy thiếu bằng chứng thành 0.']])
    return dict(archive_texts=len(approved),words=sum(len(t.split()) for t in approved.values()),matched=totals,queue=len(gaps))
