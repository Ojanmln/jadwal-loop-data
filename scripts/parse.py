import pdfplumber,re,json,sys,collections
TIME=re.compile(r'^\d{1,2}[:.]\d\d$')
CODE=re.compile(r'^[A-Z]{2,5}$')
def cx(w): return (w['x0']+w['x1'])/2
def parse(path,verbose=False):
    pdf=pdfplumber.open(path);tables=[]
    for pn,p in enumerate(pdf.pages):
        W=p.extract_words(keep_blank_chars=False)
        lines=collections.defaultdict(list)
        for w in W: lines[round(w['top'])].append(w)
        ys=sorted(lines)
        # title lines
        nos=[w for w in W if w['text'] in('NO.','No.','NO')]
        if not nos: continue
        nos.sort(key=lambda w:w['x0'])
        # segments
        segx=[w['x0']-4 for w in nos]+[p.width+1]
        for si,nw in enumerate(nos):
            x0,x1=segx[si],segx[si+1]
            inseg=lambda w:x0<=w['x0']<x1
            # header codes line: line below NO. with >=3 codes
            hdr=None
            BAD=('NO','KA','RELASI','NOMOR','STASIUN','KETERANGAN')
            for y in ys:
                if y<nw['top']-12 or y>nw['top']+30: continue
                cs=[w for w in lines[y] if inseg(w) and CODE.match(w['text']) and w['text'] not in BAD]
                if len(cs)>=3:
                    cs=[w for yy in ys if y-1<=yy<=y+4 for w in lines[yy] if inseg(w) and CODE.match(w['text']) and w['text'] not in BAD]
                    hdr=(max(round(w['top']) for w in cs),cs);break
            if not hdr: continue
            hy,cs=hdr
            cols=[(cx(w),w['text']) for w in sorted(cs,key=lambda w:w['x0'])]
            gap=min(b[0]-a[0] for a,b in zip(cols,cols[1:])) if len(cols)>1 else 40
            # title
            tl=[w for y in ys if nw['top']-60<y<nw['top']-8 for w in lines[y] if inseg(w)]
            title=' '.join(w['text'] for w in sorted(tl,key=lambda w:(round(w['top']),w['x0'])))
            rel_w=[w for w in W if inseg(w) and w['text']=='RELASI' and abs(w['top']-nw['top'])<6]
            ket_w=[w for w in W if inseg(w) and w['text'].startswith('KETERANGAN')]
            relx=rel_w[0]['x0']-8 if rel_w else nw['x0']+40
            firstcol=cols[0][0]-gap/2
            # anchors
            anchors=[w for w in W if inseg(w) and w['top']>hy+3 and re.fullmatch(r'\d{1,3}',w['text']) and abs(w['x0']-nw['x0'])<10]
            anchors.sort(key=lambda w:w['top'])
            rows=[]
            for i,a in enumerate(anchors):
                ay=a['top']
                prev=anchors[i-1]['top'] if i else hy
                nxt=anchors[i+1]['top'] if i+1<len(anchors) else 1e9
                lo=max(ay-3.6,(prev+ay)/2);hi=min(ay+3.6,(ay+nxt)/2)
                ws=[w for w in W if inseg(w) and lo<=w['top']<=hi and w is not a]
                kaw=[w for w in ws if w['x0']<relx and w['x0']>a['x1']]
                ka=re.findall(r'\d{3,4}[A-Z]?','  '.join(w['text'] for w in sorted(kaw,key=lambda w:w['x0'])))
                ws2=[w for w in W if inseg(w) and (prev+ay)/2<w['top']<(ay+nxt)/2 and w is not a]
                kaw=[w for w in ws2 if w['x0']<relx and w['x0']>a['x1']]
                ka=re.findall(r'\d{3,4}[A-Z]?','  '.join(w['text'] for w in sorted(kaw,key=lambda w:w['x0'])))
                relw=[w for w in ws2 if a['x1']<w['x0']<firstcol and not TIME.match(w['text']) and (re.search('[A-Za-z]',w['text']) or (w['text']=='-' and w['x0']>relx-25))]
                rel=' '.join(w['text'] for w in sorted(relw,key=lambda w:(round(w['top']/3),w['x0'])))
                rel=re.sub(r'\s*-\s*','-',rel).replace('- ','-')
                times={}
                notew=[]
                for w in ws:
                    if w['x0']<firstcol: continue
                    t=w['text']
                    if TIME.match(t) or t=='Ls':
                        c=min(cols,key=lambda q:abs(q[0]-cx(w)))
                        if abs(c[0]-cx(w))<gap*0.75:
                            times[c[1]]=t.replace('.',':').zfill(5) if t!='Ls' else 'Ls';continue
                    notew.append(w)
                note=' '.join(w['text'] for w in sorted(notew,key=lambda w:(round(w['top']),w['x0'])))
                rows.append({'no':int(a['text']),'ka':ka,'rel':rel,'t':times,'note':note})
            tables.append({'page':pn+1,'title':title,'st':[c[1] for c in cols],'rows':rows})
    return tables
if __name__=='__main__':
    T=parse(sys.argv[1])
    json.dump(T,open(sys.argv[2],'w'))
    for t in T: print(t['page'],len(t['rows']),t['title'][:90],'|',' '.join(t['st']))
