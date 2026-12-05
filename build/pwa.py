"""Maakt de GitHub-site installeerbaar als webapp (manifest, iconen, service worker).
Draai na het kopiëren van index.html en klassiek.html naar docs/."""
import os,json
from PIL import Image,ImageDraw,ImageFont
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','docs')
NAVY=(15,34,51);LIGHT=(238,241,243)
def icon(n,pad):
    im=Image.new('RGB',(n,n),NAVY);d=ImageDraw.Draw(im)
    f=ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf',int(n*(0.62-pad)))
    b=d.textbbox((0,0),'S',font=f);w,h=b[2]-b[0],b[3]-b[1]
    d.text(((n-w)/2-b[0],(n-h)/2-b[1]),'S',font=f,fill=LIGHT)
    return im
for n in (192,512):icon(n,0).save(f'{R}/icons/icon-{n}.png');icon(n,.16).save(f'{R}/icons/maskable-{n}.png')
icon(180,0).save(f'{R}/icons/apple-touch-icon.png')
json.dump({"name":"Stemwijzer met gevolgen","short_name":"Stemwijzer","description":"Een stemwijzer die laat zien wat je politieke keuzes betekenen en kosten.","lang":"nl","start_url":"./","scope":"./","display":"standalone","background_color":"#fcfcfa","theme_color":"#0f2233",
 "icons":[{"src":"icons/icon-192.png","sizes":"192x192","type":"image/png"},{"src":"icons/icon-512.png","sizes":"512x512","type":"image/png"},{"src":"icons/maskable-192.png","sizes":"192x192","type":"image/png","purpose":"maskable"},{"src":"icons/maskable-512.png","sizes":"512x512","type":"image/png","purpose":"maskable"}]},open(f'{R}/manifest.webmanifest','w'),ensure_ascii=False,indent=1)
open(f'{R}/sw.js','w').write("""// Netwerk eerst, zodat updates direct doorkomen; offline valt hij terug op de laatst bewaarde versie.
const C='stemwijzer-v1';const PRE=['./','index.html','klassiek.html','data.json','manifest.webmanifest','icons/icon-192.png'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(C).then(c=>c.addAll(PRE)).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==C).map(x=>caches.delete(x)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{const r=e.request;if(r.method!=='GET')return;const same=new URL(r.url).origin===location.origin;
 if(!same&&!r.url.includes('fonts.g'))return;
 e.respondWith(fetch(r).then(res=>{if(res.ok||res.type==='opaque'){const cp=res.clone();caches.open(C).then(c=>c.put(r,cp))}return res}).catch(()=>caches.match(r,{ignoreSearch:true}).then(m=>m||caches.match('index.html'))))});
""")
HEAD='<link rel="manifest" href="manifest.webmanifest">\n<meta name="theme-color" content="#0f2233">\n<link rel="icon" href="icons/icon-192.png">\n<link rel="apple-touch-icon" href="icons/apple-touch-icon.png">\n<meta name="apple-mobile-web-app-capable" content="yes">\n<meta name="apple-mobile-web-app-title" content="Stemwijzer">\n'
REG='<script>if(\'serviceWorker\' in navigator)addEventListener(\'load\',()=>navigator.serviceWorker.register(\'sw.js\').catch(()=>{}))</script>\n'
for f in ('index.html','klassiek.html'):
    p=f'{R}/{f}';s=open(p).read()
    if 'manifest.webmanifest' not in s:
        s=s.replace('<meta name="viewport"',HEAD+'<meta name="viewport"',1)
        s=s.replace('</body>',REG+'</body>',1)
    open(p,'w').write(s)
print('ok')
