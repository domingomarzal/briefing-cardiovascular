#!/usr/bin/env python3
# PASO 1b — recuperacion de elegibles detectados por la auditoria de cobertura (Crossref).
import urllib.request,urllib.parse,json,time,os,xml.etree.ElementTree as ET
EU="https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
B=os.path.dirname(os.path.abspath(__file__))
DOIS=["10.1016/j.atherosclerosis.2026.121977","10.1001/jama.2026.22228"]
def get(u,data=None):
    for _ in range(4):
        try:
            with urllib.request.urlopen(u,data=data,timeout=90) as r: return r.read()
        except Exception: time.sleep(3)
    return b""
def articledate(a):
    ad=a.find(".//Article/ArticleDate")
    if ad is not None:
        y=ad.findtext("Year");m=ad.findtext("Month");d=ad.findtext("Day")
        if y and m and d: return f"{y}/{int(m):02d}/{int(d):02d}"
    for t in ("pubmed","entrez"):
        pd=a.find(f".//PubMedPubDate[@PubStatus='{t}']")
        if pd is not None:
            y=pd.findtext("Year");m=pd.findtext("Month");d=pd.findtext("Day")
            if y and m and d: return f"{y}/{int(m):02d}/{int(d):02d}"
    return ""
el=json.load(open(B+"/n25_el.json"))
have={(r.get('doi') or '').lower() for r in el}
add=[]
for doi in DOIS:
    if doi.lower() in have: print("ya esta:",doi); continue
    j=json.loads(get(EU+f"esearch.fcgi?db=pubmed&term={urllib.parse.quote(doi+'[doi]')}&retmode=json") or b'{}')
    ids=j.get("esearchresult",{}).get("idlist",[])
    if not ids: print("NO en PubMed:",doi); continue
    xml=get(EU+"efetch.fcgi",urllib.parse.urlencode({"db":"pubmed","id":ids[0],"retmode":"xml"}).encode())
    root=ET.fromstring(xml)
    for a in root.findall(".//PubmedArticle"):
        t=a.find(".//ArticleTitle"); ttl="".join(t.itertext()) if t is not None else ""
        jr=a.findtext(".//Journal/ISOAbbreviation") or ""
        pts=[p.text for p in a.findall(".//PublicationType") if p.text]
        ab=" ".join((((x.get("Label")+": ") if x.get("Label") else "")+"".join(x.itertext())) for x in a.findall(".//Abstract/AbstractText")).strip()
        pii=""
        pe=a.find("./PubmedData/ArticleIdList/ArticleId[@IdType='pii']")
        if pe is not None: pii=pe.text
        rec=dict(pmid=a.findtext("./MedlineCitation/PMID",""),journal=jr,title=ttl,ptypes=pts,
                 abstract=ab,doi=doi,pii=pii,adate=articledate(a),_oblig=False,_noabs=not bool(ab),
                 _rec="[recuperado por Crossref]")
        add.append(rec); print("RECUPERADO:",jr,"|",articledate(a),"|",ttl[:80],"| abstract:",len(ab))
    time.sleep(0.4)
if add:
    el+=add
    json.dump(el,open(B+"/n25_el.json","w"),ensure_ascii=False)
print("ELEGIBLES ahora:",len(el))
