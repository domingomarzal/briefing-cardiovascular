#!/usr/bin/env python3
# PASO 1b - recuperacion de elegibles detectados por la auditoria de cobertura (Crossref).
import urllib.request,urllib.parse,json,time,os,re,xml.etree.ElementTree as ET
EU="https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
UA={"User-Agent":"BriefingCardiovascular/1.0 (academic literature monitoring; https://domingomarzal.github.io/briefing-cardiovascular/)"}
B=os.path.dirname(os.path.abspath(__file__))
DOIS=["10.4244/EIJ-D-26-00915","10.4244/EIJ-D-26-00593","10.4244/EIJ-D-26-00702",
      "10.4244/EIJ-D-26-00813","10.4244/EIJ-D-26-00249",
      "10.1016/j.atherosclerosis.2026.121979","10.1016/j.jacadv.2026.103535"]
def get(u,data=None,hdr=None):
    for _ in range(4):
        try:
            rq=urllib.request.Request(u,data=data,headers=hdr or {})
            with urllib.request.urlopen(rq,timeout=90) as r: return r.read()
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
def strip(h):
    h=re.sub(r'<jats:title[^>]*>(.*?)</jats:title>',r'\1: ',h or '',flags=re.S)
    h=re.sub(r'<[^>]+>',' ',h); h=h.replace('&lt;','<').replace('&gt;','>').replace('&amp;','&')
    return re.sub(r'\s+',' ',h).strip()
el=json.load(open(B+"/n26_el.json"))
have={(r.get('doi') or '').lower() for r in el}
add=[]
for doi in DOIS:
    if doi.lower() in have: print("ya esta:",doi); continue
    rec=None
    j=json.loads(get(EU+f"esearch.fcgi?db=pubmed&term={urllib.parse.quote(doi+'[doi]')}&retmode=json") or b'{}')
    ids=j.get("esearchresult",{}).get("idlist",[])
    if ids:
        xml=get(EU+"efetch.fcgi",urllib.parse.urlencode({"db":"pubmed","id":ids[0],"retmode":"xml"}).encode())
        try: root=ET.fromstring(xml)
        except Exception: root=None
        if root is not None:
            for a in root.findall(".//PubmedArticle"):
                t=a.find(".//ArticleTitle"); ttl="".join(t.itertext()) if t is not None else ""
                jr=a.findtext(".//Journal/ISOAbbreviation") or ""
                pts=[p.text for p in a.findall(".//PublicationType") if p.text]
                ab=" ".join((((x.get("Label")+": ") if x.get("Label") else "")+"".join(x.itertext())) for x in a.findall(".//Abstract/AbstractText")).strip()
                pii=""
                pe=a.find("./PubmedData/ArticleIdList/ArticleId[@IdType='pii']")
                if pe is not None: pii=pe.text
                rec=dict(pmid=a.findtext("./MedlineCitation/PMID",""),journal=jr,title=ttl,ptypes=pts,
                         abstract=ab,doi=doi,pii=pii,adate=articledate(a),_src="PubMed")
    # fallback: Crossref (titulo/tipo/abstract si lo deposita)
    cr=json.loads(get("https://api.crossref.org/works/"+urllib.parse.quote(doi),hdr=UA) or b'{}').get("message",{})
    if rec is None and cr:
        po=cr.get("published-online",{}).get("date-parts",[[None]])[0] or cr.get("issued",{}).get("date-parts",[[None]])[0]
        ad="%04d/%02d/%02d"%(po[0],po[1] if len(po)>1 else 1,po[2] if len(po)>2 else 1) if po and po[0] else ""
        rec=dict(pmid="",journal=(cr.get("container-title") or [""])[0],title=strip((cr.get("title") or [""])[0]),
                 ptypes=[cr.get("type","")],abstract=strip(cr.get("abstract","")),doi=doi,
                 pii=next((x for x in cr.get("alternative-id",[]) if x.startswith("S")),""),adate=ad,_src="Crossref")
    elif rec is not None and not rec["abstract"] and cr.get("abstract"):
        rec["abstract"]=strip(cr["abstract"]); rec["_src"]+="+Crossref(abstract)"
    if rec is None: print("NO encontrado:",doi); continue
    # normaliza nombre de revista
    rec["journal"]={"EuroIntervention":"EuroIntervention","Atherosclerosis":"Atherosclerosis",
                    "JACC: Advances":"JACC Adv","JACC Adv":"JACC Adv"}.get(rec["journal"],rec["journal"])
    rec["_oblig"]=False; rec["_noabs"]=not bool(rec["abstract"]); rec["_rec"]="[recuperado por Crossref]"
    add.append(rec)
    print("RECUPERADO[%s]:"%rec["_src"],rec["journal"],"|",rec["adate"],"|",rec["title"][:78],"| abs:",len(rec["abstract"]))
    time.sleep(0.4)
if add:
    el+=add; json.dump(el,open(B+"/n26_el.json","w"),ensure_ascii=False)
print("ELEGIBLES ahora:",len(el))
