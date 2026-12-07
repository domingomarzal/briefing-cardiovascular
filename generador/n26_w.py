#!/usr/bin/env python3
# Reparte la seleccion (n26_sel.json) en 5 lotes de redaccion de fichas: n26_w0..4.json
import json, os, math
B = os.path.dirname(os.path.abspath(__file__))
SEC = {1:"Cardiologia preventiva",2:"Cardiometabolismo",3:"Dislipemia",4:"Cardiopatia isquemica",
       5:"Insuficiencia cardiaca",6:"Miocardiopatias",7:"Valvulopatias",8:"Imagen cardiaca",
       9:"Cardiologia intervencionista",10:"Arritmias y electrofisiologia"}
# Contenido VERIFICADO en fuentes oficiales para el unico documento de inclusion obligatoria que
# NO tiene abstract (PASO 2, excepcion): paginas del ACC (Journal Scan, 2-dic-2026) y de la AHA
# ("Top Things to Know"). NO contiene ninguna cifra que no este en esas fuentes.
FUENTE = {
 "a11": ("Documento SIN abstract en PubMed ni en Crossref (es lo normal en los documentos de "
   "sociedad). Contenido VERIFICADO en la cobertura oficial de las sociedades (Journal Scan del "
   "American College of Cardiology, 2-dic-2026, y pagina 'Top Things to Know' de la American Heart "
   "Association). Usa EXCLUSIVAMENTE estos puntos; NO anadas nada mas, y NO escribas clases de "
   "recomendacion ni niveles de evidencia (el documento no es una guia y las fuentes no los dan):\n"
   "- Es el primer documento de formacion dedicado a la cardiologia de cuidados criticos, una "
   "subespecialidad aun en maduracion; las sociedades lo describen como un marco vivo.\n"
   "- La formacion avanzada requiere al menos UN ano dedicado de formacion adicional mas alla de "
   "la formacion general en cardiologia.\n"
   "- Define competencias en cuidados criticos cardiovasculares y en cuidados criticos generales, "
   "pericia en procedimientos, liderazgo y gestion, actividad academica y desarrollo profesional "
   "continuado.\n"
   "- Organiza la formacion en cuatro bloques: cuidados criticos cardiacos, cuidados criticos "
   "generales, estandares de programa e infraestructura, y componentes de la formacion.\n"
   "- Propone referencias de volumen minimo de procedimientos, tomadas en gran medida de la "
   "literatura de cuidados criticos adyacente, porque apenas existian datos propios de la "
   "cardiologia de cuidados criticos.\n"
   "- Aborda por primera vez en esta serie de documentos el desgaste profesional (burnout) y el "
   "bienestar del profesional en formacion.\n"
   "- Publicacion SIMULTANEA en J Am Coll Cardiol y en Circulation (3-dic-2026).\n"
   "El 'deque' debe decir que es un documento conjunto de ACC/AHA/HFSA/SCAI sobre la formacion "
   "avanzada en cardiologia de cuidados criticos, dirigido a programas de formacion, directores de "
   "programa y cardiologos en formacion, y que es el primer documento dedicado a esta "
   "subespecialidad. En 'conclusiones' ('Que cambia en la practica') di con honestidad que el "
   "detalle de competencias y volumenes debe consultarse en el documento original.")
}
sel = json.load(open(B+'/n26_sel.json'))
# orden de redaccion: por clave numerica
sel.sort(key=lambda o: int(o['key'][1:]))
n = len(sel); per = math.ceil(n/5)
for b in range(5):
    lot = []
    for o in sel[b*per:(b+1)*per]:
        e = dict(key=o['key'], journal=o['journal'], doi=o['doi'], seccion=SEC[o['sec']],
                 ptype=o['ptype'], acr=o['acr'], prio=o['prio'], title=o['title'],
                 abstract=o['abstract'])
        if o['key'] in FUENTE: e['fuente_verificada'] = FUENTE[o['key']]
        if o.get('alt'): e['publicacion_simultanea'] = o['alt']
        lot.append(e)
    json.dump(lot, open(B+'/n26_w%d.json'%b,'w'), ensure_ascii=False, indent=1)
    print('n26_w%d.json: %d fichas -> %s'%(b, len(lot), ', '.join(x['key'] for x in lot)))
