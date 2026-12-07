#!/usr/bin/env python3
# PASO 1b (2.a pasada) - RESCATE DE ABSTRACTS POR CROSSREF.
# PubMed dejo 73 articulos de la ventana SIN abstract (retraso de indexacion, no ausencia real).
# Se pide a Crossref el abstract DEPOSITADO POR EL EDITOR. Solo entran los que de verdad traen
# un resumen (>=350 car.); el resto se quedan descartados por "sin abstract en PubMed".
import urllib.request,urllib.parse,json,time,os,re
UA={"User-Agent":"BriefingCardiovascular/1.0 (academic literature monitoring; https://domingomarzal.github.io/briefing-cardiovascular/)"}
B=os.path.dirname(os.path.abspath(__file__))
D1,D2='2026/11/30','2026/12/06'
def get(u):
    for _ in range(5):
        try:
            with urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60) as r: return json.loads(r.read())
        except Exception: time.sleep(6)
    return {}
def strip(h):
    h=h or ''
    h=re.sub(r'<jats:title[^>]*>(.*?)</jats:title>',lambda m:m.group(1).strip().rstrip(':')+': ',h,flags=re.S|re.I)
    h=re.sub(r'<[^>]+>',' ',h)
    for a,b in (('&lt;','<'),('&gt;','>'),('&amp;','&'),('&#x0003c;','<'),('&#x0003e;','>'),('&#x02009;',' ')): h=h.replace(a,b)
    h=re.sub(r'^\s*Abstract[:\s]*','',h,flags=re.I)
    return re.sub(r'\s+',' ',h).strip()
# documentos de sociedad de inclusion obligatoria detectados a mano (el regex de n26_el.py no
# cubre "Advanced Training Statement"): statement conjunto ACC/AHA/HFSA/SCAI, publicado a la vez
# en J Am Coll Cardiol y Circulation -> UNA sola ficha, revista principal J Am Coll Cardiol.
OBLIG={'10.1016/j.jacc.2026.09.003'}
DEDUP={'10.1161/cir.0000000000001497':('Circulation','10.1161/CIR.0000000000001497')}
recs=json.load(open(B+'/n26_corpus.json'))['recs']
el=json.load(open(B+'/n26_el.json'))
have={(r.get('doi') or '').lower() for r in el}
cand=[x for x in recs if D1<=x['adate']<=D2 and not x['abstract']
      and set(x['ptypes'])<={'Journal Article','Review'} and x.get('doi')
      and (x['doi'] or '').lower() not in have]
print('candidatos a rescate de abstract:',len(cand))
add=[];sinabs=[]
for x in cand:
    doi=x['doi']
    if doi.lower() in DEDUP: continue
    m=get('https://api.crossref.org/works/'+urllib.parse.quote(doi)).get('message',{})
    ab=strip(m.get('abstract',''))
    pg=m.get('page','') or ''
    if len(ab)<350 and doi.lower() not in OBLIG:
        sinabs.append((x['journal'],doi,x['title'][:60],len(ab))); time.sleep(0.4); continue
    r=dict(x); r['abstract']=ab
    r['_oblig']= doi.lower() in OBLIG
    r['_noabs']= not bool(ab)
    r['_rec']='[abstract recuperado del editor via Crossref]'
    r['_pages']=pg
    if doi.lower() in OBLIG:
        d=DEDUP.get('10.1161/cir.0000000000001497')
        r['_alt']=[d]
    add.append(r)
    print('  ABSTRACT OK %-28s %-42s %5d car. | %s'%(x['journal'][:28],doi,len(ab),x['title'][:60]))
    time.sleep(0.4)
print('\nsin abstract tampoco en Crossref:',len(sinabs))
for j,d,t,n in sinabs: print('   %-28s %-42s (%d) %s'%(j[:28],d,n,t))
if add:
    el+=add; json.dump(el,open(B+'/n26_el.json','w'),ensure_ascii=False)
json.dump([dict(journal=j,doi=d,title=t) for j,d,t,n in sinabs],open(B+'/n26_sin_abstract.json','w'),ensure_ascii=False,indent=1)
print('\nELEGIBLES ahora:',len(el),'(+%d)'%len(add))
