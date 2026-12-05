import sys,re
fn,pat=sys.argv[1],sys.argv[2]
t=open(fn,errors='ignore').read()
pages=t.split('\f') if '\f' in t else [t]
for i,p in enumerate(pages,1):
  lines=p.split('\n')
  for j,l in enumerate(lines):
    if re.search(pat,l,re.I):
      ctx=' '.join(x.strip() for x in lines[max(0,j-1):j+3])
      print(f'[p{i}] {re.sub(" +"," ",ctx)[:330]}')
