import csv,re,unicodedata
def norm(s): s=unicodedata.normalize('NFKC',s).lower(); s=re.sub(r'\u00ad\s*|[\x00-\x08\x0b\x0e-\x1f]','',s); s=re.sub(r'-\s+','',s); return re.sub(r'[^a-z0-9€%]+',' ',s).strip()
docs={}
for party,f,off in [('D66','d66.txt',0),('VVD','vvd.txt',0),('CDA','cda.txt',-1)]:
  P=open(f,errors='ignore').read().split('\f'); docs[party]=[(i+1+off,norm(p)) for i,p in enumerate(P)]
L=open('glpvda.txt',errors='ignore').read().split('\n')
foot=[(i,int(m.group(1))) for i,l in enumerate(L) for m in [re.search(r'GroenLinks-PvdA\s+(\d+)\s+Verkiezingsprogramma',l)] if m]
chunks=[];prev=0
for i,p in foot: chunks.append((p,norm(' '.join(L[prev:i+1])))); prev=i+1
docs['GL-PvdA']=chunks
import sys
for party,f in [('PVV','PVV'),('JA21','JA21'),('FvD','FVD'),('BBB','BBB'),('SP','SP'),('DENK','DENK'),('PvdD','PvdD'),('SGP','SGP'),('CU','CU'),('50PLUS','50PLUS'),('Volt','Volt')]:
  P=open(f+'.ptxt',errors='ignore').read().split('\f'); docs[party]=[(i+1,norm(p)) for i,p in enumerate(P)]
  import os
  if os.path.exists(f+'.plain'): docs[party]+=[(i+1,norm(p)) for i,p in enumerate(open(f+'.plain',errors='ignore').read().split('\f'))]
for r in csv.DictReader(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')+'/data/codes.tsv'),delimiter='\t'):
  if r['party'] not in docs or 'Engelse' in r['page'] or 'Clingendael' in r['page']: continue
  q=norm(r['quote']); w=q.split()
  hit=None
  for n in (len(w),8,5):
    k=' '.join(w[:n])
    for pg,t in docs[r['party']]:
      if k and k in t: hit=(pg,n);break
    if hit:break
  print(r['party'],r['issue'],r['opt'],'opgegeven p',r['page'],'->',('NIET GEVONDEN' if not hit else f"p{hit[0]}"+('' if hit[1]==len(w) else f" (deels {hit[1]}w)")))
