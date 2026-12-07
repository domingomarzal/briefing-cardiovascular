#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# PASO 7b - deja escrito n26_linkcheck_pendiente.json con los 36 enlaces finales del numero,
# aplicando la MISMA precedencia que gen_bilingue.jlink(): linkfix > jlinks > doi.org.
import json, os, datetime, urllib.parse
B = os.path.dirname(os.path.abspath(__file__))
sel = json.load(open(B + '/n26_sel.json'))
jl = json.load(open(B + '/n26_jlinks.json'))
try: fix = json.load(open(B + '/n26_linkfix.json'))
except Exception: fix = {}
RIESGO = ('jacc.org', 'sciencedirect.com', 'heartrhythmjournal.com',
          'atherosclerosis-journal.com', 'pcronline.com')
pend, riesgo = [], []
for o in sorted(sel, key=lambda x: int(x['key'][1:])):
    k = o['key']
    if k in fix: url = 'https://pubmed.ncbi.nlm.nih.gov/%s/' % o['pmid']
    elif k in jl: url = jl[k]
    else: url = 'https://doi.org/' + (o['doi'] or '')
    pend.append(dict(key=k, journal=o['journal'], url=url))
    if any(h in urllib.parse.urlparse(url).netloc for h in RIESGO): riesgo.append(k)
EXPL = (
 "PASO 7b. La revision enlace a enlace exige un navegador REAL: curl y Chrome headless reciben el "
 "muro de Cloudflare identico para un enlace bueno y para uno roto, y Crossref solo confirma que el "
 "DOI existe, no que la pagina aterrice en el articulo. Ademas, la red de este entorno solo alcanza "
 "api.crossref.org, eutils.ncbi.nlm.nih.gov y domingomarzal.github.io, asi que jacc.org, "
 "sciencedirect.com, ahajournals.org, heartrhythmjournal.com, pcronline.com y doi.org ni siquiera "
 "resuelven por DNS. "
 "LO QUE SI SE EJECUTO AQUI: (1) verifica_enlaces.py 26 -> los 36 enlaces superan la comprobacion de "
 "Crossref (DOI registrado, titulo que casa y, en los de PII, PII que corresponde al DOI); "
 "(2) check_links.py n26 -> 4 avisos de 'DOI NO REGISTRADO' (a3, a6, a10, a19) que se comprobaron UNO "
 "A UNO contra api.crossref.org/works/<doi>: los cuatro devuelven HTTP 200 con el titulo correcto, es "
 "decir son los falsos positivos por rate-limiting que describe la SKILL. Por tanto NO hizo falta "
 "ningun linkfix (n26_linkfix.json = {}). "
 "PENDIENTE PARA EL MAC: abrir los 36 enlaces de 4 en 4 en el Chrome real "
 "(python3 generador/revisar_enlaces.py 26), anotar los que den <title> 'Page Not Found' "
 "('Just a moment...' NO es fallo: reabrir y releer) y redirigirlos con "
 "python3 generador/enlaces_directos.py 26 --pii <clave> <clave> ..., despues regenerar con "
 "python3 generador/gen_bilingue.py n26 y python3 generador/gen_audit_N26.py, ejecutar sync.py, "
 "republicar y escribir n26_linkcheck_hecho.json. Si cambia algun enlace del Destacado (a32) o del "
 "Top 3 (a1, a11, a33), actualizar el borrador de Gmail con update_draft. "
 "Subconjunto de MAYOR riesgo historico (familia JACC y Elsevier, donde han aparecido todos los rotos "
 "de N7 a N25): " + ", ".join(riesgo) + ". Aun asi la regla dura del usuario (14/09/2026) es revisar "
 "TODOS los enlaces, uno por uno: no hay atajo fiable (en N14 a37 abria y a39 no, con DOI "
 "consecutivos del mismo fasciculo).")
out = dict(numero=26, generado=str(datetime.date.today()), motivo="nube", explicacion=EXPL,
           verifica_enlaces_crossref="36/36 OK", linkfix_aplicados=fix,
           total=len(pend), riesgo_alto=riesgo, pendientes=pend)
json.dump(out, open(B + '/n26_linkcheck_pendiente.json', 'w'), ensure_ascii=False, indent=1)
if not os.path.exists(B + '/n26_linkfix.json'):
    json.dump({}, open(B + '/n26_linkfix.json', 'w'))
print('n26_linkcheck_pendiente.json: %d enlaces, %d de riesgo alto (%s)'
      % (len(pend), len(riesgo), ', '.join(riesgo)))
