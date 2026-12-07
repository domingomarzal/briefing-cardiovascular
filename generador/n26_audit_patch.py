#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Construye gen_audit_N26.py a partir de gen_audit_N25.py: sustituye fechas, plantilla, Destacado,
# Top 3 y la nota de selección, y ARREGLA el párrafo de introducción, que venía acumulando texto
# duplicado número tras número (en el audit del N25 la frase «ampliada con los artículos que el
# editor publicó…» aparece TRES veces, porque el generador insertaba el texto largo sobre un
# texto que ya lo contenía). Ahora se sustituye el párrafo ENTERO por regex, que es idempotente.
import io, re

S = io.open('gen_audit_N25.py', encoding='utf-8').read()

# --- 1) sustituciones mecánicas ---------------------------------------------------------------
rep = [
    ('# Auditoría N25 (23-29 nov 2026). Parte del audit de N23 como plantilla y sustituye filas + datos.',
     '# Auditoría N26 (30 nov - 6 dic 2026). Parte del audit de N25 como plantilla y sustituye filas + datos.'),
    ('D1, D2 = "2026/11/23", "2026/11/29"', 'D1, D2 = "2026/11/30", "2026/12/06"'),
    ('DEST = "a1"; TOP3 = ("a25", "a39", "a30")  # = gen_bilingue (Destacado cambiado a a11 el 23-nov 09:12)',
     'DEST = "a32"; TOP3 = ("a1", "a11", "a33")  # = gen_bilingue n26'),
    ('# En N25 el cruce de DOI con todos los números anteriores no detectó ningún duplicado.\n'
     '# Excluidos por DECISIÓN EDITORIAL (ámbito). En N25 no hay ninguno.\n'
     'FUERA_AMBITO = set()\n'
     'NOELIG.add("CR:10.1016/j.jchf.2026.103500")  # CAMEO-SEMA: artículo de diseño, sin resultados\n',
     '# En N26 el cruce de DOI con todos los números anteriores no detectó ningún duplicado.\n'
     '# Excluidos por DECISIÓN EDITORIAL (ámbito). En N26 no hay ninguno.\n'
     'FUERA_AMBITO = set()\n'),
    ("'Artículos revisados · 23 al 29 de noviembre de 2026'",
     "'Artículos revisados · 30 de noviembre al 6 de diciembre de 2026'"),
    ("'2026/11/23–2026/11/29'", "'2026/11/30–2026/12/06'"),
    ("'23 – 29 nov 2026'", "'30 nov – 6 dic 2026'"),
    ('23 – 29 nov 2026; n.º revisados/seleccionados', '30 nov – 6 dic 2026; n.º revisados/seleccionados'),
    ('BASE + "/n24/articulos-revisados.html"', 'BASE + "/n25/articulos-revisados.html"'),
]
for a, b in rep:
    assert S.count(a) == 1, 'no casa 1 vez: ' + a[:70]
    S = S.replace(a, b)

# --- 2) el bloque que corrompía el párrafo de introducción -------------------------------------
# Se sustituye por un regex sobre el PRIMER <p class="intro"> del documento, que reescribe el
# párrafo completo. Así nunca se vuelve a acumular texto.
old_block_start = 'head = head.replace(\n  "Auditoría completa de la búsqueda semanal en PubMed",'
i = S.index(old_block_start)
j = S.index('try:\n    _fix = json.load', i)
INTRO = ('INTRO = (\'<p class="intro">Auditoría completa de la búsqueda semanal en PubMed, ampliada con los \'\n'
 " 'artículos que el editor publicó en la ventana y que PubMed no había indexado, recuperados por '\n"
 " 'Crossref (auditoría de cobertura, PASO 1b). Esta semana la auditoría de cobertura encontró 90 DOI '\n"
 " 'depositados por el editor y no recogidos por la búsqueda: 76 son material no cardiovascular, '\n"
 " 'opinión, cartas, noticias o portadas de fascículo de <i>Lancet</i>, <i>JAMA</i>, '\n"
 " '<i>N Engl J Med</i> y <i>J Am Coll Cardiol</i>, y 7 eran candidatos cardiovasculares reales '\n"
 " '(5 de <i>EuroIntervention</i>, 1 de <i>Atherosclerosis</i> y 1 de <i>JACC: Advances</i>). De esos '\n"
 " '7 solo uno tiene resumen obtenible; los otros seis no están en PubMed, Crossref no deposita su '\n"
 " 'resumen y la red de la nube no alcanza a la web del editor, de modo que figuran aquí como '\n"
 " 'descartados por la regla del abstract, sin inventar contenido. Se revisó además, uno a uno, los '\n"
 " '73 registros de la ventana que PubMed trae SIN resumen, pidiendo su abstract a Crossref: ninguno '\n"
 " 'lo tiene depositado. Entre ellos se detectó a mano un documento de INCLUSIÓN OBLIGATORIA que el '\n"
 " 'filtro automático no reconocía —el <i>2026 ACC/AHA/HFSA/SCAI Advanced Training Statement on '\n"
 " 'Critical Care Cardiology</i>—, que se ha incorporado al número con su contenido verificado en la '\n"
 " 'cobertura oficial del ACC y de la AHA.</p>')\n"
 "head = re.sub(r'<p class=\"intro\">Auditor[^<]*?</p>', lambda _m: INTRO, head, count=1, flags=re.S)\n")
S = S[:i] + INTRO + S[j:]

# --- 3) nota de selección de la semana ---------------------------------------------------------
NOTA = """NOTA_TOP3 = ('<p class="intro" style="margin-top:10px;"><b>Nota sobre la selección de N26.</b> '
 'Semana <b>sin congreso</b>: la cuarta posterior al AHA Scientific Sessions 2026 (6-9 nov, Chicago). Semana de '
 'volumen bajo y predominio de metaanálisis, registros y análisis secundarios: <b>ningún artículo alcanza la '
 'etiqueta Imprescindible</b> esta semana, y dos secciones —<i>Dislipemia</i> y <i>Cardiopatía isquémica</i>— se '
 'quedan sin ningún artículo elegible. '
 '<b>El Destacado y los tres titulares de «No te los puedes perder» salen directamente del ranking de la '
 'rúbrica</b>, sin decisión editorial que los altere: Destacado el <b>ensayo NEXAF</b> (un año de ejercicio '
 'supervisado y con seguimiento remoto en la fibrilación auricular no permanente, <i>BMJ</i>, a32, 6,81) y '
 'titulares el <b>Scientific Statement de la AHA sobre rehabilitación cardiaca virtual, remota e híbrida</b> '
 '(<i>Circulation</i>, a1, 6,75), el <b>2026 ACC/AHA/HFSA/SCAI Advanced Training Statement on Critical Care '
 'Cardiology</b> (<i>J Am Coll Cardiol</i>, publicación simultánea en <i>Circulation</i>, a11, 6,71) y el '
 '<b>metaanálisis del Scientific Initiatives Committee de la EHRA</b> sobre el manejo del estilo de vida y de '
 'los factores de riesgo en la fibrilación auricular (<i>Europace</i>, a33, 6,57). '
 '<b>Repercusión (eje REP).</b> Esta semana SÍ se ha podido verificar la señal web: la revisión obligatoria de '
 'Medscape (podcast <i>This Week in Cardiology</i> del 4-dic) y la búsqueda por artículo confirmaron nota de '
 'prensa de la ESC, nota de prensa del BMJ Group y cobertura en EurekAlert y News-Medical para NEXAF, página '
 '«Top Things to Know» de la AHA para el statement de rehabilitación cardiaca y Journal Scan del ACC para el '
 'statement de formación. Se ajustó REP de forma explícita y justificada en siete artículos (a1, a11, a17, a18, '
 'a32, a33 y a36); el resto conserva una puntuación deliberadamente conservadora. '
 '<b>Inclusión obligatoria.</b> Dos documentos de sociedad entran sin competir por plaza (PASO 2): el '
 'Scientific Statement de la AHA (a1) y el statement conjunto ACC/AHA/HFSA/SCAI (a11). El '
 '<i>20th consensus document</i> del European Bifurcation Club (<i>EuroIntervention</i>) <b>no</b> pertenece a '
 'la lista cerrada ESC/ACC/AHA/SEC y no tiene resumen obtenible, de modo que figura como descartado por la '
 'regla del abstract: se deja constancia expresa para que el usuario decida si lo quiere recuperar a mano. '
 '<b>Verificación de enlaces.</b> La capa de Crossref (<code>verifica_enlaces.py</code>) se ha ejecutado aquí; '
 'la revisión enlace a enlace en un navegador real queda <b>pendiente</b>, porque la red de la nube no alcanza a '
 'los editores. Las claves y las URL quedan anotadas en <code>n26_linkcheck_pendiente.json</code> para cerrarla '
 'desde el Mac. '
 '<b>Secciones cortas, sin relleno:</b> <i>Dislipemia</i> y <i>Cardiopatía isquémica</i> aparecen sin novedades '
 'relevantes, e <i>Imagen cardíaca</i> y <i>Cardiología intervencionista</i> se quedan con 3 fichas: son todas '
 'las elegibles de la semana en esos apartados.</p>')
"""
m = re.search(r'^NOTA_TOP3 = \(.*?\n(?=head = re\.sub\(r\'<p class="intro" style="margin-top:10px;")',
              S, re.S | re.M)
assert m, 'no encuentro NOTA_TOP3'
S = S[:m.start()] + NOTA + S[m.end():]

# --- 4) n25 -> n26 en el resto (rutas de ficheros, títulos, etiquetas) --------------------------
S = S.replace('/n25_', '/n26_').replace('n25_linkcheck', 'n26_linkcheck')
# ⚠️ OJO: la plantilla que se LEE y el fichero que se ESCRIBE tenían la MISMA cadena. Al
# protegerlas las dos con un marcador, la ruta de SALIDA se quedaba en n25 y el audit del número
# anterior se sobrescribía (pasó de verdad el 7-dic-2026 y hubo que restaurarlo con git checkout).
# Se sustituye SOLO la línea de lectura (src = io.open...) y SOLO la de escritura (outs = [...]).
S = S.replace('src = io.open(BASE + "/n25/articulos-revisados.html"',
              'src = io.open(@@TPL@@')
S = S.replace('"/n25/articulos-revisados.html"', '"/n26/articulos-revisados.html"')
S = S.replace('@@TPL@@', 'BASE + "/n25/articulos-revisados.html"')
S = S.replace("'· Briefing Cardiovascular · N25'", "'· Briefing Cardiovascular · N26'")
S = S.replace('<span class="num">N25</span>', '<span class="num">N26</span>')
S = S.replace("'Reglas de selección (N25).'", "'Reglas de selección (N26).'")
S = S.replace('Briefing Cardiovascular_N25', 'Briefing Cardiovascular_N26')
S = S.replace('print("audit N25:"', 'print("audit N26:"')

io.open('gen_audit_N26.py', 'w', encoding='utf-8').write(S)
print('gen_audit_N26.py escrito,', len(S), 'bytes')
for bad in ('n25_', 'N25', '/n25/articulos'):
    n = S.count(bad)
    print('   restos de %-18s %d %s' % (bad, n, '(ok: es la plantilla)' if bad == '/n25/articulos' and n == 1 else ''))
