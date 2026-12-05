import sys,re
fn,pat=sys.argv[1],sys.argv[2]; w=int(sys.argv[3]) if len(sys.argv)>3 else 350
t=open(fn,errors='ignore').read().split('\f')
for i,p in enumerate(t,1):
  s=re.sub(r'([a-zà-ÿ])- ([a-zà-ÿ])',r'\1\2',' '.join(p.split()))
  for m in re.finditer(pat,s,re.I):
    print(f'[p{i}] ...{s[max(0,m.start()-w):m.end()+w]}...\n')
