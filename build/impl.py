import os
# Gevolgen per antwoord ("je kiest dit, maar...") + kengetallen. Bouwt impl.json.
# amt = mld euro per jaar rond 2030 t.o.v. het basispad (+ = kost geld, - = levert op). None = niet te becijferen.
# lab: cpb | officieel | onafh | eigen (eigen = eigen rekensom op basis van genoemde bron)
import json
SRC={
 'sleutel':dict(t='Ministerie van Financiën, Fiscale sleuteltabel 2027 (september 2026)',u='https://www.eerstekamer.nl/overig/20260915/fiscale_sleuteltabel_2027/document',lab='officieel'),
 'kik':dict(t='CPB, Keuzes in Kaart 2027-2030 (oktober 2025)',u='https://www.cpb.nl/system/files/cpbmedia/CPB_Keuzes-in-Kaart-2027-2030.pdf',lab='cpb'),
 'er':dict(t='CPB, Doorrekening beleidsopties voor het eigen risico (februari 2025), tabel 1 en 2',u='https://cpb.nl/sites/default/files/omnidownload/CPB_publicatie-doorrekening-beleidsopties-voor-het-eigen-risico.pdf',lab='cpb'),
 'saffier':dict(t='CPB, Macro-economische en budgettaire effecten van beleidsvarianten met Saffier 3.0 (augustus 2023), tabel 2.8',u='https://www.cpb.nl/sites/default/files/omnidownload/CPB-Publicatie-Macro-economische-en-budgettaire-effecten-beleidsvarianten-saffier-3-0.pdf',lab='cpb'),
 'kern':dict(t='Kamerbrief Klimaat en Groene Groei, voortgang nieuwbouw kerncentrales, 17 oktober 2025 (Kamerstuk 32645, nr. 161)',u='https://www.eerstekamer.nl/nonav/behandeling/20251017/brief_regering_voortgangsbrief/document3/f=/vmrvjze7ykvl.pdf',lab='officieel'),
 'hra':dict(t='ESB, N. Verheuvel, "Budgettair belang hypotheekrenteaftrek stijgt opnieuw" (5 september 2025)',u='https://esb.nu/budgettair-belang-hypotheekrenteaftrek-stijgt-opnieuw/',lab='onafh'),
 'aow':dict(t='ESB, Verbon en Hollanders, "AOW-leeftijdsverlaging niet zo duur als gedacht" (31 juli 2017), met CPB-projectie',u='https://esb.nu/aow-leeftijdsverlaging-niet-zo-duur-als-gedacht/',lab='onafh'),
 'szw':dict(t='Antwoorden minister SZW op Kamervragen, 12 maart 2026 (Aanhangsel Handelingen 2025-2026, nr. 1250)',u='https://zoek.officielebekendmakingen.nl/ah-tk-20252026-1250.pdf',lab='officieel'),
 'cbs':dict(t='CBS: bbp 2025 ongeveer 1.172 mld (afgeleid uit schuld 524 mld = 44,7% bbp) en 8,47 miljoen huishoudens (1 januari 2025)',u='https://www.cbs.nl/nl-nl/longread/diversen/2026/overheidstekort-en-schuld-toegenomen-in-2025',lab='officieel'),
 'ww':dict(t='CPB, Doorrekening beleidsopties WW (23 september 2026), tabel 4.1',u='https://www.cpb.nl/system/files/cpbmedia/CPB-publicatie-doorrekening-beleidsopties-ww.pdf',lab='cpb'),
 'fraude':dict(t='Ministerie van SZW, Jaarverslag 2024, kerncijfers handhaving (tabel 1) en uitgaven (tabel 6)',u='https://zoek.officielebekendmakingen.nl/kst-36740-XV-1.html',lab='officieel'),
 'pefd':dict(t='Parlementaire enquêtecommissie Fraudebeleid en Dienstverlening, "Blind voor mens en recht" (26 februari 2024)',u='https://www.tweedekamer.nl/nieuws/kamernieuws/enquetecommissie-fraudebeleid-en-dienstverlening-overhandigt-rapport',lab='officieel'),
 'mfk':dict(t='Kamerbrief kabinetsappreciatie MFK-voorstellen 2028-2034, 12 september 2025 (Kamerstuk 21501-20, nr. 2268), p. 3-4 en 22',u='https://www.staten-generaal.nl/eu/behandeling/20250912/brief_regering_kabinetsappreciatie/document3/f=/vmr82n0ujfys.pdf',lab='officieel'),
 'rijk':dict(t='Rijksoverheid, "Kabinet aan de slag met 22 procent structurele bezuiniging bij rijksoverheid" (14 maart 2025)',u='https://www.rijksoverheid.nl/actueel/nieuws/2025/03/14/kabinet-aan-de-slag-met-22-procent-structurele-bezuiniging-bij-rijksoverheid',lab='officieel'),
 'gw':dict(t='Grondwet, artikel 137',u='https://wetten.overheid.nl/BWBR0001840',lab='officieel'),
}
# Kengetallen voor omrekenen (de rekening)
KEN=dict(ib1=3.947,btw=4.257,vpb=1.195,box3=0.135,ahk100=0.853,ak100=0.783,huish=8.466,bbp=1172)
def o(m,amt=None,lab=None,src=(),n=None,h=None,menu=None,need=None,amt35=None): return dict(m=m,amt=amt,lab=lab,src=list(src),n=n,h=h,menu=menu,need=need,amt35=amt35)
LEV=[ # dekkingsmenu: bedragen mld/jaar rond 2030 t.o.v. basispad
 dict(id='zorg',t='Bezuinigen op zorg',amt=7.4,lab='cpb',src=['kik'],g='CPB: D66 buigt 7,4 mld om in de zorg, de VVD 9,7 mld. Dat gaat via hogere eigen betalingen, een kleiner basispakket en doelmatigheid. Chronisch zieken en ouderen merken dit het meest.',iss='eigenrisico',ok=['b','c','d'],inc=False),
 dict(id='socz',t='Versoberen sociale zekerheid',amt=4.3,lab='cpb',src=['kik'],g='CPB: de VVD geeft 4,3 mld minder uit aan sociale zekerheid dan het basispad, bijvoorbeeld door een kortere WW. Dat raakt werklozen en mensen met een uitkering.',iss='socza',ok=['c']),
 dict(id='os',t='Ontwikkelingshulp flink verlagen',amt=4.0,lab='cpb',src=['kik'],g='CPB: VVD, BBB en JA21 besparen rond 4 mld ten opzichte van het basispad. Minder noodhulp en opvang in de regio.',iss='os',ok=['c','d']),
 dict(id='er',t='Eigen risico terug naar 385 euro',amt=3.9,lab='eigen',src=['er'],g='Afgeleid van de CPB-raming voor het eigen risico. Mensen met veel zorgkosten betalen meer, en sommigen stellen zorg uit.',iss='eigenrisico',ok=['c','d']),
 dict(id='hra',t='Hypotheekrenteaftrek geleidelijk afbouwen',amt=2.0,lab='eigen',src=['hra'],g='Huizenbezitters met een hypotheek gaan meer betalen. In 2030 levert dat nog maar een deel van de ongeveer 11 mld op.',iss='hra',ok=['a','b']),
 dict(id='ond',t='Bezuinigen op hoger onderwijs',amt=1.5,lab='cpb',src=['kik'],g='CPB: de VVD bezuinigt per saldo 1,5 mld ten opzichte van het basispad. Dat kan kennis en verdienvermogen op termijn raken.',iss='onderwijs',ok=['d']),
 dict(id='ib',t='Inkomstenbelasting +1%-punt (eerste schijf)',amt=3.9,lab='officieel',src=['sleutel'],g='Vrijwel alle werkenden en gepensioneerden betalen mee.',iss='arbeid',ok=['d']),
 dict(id='ww',t='WW-duur van 24 naar 12 maanden',amt=1.3,lab='cpb',src=['ww'],g='CPB (september 2026): levert structureel 1,3 mld per jaar op en zo\'n 8.000 extra voltijdbanen. Wie langer dan een jaar werkloos is, valt eerder terug op de bijstand, waar je eerst je spaargeld moet opmaken.',iss='voorwaarden',ok=['c']),
 dict(id='rijk',t='Rijksoverheid nog een keer fors inkrimpen',amt=1.0,lab='eigen',src=['rijk','kik'],g='Het kabinet bezuinigt al 22% op het Rijk, goed voor 1 mld structureel. Nog zo\'n ronde levert grofweg weer 1 mld op. Het CPB ziet bij partijen nauwelijks bezuinigingen op openbaar bestuur (de VVD zit 0,2 mld onder het basispad). Wie breder op "ambtenaren" wil bezuinigen, raakt ook leraren, agenten en militairen.',iss='omvang',ok=['a','b'],inc=False),
 dict(id='btw',t='Btw +1%-punt (hoog tarief)',amt=4.3,lab='officieel',src=['sleutel'],g='Iedereen betaalt mee via de prijzen. Naar verhouding weegt het zwaarder voor lage inkomens.',iss=None,ok=[]),
 dict(id='vpb',t='Winstbelasting bedrijven +1%-punt',amt=1.2,lab='officieel',src=['sleutel'],g='Bedrijven betalen. Een deel komt via lonen en prijzen bij werknemers en consumenten terecht.',iss='bedrijf',ok=['a','b']),
]
PAY=dict(k='pay',t='Waar haal je dit geld vandaan? Klik aan wat je accepteert.')
CUT=lambda t,tg=None: dict(k='cut',t=t,target=tg)
I={
'saldo':[
 o('Dat betekent ongeveer 12 miljard euro per jaar bezuinigen of meer belasting heffen, bijvoorbeeld minder geld voor zorg of sociale zekerheid. Zoveel is nodig om het tekort met 1% bbp te verkleinen, bijvoorbeeld van 2,5% naar 1,5% in 2030. Bijna 3%-punt inkomstenbelasting is ongeveer 1.400 euro per huishouden.',amt=11.7,lab='eigen',src=['kik','sleutel','cbs'],menu=CUT('Waar haal je die 12 miljard vandaan? Klik aan wat je accepteert.',11.7),need='Nodig om het tekort met 1% bbp te verkleinen'),
 o('Dat betekent dat er weinig ruimte is voor nieuwe plannen. Het tekort zit met 2,5% bbp in 2030 al dicht bij de Europese grens van 3%. Elke extra uitgave die je in de volgende vragen kiest, moet je dus betalen met een bezuiniging of een belastingverhoging. Ook op dit pad stijgt de schuld volgens het CPB tot 126% bbp in 2060.',src=['kik']),
 o('Dat betekent meer lenen: elke 1% bbp extra tekort is ongeveer 12 miljard euro per jaar. Rente en aflossing komen bij toekomstige belastingbetalers terecht. Met 2,5% in het basispad zit je bij 1% extra al boven de Europese grens van 3%.',lab='eigen',src=['kik','cbs']),
 o('Dat betekent dat Nederland in een Europese procedure kan belanden, met eisen om alsnog te bezuinigen. Volgens het CPB komt JA21 op 3,6% uit en Volt op 3,0%.',src=['kik'],h='Europese begrotingsregels zijn bindend. Boven 3% volgt een buitensporigtekortprocedure.'),
],
'omvang':[
 o('Dat betekent taken schrappen of versoberen, vooral in zorg, sociale zekerheid en ontwikkelingshulp. Volgens het CPB bezuinigen partijen die dit willen vooral op zorg, sociale zekerheid en ontwikkelingshulp. Zelfs bij de VVD stijgen de uitgaven tussen 2027 en 2030 nog met 20,6 miljard euro, tegen 30,4 miljard in het basispad.',src=['kik'],menu=CUT('Waar zou jij minder willen uitgeven?')),
 o('Dat betekent dat de uitgaven toch met 30,4 miljard euro stijgen (2027-2030), vooral door zorg en vergrijzing. Wil je ergens meer aan uitgeven, dan moet het elders minder.',src=['kik']),
 o('Dat betekent hogere lasten. Bij de partijen die dit willen verhoogt het CPB de lasten met 19 tot 31 miljard euro (D66, GL-PvdA, Volt). Iemand betaalt dus mee: bedrijven, vermogenden, werkenden of consumenten.',src=['kik'],menu=PAY),
],
'vermogen':[
 o('Dat betekent dat vermogenden en aandeelhouders flink meer gaan betalen. Het CPB rekent bij GL-PvdA en D66 met rond 20 miljard euro extra lasten op vermogen en winst (2027-2030). Hoeveel het echt oplevert, hangt af van ontwijking en vertrek. Ter vergelijking: 1%-punt hoger box 3-tarief levert maar 0,14 miljard op.',src=['kik','sleutel']),
 o('Dat betekent een beperkte extra opbrengst. Een voorbeeld: 1%-punt meer box 2-belasting levert 0,14 tot 0,15 miljard op. Voor grote plannen is meer nodig, uit andere bronnen.',src=['sleutel']),
 o('Dat betekent dat geld voor nieuwe plannen van werkenden, consumenten of bezuinigingen moet komen.'),
 o('Dat betekent minder belastinginkomsten, die elders gedekt moeten worden. Het voordeel komt vooral bij huishoudens met veel vermogen terecht.',menu=PAY),
],
'topinkomen':[
 o('Dat betekent dat hoge inkomens meer betalen. Hoeveel het oplevert hangt af van de grens en het tarief; topinkomens kunnen deels uitwijken, bijvoorbeeld via een eigen bv.'),
 o('Dat betekent dat het tarief voor hoge inkomens blijft zoals het is, bijna 50% boven de grens van de tweede schijf.'),
 o('Dat betekent dat hoge inkomens minder betalen. Dat kost geld, of de lasten schuiven naar lage en middeninkomens, tenzij de belastingvrije voet hoog is. Een vlaktaks is door het CPB niet doorgerekend.',menu=PAY),
],
'arbeid':[
 o('Dat kost geld: 500 euro extra arbeidskorting kost ongeveer 3,9 miljard euro per jaar.',amt=3.9,lab='eigen',src=['sleutel'],menu=PAY),
 o('Dat kost veel geld: 1%-punt lager tarief in de eerste schijf kost ongeveer 3,9 miljard euro per jaar. Een groot deel van het voordeel gaat naar hogere inkomens.',amt=3.9,lab='eigen',src=['sleutel'],menu=PAY),
 o('Dat betekent dat werk relatief zwaar belast blijft, maar het geeft ruimte voor andere keuzes.'),
 o('Dat betekent dat vrijwel alle werkenden meer betalen: 1%-punt in de eerste schijf levert ongeveer 3,9 miljard euro op, zo\'n 470 euro per huishouden. Meer werken wordt minder lonend.',amt=-3.9,lab='eigen',src=['sleutel','cbs']),
],
'bedrijf':[
 o('Dat betekent dat bedrijven meer betalen: 3%-punt hogere winstbelasting levert ongeveer 3,6 miljard euro op. Maar winst kan naar het buitenland verschuiven, en een deel van de last komt via lonen en prijzen bij werknemers en consumenten terecht.',amt=-3.6,lab='eigen',src=['sleutel']),
 o('Dat betekent dat specifieke sectoren een regeling kwijtraken. Ter vergelijking: 1%-punt winstbelasting staat voor ongeveer 1,2 miljard euro.',amt=-1.2,lab='eigen',src=['sleutel']),
 o('Dat betekent dat bedrijven niet meebetalen aan nieuwe plannen.'),
 o('Dat kost geld: 1%-punt lagere winstbelasting kost ongeveer 1,2 miljard euro per jaar. Of dat zich terugverdient via investeringen is onzeker.',amt=1.2,lab='eigen',src=['sleutel'],menu=PAY),
],
'minloon':[
 o('Dat kost geld, omdat AOW en bijstand meestijgen. Bij 10% hoger minimumloon verslechtert het saldo volgens het CPB met 0,4% bbp per jaar. Dat is ongeveer 4,7 miljard euro, grofweg 1,2%-punt inkomstenbelasting of zo\'n 550 euro per huishouden per jaar.',amt=4.7,lab='eigen',src=['saffier','sleutel','cbs'],menu=PAY),
 o('Dat kost geld: een verhoging van ongeveer 5% kost naar verhouding zo\'n 2,3 miljard euro per jaar. GL-PvdA wil 5,7%.',amt=2.3,lab='eigen',src=['saffier','kik'],menu=PAY),
 o('Dat betekent dat de koopkracht van de laagste inkomens afhangt van de jaarlijkse indexatie.'),
 o('Dat betekent dat mensen met het laagste inkomen erop achteruitgaan. Het levert ongeveer 2,3 miljard euro op bij 5% minder.',amt=-2.3,lab='eigen',src=['saffier']),
],
'voorwaarden':[
 o('Dat betekent minder druk om snel werk te vinden en minder controle. Het kost ook geld als de WW langer wordt of verkortingen niet doorgaan: volgens het CPB scheelt 18 in plaats van 24 maanden WW 0,4 miljard euro per jaar, en 12 maanden 1,3 miljard. Hoeveel extra mensen in een uitkering blijven, is niet doorgerekend.',src=['ww'],menu=PAY),
 o('Dat betekent dat de huidige mix blijft: sollicitatieplicht, een tegenprestatie die gemeenten mogen vragen, en een WW van maximaal 24 maanden. Het kabinet wil die WW-duur vanaf 2028 terugbrengen naar 18 maanden, wat volgens het CPB 0,4 miljard euro per jaar oplevert.',src=['ww']),
 o('Dat betekent kortere WW en vaker korten op de uitkering. Een WW van 12 in plaats van 24 maanden levert volgens het CPB structureel 1,3 miljard euro per jaar op, en zo\'n 8.000 extra voltijdbanen. Het CPB noemt dat effect beperkt. Fraude aanpakken levert veel minder op dan vaak wordt gedacht: UWV, SVB en gemeenten stelden in 2023 samen 54 miljoen euro aan benadeling vast, terwijl bijstand en WW samen ruim 10 miljard euro kosten. Er is wel een onbekend deel dat niet wordt ontdekt. En strenger controleren raakt ook mensen die zich vergissen: de enquêtecommissie Fraudebeleid concludeerde in 2024 dat de harde fraudeaanpak bij toeslagen en uitkeringen grote groepen onschuldige mensen trof.',amt=-1.3,lab='cpb',src=['ww','fraude','pefd'],h='Kortere WW en strengere sancties zijn gewone wetgeving. Een harde fraudeaanpak moet binnen de grenzen blijven die de enquêtecommissie en de rechter hebben gesteld (eigen inschatting).'),
 o('Dat betekent dat de overheid werk organiseert voor wie geen gewone baan vindt, en dat moet betalen: loon in plaats van een uitkering, plus begeleiding. Hoeveel dat kost, hangt af van het aantal banen en het loon; er is geen onafhankelijke raming van de plannen van CDA of SP. Een risico is verdringing: basisbanen mogen geen gewone banen vervangen.',h='Gemeenten moeten de banen organiseren; zonder extra geld en personeel lukt dat niet (eigen inschatting).',menu=PAY),
],
'socza':[
 o('Dat betekent een grote stelselwijziging met fors hogere belastingen. Het CPB heeft vergelijkbare plannen bij Volt en JA21 doorgerekend. De uitvoering is een groot risico voor de Belastingdienst.',src=['kik'],h='Grote stelselwijziging met uitvoeringsrisico (eigen inschatting).',menu=PAY),
 o('Dat betekent dat er altijd mensen op achteruitgaan, omdat het budget gelijk blijft.'),
 o('Dat betekent minder inkomen voor wie werkloos of arbeidsongeschikt raakt. Het CPB ziet bij de VVD 4,3 miljard euro minder uitgaven aan sociale zekerheid.',amt=-4.3,lab='cpb',src=['kik']),
],
'euschuld':[
 o('Dat betekent dat Nederland meebetaalt aan rente en aflossing van wat de EU samen leent. Van elke 100 miljard euro staat Nederland grofweg voor 6,4 miljard garant, naar zijn aandeel in het EU-inkomen. Alleen al het coronaherstelfonds kost de EU in 2028-2034 168 miljard euro; het Nederlandse deel is grofweg 1,5 miljard euro per jaar. D66 wil 750 tot 800 miljard per jaar extra Europese investeringen; voor Nederland zou dat bij gezamenlijk lenen om tientallen miljarden aan garanties gaan.',src=['mfk'],h='Nieuwe gezamenlijke schuld vraagt een besluit met unanimiteit en goedkeuring door alle nationale parlementen. Nederland heeft dus een veto (eigen inschatting op basis van de EU-verdragen).',menu=PAY),
 o('Dat betekent dat Nederland per geval meebeslist en meebetaalt, zoals bij het coronaherstelfonds: daarvan is het Nederlandse deel van rente en aflossing grofweg 1,5 miljard euro per jaar in 2028-2034. Wat een noodsituatie is, wordt een politieke discussie.',src=['mfk'],h='Elk nieuw fonds vraagt unanimiteit; Nederland kan voorwaarden stellen.'),
 o('Dat betekent dat grote Europese investeringen, bijvoorbeeld in defensie of stroomnetten, uit de nationale begrotingen moeten komen of niet doorgaan. De bestaande schuld van het coronaherstelfonds moet Nederland wel mee aflossen: grofweg 1,5 miljard euro per jaar in 2028-2034.',src=['mfk'],h='Nederland kan nieuwe gezamenlijke schuld tegenhouden, maar de bestaande afspraken niet eenzijdig opzeggen.'),
],
'arbmig':[
 o('Dat betekent minder personeel in sectoren als land- en tuinbouw, distributie en zorg. Binnen de EU geldt vrij verkeer van werknemers, dus quota kunnen alleen voor mensen van buiten de EU.',h='Vrij verkeer van werknemers is EU-recht.'),
 o('Dat betekent duurdere arbeid in sectoren die op arbeidsmigranten draaien, en waarschijnlijk hogere prijzen.'),
 o('Dat betekent dat de druk op huisvesting en voorzieningen in sommige regio\'s blijft.'),
 o('Dat betekent meer vraag naar woningen in een krappe markt.'),
],
'woning':[
 o('Dat betekent dat de overheid zelf grond koopt en woningen laat bouwen, en dat moet betalen. Het CPB ziet het woningaanbod op lange termijn vooral stijgen bij partijen met hogere woningbouwsubsidies.',src=['kik'],menu=PAY),
 o('Dat betekent dat het Rijk locaties kan aanwijzen, ook tegen de wil van gemeenten in, terwijl corporaties en marktpartijen bouwen.'),
 o('Dat betekent sneller vergunningen en minder eisen, maar minder sturing op wat er gebouwd wordt en voor wie.'),
 o('Dat betekent dat de markt bepaalt wat er gebouwd wordt. Betaalbare woningen komen er dan vooral als ze rendabel zijn.'),
],
'huur':[
 o('Dat betekent lagere woonlasten voor huurders, maar minder inkomsten voor verhuurders. Corporaties hebben dan minder geld om te bouwen en te isoleren, tenzij de overheid bijspringt, en particuliere verhuurders verkopen eerder.',menu=PAY),
 o('Dat betekent dat de Wet betaalbare huur blijft: ook veel middenhuurwoningen hebben een maximale huur via een puntenstelsel.'),
 o('Dat betekent hogere huren in het middensegment, met als doel dat beleggers weer meer huurwoningen bouwen en aanbieden.'),
],
'bouwgroen':[
 o('Dat betekent duurdere woningen per stuk en een lager bouwtempo. Het landschap blijft wel gespaard.'),
 o('Dat betekent per locatie een afweging, en dat kost tijd.'),
 o('Dat betekent minder open ruimte en nieuwe wegen, ov en voorzieningen in het buitengebied.'),
],
'hra':[
 o('Dat betekent dat huizenbezitters met een hypotheek in één keer hogere maandlasten krijgen, en de huizenprijzen kunnen dalen. Het levert de schatkist rond 11 miljard euro per jaar op.',amt=-11,lab='eigen',src=['hra']),
 o('Dat betekent dat huizenbezitters geleidelijk meer gaan betalen. In 2030 levert het grofweg 1 tot 4 miljard euro op, afhankelijk van het tempo (12 of 30 jaar).',amt=-2,lab='eigen',src=['hra','kik']),
 o('Dat betekent dat de aftrek van rond 11 miljard euro per jaar blijft, en dat het voordeel vooral bij hogere inkomens met grote hypotheken terechtkomt.',src=['hra']),
 o('Dat kost extra geld en kan de huizenprijzen verder opdrijven.',menu=PAY),
],
'eigenrisico':[
 o('Dat kost extra geld bovenop de verlaging naar 170 euro die al gepland is, omdat mensen meer zorg gebruiken. Dat bedrag is niet doorgerekend. Je betaalt het via een hogere zorgpremie of belasting.',src=['kik','er'],menu=PAY),
 o('Dat is al het huidige beleid (naar ongeveer 170 euro in 2030). Het is wel duur: het CPB rekende voor een vergelijkbare verlaging met ongeveer 4 miljard euro per jaar. Dat zit al in de begroting.',amt=0,src=['er','kik']),
 o('Dat betekent dat mensen met veel zorgkosten meer betalen, en sommigen zorg uitstellen. Het bespaart ongeveer 4 miljard euro per jaar ten opzichte van het huidige beleid.',amt=-3.9,lab='eigen',src=['er']),
 o('Dat betekent dat chronisch zieken en lage inkomens het hardst geraakt worden. Het bespaart iets meer dan 4 miljard euro.',amt=-4.2,lab='eigen',src=['er']),
],
'zorgstelsel':[
 o('Dat betekent een stelselwijziging van jaren, zonder onafhankelijke kostenraming.',h='Stelselwijziging met lange invoering (eigen inschatting).'),
 o('Dat betekent minder prikkels voor verzekeraars en aanbieders om op kosten te letten.'),
 o('Dat betekent dat zorg het snelst groeiende deel van de begroting blijft. Die groei moet elders gecompenseerd worden.'),
 o('Dat betekent meer risico en meer eigen kosten voor patiënten.'),
],
'onderwijs':[
 o('Dat kost volgens het CPB ongeveer 5 miljard euro per jaar extra in 2030 (D66-niveau). En door het lerarentekort is extra geld niet snel om te zetten in meer leraren.',amt=5,lab='cpb',src=['kik'],menu=PAY),
 o('Dat kost geld: bij CDA, SGP en JA21 berekent het CPB 0,3 tot 1,9 miljard euro extra per jaar.',amt=1,lab='cpb',src=['kik'],menu=PAY),
 o('Dat betekent dat het onderwijsbudget alleen meegroeit met het basispad.'),
 o('Dat betekent minder geld voor hoger onderwijs en minder internationale studenten. Dat kan op termijn kennis en verdienvermogen raken. Het levert volgens het CPB ongeveer 1,5 miljard euro op.',amt=-1.5,lab='cpb',src=['kik']),
],
'klimaat':[
 o('Dat betekent hogere heffingen op uitstoot of extra subsidies. Het CPB berekent bij D66 bijvoorbeeld 8,8 miljard euro extra lasten op klimaat en milieu (2027-2030). Bedrijven en huishoudens met veel uitstoot betalen meer.',src=['kik'],menu=PAY),
 o('Dat betekent flinke investeringen voor bedrijven en huishoudens, bijvoorbeeld in isolatie en elektrificatie.'),
 o('Dat betekent dat het risico groeit dat Nederland Europese doelen mist. Het EU-emissiehandelssysteem blijft gewoon gelden.',h='De EU-klimaatwet en het emissiehandelssysteem zijn bindend (eigen inschatting).'),
 o('Dat betekent dat Nederland toch aan de Europese klimaatwet en het emissiehandelssysteem gebonden blijft. Nationale maatregelen verdwijnen, de Europese verplichtingen niet.',h='De EU-klimaatwet en het emissiehandelssysteem blijven bindend (eigen inschatting).'),
],
'kern':[
 o('Dat betekent een investering van grofweg 40 tot 60 miljard euro voor vier centrales: het ministerie raamt twee centrales op 20 tot 30 miljard, zonder financieringskosten. De overheid financiert de bouw. Eerste stroom komt pas na meer dan tien jaar.',src=['kern'],h='Lange doorlooptijd, hoge investering en kostenrisico.'),
 o('Dat betekent een publieke investering van 20 tot 30 miljard euro voor twee grote centrales, met het risico dat de kosten oplopen. Eerste stroom komt pas na meer dan tien jaar.',src=['kern'],h='Lange doorlooptijd (eigen inschatting).'),
 o('Dat betekent meer wind, zon, opslag en netcapaciteit, en die kosten ook ruimte en geld.'),
],
'stikstof':[
 o('Dat betekent dat boeren gedwongen stoppen, met recht op compensatie. Uitkoop kost miljarden.',h='Eigendomsbescherming (EVRM, Eerste Protocol) en compensatie (eigen inschatting).',menu=PAY),
 o('Dat betekent een langzamer tempo, terwijl de vergunningverlening voor bouw en bedrijven intussen kan vastlopen.'),
 o('Dat betekent een juridisch kwetsbare aanpak. De Raad van State keurde in 2019 het PAS af omdat de natuurwinst onvoldoende zeker was.'),
 o('Dat betekent dat vergunningen bij de rechter kunnen blijven sneuvelen, want de Europese Habitatrichtlijn blijft gelden.',h='De Habitatrichtlijn blijft bindend (eigen inschatting).'),
],
'defensie':[
 o(amt35=19.3,m='Dat kost meer dan de 6,3 miljard euro extra in 2030 die het CPB voor de NAVO-norm rekent. Personeel is daarbij net zo goed een knelpunt als geld.',amt=6.3,lab='cpb',src=['kik'],menu=PAY),
 o(amt35=19.3,m='Dat kost volgens het CPB 6,3 miljard euro extra in 2030 ten opzichte van het basispad, oplopend tot 19,3 miljard in 2035. Dat is grofweg 1,6%-punt inkomstenbelasting, of zo\'n 740 euro per huishouden.',amt=6.3,lab='cpb',src=['kik','sleutel']),
 o('Dat betekent dat Nederland een NAVO-afspraak niet nakomt die het heeft onderschreven. Wel blijft er ruimte op de begroting.'),
],
'oekraine':[
 o('Dat betekent extra geld of leningen bovenop de bestaande miljarden.',menu=PAY),
 o('Dat betekent elk jaar een substantieel bedrag op de begroting.'),
 o('Dat betekent minder uitgaven, maar ook gevolgen voor de Europese veiligheid. Hoe zwaar die wegen, schatten partijen heel verschillend in.'),
],
'os':[
 o('Dat kost 1,5 tot 3,8 miljard euro per jaar extra. In het basispad dalen de uitgaven al met 2 miljard euro. Richting 0,7% bni kost volgens het CPB (GL-PvdA, Volt) 1,5 tot 3,8 miljard euro per jaar extra.',amt=1.5,lab='cpb',src=['kik'],menu=PAY),
 o('Dat betekent dat de daling van 2 miljard euro die al in het basispad zit, doorgaat.',src=['kik']),
 o('Dat betekent minder noodhulp en ontwikkelingsprojecten. Het levert volgens het CPB (VVD, BBB, JA21) rond 4 miljard euro per jaar op.',amt=-4,lab='cpb',src=['kik']),
 o('Dat betekent ook geen noodhulp en geen opvang in de regio meer. Het levert meer dan 4 miljard euro op, maar het CPB heeft voor volledig afschaffen geen bedrag.',amt=-4,lab='cpb',src=['kik']),
],
'asiel':[
 o('Dat betekent uit het Vluchtelingenverdrag of het EVRM stappen, of die verdragen wijzigen. Binnen de huidige verdragen is een asielstop niet uitvoerbaar.',h='Juridisch niet uitvoerbaar binnen bestaande verdragen (eigen inschatting).'),
 o('Dat betekent maatregelen binnen de Europese regels, en die ruimte is beperkt.'),
 o('Dat betekent investeren in opvang en snelle procedures, en meedoen aan de Europese verdeling van asielzoekers.'),
 o('Dat betekent meer opvangplekken en woningen nodig, in een krappe woningmarkt.',menu=PAY),
],
'europa':[
 o('Dat betekent dat Nederland bevoegdheden overdraagt, via een verdragswijziging die alle lidstaten moeten goedkeuren.'),
 o('Dat betekent samenwerking binnen de huidige verdragen.'),
 o('Dat betekent dat grote vraagstukken zoals defensie en energie bij de lidstaten blijven.'),
 o('Dat betekent onderhandelen met alle lidstaten, want bevoegdheden terughalen kan alleen met instemming van iedereen.'),
 o('Dat betekent een uittreding via artikel 50 en jaren onderhandelen. De economische gevolgen zijn niet door het CPB doorgerekend.',h='Artikel 50 VEU, onzekere economische gevolgen.'),
],
'mobiliteit':[
 o('Dat betekent dat wie veel of in de spits rijdt meer betaalt, ook mensen op het platteland die afhankelijk zijn van de auto. Invoering vraagt een grote uitvoeringsoperatie.'),
 o('Dat betekent dat de huidige mix van belasting op aanschaf, bezit en brandstof blijft.'),
 o('Dat kost belastinggeld: 1 cent minder accijns op benzine kost ongeveer 51 miljoen euro per jaar, 10 cent dus ongeveer 0,5 miljard.',amt=0.5,lab='eigen',src=['sleutel'],menu=PAY),
],
'ovweg':[
 o('Dat betekent minder geld voor nieuwe wegen, terwijl de files blijven. Nieuwe spoorlijnen kosten miljarden en duren jaren.',menu=PAY),
 o('Dat betekent dat het geld over twee doelen verdeeld wordt, dus voor elk minder, tenzij het totale budget stijgt.',menu=PAY),
 o('Dat betekent minder geld voor ov, terwijl treinen en bussen al vol zitten. Nieuwe wegen trekken vaak extra verkeer aan en vragen stikstofruimte.',menu=PAY),
],
'aow':[
 o('Dat kost op lange termijn veel: bevriezen op 67 kost volgens CPB-projecties 1 tot 1,2% bbp in 2060, verlagen naar 65 zelfs 1,9 tot 2,4% bbp. Omgerekend naar de economie van nu is dat 12 tot 28 miljard euro per jaar. Die rekening komt vooral bij jongere generaties.',lab='eigen',src=['aow','cbs'],h='Grote lange-termijnkosten, niet doorgerekend voor de partijen die dit willen.',menu=PAY),
 o('Dat kost structureel geld zolang de levensverwachting stijgt, maar minder dan bevriezen.',menu=PAY),
 o('Dat betekent langer doorwerken naarmate de levensverwachting stijgt (2/3 van de stijging).'),
 o('Dat betekent nog langer doorwerken. Het bespaart geld: de 1-op-1-koppeling scheelt volgens het ministerie ongeveer 1,1 miljard euro in 2034. Het kabinet heeft dat plan gepauzeerd.',src=['szw']),
],
'wtp':[
 o('Dat betekent pensioenaanspraken die al zijn omgezet opnieuw omzetten, met hoge uitvoeringskosten en juridische risico\'s.',h='Uitvoeringstechnisch en juridisch zeer complex (eigen inschatting).'),
 o('Dat betekent extra onzekerheid voor deelnemers tijdens de overgang.'),
 o('Dat betekent dat pensioenen meer meebewegen met de beurs.'),
],
'referendum':[
 o('Dat betekent een grondwetswijziging in twee lezingen, met in de tweede lezing een tweederdemeerderheid in beide Kamers.',src=['gw'],h='Grondwetswijziging met tweederdemeerderheid nodig.'),
 o('Dat betekent dat kiezers alleen via verkiezingen invloed houden op afzonderlijke wetten.'),
],
}
json.dump(dict(src=SRC,ken=KEN,opt=I,lev=LEV),open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')+'/build/impl.json','w'),ensure_ascii=False,indent=0)
iss=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')+'/build/issues.json'))
for i in iss:
  assert len(I[i['id']])==len(i['opts']),(i['id'],len(I[i['id']]),len(i['opts']))
print('ok',sum(len(v) for v in I.values()))
