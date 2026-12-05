import csv, json, sys
import os
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','')
KIK='https://www.cpb.nl/system/files/cpbmedia/CPB_Keuzes-in-Kaart-2027-2030.pdf'
P=[ # id, naam, zetels, programmatitel, url, cpb-hoofdstuk-url, cpb pagina's
("D66","D66",26,"Het kan wél","https://dnpprepo.ub.rug.nl/88770/43/D66%20Verkiezingsprogramma%20TK%202025-2030.pdf","https://www.cpb.nl/system/files/cpbmedia/H5-D66.pdf","62-75"),
("PVV","PVV",26,"Dit is uw land!","https://dnpprepo.ub.rug.nl/88766/1/PVV%20Verkiezingsprogramma%20TK%202025.pdf",None,None),
("VVD","VVD",22,"Sterker uit de storm","https://dnpprepo.ub.rug.nl/88735/1/VVD%20Verkiezingsprogramma%20TK%202025.pdf","https://www.cpb.nl/system/files/cpbmedia/H3-VVD.pdf","38-49"),
("GL-PvdA","GroenLinks-PvdA",20,"Een nieuwe start voor Nederland","https://dnpprepo.ub.rug.nl/88754/7/GL-PvdA%20Verkiezingsprogramma%20TK%202025-2029.pdf",KIK,"hoofdstuk 2"),
("CDA","CDA",18,"Bouwen op vertrouwen","https://dnpprepo.ub.rug.nl/88765/7/CDA%20Verkiezingsprogramma%20TK%202025%20Definitief.pdf","https://www.cpb.nl/system/files/cpbmedia/H7-CDA.pdf","86-98"),
("JA21","JA21",9,"De juiste aanpak voor Nederland","https://dnpprepo.ub.rug.nl/88762/7/JA21%20Verkiezingsprogramma%20TK%202025%20definitief.pdf","https://www.cpb.nl/system/files/cpbmedia/H11-JA21.pdf","137-149"),
("FvD","FvD",7,"Een nieuwe kans voor Nederland","https://dnpprepo.ub.rug.nl/88769/1/FVD%20Verkiezingsprogramma%20TK%202025.pdf",None,None),
("BBB","BBB",4,"BBB levert","https://dnpprepo.ub.rug.nl/88739/7/BBB%20Verkiezingsprogramma%20TK2025.pdf","https://www.cpb.nl/system/files/cpbmedia/H6-BBB.pdf","76-85"),
("SP","SP",3,"Super sociaal","https://dnpprepo.ub.rug.nl/88738/7/SP-verkiezingsprogramma-TK2025.pdf",None,None),
("DENK","DENK",3,"Nu is het moment meer dan ooit!","https://dnpprepo.ub.rug.nl/88779/1/DENK%20Verkiezingsprogramma%20TK%202025.pdf",None,None),
("PvdD","Partij voor de Dieren",3,"Natuurlijk","https://dnpprepo.ub.rug.nl/88761/7/PvdD%20Verkiezingsprogramma%20TK%202025.pdf",None,None),
("SGP","SGP",3,"Stem christelijk voor Nederland","https://dnpprepo.ub.rug.nl/88768/7/SGP%20Verkiezingsprogramma%20TK%202025-2029.pdf","https://www.cpb.nl/system/files/cpbmedia/H8-SGP.pdf","98-109"),
("CU","ChristenUnie",3,"Opstaan voor het goede","https://dnpprepo.ub.rug.nl/88763/1/CU%20Verkiezingsprogramma%20TK%202025.pdf","https://www.cpb.nl/system/files/cpbmedia/H9-ChristenUnie.pdf","110-122"),
("50PLUS","50PLUS",2,"Wij doen mee","https://www.50pluspartij.nl/wp-content/uploads/2025/09/Verkiezingsprogramma_2025-2029_50PLUS.pdf",None,None),
("Volt","Volt",1,"Doe iets nieuws","https://dnpprepo.ub.rug.nl/88740/13/Volt%20Verkiezingsprogramma%20TK%202025.pdf","https://www.cpb.nl/system/files/cpbmedia/H10-Volt.pdf","123-136"),
]
# CPB Keuzes in Kaart 2027-2030 kerncijfers. saldo/schuld: tabel 1.4.1 p.15; uitgaven: tabel 1.3.1 p.11; lasten: tabel 1.3.2 p.12;
# koopkracht/armoede: tabel 1.4.3 p.18; bbp: tabel 1.4.2 p.17; werkgelegenheid: tabel 1.4.6 p.21. Bedragen mld euro 2027-2030 incl. basispad.
FIN_KEYS=["saldo2030","schuld2030","schuld2060","uitg2060","last2060","duitg","dlast","kkMed","kkQ1","kkQ5","bbp","werk","armoede","lGez","lBedr","zorg","onderwijs","defensie","socz","intsam","bereik"]
FIN={
"basis":[-2.5,50.0,126,46.5,42.7,30.4,11.8,0.6,0.6,0.8,1.3,0,2.6,9.4,2.2,16.1,1.1,3.1,6.1,-2.2,2.1],
"GL-PvdA":[-2.3,48.4,130,50.9,47.2,45.3,24.9,2.3,3.5,0.5,1.6,-3.0,1.6,-4.3,25.9,17.9,4.1,9.4,1.4,-0.7,5.7],
"VVD":[-2.4,48.6,107,44.9,42.2,20.6,3.9,0.8,0.6,0.8,1.3,1.2,3.5,3.0,0.9,6.4,-0.4,9.4,1.8,-6.1,3.1],
"D66":[-2.8,51.5,127,47.8,44.9,49.4,19.3,1.1,0.9,0.8,1.6,-0.4,2.3,7.8,10.0,8.7,6.2,9.4,5.9,-1.2,6.5],
"BBB":[-2.4,49.6,124,46.6,42.8,29.3,10.8,0.6,0.6,0.8,1.4,-0.4,2.6,9.0,1.7,15.5,0.8,9.4,6.4,-6.1,2.1],
"CDA":[-2.8,49.0,133,46.5,43.0,35.2,13.3,0.6,0.6,0.9,1.3,0.2,2.5,9.4,3.3,10.5,1.4,9.4,6.8,-2.0,2.5],
"SGP":[-2.4,49.9,138,46.8,43.0,31.2,14.1,0.6,0.8,0.6,1.3,-1.5,2.6,6.2,6.1,10.6,1.5,9.4,4.0,-1.8,3.1],
"CU":[-2.3,49.2,133,52.0,48.5,30.4,11.8,1.6,1.4,1.4,1.3,-2.7,1.8,-0.4,9.6,10.0,1.2,9.4,0.2,-1.2,4.3],
"Volt":[-3.0,48.9,150,49.5,45.8,77.2,31.1,1.6,1.9,1.3,1.1,-2.9,2.2,59.4,-31.3,11.0,3.9,9.4,39.4,1.6,6.4],
"JA21":[-3.6,51.1,114,45.7,44.0,24.3,-1.9,1.1,2.7,1.3,1.2,-1.4,2.6,1.3,-3.1,6.7,3.0,7.1,11.7,-6.5,3.0],
}
fin={k:dict(zip(FIN_KEYS,v)) for k,v in FIN.items()}
ISS=json.load(open(D+'build/issues.json'))
iss_ids=[i['id'] for i in ISS]
pos={p[0]:{} for p in P}
def load(fn,src):
  for r in csv.DictReader(open(fn),delimiter='\t'):
    if r['issue'] not in iss_ids: print('bad issue',r,file=sys.stderr); continue
    d=dict(opt=r['opt'],src=src,page=r['page'],quote=r['quote'],conc=r['conc'])
    if 'Clingendael' in r['page']: d.update(src='onafh',url='https://www.clingendael.org/sites/default/files/2025-10/Kiezen_op_een_Kantelpunt.pdf',bron='Clingendael, Kiezen op een Kantelpunt (okt. 2025)')
    if 'Engelse versie' in r['page']: d.update(url='https://dnpprepo.ub.rug.nl/88770/20/D66%20Election%20program%202025-2030.pdf',bron='D66 Election program 2025-2030 (officiële Engelse versie)')
    pos[r['party']][r['issue']]=d
load(D+'data/codes.tsv','programma')
load(D+'build/cpb_overlay.tsv','cpb')
# Afgeleid uit CPB-cijfers: saldo en omvang voor doorgerekende partijen (regel in methodiek).
for k,f in fin.items():
  if k=='basis': continue
  ds=round(f['saldo2030']-fin['basis']['saldo2030'],1)
  o='d' if f['saldo2030']<-3.0 else ('a' if ds>=0.3 else ('b' if ds>=-0.2 else 'c'))
  pos[k]['saldo']=dict(opt=o,src='cpb',page='15 (tabel 1.4.1)',quote=f"CPB: EMU-saldo 2030 {f['saldo2030']:.1f}% bbp (basispad -2,5%); verschil {ds:+.1f}%-punt.".replace('.',','),conc='C')
  du=round(f['duitg']-fin['basis']['duitg'],1)
  o='c' if du>10 else ('a' if du<-5 else 'b')
  pos[k]['omvang']=dict(opt=o,src='cpb',page='11 (tabel 1.3.1)',quote=f"CPB: totale overheidsuitgaven 2027-2030 {du:+.1f} mld t.o.v. basispad.".replace('.',','),conc='C')
ABS={}
for r in csv.DictReader(open(D+'build/absent.tsv'),delimiter='\t'): ABS.setdefault(r['party'],{})[r['issue']]=r['note']
FEAS=json.load(open(D+'build/feas.json'))
out=dict(meta=dict(
  versie="2026-12-04", peildatum="4 december 2026",
  verkiezing="Eerstvolgende Tweede Kamerverkiezing (datum onbekend). Gebaseerd op de programma's voor de TK-verkiezing van 29 oktober 2025.",
  cpb=dict(titel="CPB, Keuzes in Kaart 2027-2030 (oktober 2025)",url=KIK),
  pbl=dict(titel="PBL, nieuwsbericht 10 oktober 2025: Partijen maken fundamenteel andere keuzes in klimaat- en stikstofbeleid",url="https://www.pbl.nl/actueel/nieuws/pbl-partijen-maken-fundamenteel-andere-keuzes-in-klimaat-en-stikstofbeleid"),
  uitslag=dict(titel="Parlement.com, Tweede Kamerverkiezingen 2025 (zetels)",url="https://www.parlement.com/id/vmo0cre2c5v0/tweede_kamerverkiezingen_2025"),
  volledig_gecontroleerd=[p[0] for p in P],
  niet_doorgerekend=[p[0] for p in P if not p[5]],
),
 parties=[dict(id=p[0],naam=p[1],zetels=p[2],programma=dict(titel=p[3],url=p[4]),cpb=(dict(url=p[5],paginas=p[6]) if p[5] else None),fin=fin.get(p[0])) for p in P],
 basis=fin['basis'], issues=ISS, positions=pos, absent=ABS, feasibility=FEAS)
out['impl']=json.load(open(D+'build/impl.json'))
json.dump(out,open(D+'docs/data.json','w'),ensure_ascii=False,indent=0)
n=sum(len(v) for v in pos.values()); print('posities',n,'van',len(P)*len(ISS))
for p in P: print(p[0],len(pos[p[0]]),[i for i in iss_ids if i not in pos[p[0]]])
