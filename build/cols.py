import pdfplumber,sys
src,name=sys.argv[1],sys.argv[2]
def coltext(words,x0,x1):
  ws=[w for w in words if x0<=(w['x0']+w['x1'])/2<x1]
  if not ws: return ''
  lo,hi=int(min(w['x0'] for w in ws)),int(max(w['x1'] for w in ws))+1
  cov=[0]*(hi-lo+1)
  for w in ws:
    for x in range(int(w['x0'])-lo,int(w['x1'])-lo+1): cov[x]+=1
  cuts=[];run=0
  for i,c in enumerate(cov):
    if c<=2: run+=1
    else:
      if run>=9: cuts.append(lo+i-run//2-1)
      run=0
  bounds=[lo]+cuts+[hi+1]; out=[]
  for a,b in zip(bounds,bounds[1:]):
    cw=sorted([w for w in ws if a<=w['x0']<b],key=lambda w:(round(w['top']/3),w['x0']))
    lines=[];cur=None
    for w in cw:
      k=round(w['top']/3)
      if cur is None or abs(k-cur)>1: lines.append([]);cur=k
      lines[-1].append(w['text'])
    out.append('\n'.join(' '.join(l) for l in lines))
  return '\n\n'.join(out)
pages={}
with pdfplumber.open(src) as pdf:
  for pi,pg in enumerate(pdf.pages,1):
    words=pg.extract_words(keep_blank_chars=False,use_text_flow=False)
    W=pg.width
    if W<700 or len(sys.argv)>3: pages[pi]=coltext(words,0,W)
    else:
      pages[2*pi-2]=coltext(words,0,W/2); pages[2*pi-1]=coltext(words,W/2,W)
m=max(pages); open(name+'.ptxt','w').write('\f'.join(pages.get(k,'') for k in range(1,m+1)))
print(name,m)
