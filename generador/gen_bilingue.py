# -*- coding: utf-8 -*-
import json, io, os, html
from urllib.parse import quote

DATA = json.load(open("/tmp/n2_data.json")) if os.path.exists("/tmp/n2_data.json") else {}
NUM = "Nº 2"
PERIOD = ("15 al 21 de junio de 2026", "June 15–21, 2026")
DESTACADO_KEY = "a017"
TOP3 = ["a004", "a009", "a023"]
_ACR_N2 = {"a017":" (PARTNER 2A)","a018":" (PARTNER 2 · SAPIEN 3)","a009":" (MAPLE-HCM)","a130":" (SPYRAL HTN-ON MED)","a022":" (SAFEHEART)","a015":" (VRONI)","a052":" (PRIME-MR)","a045":" (SINGLE SHOT CHAMPION)","a085":" (ROMIAE)","a093":" (DAN-RSV)","a116":" (ISACS-TC)","a050":" (OCEAN-Mitral)","a121":" (CRCS-K-NIH)","a109":" (FOURIER-OLE)","a019":" (PREVUE-VALVE)","a035":" (PULSTA)","a136":" (SUPPRESS-AF)","a028":" (CAMERA-MRI)"}

_ACR = _ACR_N2
SECES = {1:"Cardiología preventiva",2:"Cardiometabolismo",3:"Dislipemia",4:"Cardiopatía isquémica",5:"Insuficiencia cardíaca",6:"Miocardiopatías",7:"Valvulopatías",8:"Imagen cardíaca",9:"Cardiología intervencionista",10:"Arritmias y electrofisiología"}
SECEN = {1:"Preventive cardiology",2:"Cardiometabolic",3:"Lipids",4:"Ischemic heart disease",5:"Heart failure",6:"Cardiomyopathies",7:"Valvular heart disease",8:"Cardiac imaging",9:"Interventional cardiology",10:"Arrhythmias and electrophysiology"}
PTEN = {"Ensayo clínico aleatorizado":"Randomized controlled trial","Análisis secundario de ensayo clínico":"Secondary analysis of a clinical trial","Metaanálisis":"Meta-analysis","Revisión sistemática":"Systematic review","Artículo de revisión":"Review article","Guía de práctica clínica":"Clinical practice guideline","Scientific Statement":"Scientific Statement","Documento de consenso":"Consensus document","Estudio de cohorte":"Cohort study","Registro":"Registry","Estudio de casos y controles":"Case-control study","Estudio observacional":"Observational study","Emulación de ensayo diana":"Target trial emulation","Estudio diagnóstico":"Diagnostic study","Estudio pronóstico":"Prognostic study","Inteligencia artificial / modelo predictivo":"Artificial intelligence / predictive model","Investigación original":"Original research","Evaluación económica":"Economic evaluation"}
SECTION_COLORS = {1:"#0fa6ae",2:"#e08e0b",3:"#5aa82f",4:"#e0443c",5:"#2f7fe6",6:"#8b54d6",7:"#11a87d",8:"#e2670c",9:"#d43d8c",10:"#4b57c9"}
IMP = {"Imprescindible":"alto","Relevante":"medio","Complementario":"bajo"}
DISC = ("Revisión e interpretación semanal de la evidencia científica publicada más relevante en medicina cardiovascular. Los artículos originales deben consultarse en el contexto de las guías de práctica clínica vigentes antes de modificar la práctica asistencial.",
        "Weekly review and interpretation of the most relevant published evidence in cardiovascular medicine. Original articles should be consulted in the context of current clinical practice guidelines before changing clinical practice.")

def ae(s): return html.escape(s or "", quote=True)
def he(s): return html.escape(s or "", quote=False)
def T(es, en, cls=""):
    c = (" "+cls) if cls else ""
    return '<span class="i18n%s" data-es="%s" data-en="%s">%s</span>' % (c, ae(es), ae(en), he(es))

def jlink(doi, title, key=None):
    # LINKFIX: destino alternativo para los artículos cuyo DOI NO aterriza en el artículo.
    # Caso conocido (N7): doi.org -> linkinghub.elsevier.com -> raíz de jacc.org "Page Not Found"
    # en algunos artículos de la familia JACC. Se sustituye por su página de PubMed, que
    # siempre resuelve y ofrece el enlace al editor. El mapa lo genera check_links.py.
    if key and key in LINKFIX:
        return LINKFIX[key]
    # JLINKS: URL DIRECTA del editor, que es lo que manda el PASO 5 de la SKILL desde
    # junio de 2026 («prefiriendo la URL DIRECTA del editor, para que abra sin saltos»)
    # y que hasta N14 no se aplicaba: TODO salía por doi.org. Enviar la familia JACC por
    # doi.org es justamente lo que la hacía rebotar en linkinghub. El mapa lo genera
    # generador/enlaces_directos.py a partir de la plataforma de cada revista y del PII
    # que el propio editor registra en Crossref. Ver PASO 7b.
    if key and key in JLINKS:
        return JLINKS[key]
    return ("https://doi.org/"+doi) if doi else ("https://pubmed.ncbi.nlm.nih.gov/?term="+quote(title))

def titles(a):
    en = a["title_en"].rstrip(); en = en[:-1].rstrip() if en.endswith(".") else en
    es = a["title_es"].rstrip(); es = es[:-1].rstrip() if es.endswith(".") else es
    ac = _ACR.get(a["key"], "")
    if ac and ac.strip(" ()") not in en: en += ac
    if ac and ac.strip(" ()") not in es: es += ac
    return es, en

VARIANTS = {
 "briefing": dict(
   fname="index", title_html='Briefing <span class="ac">Cardiovascular</span>',
   foot_html='Briefing <span class="ac">Cardiovascular</span>',
   root="--headbg:linear-gradient(135deg,#0a3d62 0%,#072b46 100%);--titleac:#0f9aa0;--top3bg:#0a3d62;--top3star:#0f9aa0;--numborder:#0f9aa0;--numtext:#bdeaeb;--periodoc:#aac3d1;",
   title_lang="es",  # briefing: en ESP los títulos van en ESPAÑOL (regla del usuario, 31/08/2026)
   # Nombre HABLADO por el motor de audio. sp_nom = con artículo ("vamos a ver EL Briefing…"),
   # sp_gen = genitivo ("el destacado DEL Briefing…"), sp_end = cierre ("aquí termina…").
   sp_nom=("el Briefing Cardiovascular", "Briefing Cardiovascular"),
   sp_gen=("del Briefing Cardiovascular", "from Briefing Cardiovascular"),
   sp_end=("el briefing", "the briefing")),
 "ciencia": dict(
   fname="cardio-al-dia", title_html='Cardio al d<span class="ac iabig">IA</span>',
   foot_html='Cardio al d<span class="ac">IA</span>',
   root="--headbg:linear-gradient(135deg,#0a3d62 0%,#072b46 100%);--titleac:#0f9aa0;--top3bg:#0a3d62;--top3star:#0f9aa0;--numborder:#0f9aa0;--numtext:#bdeaeb;--periodoc:#aac3d1;",
   title_lang="es",  # ciencia: ES mode = Spanish titles
   # «Cardio al día» es su nombre: en el audio NUNCA se dice «Briefing Cardiovascular».
   # Va con tilde y sin el juego tipográfico «dIA» para que el sintetizador lo lea bien.
   sp_nom=("Cardio al día", "Cardio al día"),
   sp_gen=("de Cardio al día", "from Cardio al día"),
   sp_end=("Cardio al día", "Cardio al día")),
}

# ---- build per-article presentation ----
BY = {}; ALL = {}; VIZ = ""; LINKFIX = {}; JLINKS = {}; PIN_FIRST = set()
def setup(cfg):
    global DATA, NUM, PERIOD, DESTACADO_KEY, TOP3, _ACR, VIZ, BY, ALL, LINKFIX, JLINKS, PIN_FIRST
    DATA = json.load(open(cfg["data"])); NUM = cfg["num"]; PERIOD = cfg["period"]
    DESTACADO_KEY = cfg["dest"]; TOP3 = cfg["top3"]; _ACR = cfg["acr"]; VIZ = cfg["viz"]
    LINKFIX = cfg.get("linkfix", {})
    JLINKS  = cfg.get("jlinks", {})
    # Fichas que, por decisión editorial, abren su sección pase lo que pase con la prioridad (N21: SEASON-AR).
    PIN_FIRST = set(cfg.get("first", []))
    BY = {}
    for k, a in DATA.items():
        es, en = titles(a); a["_t_es"], a["_t_en"] = es, en
        BY.setdefault(a["sec"], []).append(a)
    for s in BY: BY[s].sort(key=lambda x:-x["total"])
    ALL = {k:a for k,a in DATA.items()}

CSS = """
*{box-sizing:border-box;} html{scroll-behavior:smooth;}
body{margin:0;background:#eceff4;color:#16202e;font-family:"Segoe UI",-apple-system,BlinkMacSystemFont,Roboto,Helvetica,Arial,sans-serif;line-height:1.55;font-size:16px;-webkit-print-color-adjust:exact;print-color-adjust:exact;}
:root{--ink:#16202e;--gris:#5d6878;--suave:#8c97a6;--linea:#e7ebf1;--linea2:#eef1f6;--papel:#fff;--navy:#0a3d62;--teal:#0f9aa0;--teal-soft:#f2f9f9;--titulo:#103a47;--jhover:#0a3d62;--imp-alto:#b23b46;--imp-medio:#c08416;--imp-bajo:#3a8a63;}
.wrap{max-width:1040px;margin:24px auto;background:var(--papel);box-shadow:0 4px 22px rgba(16,21,31,.09);border-radius:14px;overflow:hidden;}
.mast{background:var(--headbg);color:#fff;padding:24px 40px 20px;}
.mast-title{margin:0;font-size:36px;font-weight:800;letter-spacing:-.02em;line-height:1;}
.mast-title .ac{color:var(--titleac);} .mast-title .iabig{font-size:inherit;}
.mast-bottom{display:flex;justify-content:space-between;align-items:center;gap:16px;margin-top:20px;}
.lang{display:inline-flex;border:1px solid rgba(255,255,255,.32);border-radius:20px;overflow:hidden;}
.lang button{font-family:inherit;border:none;background:transparent;color:#cdd8e0;font-size:11px;font-weight:700;letter-spacing:.05em;padding:5px 13px;cursor:pointer;}
.lang button.on{background:var(--titleac);color:#fff;}
.mast-meta{display:flex;align-items:center;gap:12px;}
.mast-meta .periodo{font-size:13px;color:var(--periodoc);white-space:nowrap;}
.mast-meta .num{border:1.5px solid var(--numborder);color:var(--numtext);font-weight:700;font-size:13px;padding:4px 15px;border-radius:30px;letter-spacing:.04em;white-space:nowrap;}
.mast-rule{height:1px;background:rgba(255,255,255,.16);margin-top:18px;}
main{padding:24px 40px 0;}
.destacado{margin:0 0 6px;border:1px solid var(--linea);border-left:4px solid var(--titleac);border-radius:10px;background:#fbfdfd;padding:18px 22px;}
.destacado .d-top{display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap;margin-bottom:4px;}
.destacado .d-kicker{font-size:13px;font-weight:700;font-family:Arial,Helvetica,sans-serif;color:var(--titleac);}
.destacado .d-grid{display:grid;grid-template-columns:minmax(0,1fr) 180px;gap:22px;align-items:center;margin-top:6px;}
.destacado .d-viz{max-width:180px;overflow:hidden;}
.destacado .d-viz svg{width:100%;height:auto;display:block;}
.destacado .d-viz img{max-width:100%;height:auto;display:block;}
.destacado .d-viz-open{display:block;max-width:180px;position:relative;border-radius:8px;transition:box-shadow .15s;cursor:pointer;}
.destacado .d-viz-open:hover{box-shadow:0 0 0 2px var(--titleac);}
.cmodal-viz{max-width:600px;text-align:center;}
.cmodal-viz .d-viz{max-width:100%;overflow:visible;margin:6px auto 0;}
.cmodal-viz .d-viz svg{width:100%;height:auto;display:block;}
.d-viz-cap{margin:12px 4px 0;font-size:12.5px;color:var(--suave);text-align:center;}
.destacado h2{margin:4px 0 8px;font-size:20px;line-height:1.25;color:var(--titulo);font-weight:800;text-align:justify;}
.destacado p{margin:6px 0;font-size:14.5px;text-align:justify;}
.top3{margin:26px 0 4px;border:1px solid var(--linea);border-radius:12px;overflow:hidden;}
.top3 .t3h{display:flex;align-items:center;gap:8px;padding:11px 18px;background:var(--top3bg);color:#fff;}
.top3 .t3h .star{color:var(--top3star);font-size:15px;}
.top3 .t3h h3{margin:0;font-size:14px;font-weight:800;}
.top3 ol{margin:0;padding:4px 22px;list-style:none;}
.top3 li{display:grid;grid-template-columns:1fr 180px;gap:22px;align-items:start;padding:13px 0;border-bottom:1px solid var(--linea2);}
.top3 li:last-child{border-bottom:none;}
.top3 .t3main{display:flex;gap:13px;align-items:flex-start;min-width:0;}
.top3 .rk{flex:0 0 auto;width:23px;height:23px;border-radius:50%;background:var(--teal-soft);color:var(--teal);font-weight:800;font-size:13px;display:flex;align-items:center;justify-content:center;margin-top:2px;}
.top3 .t3t{font-size:16px;font-weight:700;color:var(--titulo);text-decoration:none;line-height:1.32;text-align:justify;display:block;cursor:pointer;}
.top3 .t3t:hover{color:var(--titleac);}
.top3 .t3aside{text-align:right;display:flex;flex-direction:column;align-items:flex-end;gap:5px;padding-top:2px;}
.top3 .t3s{font-size:13px;font-weight:700;font-family:Arial,Helvetica,sans-serif;color:var(--suave);}
.indice{margin:24px 0 4px;border:1px solid var(--linea);border-radius:10px;padding:6px;}
.indice h3{margin:6px 12px 8px;font-size:13px;font-weight:700;font-family:Arial,Helvetica,sans-serif;color:var(--suave);}
.indice ol{margin:0;padding:0;list-style:none;display:grid;grid-template-columns:1fr 1fr;gap:1px;}
.indice li .ix{display:flex;justify-content:flex-start;align-items:center;gap:8px;cursor:pointer;text-decoration:none;color:var(--ink);font-size:14.5px;padding:8px 16px;border-radius:7px;}
.indice li .ix:hover{background:#f5f7fa;}
.indice .nn{font-weight:800;font-size:12px;margin-right:11px;display:inline-flex;align-items:center;justify-content:center;width:25px;height:19px;border-radius:5px;}
.filtros{display:flex;gap:8px;flex-wrap:wrap;margin:20px 2px 4px;align-items:center;justify-content:flex-end;}
.filtro{cursor:pointer;border:1px solid var(--linea);background:#fff;border-radius:30px;padding:6px 13px;font-size:12.5px;color:var(--gris);display:inline-flex;align-items:center;gap:7px;}
.filtro:hover{border-color:var(--titleac);color:var(--navy);}
.filtro.on{background:var(--navy);border-color:var(--navy);color:#fff;}
.dot{display:inline-block;width:9px;height:9px;border-radius:50%;}
.d-alto{background:var(--imp-alto);} .d-medio{background:var(--imp-medio);} .d-bajo{background:var(--imp-bajo);}
.ptype{font-size:13px;font-weight:700;font-family:Arial,Helvetica,sans-serif;color:var(--teal);}
.jwrap{margin-top:14px;display:flex;align-items:center;justify-content:flex-end;gap:8px;flex-wrap:wrap;}
.j{display:inline-flex;align-items:center;gap:6px;text-decoration:none;font-size:13px;font-family:Arial,Helvetica,sans-serif;font-weight:700;color:var(--teal);text-align:right;}
.j:hover{color:var(--jhover);text-decoration:underline;text-underline-offset:3px;}
.sec{margin-top:0;} .sec:first-of-type{margin-top:18px;} .sec:last-of-type .sec-head{border-bottom:none;}
.sec,.indice{scroll-margin-top:22px;}
.sec-head{display:flex;align-items:center;gap:14px;padding:21px 4px;border-bottom:1px solid var(--linea);cursor:pointer;text-decoration:none;color:inherit;user-select:none;}
.sec-num{flex:0 0 auto;width:30px;height:30px;border-radius:8px;display:flex;align-items:center;justify-content:center;font-size:13px;font-weight:800;}
.sec-head h2{margin:0;font-size:17px;color:var(--navy);font-weight:800;}
.sec-head .chev{flex:0 0 auto;margin-left:auto;font-size:30px;line-height:1;position:relative;top:-2px;transition:transform .18s ease;}
/* 📱 30-nov-2026: SIN JavaScript (visor del iPhone al abrir desde WhatsApp/Archivos) las secciones van
   ABIERTAS: el visor no aplica :target y no se podían desplegar. El plegado solo se activa con html.js. */
.sec .chev{transform:rotate(90deg);} html.js .sec .chev{transform:none;}
html.js .sec-body{display:none;} html.js .sec.open .sec-body{display:block;} html.js .sec.open .chev{transform:rotate(90deg);}
#nolink{position:fixed;inset:0;z-index:900;background:rgba(10,30,50,.45);display:flex;align-items:flex-end;justify-content:center;padding:16px;}
#nolink .nl-box{background:#fff;border-radius:14px;max-width:460px;width:100%;padding:18px 18px 14px;font-family:Arial,Helvetica,sans-serif;box-shadow:0 10px 30px rgba(0,0,0,.3);}
#nolink .nl-t{margin:0 0 6px;font-weight:800;font-size:16px;color:var(--navy);} #nolink .nl-s{margin:0 0 10px;font-size:14px;line-height:1.4;color:#37414f;}
#nolink .nl-u{width:100%;box-sizing:border-box;font-size:13px;padding:8px;border:1px solid #cfd8e0;border-radius:8px;margin-bottom:10px;}
#nolink .nl-b{display:flex;flex-direction:column;gap:8px;} #nolink button{font-size:15px;padding:11px;border-radius:9px;border:none;background:var(--navy);color:#fff;font-weight:700;}
#nolink button.nl-x{background:#e9eef2;color:#37414f;} #nolink .nl-ok{margin:8px 0 0;font-size:13px;color:#0f9aa0;text-align:center;min-height:1em;}
html.js body.filtering .sec-body{display:block;} html.js body.filtering .sec .chev{transform:rotate(90deg);}
.sec-foot{padding:12px 0 2px;text-align:right;} body.filtering .sec-foot{display:none;}
article{padding:20px 0;border-bottom:1px solid var(--linea2);} .sec-body article:last-of-type{border-bottom:none;}
.nonews{margin:6px 0 2px;padding:14px 16px;font-size:14px;font-style:italic;color:var(--suave);background:#f5f7fa;border:1px dashed var(--linea);border-radius:8px;}
.card-top{display:flex;align-items:center;justify-content:space-between;gap:10px;margin-bottom:7px;flex-wrap:wrap;}
article h4{margin:0 0 8px;font-size:17px;font-weight:700;line-height:1.34;color:var(--titulo);text-align:justify;}
.a-body p{margin:5px 0;font-size:14.5px;color:#37414f;text-align:justify;}
.why{margin-top:8px;padding-left:13px;border-left:2px solid var(--titleac);} .why b{color:var(--titleac);}
footer{background:#eef3f6;color:#5d6878;padding:22px 40px;border-top:3px solid var(--titleac);font-size:12.5px;}
footer .ftable{width:100%;border-collapse:collapse;}
footer .fleft{vertical-align:middle;padding-right:40px;} footer .fright{vertical-align:middle;text-align:right;border-left:1px solid #d4dde3;padding-left:40px;width:1%;white-space:nowrap;}
footer .fmark{font-weight:800;color:var(--navy);font-size:17px;} footer .fmark .ac{color:var(--titleac);}
footer .fbody{margin-top:8px;line-height:1.5;font-size:10.5px;color:#5d6878;text-align:justify;}
footer .fsign{width:auto;max-height:68px;height:auto;display:inline-block;}
.toindex{font-size:22px;color:var(--titleac);text-decoration:none;font-weight:700;}
.backtop{position:fixed;bottom:20px;right:20px;z-index:60;width:48px;height:48px;background:var(--navy);color:#fff;border-radius:50%;text-decoration:none;font-size:23px;display:inline-flex;align-items:center;justify-content:center;box-shadow:0 4px 14px rgba(0,0,0,.28);}
.backtop:hover{background:var(--titleac);}
.ml{color:inherit;text-decoration:none;cursor:pointer;} .ml:hover{color:var(--titleac);}
.cmodal{position:fixed;top:0;left:0;right:0;bottom:0;z-index:300;display:none;align-items:center;justify-content:center;padding:24px 18px;}
.mcb{position:absolute;width:1px;height:1px;opacity:0;pointer-events:none;}
.mcb:checked + .cmodal{display:flex;}
.cmodal-bg{position:fixed;top:0;left:0;right:0;bottom:0;background:rgba(16,21,31,.55);cursor:pointer;}
.cmodal-box{position:relative;z-index:1;background:#fff;max-width:700px;width:100%;max-height:88vh;overflow-y:auto;border-radius:14px;padding:26px 30px 30px;box-shadow:0 18px 50px rgba(0,0,0,.35);}
.cmodal-x{position:absolute;top:6px;right:16px;font-size:30px;color:var(--suave);text-decoration:none;cursor:pointer;}
.modal-body ul.mnov{margin:4px 0 14px;padding-left:22px;}
/* ---- Audio (Web Speech API): mejora progresiva, el texto sigue estando sin JS ---- */
.abtn{display:none;align-items:center;justify-content:center;width:30px;height:30px;flex:0 0 30px;border:none;background:transparent;padding:0;border-radius:50%;cursor:pointer;color:var(--teal);transition:background .15s;}
body.has-audio .abtn{display:inline-flex;}
.abtn:hover{background:color-mix(in srgb, currentColor 13%, transparent);}
.abtn:focus-visible{outline:2px solid currentColor;outline-offset:1px;}
.abtn svg{display:block;pointer-events:none;}
/* REPRODUCIENDO = la onda se mueve · PAUSA = dos barras quietas */
.abtn .ic-p{display:none;}
.abtn.paused .ic-w{display:none;} .abtn.paused .ic-p{display:block;}
.abtn .wv line{stroke:currentColor;stroke-width:1.9;stroke-linecap:round;transform-origin:12px 12px;}
@keyframes wvb{0%,100%{transform:scaleY(.42)}50%{transform:scaleY(1.12)}}
.abtn.live .wv line{animation:wvb .85s ease-in-out infinite;}
.abtn.live .wv line:nth-of-type(1){animation-delay:0s}
.abtn.live .wv line:nth-of-type(2){animation-delay:.13s}
.abtn.live .wv line:nth-of-type(3){animation-delay:.26s}
.abtn.live .wv line:nth-of-type(4){animation-delay:.39s}
.abtn.live .wv line:nth-of-type(5){animation-delay:.52s}
@media (prefers-reduced-motion:reduce){.abtn.live .wv line{animation:none;}}
/* en la cabecera, sobre fondo navy */
.mast .abtn{color:#bdeaeb;border:1px solid rgba(255,255,255,.32);}
/* Destacado: el botón queda a la altura de la PRIMERA línea del título, pero
   desplazado hasta el borde derecho del bloque — el título vive en la columna
   izquierda de una rejilla 1fr/180px con gap 22px, así que hay que salvar esos
   202 px para alinearlo con «Guía de práctica clínica» y con las revistas.
   OJO (corregido 7-sep-2026 a petición del usuario): el botón va POSICIONADO EN ABSOLUTO,
   no con margin-right negativo dentro de un flex. Con el margen negativo, el h2 (flex-grow:1)
   se estiraba esos 202 px más allá de su columna y el TÍTULO DEL DESTACADO ocupaba todo el
   ancho de la tarjeta, en vez de tener el mismo ancho que el texto de debajo. Sacándolo del
   flujo, el h2 recupera el ancho de la columna izquierda y el botón queda EXACTAMENTE donde
   estaba: su borde derecho a 202 px del borde de la columna = borde derecho del bloque.
   En móvil (<=620px) la rejilla es de una sola columna: ahí vuelve al flujo (position:static). */
.d-h2row{position:relative;}
.d-h2row h2{margin-right:0;}
.d-h2row .abtn{position:absolute;top:3px;right:-202px;}
/* Aviso de un solo toque cuando el navegador exige gesto para hablar */
.gesto{position:fixed;left:0;right:0;bottom:0;z-index:600;display:flex;justify-content:center;
  padding:16px;pointer-events:none;}
.gesto button{pointer-events:auto;display:inline-flex;align-items:center;gap:10px;
  border:0;border-radius:999px;cursor:pointer;padding:13px 24px;
  font:600 15px/1 inherit;color:#fff;background:#0f9aa0;
  box-shadow:0 6px 22px rgba(15,23,42,.28);}
.gesto button:hover{background:#0c8288;}
@media(max-width:620px){.d-h2row{display:flex;align-items:flex-start;gap:14px;}
  .d-h2row h2{flex-grow:1;min-width:0;}
  .d-h2row .abtn{position:static;margin-top:3px;}}
/* Top 3: sobre fondo navy, en verde claro para que se lea */
.top3 .t3h{display:flex;align-items:center;}
.top3 .t3h h3{flex-grow:1;min-width:0;}
.top3 .t3h .abtn{color:#bdeaeb;}
.top3 .t3h .abtn:hover{background:rgba(255,255,255,.16);}
.sec-head-row{display:flex;align-items:center;}
.sec-head-row .sec-head{flex-grow:1;min-width:0;}
.sec-head-row .abtn{margin:0 4px 0 8px;}
.chevlink{display:inline-flex;align-items:center;text-decoration:none;padding:0 2px;}
.langwrap{display:flex;align-items:center;gap:8px;}
.cmodal-head{display:flex;align-items:center;gap:10px;margin-bottom:2px;}
.cmodal-head .modal-type{flex-grow:1;min-width:0;}
.cmodal-head .cmodal-x{position:static;font-size:26px;line-height:1;}
.cmodal-box{padding-top:20px;}
.mast .abtn:hover{background:rgba(255,255,255,.14);}
/* dentro del pop-up, a la izquierda de la X */

/* barra de audio flotante mientras suena */
/* Barra de audio: compacta (solo controles). Se despliega si quieres ver qué suena. */
.abar{position:fixed;right:20px;bottom:20px;z-index:400;display:none;align-items:center;gap:6px;background:var(--navy);color:#fff;border-radius:26px;padding:7px 9px;box-shadow:0 8px 26px rgba(10,61,98,.34);max-width:min(420px,92vw);}
body.audio-live .abar{display:flex;}
.abar .txt{display:none;font-size:12.5px;line-height:1.35;padding:0 4px 0 6px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;max-width:210px;}
.abar.open .txt{display:block;}
.abar select{display:none;}
.abar .vel{background:rgba(255,255,255,.16);color:#fff;border:none;border-radius:15px;font:inherit;font-size:11.5px;padding:5px 7px;cursor:pointer;}
.abar .vel option{color:#16202e;}
.abar.open select{display:block;}
.abar .exp svg{transition:transform .18s;}
.abar.open .exp svg{transform:rotate(180deg);}
.abar button{border:none;background:rgba(255,255,255,.16);color:#fff;width:30px;height:30px;flex:0 0 30px;border-radius:50%;cursor:pointer;display:inline-flex;align-items:center;justify-content:center;padding:0;}
.abar button:hover{background:rgba(255,255,255,.28);}
@media print{.abtn,.abar{display:none!important;}}
/* Aviso: fuera de Chrome las voces del sistema son mucho peores */
.chrome-ask{position:fixed;inset:0;z-index:500;display:none;align-items:center;justify-content:center;padding:24px;}
body.ask-chrome .chrome-ask{display:flex;}
.chrome-ask .bg{position:absolute;inset:0;background:rgba(16,21,31,.55);}
.chrome-ask .box{position:relative;z-index:1;background:#fff;max-width:380px;width:100%;border-radius:16px;padding:26px 26px 22px;box-shadow:0 20px 56px rgba(10,61,98,.34);text-align:center;}
.chrome-ask .hd{display:flex;flex-direction:column;align-items:center;gap:12px;margin-bottom:2px;}
.chrome-ask .ic{width:46px;height:46px;flex:0 0 46px;border-radius:50%;background:var(--teal-soft);display:flex;align-items:center;justify-content:center;}
.chrome-ask h4{margin:0;font-size:16.5px;color:var(--titulo);font-weight:800;letter-spacing:-.01em;line-height:1.35;}
.chrome-ask p{margin:0 0 8px;font-size:14px;color:var(--gris);line-height:1.55;text-align:justify;}
.chrome-ask .acts{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:20px;}
.chrome-ask button{font-family:inherit;border:none;border-radius:10px;padding:12px 10px;font-size:13.5px;font-weight:700;cursor:pointer;width:100%;}
.chrome-ask .go{background:var(--navy);color:#fff;}
.chrome-ask .go:hover{background:#08324f;}
.chrome-ask .stay{background:#eef3f6;color:var(--gris);}
.chrome-ask .stay:hover{background:#e2eaef;}
.chrome-ask .copied-msg{display:none;margin:16px 0 0;font-size:13px;color:var(--teal);font-weight:700;text-align:center;line-height:1.5;}
.chrome-ask .box.copied .copied-msg{display:block;}

.modal-body ul.mnov li{margin:6px 0;text-align:justify;}
.modal-type{font-size:13px;font-weight:700;font-family:Arial,Helvetica,sans-serif;color:var(--teal);margin-bottom:8px;}
.modal-title{margin:0 0 16px;font-size:20px;font-weight:800;color:var(--titulo);line-height:1.3;text-align:justify;}
.modal-body{font-size:14.5px;color:#37414f;line-height:1.6;text-align:justify;}
.modal-body p{margin:0 0 11px;} .modal-body b{color:var(--navy);}
.modal-links{margin-top:18px;display:flex;gap:8px;justify-content:flex-end;}
@media(max-width:620px){.wrap{margin:0;border-radius:0;}.mast{padding:22px 18px 18px;}main{padding:18px 18px 0;}footer{padding:22px 18px;}.indice ol{grid-template-columns:1fr;}.mast-title{font-size:27px;}.destacado .d-grid{grid-template-columns:1fr;gap:14px;}.top3 li{grid-template-columns:1fr;gap:7px;}.top3 .t3aside{text-align:left;align-items:flex-start;flex-direction:row;gap:12px;}.fleft,.fright{display:block;width:100%;border-left:0;padding:0;}.fright{margin-top:16px;border-top:1px solid #d4dde3;padding-top:16px;text-align:left;}}
@media print{.backtop,.filtros,.lang{display:none;}.sec-body{display:block!important;}.chev{display:none;}.cmodal{display:none!important;}}
"""

def colorcss():
    return "\n".join(".c%d{background:%s;color:#fff;} .indice .nn.c%d{background:transparent;color:%s;} .chev.t%d{color:%s;}"%(n,c,n,c,n,c) for n,c in SECTION_COLORS.items())

def jl(a, t3=False):
    href = jlink(a["doi"], a["title_en"], a["key"]); cls = "j t3j" if t3 else "j"
    # SIN target en el marcado (30/11/2026). El visor de documentos del iPhone (el que
    # abre un HTML recibido por WhatsApp o desde Archivos) no tiene pestanas. En un
    # navegador de verdad, el SCRIPT vuelve a poner target="_blank". Ojo: ese visor
    # bloquea toda navegacion; si el enlace no se abre, el SCRIPT ofrece copiarlo
    # (hoja #nolink) o la version web.
    return '<a class="%s" href="%s">%s</a>' % (cls, href, he(a["journal"]))

def ptype_span(a):
    return T(a["ptype"], PTEN.get(a["ptype"], a["ptype"]), "ptype")

def abtn(kind, ref="", color="", extra=""):
    """Botón de audio (icono de onda de sonido). kind: art | sec | all.
    color: color CSS a heredar (el de la sección cuando procede)."""
    sty = (' style="color:%s"' % color) if color else ""
    lab = {"art": "Escuchar este artículo", "sec": "Escuchar esta sección",
           "all": "Escuchar el briefing", "top3": "Escuchar los tres destacados"}[kind]
    return ('<button class="abtn" type="button" data-a="%s" data-ref="%s" aria-label="%s"%s%s>'
            '<svg class="ic-w wv" width="18" height="18" viewBox="0 0 24 24" fill="none" aria-hidden="true">'
            '<line x1="4.5" y1="10" x2="4.5" y2="14"/><line x1="8.2" y1="7.4" x2="8.2" y2="16.6"/>'
            '<line x1="12" y1="5" x2="12" y2="19"/><line x1="15.8" y1="7.4" x2="15.8" y2="16.6"/>'
            '<line x1="19.5" y1="10" x2="19.5" y2="14"/></svg>'
            '<svg class="ic-p" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            'stroke-width="1.9" stroke-linecap="round" aria-hidden="true">'
            '<line x1="9" y1="7" x2="9" y2="17"/><line x1="15" y1="7" x2="15" y2="17"/></svg>'
            '</button>') % (kind, ref, lab, sty, extra)

def modal(a):
    es, en = a["_t_es"], a["_t_en"]; cid = "cb-a-"+a["key"]
    e, n = a["es"], a["en"]
    # Las guías/consensos/statements no tienen "Resultados" ni "Conclusiones": llevan
    # "Novedades" (recomendaciones nuevas o modificadas) y "Qué cambia en la práctica".
    if a["ptype"] in ("Guía de práctica clínica", "Documento de consenso", "Scientific Statement"):
        l2 = T("Novedades.", "What’s new.")
        l3 = T("Qué cambia en la práctica.", "What changes in practice.")
    else:
        l2 = T("Resultados.", "Results.")
        l3 = T("Conclusiones.", "Conclusions.")
    def blk(label, kes, ken):
        # Si el contenido es una LISTA, se pinta como viñetas (cada <li> con su propio span i18n)
        # para que las novedades de las guías se lean de un vistazo. Si es texto, párrafo normal.
        if isinstance(kes, list):
            lis = "".join("<li>%s</li>" % T(a, b) for a, b in zip(kes, ken))
            return "<p><b>%s</b></p><ul class=\"mnov\">%s</ul>" % (label, lis)
        return "<p><b>%s</b> %s</p>" % (label, T(kes, ken))
    body = (blk(T("De qué va.","What it’s about."), e.get("deque",""), n.get("deque",""))
          + blk(l2, e.get("resultados",""), n.get("resultados",""))
          + blk(l3, e.get("conclusiones",""), n.get("conclusiones","")))
    mt = '<h3 class="modal-title" data-es="%s" data-en="%s">%s</h3>' % (ae(es if VAR["title_lang"]=="es" else en), ae(en), he(es if VAR["title_lang"]=="es" else en))
    return ('<input type="checkbox" id="%s" class="mcb"><div class="cmodal"><label class="cmodal-bg" for="%s"></label>'
            '<div class="cmodal-box"><div class="cmodal-head"><div class="modal-type">%s</div>' + abtn("art", a["key"], "" if (a["key"] == DESTACADO_KEY or a["key"] in TOP3) else SECTION_COLORS[a["sec"]]) + '<label class="cmodal-x" for="%s" aria-label="Cerrar">&times;</label></div>'
            '%s<div class="modal-body">%s</div>'
            '<div class="modal-links">%s</div></div></div>') % (cid, cid, ptype_span(a), cid, mt, body, jl(a))

def article(a):
    imp = IMP[a["prio"]]; es, en = a["_t_es"], a["_t_en"]
    dt = es if VAR["title_lang"]=="es" else en
    title = '<label class="ml" for="cb-a-%s" data-es="%s" data-en="%s">%s</label>' % (a["key"], ae(es if VAR["title_lang"]=="es" else en), ae(en), he(dt))
    return ('<article id="a-%s" data-impact="%s"><div class="card-top">%s<span class="impact"><span class="dot d-%s"></span></span></div>'
            '<h4>%s</h4><div class="a-body"><p>%s</p><p class="why"><b>%s</b> %s</p><div class="jwrap">%s</div></div></article>') % (
            a["key"], imp, ptype_span(a), imp, title,
            T(a["es"].get("resumen",""), a["en"].get("resumen","")),
            T("Por qué importa:","Why it matters:"), T(a["es"].get("why",""), a["en"].get("why","")), jl(a))

PRIO_RANK = {"alto":0,"medio":1,"bajo":2}
def _grp(a): return 0 if a["key"]==DESTACADO_KEY else (1 if a["key"] in TOP3 else 2)

def build(variant):
    global VAR; VAR = VARIANTS[variant]
    sections=[]
    for s in range(1,11):
        sections.append((s, BY.get(s, [])))
    # index
    idx = ""
    for s,arts in sections:
        idx += '<li><a class="ix" href="#s%d"><span><span class="nn c%d">%02d</span>%s</span></a></li>\n' % (s,s,s,T(SECES[s],SECEN[s]))
    # top3
    t3 = ""
    for i,k in enumerate(TOP3,1):
        a=ALL[k]; es,en=a["_t_es"],a["_t_en"]; dt = es if VAR["title_lang"]=="es" else en
        t3 += ('<li><div class="t3main"><span class="rk">%d</span><label class="t3t" for="cb-a-%s" data-es="%s" data-en="%s">%s</label></div>'
               '<div class="t3aside">%s%s</div></li>\n') % (i,k, ae(es if VAR["title_lang"]=="es" else en), ae(en), he(dt), jl(a,True), '<span class="t3s">%s</span>'%T(SECES[a["sec"]],SECEN[a["sec"]]))
    # sections
    AB_SEC = {s: abtn("sec", str(s), SECTION_COLORS[s]) for s in range(1,11)}
    secs=""
    for s,arts in sections:
        if not arts:
            ah = '<p class="nonews">%s</p>' % T("Sin novedades relevantes esta semana.","No relevant updates this week.")
        else:
            ordered=sorted(arts, key=lambda a:(a["key"] not in PIN_FIRST, PRIO_RANK[IMP[a["prio"]]], _grp(a), -a["total"]))
            ah="\n".join(article(a) for a in ordered)
        secs += ('<section class="sec" id="s%d"><div class="sec-head-row"><a class="sec-head" href="#s%d"><span class="sec-num c%d">%02d</span><h2>%s</h2></a>' + AB_SEC[s] + '<a class="chevlink" href="#s%d" aria-label="Desplegar"><span class="chev t%d">▸</span></a></div>'
                 '<div class="sec-body">%s<div class="sec-foot"><a href="#indice" class="toindex" aria-label="Secciones">↩︎</a></div></div></section>\n') % (s,s,s,s,T(SECES[s],SECEN[s]),s,s,ah)
    modals="\n".join(modal(a) for _,arts in sections for a in arts)
    # Figura del Destacado ampliable como pop-up (mismo checkbox-hack sin JS que las fichas;
    # funciona en Quick Look del iPhone). El cambio de idioma actúa sobre TODOS los [data-es],
    # así que la copia grande del modal también traduce sola.
    if VIZ.strip():
        viz_open = '<label class="d-viz-open" for="cb-viz" aria-label="Ampliar figura">%s</label>' % VIZ
        viz_modal = ('<input type="checkbox" id="cb-viz" class="mcb"><div class="cmodal">'
                     '<label class="cmodal-bg" for="cb-viz"></label>'
                     '<div class="cmodal-box cmodal-viz"><label class="cmodal-x" for="cb-viz" aria-label="Cerrar">&times;</label>'
                     '<div class="d-viz-big">%s</div>'
                     '<p class="d-viz-cap" data-es="%s" data-en="%s">%s</p></div></div>') % (
                     VIZ, ae("Figura del Destacado de la semana"), ae("Highlight of the week — figure"),
                     he("Figura del Destacado de la semana"))
        modals = modals + viz_modal
    else:
        viz_open = VIZ
    dest=ALL[DESTACADO_KEY]; de,den=dest["_t_es"],dest["_t_en"]; ddt = de if VAR["title_lang"]=="es" else den
    svg = ('<svg viewBox="0 0 200 190" xmlns="http://www.w3.org/2000/svg">'
      '<text x="100" y="16" font-size="11" font-weight="700" fill="#5d6878" text-anchor="middle" data-es="Mortalidad a 10 años" data-en="10-year mortality">Mortalidad a 10 años</text>'
      '<rect x="40" y="34" width="48" height="96" rx="3" fill="#0a3d62" fill-opacity="0.12" stroke="#0a3d62" stroke-width="1.4"/><rect x="40" y="40" width="48" height="90" fill="#0a3d62" fill-opacity="0.85"/>'
      '<rect x="112" y="34" width="48" height="96" rx="3" fill="#0f9aa0" fill-opacity="0.12" stroke="#0f9aa0" stroke-width="1.4"/><rect x="112" y="44" width="48" height="86" fill="#0f9aa0" fill-opacity="0.85"/>'
      '<text x="64" y="120" font-size="14" font-weight="800" fill="#fff" text-anchor="middle">86%</text><text x="136" y="120" font-size="14" font-weight="800" fill="#fff" text-anchor="middle">83%</text>'
      '<text x="64" y="148" font-size="11" font-weight="700" fill="#0a3d62" text-anchor="middle">TAVR</text><text x="136" y="148" font-size="11" font-weight="700" fill="#0f9aa0" text-anchor="middle" data-es="Cirugía" data-en="Surgery">Cirugía</text>'
      '<text x="100" y="172" font-size="9.5" fill="#8c97a6" text-anchor="middle">HR 1,13 (1,02-1,25)</text></svg>')
    destacado = ('<div class="destacado"><div class="d-top"><span class="d-kicker">%s</span>%s</div>'
      '<div class="d-grid"><div class="d-text"><div class="d-h2row"><h2><label class="ml" for="cb-a-%s" data-es="%s" data-en="%s">%s</label></h2>' + abtn("art", DESTACADO_KEY) + '</div>'
      '<p>%s</p><p class="why"><b>%s</b> %s</p><div class="jwrap">%s</div></div>'
      '%s</div></div>') % (
      T("★ Destacado de la semana","★ Highlight of the week"), ptype_span(dest), DESTACADO_KEY,
      ae(de if VAR["title_lang"]=="es" else den), ae(den), he(ddt),
      T(dest["es"].get("resumen",""), dest["en"].get("resumen","")),
      T("Por qué importa:","Why it matters:"), T(dest["es"].get("why",""), dest["en"].get("why","")), jl(dest), viz_open)

    # Datos para el motor de audio: qué leer y en qué orden
    _sec_keys = {s: [a["key"] for a in sorted(BY.get(s, []), key=lambda x: (x["key"] not in PIN_FIRST, -x["total"]))] for s in range(1, 11)}
    # %B/%G/%E = nombre hablado de ESTA variante. El briefing dice «Briefing Cardiovascular»;
    # el Cardio al día dice «Cardio al día». %N y %s los sustituye el JS en tiempo de ejecución.
    def _nombra(d):
        for li, lang in enumerate(("es", "en")):
            for k, v in d[lang].items():
                if isinstance(v, str):
                    d[lang][k] = (v.replace("%B", VAR["sp_nom"][li])
                                   .replace("%G", VAR["sp_gen"][li])
                                   .replace("%E", VAR["sp_end"][li]))
        return d
    AUDIO_DATA = ('<script>window.BRIEF_AUDIO=' + json.dumps({
        "dest": DESTACADO_KEY, "top3": list(TOP3), "secs": _sec_keys,
        "names": {"es": SECES, "en": SECEN},
        "num": NUM.replace("Nº", "").strip(), "per": {"es": PERIOD[0], "en": PERIOD[1]},
        "i18n": _nombra({
          "es": {"hola": "Hola, vamos a ver %B número %N. Empezamos con el destacado de la semana.",
                 "dest": "Vamos a comenzar con la publicación destacada de la semana.",
                 "destOnly": "Hola, vamos a ver el destacado de la semana %G número %N.",
                 "top3": "Continuamos con las publicaciones que no te puedes perder.",
                 "top3Only": "Hola, vamos a ver «No te los puedes perder» %G número %N.",
                 "sec": "Continuamos con la sección de %s.",
                 "secOnly": "Hola, vamos a ver la sección de %s %G número %N.",
                 "end": "Aquí termina %E. Hasta la semana que viene.", "lang": "es-ES", "voz": "Voz", "vel": "Velocidad"},
          "en": {"hola": "Hello, this is %B number %N. We begin with the highlight of the week.",
                 "dest": "Let us begin with the highlight of the week.",
                 "destOnly": "Hello, this is the highlight of the week, %G number %N.",
                 "top3": "Next, the articles you should not miss.",
                 "top3Only": "Hello, these are the articles you should not miss, %G number %N.",
                 "sec": "Now the section on %s.",
                 "secOnly": "Hello, this is the section on %s, %G number %N.",
                 "end": "That is the end of %E. See you next week.", "lang": "en-GB", "voz": "Voice", "vel": "Speed"}})
    }, ensure_ascii=False) + ';</script>')
    root = ":root{"+VAR["root"]+"}"
    HTML = ('<!DOCTYPE html><html lang="es"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">'
      '<script>document.documentElement.className+=\' js\';</script><title>%s</title><style>%s\n%s\n%s</style></head><body><div class="wrap">'
      '<div class="mast"><h1 class="mast-title">%s</h1><div class="mast-bottom">'
      '<div class="langwrap"><div class="lang"><button data-l="es" class="on">ESP</button><button data-l="en">ENG</button></div>' + abtn("all") + '</div>' +
      '<div class="mast-meta"><span class="periodo" data-es="%s" data-en="%s">%s</span><span class="num">%s</span></div>'
      '</div><div class="mast-rule"></div></div><main>%s'
      '<div class="top3"><div class="t3h"><span class="star">★</span><h3>%s</h3>' + abtn("top3") + '</div><ol>%s</ol></div>'
      '<div class="indice" id="indice"><h3>%s</h3><ol>%s</ol></div>'
      '<div class="filtros"><span class="filtro on" data-f="all">%s</span><span class="filtro" data-f="alto"><span class="dot d-alto"></span> %s</span>'
      '<span class="filtro" data-f="medio"><span class="dot d-medio"></span> %s</span><span class="filtro" data-f="bajo"><span class="dot d-bajo"></span> %s</span></div>'
      '%s</main>%s'
      '<footer><table class="ftable"><tr><td class="fleft"><div class="fmark">%s</div>'
      '<div class="fbody" data-es="%s" data-en="%s">%s</div></td>'
      '<td class="fright"><img class="fsign" src="data:image/png;base64,%s" alt="Domingo Marzal"></td></tr></table></footer>'
      '</div>'
      '<div class="chrome-ask" role="dialog" aria-modal="true"><div class="bg" data-ck="stay"></div><div class="box">'
      '<div class="hd"><div class="ic"><svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#0f9aa0" stroke-width="1.8" stroke-linecap="round"><line x1="4.5" y1="10" x2="4.5" y2="14"/><line x1="8.2" y1="7.4" x2="8.2" y2="16.6"/><line x1="12" y1="5" x2="12" y2="19"/><line x1="15.8" y1="7.4" x2="15.8" y2="16.6"/><line x1="19.5" y1="10" x2="19.5" y2="14"/></svg></div>'
      '<h4 class="i18n" data-es="Se escucha mucho mejor en Chrome" data-en="It sounds much better in Chrome">Se escucha mucho mejor en Chrome</h4></div>'
      '<div class="acts"><button class="go" data-ck="go"><span class="i18n" data-es="Escuchar en Chrome" data-en="Listen in Chrome">Escuchar en Chrome</span></button>'
      '<button class="stay" data-ck="stay"><span class="i18n" data-es="Escuchar aquí" data-en="Listen here">Escuchar aquí</span></button></div>'
      '<p class="copied-msg"></p>'
      '</div></div>'
      '<div class="abar" role="status">'
      '<select class="vel"><option value="1">1&#215;</option><option value="1.25">1,25&#215;</option><option value="1.5">1,5&#215;</option></select>'
      '<button class="exp" data-ab="exp" aria-label="Ver qué suena"><svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M15 5l-7 7 7 7"/></svg></button>'
      '<span class="txt"></span>'
      '<button data-ab="pp" aria-label="Pausar o reanudar"><svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><line x1="9" y1="7" x2="9" y2="17"/><line x1="15" y1="7" x2="15" y2="17"/></svg></button>'
      '<button data-ab="st" aria-label="Detener"><svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><line x1="6" y1="6" x2="18" y2="18"/><line x1="18" y1="6" x2="6" y2="18"/></svg></button></div>'
      '%s</body></html>') % (
        ("Cardio al día" if variant=="ciencia" else "Briefing Cardiovascular"), CSS, colorcss(), root,
        VAR["title_html"], ae(PERIOD[0]), ae(PERIOD[1]), he(PERIOD[0]), NUM,
        destacado, T("No te los puedes perder","Don’t miss these"), t3,
        T("Secciones","Sections"), idx,
        T("Todos","All"), T("Imprescindible","Essential"), T("Relevante","Relevant"), T("Complementario","Complementary"),
        secs, modals, VAR["foot_html"], ae(DISC[0]), ae(DISC[1]), he(DISC[0]), LOGO_B64, AUDIO_DATA + SCRIPT)
    return HTML

# La firma vive siempre junto a este script, dentro de <repo>/generador/: se resuelve por
# ruta relativa para que el generador funcione igual en el Mac y en la nube.
LOGO_B64 = __import__("base64").b64encode(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "firma_DM_horizontal.png"), "rb").read()).decode()

SCRIPT = """<script>
(function(){
 // Enlaces a revistas en pestana nueva SOLO cuando hay navegador (ver jl()).
 document.querySelectorAll('a.j').forEach(function(a){ a.setAttribute('target','_blank'); a.setAttribute('rel','noopener'); });
 /* 📱 30-nov-2026. El visor del iPhone que abre el HTML recibido por WhatsApp SÍ ejecuta
    JavaScript (los audios suenan) pero BLOQUEA TODA NAVEGACIÓN: ni saltos #s1 ni enlaces
    externos. Por eso: (a) secciones e índice se abren con clases, sin tocar la URL; (b) si
    al tocar una revista la página sigue a la vista tras 900 ms, el enlace no se abrió y
    ofrecemos copiarlo o abrir la versión web, donde todo funciona. */
 var WEB='__WEBURL__';
 function hoja(url){
  var h=document.getElementById('nolink'); if(h) h.remove();
  h=document.createElement('div'); h.id='nolink';
  h.innerHTML='<div class="nl-box"><p class="nl-t">Este visor no abre enlaces</p><p class="nl-s">Si lo has abierto desde WhatsApp o Archivos, copia el enlace y pégalo en Safari, o abre la versión web, donde todo funciona.</p><input class="nl-u" readonly><div class="nl-b"><button type="button" data-c="u">Copiar enlace del artículo</button><button type="button" data-c="w">Copiar enlace de la versión web</button><button type="button" data-c="x" class="nl-x">Cerrar</button></div><p class="nl-ok"></p></div>';
  document.body.appendChild(h);
  var inp=h.querySelector('.nl-u'); inp.value=url;
  function copia(txt){
   inp.value=txt; inp.focus(); inp.select(); try{inp.setSelectionRange(0,txt.length);}catch(e){}
   var ok=false; try{ok=document.execCommand('copy');}catch(e){}
   if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(txt).then(function(){},function(){});ok=true;}
   h.querySelector('.nl-ok').textContent=ok?'Copiado. Pégalo en Safari.':'Mantén pulsado el texto de arriba para copiarlo.';
  }
  h.addEventListener('click',function(e){var b=e.target.closest('button');if(!b){if(e.target===h)h.remove();return;}
   var c=b.getAttribute('data-c'); if(c==='x'){h.remove();return;} copia(c==='w'?WEB:url);});
 }
 /* AVISO SOLO PARA EL VISOR DE WHATSAPP/ARCHIVOS DEL iPHONE (7/12/2026). Ese visor no suena
    (ni voz ni audio grabado: «error 4») y no abre enlaces. Se detecta por iOS sin «Safari/» en
    el userAgent y archivo local (no http): en Safari, Chrome, el Mac y los ordenadores NO sale. */
 (function(){
  var ua=navigator.userAgent;
  var visor=/iPhone|iPad|iPod/.test(ua)&&!/Safari\//.test(ua)&&!/CriOS|FxiOS|EdgiOS/.test(ua)&&!/^https?:/.test(location.protocol);
  if(!visor) return;
  var en=(document.documentElement.getAttribute('lang')||'es')==='en';
  var st=document.createElement('style');
  st.textContent='#visorwa{background:#fff4d6;border-bottom:2px solid #e0a800;padding:12px 14px;font-family:Arial,Helvetica,sans-serif;color:#3a2e00;}'
   +'#visorwa p{margin:0 0 8px;font-size:15px;line-height:1.4;} #visorwa b{color:#16202e;}'
   +'#visorwa .vu{display:block;width:100%;box-sizing:border-box;font-size:13px;padding:8px;border:1px solid #e0c56a;border-radius:8px;margin:0 0 8px;background:#fff;color:#16202e;-webkit-user-select:all;user-select:all;}'
   +'#visorwa button{font-size:15px;padding:10px 14px;border-radius:9px;border:none;background:#16202e;color:#fff;font-weight:700;width:100%;}'
   +'#visorwa .vok{margin:6px 0 0;font-size:13px;color:#0f7a4f;text-align:center;min-height:1em;}';
  document.head.appendChild(st);
  var b=document.createElement('div'); b.id='visorwa';
  b.innerHTML='<p><b>'+(en?'Open it in Safari to listen to the audio and open the links.':'Ábrelo en Safari para escuchar el audio y abrir los enlaces.')+'</b> '
   +(en?'This WhatsApp viewer plays no sound and blocks links. Copy the address and paste it into Safari:':'Este visor de WhatsApp no reproduce sonido ni abre enlaces. Copia la dirección y pégala en Safari:')+'</p>'
   +'<input class="vu" readonly><button type="button">'+(en?'Copy the address for Safari':'Copiar la dirección para Safari')+'</button><p class="vok"></p>';
  document.body.insertBefore(b,document.body.firstChild);
  var inp=b.querySelector('.vu'); inp.value=WEB;
  b.querySelector('button').addEventListener('click',function(){
   inp.focus(); inp.select(); try{inp.setSelectionRange(0,WEB.length);}catch(e){}
   var ok=false; try{ok=document.execCommand('copy');}catch(e){}
   if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(WEB).then(function(){},function(){});ok=true;}
   b.querySelector('.vok').textContent=ok?(en?'Copied. Open Safari and paste it in the address bar.':'Copiada. Abre Safari y pégala en la barra de direcciones.'):(en?'Press and hold the address above to copy it.':'Mantén pulsada la dirección de arriba para copiarla.');
  });
  /* un toque en cualquier botón de audio lleva al aviso en vez de quedarse mudo */
  window.addEventListener('click',function(e){
   var a=e.target.closest&&e.target.closest('.abtn'); if(!a) return;
   e.preventDefault(); e.stopPropagation(); if(e.stopImmediatePropagation) e.stopImmediatePropagation();
   try{b.scrollIntoView({behavior:'smooth',block:'start'});}catch(x){window.scrollTo(0,0);}
   b.style.outline='3px solid #e0a800'; setTimeout(function(){b.style.outline='';},1600);
  },true);
 })();
 var nlT=null; function nlNo(){ if(nlT){clearTimeout(nlT);nlT=null;} }
 window.addEventListener('pagehide',nlNo); window.addEventListener('blur',nlNo);
 document.addEventListener('visibilitychange',function(){if(document.visibilityState!=='visible')nlNo();});
 document.addEventListener('click',function(e){
  var a=e.target.closest&&e.target.closest('a.j'); if(!a||e.defaultPrevented) return;
  if(e.metaKey||e.ctrlKey||e.shiftKey) return;
  nlNo(); var u=a.href; nlT=setTimeout(function(){nlT=null; if(document.visibilityState==='visible') hoja(u);},900);
 });
 function setLang(l){
  document.querySelectorAll('[data-es]').forEach(function(e){var v=e.getAttribute('data-'+l); if(v!==null) e.textContent=v;});
  document.documentElement.setAttribute('lang', l==='en'?'en':'es');
  document.querySelectorAll('.lang button').forEach(function(b){b.classList.toggle('on', b.getAttribute('data-l')===l);});
 }
 document.querySelectorAll('.lang button').forEach(function(b){b.addEventListener('click',function(){setLang(b.getAttribute('data-l'));});});
 var body=document.body, btns=document.querySelectorAll('.filtro');
 function setActive(f){btns.forEach(function(x){x.classList.toggle('on',x.getAttribute('data-f')===f);});}
 function clearFilter(){body.classList.remove('filtering');document.querySelectorAll('article[data-impact]').forEach(function(a){a.style.display='';});document.querySelectorAll('section.sec').forEach(function(s){s.style.display='';});}
 var SECS=document.querySelectorAll('section.sec');
 function abre(sec){SECS.forEach(function(x){x.classList.toggle('open',x===sec);});}
 function ve(el){if(!el)return; try{el.scrollIntoView({behavior:'smooth',block:'start'});}catch(e){el.scrollIntoView(true);}}
 function collapse(){abre(null);}
 (function(){var m=(location.hash||'').match(/^#s(\d+)$/); if(m){var s=document.getElementById('s'+m[1]); if(s){abre(s);setTimeout(function(){ve(s);},60);}}})();
 btns.forEach(function(b){b.addEventListener('click',function(){var f=b.getAttribute('data-f');setActive(f);if(f==='all'){clearFilter();collapse();return;}body.classList.add('filtering');document.querySelectorAll('article[data-impact]').forEach(function(a){a.style.display=(a.getAttribute('data-impact')===f)?'':'none';});document.querySelectorAll('section.sec').forEach(function(s){var any=false;s.querySelectorAll('article[data-impact]').forEach(function(a){if(a.style.display!=='none')any=true;});s.style.display=any?'':'none';});});});
 function destino(a){var h=a.getAttribute('href')||''; return h.charAt(0)==='#'&&h.length>1?document.getElementById(h.slice(1)):null;}
 document.querySelectorAll('.indice .ix').forEach(function(a){a.addEventListener('click',function(e){var s=destino(a); if(!s)return; e.preventDefault();clearFilter();setActive('all');abre(s);ve(s);});});
 document.querySelectorAll('.sec-head, .chevlink').forEach(function(a){a.addEventListener('click',function(e){var s=destino(a); if(!s)return; e.preventDefault();
   if(s.classList.contains('open')&&!body.classList.contains('filtering')){clearFilter();setActive('all');abre(null);ve(document.getElementById('indice'));return;}
   clearFilter();setActive('all');abre(s);ve(s);});});
 document.querySelectorAll('.toindex, .backtop').forEach(function(a){a.addEventListener('click',function(e){var d=destino(a); e.preventDefault();clearFilter();setActive('all'); if(d)ve(d); else window.scrollTo(0,0);});});

 /* ================= AUDIO (Web Speech API) — mejora progresiva ================= */
 (function(){
  var SS = window.speechSynthesis, D = window.BRIEF_AUDIO;
  if (!SS || !D || typeof SpeechSynthesisUtterance === 'undefined') return;
  document.body.classList.add('has-audio');

  var Q = [], qi = 0, mode = null, ref = null, st = 'idle', btn = null, voz = null;
  /* Velocidad: por defecto 1,25x en español y 1x en inglés — las voces
     españolas suenan lentas al ritmo neutro. La elección manual se recuerda
     POR NÚMERO y por idioma: cada briefing nuevo estrena el valor por defecto,
     y volver a uno ya escuchado recupera lo que ajustaste allí. */
  var vel = 1;
  function velDef(){ return lang() === 'es' ? 1.25 : 1; }
  function velKey(){ return 'brief-vel-n' + D.num + '-' + lang(); }
  var VELS = [1, 1.25, 1.5];
  function leeVel(){
    var v = null;
    try { v = parseFloat(localStorage.getItem(velKey())); } catch(e){}
    /* si viene un valor que ya no ofrecemos (p. ej. un 2x guardado antes),
       se ignora y se vuelve al predeterminado del idioma */
    return VELS.indexOf(v) > -1 ? v : velDef();
  }
  var sesion = 0;   /* cada reproducción tiene su id: las anteriores quedan invalidadas */

  function lang(){ return document.documentElement.getAttribute('lang') === 'en' ? 'en' : 'es'; }

  /* ---------- LOCUTOR: pasa el texto ESCRITO a texto para ESCUCHAR ----------
     Un briefing está escrito para leerse: intervalos de confianza, valores de p y
     abreviaturas son imprescindibles en papel y horribles en voz alta. Aquí se
     retira el andamiaje estadístico (se conserva SIEMPRE la cifra principal y la
     dirección del efecto) y se expanden las siglas que un locutor pronunciaría. */
  var LIMPIA = [
    /* andamiaje estadístico: fuera del audio, sigue estando en el texto */
    [/\s*\((?:IC|CI)\s*(?:del\s*)?95\s*%[^)]*\)/gi, ''],
    [/[;,]?\s*(?:IC|CI)\s*(?:del\s*)?95\s*%\s*[^;.)]*/gi, ''],
    [/[;,]?\s*\bp\s*[=<>≤≥]\s*0?[.,]\d+/gi, ''],
    [/[;,]?\s*\bp\s*(?:de\s*)?no\s*inferioridad[^;.)]*/gi, ''],
    [/\s*\(\s*[;,\s]*\)/g, ''],            /* paréntesis que quedan vacíos */
    [/\s*\(\s*\)/g, '']
  ];
  var SIGLAS_ES = [
    [/\bHR\b\s*/g, 'una razón de riesgo de '], [/\bRR\b\s*/g, 'un riesgo relativo de '],
    [/\bOR\b\s*/g, 'una odds ratio de '], [/\bNNT\b/g, 'el número necesario a tratar'],
    [/\bFEVI\b/g, 'fracción de eyección'], [/\bIAMCEST\b/g, 'infarto con elevación del ST'],
    [/\bIAM\b/g, 'infarto agudo de miocardio'], [/\bSCA\b/g, 'síndrome coronario agudo'],
    [/\bICP\b/g, 'intervención coronaria percutánea'], [/\bFA\b/g, 'fibrilación auricular'],
    [/\bERC\b/g, 'enfermedad renal crónica'], [/\bECV\b/g, 'enfermedad cardiovascular'],
    [/\bARM\b/g, 'antagonista del receptor mineralocorticoide'],
    [/\bARA-?II\b/g, 'ARA dos'], [/\biSGLT2\b/g, 'inhibidores SGLT2'],
    [/\barGLP-?1\b/g, 'agonistas del receptor GLP uno'],
    [/\bcLDL\b/g, 'colesterol LDL'], [/\bLp\(a\)\b/g, 'lipoproteína A'],
    [/\bDM2\b/g, 'diabetes tipo 2'], [/\bHTA\b/g, 'hipertensión arterial'],
    [/\bPAS\b/g, 'presión arterial sistólica'], [/\bTRC\b/g, 'terapia de resincronización'],
    [/\bDAI\b/g, 'desfibrilador automático implantable'], [/\bRMC\b/g, 'resonancia magnética cardiaca'],
    [/\bmmHg\b/g, 'milímetros de mercurio'], [/\bmg\/dl\b/gi, 'miligramos por decilitro'],
    [/\bml\/min\b/gi, 'mililitros por minuto'], [/\bIMC\b/g, 'índice de masa corporal'],
    [/\bvs\.?\b/gi, 'frente a'], [/\bn\s*=\s*/g, ' '],
    [/≥/g, 'igual o mayor de '], [/≤/g, 'igual o menor de '],
    [/(\d)\s*%/g, '$1 por ciento'], [/\bIC\b(?!\s*\d)/g, 'insuficiencia cardiaca']
  ];
  var SIGLAS_EN = [
    [/\bHR\b\s*/g, 'a hazard ratio of '], [/\bRR\b\s*/g, 'a relative risk of '],
    [/\bOR\b\s*/g, 'an odds ratio of '], [/\bLVEF\b/g, 'left ventricular ejection fraction'],
    [/\bSTEMI\b/g, 'ST elevation myocardial infarction'], [/\bMI\b/g, 'myocardial infarction'],
    [/\bACS\b/g, 'acute coronary syndrome'], [/\bPCI\b/g, 'percutaneous coronary intervention'],
    [/\bAF\b/g, 'atrial fibrillation'], [/\bCKD\b/g, 'chronic kidney disease'],
    [/\bCVD\b/g, 'cardiovascular disease'], [/\bHF\b/g, 'heart failure'],
    [/\bMRA\b/g, 'mineralocorticoid receptor antagonist'], [/\bBMI\b/g, 'body mass index'],
    [/\bmmHg\b/g, 'millimetres of mercury'], [/\bvs\.?\b/gi, 'versus'],
    [/\bn\s*=\s*/g, ' '], [/≥/g, 'at least '], [/≤/g, 'at most '], [/(\d)\s*%/g, '$1 percent']
  ];
  /* Rótulos del pop-up -> transiciones que un locutor diría en voz alta */
  var ROTULOS_ES = [
    [/^De qué va\.\s*/, ''], [/^Resultados\.\s*/, 'Los resultados. '],
    [/^Conclusiones\.\s*/, 'La conclusión de los autores. '],
    [/^Novedades\.\s*$/, 'Estas son las novedades.'], [/^Novedades\.\s*/, 'Estas son las novedades. '],
    [/^Qué cambia en la práctica\.\s*/, 'Qué cambia en la práctica. '],
    [/^Novedades estructurales\.\s*/, 'Novedades estructurales. ']
  ];
  var ROTULOS_EN = [
    [/^What it.s about\.\s*/, ''], [/^Results\.\s*/, 'The results. '],
    [/^Conclusions\.\s*/, 'The authors conclude. '],
    [/^What.s new\.\s*$/, 'Here is what is new.'], [/^What.s new\.\s*/, 'Here is what is new. '],
    [/^What changes in practice\.\s*/, 'What changes in practice. ']
  ];
  function locuta(txt, L){
    var s = ' ' + (txt || '') + ' ';
    LIMPIA.forEach(function(r){ s = s.replace(r[0], r[1]); });
    (L === 'en' ? SIGLAS_EN : SIGLAS_ES).forEach(function(r){ s = s.replace(r[0], r[1]); });
    /* rangos y comparaciones que en voz alta se leen fatal */
    s = s.replace(/(\d)\s*[-–]\s*(\d)/g, L === 'en' ? '$1 to $2' : '$1 a $2');
    s = s.replace(/\s*·\s*/g, '. ').replace(/\s*—\s*/g, ', ').replace(/\s*–\s*/g, ' a ');
    /* referencias entre paréntesis que solo son ruido al oído */
    s = s.replace(/\s*\((?:NCT|ISRCTN|EudraCT)[^)]*\)/gi, '');
    s = s.replace(/\s*\(\s*(?:clinicaltrials\.gov|registro)[^)]*\)/gi, '');
    s = s.trim();
    (L === 'en' ? ROTULOS_EN : ROTULOS_ES).forEach(function(r){ s = s.replace(r[0], r[1]); });
    s = s.replace(/\.{2,}/g, '.').replace(/\s+([.,;:])/g, '$1').replace(/([.,;:])\1+/g, '$1');
    s = s.replace(/\s+/g, ' ').trim();
    if (s && !/[.!?]$/.test(s)) s += '.';     /* cerrar la frase da la cadencia final */
    return s;
  }

  function T(k){
    var s = D.i18n[lang()][k] || '';
    return s.replace('%N', D.num).replace('%P', D.per[lang()]);
  }
  function clean(s){ return (s||'').replace(/\s+/g,' ').replace(/ /g,' ').trim(); }

  /* --- voces: elige la mejor del idioma y recuerda la preferida --- */
  function voces(){
    var L = lang() === 'en' ? 'en' : 'es';
    return (SS.getVoices()||[]).filter(function(v){ return (v.lang||'').toLowerCase().indexOf(L) === 0; });
  }
  function mejorVoz(){
    var vs = voces(); if (!vs.length) return null;
    var pref = null;
    try { pref = localStorage.getItem('brief-voz-' + lang()); } catch(e){}
    if (pref){ for (var i=0;i<vs.length;i++) if (vs[i].name === pref) return vs[i]; }
    var exact = lang()==='en' ? 'en-gb' : 'es-es';
    /* preferencia explícita del usuario: Google español y Google UK English */
    var quiere = lang()==='en' ? /^google uk english/i : /^google espa/i;
    for (var q=0;q<vs.length;q++) if (quiere.test(vs[q].name)) return vs[q];
    var score = function(v){
      var n=(v.name||'').toLowerCase(), s=0;
      if ((v.lang||'').toLowerCase() === exact) s += 4;
      if (/premium/.test(n)) s += 8;              /* si algún día macOS las expone */
      else if (/enhanced|neural/.test(n)) s += 5;
      /* En Chrome aparecen las voces de Google: son las más naturales disponibles
         hoy en una web. macOS NO expone sus voces Premium ni las de Siri (verificado
         el 31/08/2026 en Chrome y en el navegador integrado), así que estas mandan. */
      if (/^google/i.test(n)) s += 7;
      if (v.localService) s += 1;
      if (/eddy|flo|grandma|grandpa|reed|rocko|sandy|shelley|bells|bad news|good news|jester|organ|cellos|zarvox|trinoids|whisper|bubbles|boing|wobble|superstar|albert|fred|junior|kathy|ralph|princess|deranged/.test(n)) s -= 12;  /* voces de novedad: nunca para un briefing clínico */
      if (/mónica|monica|paulina|jorge|diego|marisol/.test(n)) s += 2;   /* voces neutras de calidad */
      return s;
    };
    return vs.slice().sort(function(a,b){ return score(b)-score(a); })[0];
  }
  /* Las voces de red (Google) truncan los enunciados largos: se parte por frases
     para que ninguna supere ~180 caracteres. También mejora la prosodia. */
  function trocea(s){
    if (s.length <= 180) return [s];
    var frases = s.split(/(?<=[.;:])\s+/), out = [], buf = '';
    frases.forEach(function(f){
      if ((buf + ' ' + f).trim().length > 180){ if (buf) out.push(buf.trim()); buf = f; }
      else buf = (buf ? buf + ' ' : '') + f;
    });
    if (buf.trim()) out.push(buf.trim());
    /* si aún hay trozos enormes (una frase sola muy larga), partir por comas */
    var fin = [];
    out.forEach(function(x){
      if (x.length <= 220) { fin.push(x); return; }
      var p = x.split(/,\s+/), b = '';
      p.forEach(function(q){
        if ((b + ', ' + q).length > 180){ if (b) fin.push(b.replace(/[,\s]+$/, '') + '.'); b = q; }
        else b = (b ? b + ', ' : '') + q;
      });
      if (b) fin.push(b);
    });
    return fin;
  }
  function decir(txt){
    var u = new SpeechSynthesisUtterance(txt);
    u.lang = T('lang');
    /* algo por debajo del habla neutra: a 1.0 las voces atropellan las cifras.
       El multiplicador elegido por el usuario se aplica sobre esa base. */
    u.rate = 0.94 * vel; u.pitch = 1;
    var v = voz || mejorVoz(); if (v) u.voice = v;
    return u;
  }

  /* --- de dónde sale el texto: título + cuerpo del pop-up del artículo --- */
  function ficha(k){
    var cb = document.getElementById('cb-a-' + k); if (!cb) return null;
    var box = cb.nextElementSibling && cb.nextElementSibling.querySelector('.cmodal-box');
    if (!box) return null;
    var L = lang(), out = [];
    var tipo = clean(box.querySelector('.modal-type') && box.querySelector('.modal-type').textContent);
    var ti = clean(box.querySelector('.modal-title') && box.querySelector('.modal-title').textContent);
    /* el titular se anuncia como lo haría un locutor: primero qué es, luego el título */
    if (ti) out.push(locuta((tipo ? tipo + '. ' : '') + ti, L));
    var body = box.querySelector('.modal-body');
    if (body){
      /* cada apartado (De qué va / Resultados / Conclusiones) va en su propio bloque,
         y cada viñeta de una guía como frase suelta: así hay pausa entre ideas */
      Array.prototype.forEach.call(body.children, function(el){
        if (el.tagName === 'UL'){
          Array.prototype.forEach.call(el.children, function(li){
            var s = locuta(clean(li.textContent), L);
            if (s) trocea(s.replace(/\.?$/, '.')).forEach(function(x){ out.push(x); });
          });
        } else {
          var s = locuta(clean(el.textContent), L);
          if (s) trocea(s).forEach(function(x){ out.push(x); });
        }
      });
    }
    return out.length ? out : null;
  }
  function nombreSec(s){ return D.names[lang()][s] || ('' + s); }

  /* --- construcción de la cola --- */
  function cola(m, r){
    var out = [], dicho = {};
    function push(txt, et){
      if (!txt) return;
      if (typeof txt === 'string'){ out.push({ t: txt, e: et }); return; }
      txt.forEach(function(s, i){ out.push({ t: s, e: et, brk: i === txt.length - 1 }); });
    }
    if (m === 'all'){
      out.push({ t: T('hola'), e: '★', intro: true });
      var d = ficha(D.dest); if (d){ push(d, '★'); dicho[D.dest] = 1; }
      out.push({ t: T('top3'), e: '★', intro: true });
      D.top3.forEach(function(k){ var f = ficha(k); if (f){ push(f, '★'); dicho[k] = 1; } });
      for (var s = 1; s <= 10; s++){
        var ks = (D.secs[s] || []).filter(function(k){ return !dicho[k]; });
        if (!ks.length) continue;                       /* ya sonó entera arriba */
        out.push({ t: T('sec').replace('%s', nombreSec(s)), e: nombreSec(s), intro: true });
        ks.forEach(function(k){ var f = ficha(k); if (f) push(f, nombreSec(s)); });
      }
      push(T('end'), '');
    } else if (m === 'top3'){
      out.push({ t: T('top3Only'), e: '★', intro: true });
      D.top3.forEach(function(k){ push(ficha(k), '★'); });
    } else if (m === 'sec'){
      var n = parseInt(r, 10);
      out.push({ t: T('secOnly').replace('%s', nombreSec(n)), e: nombreSec(n), intro: true });
      (D.secs[n] || []).forEach(function(k){ var f = ficha(k); if (f) push(f, nombreSec(n)); });
    } else {
      /* Un artículo suelto no lleva presentación... salvo el Destacado, que sí la merece */
      if (r === D.dest) out.push({ t: T('destOnly'), e: '★', intro: true });
      var f2 = ficha(r); if (f2) push(f2, '');
    }
    return out;
  }

  /* --- reproducción --- */
  var bar = document.querySelector('.abar'), barTxt = bar && bar.querySelector('.txt');
  /* la voz se puede cambiar en cualquier momento en que la barra esté visible */
  function pinta(){
    document.querySelectorAll('.abtn').forEach(function(b){ b.classList.remove('on','live','paused'); });
    document.body.classList.toggle('audio-live', st !== 'idle');
    if (btn && st !== 'idle'){
      btn.classList.add('on');
      btn.classList.add(st === 'playing' ? 'live' : 'paused');
    }
    if (barTxt && Q[qi]) barTxt.textContent = (Q[qi].e ? Q[qi].e + ' · ' : '') + Q[qi].t.slice(0, 90);
  }
  function siguiente(mi){
    if (mi !== sesion) return;                 /* llegó tarde: hay otra reproducción */
    if (qi >= Q.length){ parar(); return; }
    var it = Q[qi], u = decir(it.t);
    /* pausa entre ideas: corta dentro de una ficha, larga al terminarla o al
       anunciar una sección — es lo que hace que no suene como un chorro de texto */
    var pausa = it.intro ? 500 : (it.brk ? 420 : 170);
    u.onend = function(){
      if (mi !== sesion || st !== 'playing') return;
      qi++; pinta();
      setTimeout(function(){ if (mi === sesion && st === 'playing') siguiente(mi); }, pausa);
    };
    u.onerror = function(){ if (mi === sesion && st === 'playing'){ qi++; siguiente(mi); } };
    SS.speak(u); pinta();
  }
  function arranca(m, r, b){
    sesion++;                                  /* invalida cualquier audio en curso */
    /* cada audio empieza con el reproductor REPLEGADO: si no, basta desplegarlo
       una vez (para elegir voz) para que aparezca abierto en todos los demás */
    if (bar) bar.classList.remove('open');
    if (SS.speaking || SS.pending) SS.cancel();   /* en WebKit, cancel()+speak() seguidos puede quedar mudo */
    Q = cola(m, r); qi = 0; mode = m; ref = r; btn = b; st = 'playing';
    if (!Q.length){ parar(); return; }
    siguiente(sesion);
  }
  function parar(){ sesion++; SS.cancel(); st = 'idle'; Q = []; qi = 0; btn = null; pinta(); }
  function pausa(){
    if (st === 'playing'){ SS.pause(); st = 'paused'; }
    else if (st === 'paused'){ SS.resume(); st = 'playing'; }
    pinta();
  }

  /* ---- ¿estamos en Chrome? Sus voces de Google son muy superiores a las del sistema ---- */
  function esChrome(){
    var ua = navigator.userAgent;
    return /Chrome|CriOS/.test(ua) && !/Edg|OPR|OPiOS|SamsungBrowser/.test(ua);
  }
  function hayVozBuena(){ return voces().some(function(v){ return /^google/i.test(v.name); }); }
  var pend = null, pendRef = null;                   /* acción aplazada por el diálogo */
  function pideChrome(fn, ref){
    pendRef = ref || 'all';
    /* solo se pregunta una vez por sesión, y solo si aquí no hay voces de Google */
    var visto = false;
    try { visto = sessionStorage.getItem('brief-chrome-ok') === '1'; } catch(e){}
    /* El criterio NO es la marca del navegador sino si hay voces de Google: hay
       navegadores integrados que se identifican como Chrome y no las traen. */
    /* Visor integrado de iOS (WhatsApp, Archivos, Mail): su navegador no lleva «Safari/» en
       el userAgent y BLOQUEA cualquier salto, también a googlechrome://. Ofrecer Chrome ahí
       deja el audio mudo (7/12/2026, N26 en WhatsApp): se habla aquí, dentro del mismo toque. */
    var ua0 = navigator.userAgent;
    var visorIOS = /iPhone|iPad|iPod/.test(ua0) && !/Safari\//.test(ua0) && !/CriOS|FxiOS|EdgiOS/.test(ua0);
    if (visto || hayVozBuena() || visorIOS){ fn(); return; }
    pend = fn; document.body.classList.add('ask-chrome');
  }
  document.addEventListener('click', function(ev){
    var ck = ev.target.closest && ev.target.closest('[data-ck]');
    if (ck){
      ev.preventDefault();
      var q = ck.getAttribute('data-ck');
      document.body.classList.remove('ask-chrome');
      try { sessionStorage.setItem('brief-chrome-ok', '1'); } catch(e){}
      if (q === 'go'){
        /* La orden de audio viaja en el hash para que Chrome retome lo que se iba a oír. */
        var destino = location.href.split('#')[0] + '#audio=' + (pendRef || 'all') + '&lang=' + lang();
        var ua = navigator.userAgent;
        var esIOS = /iPhone|iPad|iPod/.test(ua);
        if (esIOS){
          /* En iOS Chrome SÍ registra el esquema googlechrome:// */
          window.location.href = 'googlechrome://' + destino.replace(/^https?:\/\//, '');
          /* Si Chrome no se abre (no está instalado o el visor bloquea el salto), seguimos
             aquí. iOS solo deja hablar dentro de un toque: un speak() desde un temporizador
             se descarta en silencio, así que se ofrece un botón «Pulsa para escuchar». */
          var fnp = pend; pend = null;
          setTimeout(function(){
            if (document.hidden || !fnp) return;
            var es = lang() === 'es', w = document.createElement('div');
            w.className = 'gesto';
            w.innerHTML = '<button type="button"><svg viewBox="0 0 24 24" width="19" height="19" aria-hidden="true">'
              + '<path d="M8 5v14l11-7z" fill="currentColor"></path></svg><span>'
              + (es ? 'Pulsa para escuchar aquí' : 'Tap to listen here') + '</span></button>';
            document.body.appendChild(w);
            w.querySelector('button').addEventListener('click', function(e){
              e.stopPropagation(); if (w.parentNode) w.parentNode.removeChild(w); fnp();
            });
          }, 1500);
        } else {
          /* En macOS y Windows NINGÚN navegador puede abrir otro navegador: está
             prohibido por seguridad (Chrome no registra googlechrome:// fuera de iOS,
             de ahí el "address is invalid" de Safari). Lo máximo posible es dejar el
             enlace copiado para pegarlo en Chrome de un Cmd+V. */
          var ok = false;
          try { navigator.clipboard.writeText(destino); ok = true; } catch(e){}
          if (!ok){
            try {
              var ta = document.createElement('textarea');
              ta.value = destino; ta.style.position='fixed'; ta.style.opacity='0';
              document.body.appendChild(ta); ta.select(); document.execCommand('copy');
              document.body.removeChild(ta); ok = true;
            } catch(e2){}
          }
          var box = document.querySelector('.chrome-ask .box');
          if (box){
            box.classList.add('copied');
            var msg = box.querySelector('.copied-msg');
            if (msg) msg.textContent = ok
              ? (lang()==='en' ? 'Link copied. Open Chrome and paste it (⌘V): the audio starts on its own.'
                               : 'Enlace copiado. Abre Chrome y pégalo (⌘V): el audio arranca solo.')
              : (lang()==='en' ? 'Copy this page’s address and paste it into Chrome.'
                               : 'Copia la dirección de esta página y pégala en Chrome.');
          }
          /* se deja leer el aviso y se cierra solo: así puedes irte a Chrome */
          document.body.classList.add('ask-chrome');
          setTimeout(function(){
            document.body.classList.remove('ask-chrome');
            if (box) box.classList.remove('copied');
          }, 2600);
          return;
        }
      } else if (pend){ pend(); pend = null; }
      return;
    }
    var b = ev.target.closest && ev.target.closest('.abtn');
    if (b){
      ev.preventDefault(); ev.stopPropagation();
      var m = b.getAttribute('data-a'), r = b.getAttribute('data-ref');
      if (btn === b && st !== 'idle'){ pausa(); return; }
      var modo = (m === 'all' ? 'all' : (m === 'sec' ? 'sec' : (m === 'top3' ? 'top3' : 'art')));
      pideChrome(function(){ arranca(modo, r, b); },
                 modo === 'all' ? 'all' : (modo === 'top3' ? 'top3' : (modo === 'sec' ? 'sec-' + r : 'art-' + r)));
      return;
    }
    var ab = ev.target.closest && ev.target.closest('.abar button');
    if (ab){
      ev.preventDefault();
      var a = ab.getAttribute('data-ab');
      if (a === 'exp'){ bar.classList.toggle('open'); montaVoces(); }
      else if (a === 'pp') pausa();
      else parar();
      return;
    }
    /* clic fuera del diálogo desplegado → se repliega al tamaño pequeño */
    if (bar && bar.classList.contains('open') && !(ev.target.closest && ev.target.closest('.abar')))
      bar.classList.remove('open');
  }, true);

  /* al cambiar de idioma o cerrar el pop-up, se detiene: el texto ya no es el mismo */
  document.querySelectorAll('.lang button').forEach(function(x){
    x.addEventListener('click', function(){
      voz = null; parar();
      setTimeout(function(){ montaVoces(); montaVel(); }, 60);         /* voz y ritmo del idioma nuevo */
    });
  });
  window.addEventListener('beforeunload', function(){ SS.cancel(); });
  if (SS.onvoiceschanged !== undefined) SS.onvoiceschanged = function(){};

  /* selector de velocidad: 1x, 1,25x, 1,5x y 2x sobre el ritmo natural */
  function montaVel(){
    var sv = bar && bar.querySelector('.vel'); if (!sv) return;
    vel = leeVel();
    sv.value = String(vel);
    sv.setAttribute('aria-label', T('vel'));
    if (sv.dataset.listo) return;                    /* el listener se pone una sola vez */
    sv.dataset.listo = '1';
    sv.addEventListener('change', function(){
      vel = parseFloat(sv.value) || velDef();
      try { localStorage.setItem(velKey(), String(vel)); } catch(e){}
      if (st !== 'idle'){ SS.cancel(); st = 'playing'; siguiente(sesion); }   /* re-lee al ritmo nuevo */
    });
  }
  montaVel();

  /* selector de voz: aparece en la barra si el sistema ofrece más de una */
  function montaVoces(){
    if (!bar) return;
    var viejo = bar.querySelector('select.vozsel');
    var vs = voces();
    if (vs.length < 2){ if (viejo) viejo.remove(); return; }
    /* se RECONSTRUYE siempre: al cambiar de idioma y cuando el sistema añade voces nuevas */
    if (viejo) viejo.remove();
    var sel = document.createElement('select');
    sel.className = 'vozsel';                        /* no confundirlo con el de velocidad */
    sel.setAttribute('aria-label', T('voz'));
    sel.style.cssText = 'background:rgba(255,255,255,.16);color:#fff;border:none;border-radius:15px;font:inherit;font-size:11.5px;padding:5px 8px;max-width:130px;cursor:pointer';
    vs.forEach(function(v){ var o = document.createElement('option'); o.value = v.name; o.textContent = v.name; o.style.color = '#16202e'; sel.appendChild(o); });
    var actual = mejorVoz(); if (actual) sel.value = actual.name;
    sel.addEventListener('change', function(){
      voz = vs.filter(function(v){ return v.name === sel.value; })[0] || null;
      try { localStorage.setItem('brief-voz-' + lang(), sel.value); } catch(e){}
      if (st !== 'idle'){ SS.cancel(); st = 'playing'; siguiente(sesion); }   /* re-lee con la voz nueva */
    });
    bar.insertBefore(sel, bar.firstChild);
  }
  /* Si venimos de "Escuchar en Chrome", el hash trae qué había que escuchar.
     Chrome exige un gesto del usuario para hablar: un speak() automático nada
     más cargar se descarta EN SILENCIO. Por eso lo intentamos, comprobamos si
     ha sonado de verdad y, si no, ofrecemos un botón grande — un solo toque. */
  (function retoma(){
    var h = location.hash || '';
    var m = h.match(/audio=([a-z0-9\-]+)/i); if (!m) return;
    var l = (h.match(/lang=(es|en)/i) || [])[1];
    history.replaceState(null, '', location.pathname + location.search);
    /* Venir con este hash significa que el usuario YA eligió Chrome: si no lo
       marcamos, el diálogo se vuelve a abrir aquí, tapa la página y el audio
       nunca llega a sonar. */
    try { sessionStorage.setItem('brief-chrome-ok', '1'); } catch(e){}

    function lanza(){
      if (l && l !== lang()){ var bt = document.querySelector('.lang button[data-l="' + l + '"]'); if (bt) bt.click(); }
      var r = m[1], b = null;
      if (r === 'all') b = document.querySelector('.mast .abtn');
      else if (r === 'top3') b = document.querySelector('.abtn[data-a="top3"]');
      else if (r.indexOf('sec-') === 0) b = document.querySelector('.abtn[data-a="sec"][data-ref="' + r.slice(4) + '"]');
      else if (r.indexOf('art-') === 0) b = document.querySelector('.abtn[data-a="art"][data-ref="' + r.slice(4) + '"]');
      if (!b) return;

      /* NO se reproduce solo. Chrome deja speechSynthesis.speaking en true
         aunque no emita sonido si no hubo gesto del usuario, así que un
         arranque automático deja el botón "sonando" en falso y mudo. Llegamos
         en reposo y basta un toque — que sí es gesto — para que suene. */
      b.scrollIntoView({ block: 'center' });
      var es = lang() === 'es';
      var w = document.createElement('div');
      w.className = 'gesto';
      w.innerHTML = '<button type="button">'
        + '<svg viewBox="0 0 24 24" width="19" height="19" aria-hidden="true">'
        + '<path d="M8 5v14l11-7z" fill="currentColor"></path></svg>'
        + '<span>' + (es ? 'Pulsa para escuchar' : 'Tap to listen') + '</span></button>';
      document.body.appendChild(w);
      function arranca(){
        if (!w.parentNode) return;
        w.parentNode.removeChild(w);
        document.removeEventListener('click', arranca, true);
        try { b.click(); } catch(e){}
      }
      w.querySelector('button').addEventListener('click', function(ev){ ev.stopPropagation(); arranca(); });
      /* cualquier otro clic de la página sirve igual como gesto */
      setTimeout(function(){ document.addEventListener('click', arranca, true); }, 60);
    }
    setTimeout(lanza, 700);    /* dar tiempo a que carguen las voces */
  })();
  setTimeout(montaVoces, 400);
  setTimeout(montaVoces, 1500);          /* getVoices() se puebla en diferido en Safari */
  if (SS.addEventListener) SS.addEventListener('voiceschanged', montaVoces);
  else SS.onvoiceschanged = montaVoces;
 })();

})();
</script>"""

# BASE = raíz del repo. En el Mac es la ruta de siempre; en la nube (o en cualquier otro clon)
# se deduce de la ubicación de este propio fichero, que vive en <repo>/generador/.
_MACBASE = "/Users/dmarzal/Documents/Claude/Briefing Cardiovascular/briefing-cardiovascular-repo"
BASE = _MACBASE if os.path.isdir(_MACBASE) else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# LOCALBASE = carpeta de trabajo del Mac. Fuera del Mac se manda a un directorio temporal
# FUERA del repo, para no ensuciar el árbol de publicación con copias locales.
_MACLOCAL = "/Users/dmarzal/Documents/Claude/Briefing Cardiovascular"
LOCALBASE = _MACLOCAL if os.path.isdir(_MACLOCAL) else os.path.join(
    __import__("tempfile").gettempdir(), "briefing-local")
UICAR = os.path.expanduser("~/Documents/UICAR/Cardio al dIA")
DESK  = os.path.expanduser("~/Desktop")
def _acr(p): return json.load(open(p)) if os.path.exists(p) else {}
def _viz(p): return io.open(p, encoding="utf-8").read() if os.path.exists(p) else ""
CONFIGS = [
 dict(n="n0", data=BASE+"/generador/n0_data.json", num="Nº 0", period=("3 al 10 de junio de 2026","June 3–10, 2026"), dest="m021", top3=["m101","m060","m151"], acr=_acr(BASE+"/generador/n0_acr.json"), viz=_viz(BASE+"/generador/n0_viz.html"), local="Briefing Cardiovascular_N0", lnum="N0"),
 dict(n="n1", data=BASE+"/generador/n1_data.json", num="Nº 1", period=("8 al 14 de junio de 2026","June 8–14, 2026"), dest="e002", top3=["e061","e004","x2"], acr=_acr(BASE+"/generador/n1_acr.json"), viz=_viz(BASE+"/generador/n1_viz.html"), local="Briefing Cardiovascular_N1", lnum="N1"),
 dict(n="n2", data=BASE+"/generador/n2_data.json", num="Nº 2", period=("15 al 21 de junio de 2026","June 15–21, 2026"), dest="a017", top3=["a004","a009","a023"], acr=_ACR_N2, viz="", local="Briefing Cardiovascular_N2", lnum="N2"),
 dict(n="n3", data=BASE+"/generador/n3_data.json", num="Nº 3", period=("22 al 28 de junio de 2026","June 22–28, 2026"), dest="hel", top3=["avg","a110","a18"], acr=_acr(BASE+"/generador/n3_acr.json"), viz=_viz(BASE+"/generador/n3_viz.html"), local="Briefing Cardiovascular_N3", lnum="N3"),
 dict(n="n4", data=BASE+"/generador/n4_data.json", num="Nº 4", period=("29 de junio al 5 de julio de 2026","June 29 – July 5, 2026"), dest="a1", top3=["a2","a3","a4"], acr=_acr(BASE+"/generador/n4_acr.json"), viz=_viz(BASE+"/generador/n4_viz.html"), local="Briefing Cardiovascular_N4", lnum="N4"),
 dict(n="n5", data=BASE+"/generador/n5_data.json", num="Nº 5", period=("6 al 12 de julio de 2026","July 6–12, 2026"), dest="a1", top3=["a2","a3","a4"], acr=_acr(BASE+"/generador/n5_acr.json"), viz=_viz(BASE+"/generador/n5_viz.html"), local="Briefing Cardiovascular_N5", lnum="N5"),
 dict(n="n6", data=BASE+"/generador/n6_data.json", num="Nº 6", period=("13 al 19 de julio de 2026","July 13–19, 2026"), dest="a14", top3=["a39","a6","a24"], acr=_acr(BASE+"/generador/n6_acr.json"), viz=_viz(BASE+"/generador/n6_viz.html"), local="Briefing Cardiovascular_N6", lnum="N6"),
 dict(n="n7", linkfix=_acr(BASE+"/generador/n7_linkfix.json"), data=BASE+"/generador/n7_data.json", num="Nº 7", period=("20 al 26 de julio de 2026","July 20–26, 2026"), dest="a51", top3=["a11","a46","a6"], acr=_acr(BASE+"/generador/n7_acr.json"), viz=_viz(BASE+"/generador/n7_viz.html"), local="Briefing Cardiovascular_N7", lnum="N7"),
 dict(n="n8", linkfix=_acr(BASE+"/generador/n8_linkfix.json"), data=BASE+"/generador/n8_data.json", num="Nº 8", period=("27 de julio al 2 de agosto de 2026","July 27 – August 2, 2026"), dest="a6", top3=["a20","a45","a11"], acr=_acr(BASE+"/generador/n8_acr.json"), viz=_viz(BASE+"/generador/n8_viz.html"), local="Briefing Cardiovascular_N8", lnum="N8"),
 dict(n="n9", linkfix=_acr(BASE+"/generador/n9_linkfix.json"), data=BASE+"/generador/n9_data.json", num="Nº 9", period=("3 al 9 de agosto de 2026","August 3–9, 2026"), dest="a43", top3=["a6","a18","a44"], acr=_acr(BASE+"/generador/n9_acr.json"), viz=_viz(BASE+"/generador/n9_viz.html"), local="Briefing Cardiovascular_N9", lnum="N9"),
 dict(n="n10", linkfix=_acr(BASE+"/generador/n10_linkfix.json"), data=BASE+"/generador/n10_data.json", num="Nº 10", period=("10 al 16 de agosto de 2026","August 10–16, 2026"), dest="a6", top3=["a39","a16","a24"], acr=_acr(BASE+"/generador/n10_acr.json"), viz=_viz(BASE+"/generador/n10_viz.html"), local="Briefing Cardiovascular_N10", lnum="N10"),
 dict(n="n11", linkfix=_acr(BASE+"/generador/n11_linkfix.json"), data=BASE+"/generador/n11_data.json", num="Nº 11", period=("17 al 23 de agosto de 2026","August 17–23, 2026"), dest="a41", top3=["a6","a42","a46"], acr=_acr(BASE+"/generador/n11_acr.json"), viz=_viz(BASE+"/generador/n11_viz.html"), local="Briefing Cardiovascular_N11", lnum="N11"),
 dict(n="n12", linkfix=_acr(BASE+"/generador/n12_linkfix.json"), data=BASE+"/generador/n12_data.json", num="Nº 12", period=("24 al 30 de agosto de 2026","August 24–30, 2026"), dest="a21", top3=["a6","a1","a16"], acr=_acr(BASE+"/generador/n12_acr.json"), viz=_viz(BASE+"/generador/n12_viz.html"), local="Briefing Cardiovascular_N12", lnum="N12"),
 dict(n="n13", linkfix=_acr(BASE+"/generador/n13_linkfix.json"), data=BASE+"/generador/n13_data.json", num="Nº 13", period=("31 de agosto al 6 de septiembre de 2026","August 31 – September 6, 2026"), dest="a11", top3=["a12","a41","a42"], acr=_acr(BASE+"/generador/n13_acr.json"), viz=_viz(BASE+"/generador/n13_viz.html"), local="Briefing Cardiovascular_N13", lnum="N13"),
 dict(n="n14", linkfix=_acr(BASE+"/generador/n14_linkfix.json"), jlinks=_acr(BASE+"/generador/n14_jlinks.json"), data=BASE+"/generador/n14_data.json", num="Nº 14", period=("7 al 13 de septiembre de 2026","September 7–13, 2026"), dest="a30", top3=["a23","a35","a36"], acr=_acr(BASE+"/generador/n14_acr.json"), viz=_viz(BASE+"/generador/n14_viz.html"), local="Briefing Cardiovascular_N14", lnum="N14"),
 dict(n="n15", linkfix=_acr(BASE+"/generador/n15_linkfix.json"), jlinks=_acr(BASE+"/generador/n15_jlinks.json"), data=BASE+"/generador/n15_data.json", num="Nº 15", period=("14 al 20 de septiembre de 2026","September 14–20, 2026"), dest="a55", top3=["a57","a6","a32"], acr=_acr(BASE+"/generador/n15_acr.json"), viz=_viz(BASE+"/generador/n15_viz.html"), local="Briefing Cardiovascular_N15", lnum="N15"),
 dict(n="n16", linkfix=_acr(BASE+"/generador/n16_linkfix.json"), jlinks=_acr(BASE+"/generador/n16_jlinks.json"), data=BASE+"/generador/n16_data.json", num="Nº 16", period=("21 al 27 de septiembre de 2026","September 21–27, 2026"), dest="a41", top3=["a6","a36","a42"], acr=_acr(BASE+"/generador/n16_acr.json"), viz=_viz(BASE+"/generador/n16_viz.html"), local="Briefing Cardiovascular_N16", lnum="N16"),
 dict(n="n17", linkfix=_acr(BASE+"/generador/n17_linkfix.json"), jlinks=_acr(BASE+"/generador/n17_jlinks.json"), data=BASE+"/generador/n17_data.json", num="Nº 17", period=("28 de septiembre al 4 de octubre de 2026","September 28 – October 4, 2026"), dest="a1", top3=["a7","a6","a9"], acr=_acr(BASE+"/generador/n17_acr.json"), viz=_viz(BASE+"/generador/n17_viz.html"), local="Briefing Cardiovascular_N17", lnum="N17"),
 dict(n="n18", linkfix=_acr(BASE+"/generador/n18_linkfix.json"), jlinks=_acr(BASE+"/generador/n18_jlinks.json"), data=BASE+"/generador/n18_data.json", num="Nº 18", period=("5 al 11 de octubre de 2026","October 5 – 11, 2026"), dest="a2", top3=["a1","a40","a35"], acr=_acr(BASE+"/generador/n18_acr.json"), viz=_viz(BASE+"/generador/n18_viz.html"), local="Briefing Cardiovascular_N18", lnum="N18"),
 dict(n="n19", linkfix=_acr(BASE+"/generador/n19_linkfix.json"), jlinks=_acr(BASE+"/generador/n19_jlinks.json"), data=BASE+"/generador/n19_data.json", num="Nº 19", period=("12 al 18 de octubre de 2026","October 12 – 18, 2026"), dest="a16", top3=["a21","a1","a17"], acr=_acr(BASE+"/generador/n19_acr.json"), viz=_viz(BASE+"/generador/n19_viz.html"), local="Briefing Cardiovascular_N19", lnum="N19"), dict(n="n20", linkfix=_acr(BASE+"/generador/n20_linkfix.json"), jlinks=_acr(BASE+"/generador/n20_jlinks.json"), data=BASE+"/generador/n20_data.json", num="Nº 20", period=("19 al 25 de octubre de 2026","October 19 – 25, 2026"), dest="a37", top3=["a17","a6","a8"], acr=_acr(BASE+"/generador/n20_acr.json"), viz=_viz(BASE+"/generador/n20_viz.html"), local="Briefing Cardiovascular_N20", lnum="N20"),
 dict(n="n21", linkfix=_acr(BASE+"/generador/n21_linkfix.json"), jlinks=_acr(BASE+"/generador/n21_jlinks.json"), data=BASE+"/generador/n21_data.json", num="Nº 21", period=("26 de octubre al 1 de noviembre de 2026","October 26 – November 1, 2026"), dest="a6", top3=["a43","a38","a40"], first=["a40"], acr=_acr(BASE+"/generador/n21_acr.json"), viz=_viz(BASE+"/generador/n21_viz.html"), local="Briefing Cardiovascular_N21", lnum="N21"),
 dict(n="n22", linkfix=_acr(BASE+"/generador/n22_linkfix.json"), jlinks=_acr(BASE+"/generador/n22_jlinks.json"), data=BASE+"/generador/n22_data.json", num="Nº 22", period=("2 al 8 de noviembre de 2026","November 2 – 8, 2026"), dest="a11", top3=["a6","a44","a13"], acr=_acr(BASE+"/generador/n22_acr.json"), viz=_viz(BASE+"/generador/n22_viz.html"), local="Briefing Cardiovascular_N22", lnum="N22"),
 dict(n="n23", linkfix=_acr(BASE+"/generador/n23_linkfix.json"), jlinks=_acr(BASE+"/generador/n23_jlinks.json"), data=BASE+"/generador/n23_data.json", num="Nº 23", period=("9 al 15 de noviembre de 2026","November 9 – 15, 2026"), dest="a6", top3=["a48","a49","a50"], acr=_acr(BASE+"/generador/n23_acr.json"), viz=_viz(BASE+"/generador/n23_viz.html"), local="Briefing Cardiovascular_N23", lnum="N23"),
 dict(n="n24", linkfix=_acr(BASE+"/generador/n24_linkfix.json"), jlinks=_acr(BASE+"/generador/n24_jlinks.json"), data=BASE+"/generador/n24_data.json", num="Nº 24", period=("16 al 22 de noviembre de 2026","November 16 – 22, 2026"), dest="a11", top3=["a18","a38","a39"], acr=_acr(BASE+"/generador/n24_acr.json"), viz=_viz(BASE+"/generador/n24_viz.html"), local="Briefing Cardiovascular_N24", lnum="N24"),
 dict(n="n25", linkfix=_acr(BASE+"/generador/n25_linkfix.json"), jlinks=_acr(BASE+"/generador/n25_jlinks.json"), data=BASE+"/generador/n25_data.json", num="Nº 25", period=("23 al 29 de noviembre de 2026","November 23 – 29, 2026"), dest="a1", top3=["a25","a3","a30"], acr=_acr(BASE+"/generador/n25_acr.json"), viz=_viz(BASE+"/generador/n25_viz.html"), local="Briefing Cardiovascular_N25", lnum="N25"),
 dict(n="n26", linkfix=_acr(BASE+"/generador/n26_linkfix.json"), jlinks=_acr(BASE+"/generador/n26_jlinks.json"), data=BASE+"/generador/n26_data.json", num="Nº 26", period=("30 de noviembre al 6 de diciembre de 2026","November 30 – December 6, 2026"), dest="a32", top3=["a1","a11","a33"], acr=_acr(BASE+"/generador/n26_acr.json"), viz=_viz(BASE+"/generador/n26_viz.html"), local="Briefing Cardiovascular_N26", lnum="N26"),
 dict(n="n27", linkfix=_acr(BASE+"/generador/n27_linkfix.json"), jlinks=_acr(BASE+"/generador/n27_jlinks.json"), data=BASE+"/generador/n27_data.json", num="Nº 27", period=("7 al 13 de diciembre de 2026","December 7 – 13, 2026"), dest="a1", top3=["a8","a37","a39"], acr=_acr(BASE+"/generador/n27_acr.json"), viz=_viz(BASE+"/generador/n27_viz.html"), local="Briefing Cardiovascular_N27", lnum="N27"),
]
import sys as _sys
ONLY = _sys.argv[1] if len(_sys.argv) > 1 else None
for cfg in CONFIGS:
    if ONLY and cfg["n"] != ONLY: continue
    setup(cfg)
    os.makedirs(BASE+"/"+cfg["n"], exist_ok=True)
    os.makedirs(LOCALBASE+"/"+cfg["local"], exist_ok=True)
    for variant in ("briefing","ciencia"):
        h = build(variant); fn = VARIANTS[variant]["fname"]
        h = h.replace("__WEBURL__", "https://domingomarzal.github.io/briefing-cardiovascular/%s/%s.html" % (cfg["n"], fn))
        io.open(BASE+"/"+cfg["n"]+"/"+fn+".html","w",encoding="utf-8").write(h)
        if variant=="briefing":
            io.open(LOCALBASE+"/"+cfg["local"]+"/"+cfg["local"]+".html","w",encoding="utf-8").write(h)
        else:
            # El «Cardio al día» NO debe quedarse en la subcarpeta del número (regla del
            # usuario): su sitio es UICAR + una copia en el Escritorio. Si UICAR existe
            # (estamos en el Mac) se escribe allí directamente, así nunca queda suelto.
            # En la nube UICAR no existe: se deja en la subcarpeta y el Mac lo coloca.
            cad = "/Cardio al día_"+cfg["lnum"]+".html"
            if os.path.isdir(UICAR):
                io.open(UICAR+cad,"w",encoding="utf-8").write(h)
                if os.path.isdir(DESK):
                    io.open(DESK+cad,"w",encoding="utf-8").write(h)
                sob = LOCALBASE+"/"+cfg["local"]+cad          # limpiar restos de antes
                if os.path.exists(sob): os.remove(sob)
            else:
                io.open(LOCALBASE+"/"+cfg["local"]+cad,"w",encoding="utf-8").write(h)
        print(cfg["n"], variant, len(h.encode()), "bytes")
print("OK")
