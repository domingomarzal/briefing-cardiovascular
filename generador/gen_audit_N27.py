# -*- coding: utf-8 -*-
# Auditoría N27 (7 - 13 dic 2026). Parte del audit de N26 como plantilla y sustituye filas + datos.
import json, io, html, re, os, importlib.util, glob
_MACBASE = "/Users/dmarzal/Documents/Claude/Briefing Cardiovascular/briefing-cardiovascular-repo"
BASE = _MACBASE if os.path.isdir(_MACBASE) else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GEN = BASE + "/generador"
D1, D2 = "2026/12/07", "2026/12/13"
BADT = {'Editorial', 'Comment', 'Letter', 'Published Erratum', 'News', 'Case Reports'}
corpus = json.load(open(GEN + "/n27_corpus.json"))["recs"]
EL = json.load(open(GEN + "/n27_el.json"))
_selraw = json.load(open(GEN + "/n27_sel.json"))
# Artículos RECUPERADOS POR CROSSREF (el editor los publicó pero PubMed aún no los indexaba,
# PASO 1b de la SKILL): no están en el corpus de PubMed y no tienen PMID. Se añaden como
# registros sintéticos para que figuren en la auditoría con su origen declarado.
_recuperados = {}
for e in EL:
    if e.get("_rec"):
        p = e.get("pmid") or ("CR:" + (e["doi"] or e["title"][:20]))
        e["pmid"] = p
        _recuperados[e["title"].rstrip(".")] = p
        if any((c.get("doi") or "").lower()==(e["doi"] or "").lower() for c in corpus): continue
        corpus.append(dict(pmid=p, journal=e["journal"], title=e["title"], ptypes=e["ptypes"],
                           abstract=e["abstract"], doi=e["doi"], pii="", adate=e["adate"], _crossref=True))
for s in _selraw:
    if not s.get("pmid"):
        s["pmid"] = _recuperados.get(s["title"], "CR:" + s["key"])
sel = {s["pmid"]: s for s in _selraw}
DEST = "a1"; TOP3 = ("a8", "a37", "a2")  # = gen_bilingue n27
SECN = {1: "Cardiología preventiva", 2: "Cardiometabolismo", 3: "Dislipemia", 4: "Cardiopatía isquémica",
        5: "Insuficiencia cardíaca", 6: "Miocardiopatías", 7: "Valvulopatías", 8: "Imagen cardíaca",
        9: "Cardiología intervencionista", 10: "Arritmias y electrofisiología"}
def esc(s): return html.escape(s or "", quote=False)
def num(x): return ("%.1f" % x).replace(".", ",")
PTYPE_EN = {"Journal Article": "Investigación original", "Review": "Artículo de revisión", "Meta-Analysis": "Metaanálisis",
    "Systematic Review": "Revisión sistemática", "Network Meta-Analysis": "Metaanálisis",
    "Randomized Controlled Trial": "Ensayo clínico aleatorizado", "Editorial": "Editorial", "Letter": "Carta al editor",
    "Comment": "Comentario", "Published Erratum": "Corrección/Errata", "Observational Study": "Estudio observacional",
    "Multicenter Study": "Estudio observacional", "Case Reports": "Caso clínico", "Practice Guideline": "Guía de práctica clínica",
    "Guideline": "Guía de práctica clínica", "Clinical Trial": "Ensayo clínico aleatorizado",
    "Comparative Study": "Investigación original", "Validation Study": "Estudio diagnóstico", "News": "Noticia",
    "Equivalence Trial": "Ensayo clínico aleatorizado", "Consensus Development Conference": "Documento de consenso"}
def entype(pts):
    for p in ["Randomized Controlled Trial", "Meta-Analysis", "Network Meta-Analysis", "Systematic Review",
              "Practice Guideline", "Guideline", "Editorial", "Letter", "Comment", "Published Erratum", "News",
              "Case Reports", "Review", "Observational Study", "Clinical Trial", "Multicenter Study"]:
        if p in pts: return PTYPE_EN[p]
    for p in pts:
        if p in PTYPE_EN: return PTYPE_EN[p]
    return esc(pts[0]) if pts else "—"
# Motivos de descarte procedentes del CRIBADO (n17_out*.json), no de listas escritas a mano.
NOCV, BASICA, NOELIG, DUPN = set(), set(), set(), set()
for f in sorted(glob.glob(GEN + "/n27_out[0-9].json")):
    for o in json.load(open(f)):
        if o.get("elegible"): continue
        p = EL[o["idx"]]["pmid"]; m = o.get("motivo_descarte", "")
        if "duplicado" in m: DUPN.add(p)
        elif "no cardiovascular" in m: NOCV.add(p)
        elif "básica" in m: BASICA.add(p)
        else: NOELIG.add(p)
# En N27 el cruce de DOI con todos los números anteriores no detectó ningún duplicado.
# Excluidos por DECISIÓN EDITORIAL (ámbito). En N27 no hay ninguno.
FUERA_AMBITO = set()
rows = []
for a in corpus:
    p = a["pmid"]
    inwin = D1 <= a["adate"] <= D2
    has_abs = bool(a["abstract"])
    etype = not (set(a["ptypes"]) & BADT) and p not in NOELIG
    rec = dict(pmid=p, title=a["title"].rstrip("."), journal=a["journal"], adate=a["adate"], doi=a["doi"] or "",
               abstract=a["abstract"])
    if p in sel:
        g = sel[p]
        pr = {"Imprescindible": "alto", "Relevante": "medio", "Complementario": "bajo"}[g["prio"]]
        star = "dest" if g["key"] == DEST else ("top3" if g["key"] in TOP3 else "")
        rec.update(scored=True, sel=True, sec=g["sec"], ptype=g["ptype"], REL=g["rel"], CA=g["cambio"], EV=g["evid"],
                   EF=g["efecto"], REP=g["rep"], FI=g["fi"], tot=g["total"], pri=pr, pril=g["prio"], star=star, mot="")
    else:
        if p in FUERA_AMBITO: mot = "ambito"
        elif p in DUPN: mot = "dup"
        elif not inwin: mot = "periodo"
        elif not (etype and has_abs): mot = "tipo"
        elif p in NOCV: mot = "nocv"
        elif p in BASICA: mot = "basica"
        else: mot = "top5"
        rec.update(scored=False, sel=False, mot=mot, ptype=entype(a["ptypes"]))
    rows.append(rec)
order_mot = {"": 0, "top5": 1, "ambito": 2, "dup": 2, "basica": 3, "nocv": 3, "tipo": 4, "periodo": 5}
rows.sort(key=lambda r: (0 if r["scored"] else 1, -(r.get("tot", 0) if r["scored"] else 0),
                         order_mot.get(r["mot"], 6), r["journal"].lower()))
MOTTXT = {"top5": "fuera del top 5 de su sección", "basica": "ciencia básica / sin traslación clínica",
          "ambito": "fuera del ámbito de la cardiología clínica",
          "dup": "ya publicado en un número anterior",
          "nocv": "no cardiovascular", "tipo": "tipo no elegible / sin resumen"}
def motcell(r):
    if r["sel"]: return '<td class="estado"><span class="est-sel">Seleccionado</span></td>'
    if r["mot"] == "periodo":
        return f'<td class="estado"><span class="est-desc">Descartado</span><span class="est-mot">fuera de periodo (online {esc(r["adate"] or "s/f")})</span></td>'
    return f'<td class="estado"><span class="est-desc">Descartado</span><span class="est-mot">{MOTTXT.get(r["mot"], "descartado")}</span></td>'
tr = []
for i, r in enumerate(rows, 1):
    if r["scored"]:
        sec = f'{r["sec"]:02d} {SECN[r["sec"]]}'; cat = f'c{r["sec"]}'
        scs = "".join(f'<td class="sc">{v if v is not None else "—"}</td>'
                      for v in [r["REL"], r["CA"], r["EV"], r["EF"], r["REP"], r["FI"]])
        tot = f'<td class="tot">{num(r["tot"])}</td>'
        pric = f'<td class="pri"><span class="dot d-{r["pri"]}"></span>{r["pril"]}</td>'; dpri = r["pri"]
        stars = ("★★" if r["star"] == "dest" else ("★" if r["star"] == "top3" else ""))
    else:
        sec = "—"; cat = ""; scs = '<td class="sc">—</td>' * 6; tot = '<td class="tot">—</td>'
        pric = '<td class="pri">—</td>'; dpri = ""; stars = ""
    star_html = "".join(f'<span class="star">{ch}</span>' for ch in stars)
    badge = '<span class="selbadge">Sel</span>' if r["sel"] else '<span class="descbadge">Desc</span>'
    cls_tr = "sel" if r["sel"] else "desc"; dsel = "1" if r["sel"] else "0"; dest = "sel" if r["sel"] else "desc"
    art = f'{esc(r["title"])} {star_html}{badge}'
    tr.append(f'<tr class="{cls_tr}" data-pri="{dpri}" data-sel="{dsel}" data-estado="{dest}" data-cat="{cat}" '
              f'data-mot="{r["mot"] if not r["sel"] else ""}"><td class="num">{i}</td><td class="art">{art}</td>'
              f'<td class="rev">{esc(r["journal"])}</td><td class="sec">{esc(sec)}</td><td class="tipo">{esc(r["ptype"])}</td>'
              f'{scs}{tot}{pric}{motcell(r)}</tr>')
rows_html = "\n".join(tr)
ntot = len(rows); nsel = sum(1 for r in rows if r["sel"])
from collections import Counter
rev_tot = Counter(r["journal"] for r in rows); rev_sel = Counter(r["journal"] for r in rows if r["sel"])
parts = " · ".join(f"<b>{esc(jr)}</b> {rev_tot[jr]}/{rev_sel[jr]}"
                   for jr in sorted(rev_tot, key=lambda s: (-rev_sel[s], -rev_tot[s], s.lower())))
box_html = (f'Revisados / seleccionados por revista (PubMed y Crossref, 7 – 13 dic 2026; n.º revisados/seleccionados): {parts}. '
            f'<b>Total = {ntot} revisados · {nsel} seleccionados.</b>')
src = io.open(BASE + "/n26/articulos-revisados.html", encoding="utf-8").read()
sp = src.find("<tbody>") + len("<tbody>"); ep = src.rfind("</tbody>")
head = src[:sp]; tail = src[ep:]
head = re.sub(r'· Briefing Cardiovascular · N\d+', '· Briefing Cardiovascular · N27', head)
# ⚠️ El badge del masthead se sustituye por REGEX, no por cadena literal. Con la cadena literal
# no casaba y el número se quedaba congelado: el audit de N21 salió con el badge «N20» (y el de
# N20 heredaba el de N19). Con el regex se corrige de raíz para este número y los siguientes.
head = re.sub(r'<span class="num">N\d+</span>', '<span class="num">N27</span>', head, count=1)
# El periodo de la plantilla se sustituye por REGEX (no por cadena literal): así el generador
# sigue funcionando aunque se corrija el periodo del número que sirve de plantilla.
head = re.sub(r'Artículos revisados · \d+[^<]*?de \d{4}',
              'Artículos revisados · 7 al 13 de diciembre de 2026', head)
head = re.sub(r'2026/\d\d/\d\d–2026/\d\d/\d\d', '2026/12/07–2026/12/13', head)
head = re.sub(r'\d+\s*[–-]\s*\d+ (?:ene|feb|mar|abr|may|jun|jul|ago|sep|oct|nov|dic) 2026',
              '7 – 13 dic 2026', head)
head = re.sub(r'Reglas de selección \(N\d+\)\.', 'Reglas de selección (N27).', head)
NOTA_TOP3 = ('<p class="intro" style="margin-top:10px;"><b>Nota sobre la selección de N27.</b> '
 'Semana <b>sin congreso</b>: la quinta posterior al AHA Scientific Sessions 2026 (6-9 nov, Chicago). '
 'Semana dominada, sin embargo, por un documento mayor: la <b>Guía ACC/AHA 2026 de prevención primaria de la '
 'enfermedad cardiovascular</b>, publicada el 10 de diciembre en <i>Circulation</i> y en <i>J Am Coll Cardiol</i>, '
 'que retira y sustituye a la de 2019. '
 '<b>El Destacado y los tres titulares de «No te los puedes perder» salen directamente del ranking de la '
 'rúbrica</b>, sin decisión editorial que los altere: Destacado la <b>Guía ACC/AHA 2026 de prevención primaria</b> '
 '(<i>Circulation</i>, a1, 9,64) y titulares el <b>seguimiento a 30 años del WOSCOPS</b> sobre el legado de las '
 'estatinas en prevención primaria (<i>JAMA</i>, a8, 8,08), la <b>validación prospectiva de la herramienta AFTER</b> '
 'de riesgo en la fibrilación auricular atendida en urgencias (<i>Eur Heart J</i>, a37, 6,51) y el '
 '<b>Clinical Primer de la nueva era de la prevención primaria integrada</b> que contextualiza la guía '
 '(<i>Circulation</i>, a2, 6,36). '
 '<b>Repercusión (eje REP).</b> La revisión obligatoria de la señal web confirmó, para la guía, nota de ciencia y '
 'página «Top Things to Know» de la AHA, Journal Scan del ACC del 9-dic, noticia de TCTMD y nota de EurekAlert '
 '(REP 10); y para el WOSCOPS a 30 años, nota de prensa de la Universidad de Glasgow, reacción de expertos del '
 'Science Media Centre y cobertura en AJMC, Managed Healthcare Executive y 2 Minute Medicine (REP 8). Son los dos '
 'únicos ajustes de REP, los dos documentados en <code>n27_rep.json</code>; el resto conserva una puntuación '
 'deliberadamente conservadora, como corresponde a una semana sin congreso. '
 '<b>Inclusión obligatoria.</b> Cuatro documentos entran sin competir por plaza (PASO 2): la guía ACC/AHA de '
 'prevención primaria (a1), el documento de consenso de la ESC sobre seguridad cardiovascular en el cuidado del '
 'cáncer (a3), el Scientific Statement de la AHA sobre inflamación miocárdica inmunomediada (a21) y el '
 '<i>20th consensus document</i> del European Bifurcation Club sobre lesiones ostiales de la circunfleja (a32), que '
 'esta semana SÍ trae resumen y por tanto entra con ficha completa. Se descartó, en cambio, el texto de <i>Lancet</i> '
 '«Global adoption of a new universal definition of myocardial infarction»: sin resumen y sin encajar en los patrones '
 'de documento de sociedad, es un comentario sobre la adopción de la definición, no la definición. '
 '<b>Auditoría de cobertura por Crossref (PASO 1b).</b> Ejecutada aquí. Los 90 DOI de <i>J Am Coll Cardiol</i> que '
 'el editor depositó y el número no recoge son los <b>resúmenes del suplemento</b> del volumen 88, número 23 '
 '(paginación D11-D65, una o dos páginas, sin resumen): no son artículos. Los 6 de <i>N Engl J Med</i>, los 27 de '
 '<i>Lancet</i> y los 41 de <i>JAMA</i> son material no cardiovascular, opinión, cartas o contenido editorial. Sí '
 'quedan <b>cinco candidatos reales sin resumen obtenible desde la nube</b>, anotados para el Mac: dos de '
 '<i>Atherosclerosis</i> (enfermedad polivascular y manejo del cLDL; implantación y efectividad de las estatinas en '
 'ancianos con síndrome coronario agudo), uno de <i>JACC Heart Fail</i> (replanteamiento del empeoramiento de la '
 'función renal en la insuficiencia cardiaca) y dos de <i>JAMA</i> del 9-dic. '
 '<b>Verificación de enlaces.</b> La capa de Crossref (<code>verifica_enlaces.py</code>) se ha ejecutado aquí; la '
 'revisión enlace a enlace en un navegador real queda <b>pendiente</b>, porque la red de la nube no alcanza a los '
 'editores. Las claves y las URL quedan anotadas en <code>n27_linkcheck_pendiente.json</code> para cerrarla desde '
 'el Mac. '
 '<b>Secciones cortas, sin relleno:</b> <i>Cardiometabolismo</i> y <i>Valvulopatías</i> se quedan con 2 fichas, '
 '<i>Cardiopatía isquémica</i> con 3 y <i>Miocardiopatías</i> con 4: son todas las elegibles de la semana en esos '
 'apartados.</p>')
head = re.sub(r'<p class="intro" style="margin-top:10px;"><b>Nota sobre (?:el bloque|la selección).*?</p>', lambda _m: NOTA_TOP3, head, count=1, flags=re.S)
head = re.sub(r'da <b>\d+ seleccionados</b> esta semana', f'da <b>{nsel} seleccionados</b> esta semana', head)
head = re.sub(r'<div class="box">.*?</div>', lambda _m: '<div class="box">' + box_html + '</div>', head, count=1, flags=re.S)
head = re.sub(r'Listado completo de artículos revisados \(\d+\); puntuados los \d+ seleccionados',
              f'Listado completo de artículos revisados ({ntot}); puntuados los {nsel} seleccionados', head)
head = re.sub(r'mostrando \d+ de \d+ · \d+ seleccionados', f'mostrando {ntot} de {ntot} · {nsel} seleccionados', head)
head = re.sub(r'Se recuperaron <b>\d+ referencias</b>', f'Se recuperaron <b>{ntot} referencias</b>', head)
# --- Correcciones de la metodología heredada de la plantilla (7-sep-2026):
# 1) La anulación «las guías no puntúan EFECTO» fue DEROGADA el 31/08/2026: ahora SÍ lo puntúan
#    (8-10 una guía mayor de ESC/ACC/AHA), con la fórmula normal de 6 ejes.
head = head.replace("guías —sin EFECTO— y ensayos negativos",
                    "guías y consensos —que puntúan EFECTO por su respaldo institucional— y ensayos negativos")
# 1b) Y la frase gemela de la leyenda: en N14 los tres documentos de sociedad (a2, a39, a46)
#     SÍ llevan EFECTO puntuado (7, 6 y 7), así que anunciar «EFECTO = —» era falso.
head = re.sub(r'En las guías/consensos y los documentos sin resultado cuantitativo, <b>EFECTO = «—»</b>',
              'En los documentos sin resultado cuantitativo, <b>EFECTO = «—»</b>; las guías, consensos y '
              'statements de sociedad SÍ puntúan EFECTO (8-10 una guía mayor de ESC/ACC/AHA; 6-8 un '
              'consenso o statement de alcance más limitado)', head)
# 2) El corpus ya no sale solo de PubMed: la auditoría de cobertura (PASO 0.2.b) incorpora
#    los artículos que el editor publicó y PubMed no indexó, recuperados por Crossref.
INTRO = ('<p class="intro">Auditoría completa de la búsqueda semanal en PubMed, ampliada con los '
 'artículos que el editor publicó en la ventana y que PubMed no había indexado, recuperados por '
 'Crossref (auditoría de cobertura, PASO 1b). Esta semana la auditoría de cobertura encontró 90 DOI '
 'depositados por el editor y no recogidos por la búsqueda: 76 son material no cardiovascular, '
 'opinión, cartas, noticias o portadas de fascículo de <i>Lancet</i>, <i>JAMA</i>, '
 '<i>N Engl J Med</i> y <i>J Am Coll Cardiol</i>, y 7 eran candidatos cardiovasculares reales '
 '(5 de <i>EuroIntervention</i>, 1 de <i>Atherosclerosis</i> y 1 de <i>JACC: Advances</i>). De esos '
 '7 solo uno tiene resumen obtenible; los otros seis no están en PubMed, Crossref no deposita su '
 'resumen y la red de la nube no alcanza a la web del editor, de modo que figuran aquí como '
 'descartados por la regla del abstract, sin inventar contenido. Se revisó además, uno a uno, los '
 '73 registros de la ventana que PubMed trae SIN resumen, pidiendo su abstract a Crossref: ninguno '
 'lo tiene depositado. Entre ellos se detectó a mano un documento de INCLUSIÓN OBLIGATORIA que el '
 'filtro automático no reconocía —el <i>2026 ACC/AHA/HFSA/SCAI Advanced Training Statement on '
 'Critical Care Cardiology</i>—, que se ha incorporado al número con su contenido verificado en la '
 'cobertura oficial del ACC y de la AHA.</p>')
# ⚠️ el párrafo lleva <i>...</i>, así que NO vale [^<]*? : hay que usar .*? con re.S.
head = re.sub(r'<p class="intro">Auditoría completa.*?</p>', lambda _m: INTRO, head, count=1, flags=re.S)
try:
    _fix = json.load(open(GEN + "/n27_linkfix.json"))
    NO_DOI = {s["pmid"] for s in sel.values() if s["key"] in _fix}
except FileNotFoundError:
    NO_DOI = set()
new_data = [{"p": a["pmid"], "d": ("" if a["pmid"] in NO_DOI else (a["doi"] or "")), "i": a["pmid"],
             "t": a["title"].rstrip("."), "a": a["abstract"] or "[Abstract not available]"} for a in corpus]
_pd = "window.PUBMED_DATA =" + json.dumps(new_data, ensure_ascii=False) + ";"
tail = re.sub(r'window\.PUBMED_DATA =\[.*?\];', lambda _m: _pd, tail, count=1, flags=re.S)
full = head + "\n" + rows_html + "\n" + tail
outs = [BASE + "/n27/articulos-revisados.html"]
_localdir = "/Users/dmarzal/Documents/Claude/Briefing Cardiovascular/Briefing Cardiovascular_N27"
if os.path.isdir(os.path.dirname(_localdir)):
    outs.append(_localdir + "/Briefing Cardiovascular_N27_artículos revisados.html")
for outp in outs:
    os.makedirs(os.path.dirname(outp), exist_ok=True)
    io.open(outp, "w", encoding="utf-8").write(full)
print("audit N27:", ntot, "filas,", nsel, "sel")
spec = importlib.util.spec_from_file_location("aaf", GEN + "/add_audit_filters.py")
aaf = importlib.util.module_from_spec(spec); spec.loader.exec_module(aaf)
for p in outs: aaf.process(p)
spec2 = importlib.util.spec_from_file_location("aal", GEN + "/add_audit_links.py")
aal = importlib.util.module_from_spec(spec2); spec2.loader.exec_module(aal)
for p in outs:
    try: aal.process(p)
    except Exception as e: print("links warn:", e)
print("filtros + enlaces añadidos")
