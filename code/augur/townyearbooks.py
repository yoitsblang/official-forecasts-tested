"""Reads the balance and spending lines out of the state yearbooks for F540 (needs pymupdf): python townyearbooks.py"""
import pymupdf,re,csv,collections
D='AUGUR_DATA/townreserve/'; W=csv.writer(open(D+'old.csv','w',newline='',encoding='utf8')); W.writerow(['src','town','y','bal','out'])
num=lambda s: None if not re.search(r'\d',s) else (-1 if '(' in s else 1)*int(re.sub(r'[^\d]','',s))
for src in ('p2007','p2010','p2013'):
    d=pymupdf.open(D+src+'.pdf'); n=bad=0
    for p in d:
        t=p.get_text()
        if not re.search(r'FISCAL\s+YEARS\s+ENDED',t) or 'Total Fund Balance' not in t: continue
        L=collections.defaultdict(list)
        for x0,y0,x1,y1,w,*_ in p.get_text('words'):
            r=pymupdf.Rect(x0,y0,x1,y1)*p.rotation_matrix; r.normalize(); x0,y0,x1,y1=r
            L[round((y0+y1)/2/2.5)].append((x0,x1,w))
        rows=[(y,sorted(v)) for y,v in sorted(L.items())]
        yr=None; got={}
        def line(y):  # merge neighbours
            return sorted(sum([v for yy,v in rows if abs(yy-y)<=1],[]))
        for y,v in rows:
            z=[((a+b)/2,int(w)) for a,b,w in line(y) if re.fullmatch(r'20\d\d',w)]
            if yr is None and len(z)>=6: yr=sorted(z)[-5:]
            s=' '.join(w for a,b,w in line(y))
            for k,q in (('bal','Total Fund Balance'),('out','Total Expenditures and Other')):
                if q in s and k not in got: got[k]=[((a+b)/2,num(w)) for a,b,w in line(y) if re.fullmatch(r'\(?\$?\(?[\d,]{1,}\)?',w) and num(w) is not None]
        name=next((l.strip() for l in t.split('\n') if l.strip() and l.strip().upper()==l.strip() and re.search('[A-Z]{3}',l) and 'FISCAL' not in l),'?')
        if not yr or len(got.get('bal',[]))!=5 or len(got.get('out',[]))!=5: bad+=1; print('skip',src,p.number,name,yr and [a for _,a in yr],{k:len(v) for k,v in got.items()}); continue
        n+=1
        for (x,y),(a,b),(c,e) in zip(sorted(yr),sorted(got['bal']),sorted(got['out'])): W.writerow([src,name,y,b,e])
    print(src,len(d),'towns',n,'bad',bad)
