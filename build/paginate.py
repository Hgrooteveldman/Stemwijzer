import re,sys
def pages(name):
  t=open(name+'.txt',errors='ignore').read()
  out={}
  if name=='PvdD':
    parts=re.split(r'\n(\d+) Verkiezingsprogramma Partij voor de Dieren',t)
    for i in range(1,len(parts),2): out[int(parts[i])]=out.get(int(parts[i]),'')+parts[i+1]
  elif name=='Volt':
    parts=re.split(r'VERKIEZINGSPROGRAMMA\nVolt Nederland',t)
    for i,p in enumerate(parts[1:],1): out[i]=p
  elif name=='BBB':
    parts=re.split(r'\n(\d*)\n?BBB VERKIEZINGSPROGRAMMA 2025 - 2029',t)
    for i in range(1,len(parts),2):
      if parts[i]: out[int(parts[i])]=parts[i+1]
  return out
if __name__=='__main__':
  for n in ['PvdD','Volt','BBB']:
    o=pages(n); print(n,len(o),min(o),max(o))
    open(n+'.ptxt','w').write('\f'.join(o.get(i,'') for i in range(1,max(o)+1)))
