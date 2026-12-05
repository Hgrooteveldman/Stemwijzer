"""Bakt data.json in de twee pagina's, zodat ze als los html-bestand werken (docs/download/)."""
import os
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
S=os.path.join(R,'docs')
d=open(os.path.join(S,'data.json')).read()
os.makedirs(os.path.join(S,'download'),exist_ok=True)
for src,dst in [('klassiek.html','Stemwijzer.html'),('index.html','Stemwijzer-met-gevolgen.html')]:
    h=open(os.path.join(S,src)).read()
    a="fetch('data.json').then(r=>r.json())"
    assert h.count(a)==1,src
    h=h.replace(a,"Promise.resolve(window.__DATA__)")
    h=h.replace('<script>','<script>window.__DATA__='+d.replace('</','<\\/')+';</script>\n<script>',1)
    open(os.path.join(S,'download',dst),'w').write(h)
print('ok')
