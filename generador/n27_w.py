#!/usr/bin/env python3
# Reparte la seleccion (n27_sel.json) en 5 lotes de redaccion de fichas: n27_w0..4.json
import json, os, math
B = os.path.dirname(os.path.abspath(__file__))
SEC = {1:"Cardiologia preventiva",2:"Cardiometabolismo",3:"Dislipemia",4:"Cardiopatia isquemica",
       5:"Insuficiencia cardiaca",6:"Miocardiopatias",7:"Valvulopatias",8:"Imagen cardiaca",
       9:"Cardiologia intervencionista",10:"Arritmias y electrofisiologia"}
# Contenido VERIFICADO para la GUIA mayor de la semana. El abstract de PubMed de las guias de
# ACC/AHA solo trae AIM/METHODS/STRUCTURE: las NOVEDADES se toman de las fuentes oficiales.
# Fuentes consultadas el 14-dic-2026: pagina "Top Things to Know" y nota de ciencia de la AHA
# (professional.heart.org), Journal Scan del ACC "New Primary Prevention Guideline Emphasizes
# Earlier Action to Protect Lifelong CV Health" (9-dic-2026), noticia de TCTMD "New ACC/AHA
# Prevention Guidelines: Start Early, Then Tailor Over a Lifetime" y nota de EurekAlert; mas el
# abstract del Clinical Primer que acompana a la guia (Circulation, 10.1161/CIRCULATIONAHA.126.083262).
FUENTE = {
 "a1": ("Documento con abstract de PubMed PURAMENTE METODOLOGICO (AIM/METHODS/STRUCTURE): las "
   "novedades NO estan en el. Usa EXCLUSIVAMENTE los puntos siguientes, verificados en las fuentes "
   "oficiales (AHA 'Top Things to Know', Journal Scan del ACC del 9-dic-2026, TCTMD y el Clinical "
   "Primer que acompana a la guia). NO anadas NADA mas y NO escribas clases de recomendacion ni "
   "niveles de evidencia: las fuentes consultadas no los detallan.\n"
   "- Publicada el 10-dic-2026. RETIRA Y SUSTITUYE a la guia ACC/AHA de prevencion primaria de 2019. "
   "Publicacion SIMULTANEA en Circulation y en J Am Coll Cardiol. Es un documento multisociedad "
   "(ACC/AHA/AAFP/AANP/ACCP/ACOG/AMA/ASPC/PCNA) concebido como documento 'vivo'.\n"
   "- Cubre TODO el curso de la vida, de la infancia a la edad adulta avanzada: es la primera vez que "
   "ACC/AHA dedican recomendaciones de prevencion primaria cardiovascular a ninos y adolescentes, y "
   "la primera vez que se incorpora la salud gestacional materna como ventana de prevencion.\n"
   "- La prevencion empieza PRONTO: el beneficio es mayor cuanto antes se actua, y la prevencion "
   "optima exige comanejo con pediatria, obstetricia-ginecologia, medicina interna y medicina de "
   "familia.\n"
   "- La estimacion de riesgo en el adulto se apoya en las ecuaciones PREVENT, que dan riesgo a 10 Y "
   "a 30 anos (las guias previas usaban las Pooled Cohort Equations y solo 10 anos).\n"
   "- Uso SELECTIVO del calcio coronario para afinar la decision: puede informar de iniciar, aplazar, "
   "intensificar o reevaluar el tratamiento, e incluye el aprovechamiento de los hallazgos "
   "incidentales de calcio en TC no cardiacas.\n"
   "- Personalizacion del riesgo por etapa de la vida, factores especificos de sexo/genero, "
   "potenciadores del riesgo y determinantes sociales de la salud, con decision compartida.\n"
   "- ASPIRINA: uso restringido y selectivo en prevencion primaria; la AHA senala que por encima de "
   "los 70 anos es perjudicial.\n"
   "- La TERAPIA HORMONAL NO se recomienda con el unico fin de prevenir enfermedad coronaria o ictus.\n"
   "- ALCOHOL: por primera vez la guia desaconseja el consumo de alcohol con fines de prevencion "
   "cardiovascular.\n"
   "- Los habitos cardiosaludables son la BASE; la farmacoterapia se reserva, en general, para cuando "
   "los factores de riesgo no se controlan solo con estilo de vida.\n"
   "- Completa la serie reciente de guias ACC/AHA: hipertension, sindrome cardiovascular-renal-"
   "metabolico (CKM) y dislipemia.\n"
   "El 'deque' debe decir que es la guia multisociedad ACC/AHA de prevencion primaria de la "
   "enfermedad cardiovascular, dirigida a todos los clinicos que manejan riesgo cardiovascular, que "
   "retira y sustituye a la de 2019 y que abarca desde la infancia hasta la edad adulta. En "
   "'conclusiones' ('Que cambia en la practica') se puede decir con honestidad que el detalle de "
   "recomendaciones, clases y niveles debe consultarse en el documento original.")
}
sel = json.load(open(B+'/n27_sel.json'))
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
    json.dump(lot, open(B+'/n27_w%d.json'%b,'w'), ensure_ascii=False, indent=1)
    print('n27_w%d.json: %d fichas -> %s'%(b, len(lot), ', '.join(x['key'] for x in lot)))
