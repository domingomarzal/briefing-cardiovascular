#!/usr/bin/env python3
# PASO 1b/PASO 2 - entrada de ponderacion del documento de INCLUSION OBLIGATORIA que el regex
# de n26_el.py no cubria ("Advanced Training Statement" no encaja en los patrones de guia).
#
#   2026 ACC/AHA/HFSA/SCAI Advanced Training Statement on Critical Care Cardiology
#   J Am Coll Cardiol 10.1016/j.jacc.2026.09.003  (publicacion SIMULTANEA en Circulation,
#   10.1161/CIR.0000000000001497 -> una sola ficha, PASO 2 regla de encaje 7)
#
# Es idx 81 de n26_el.json (lo anadio n26_rec2.py). Se pondera aqui y se anade a n26_out4.json
# para que n26_sel.py lo recoja. Idempotente.
import json, os

B = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(B, 'n26_out4.json')
ENTRY = dict(
    idx=81, elegible=True, motivo_descarte="", sec=5,
    ptype="Scientific Statement",
    # rel 6: subespecialidad mayor (unidad de cuidados criticos cardiologicos), no decision diaria
    #        del cardiologo general. cambio 6: fija el estandar formativo de la subespecialidad.
    # evid 8: documento de sociedad robusto, cuatro sociedades. efecto 7: Scientific Statement de
    #        alcance limitado (rango 6-8 de la rubrica). rep 6: Journal Scan del ACC + Top Things
    #        to Know de la AHA. fi 8: J Am Coll Cardiol.
    rel=6, cambio=6, evid=8, efecto=7, rep=6, fi=8, acr="",
    frase="Primer documento de formacion avanzada en cardiologia de cuidados criticos de ACC/AHA/HFSA/SCAI: al menos un ano adicional de subespecializacion y competencias, estandares de programa y bienestar del residente.")

d = json.load(open(P))
if any(o['idx'] == ENTRY['idx'] for o in d):
    print('idx %d ya estaba en n26_out4.json (%d entradas)' % (ENTRY['idx'], len(d)))
else:
    d.append(ENTRY)
    json.dump(d, open(P, 'w'), ensure_ascii=False, indent=1)
    print('anadida idx %d a n26_out4.json -> %d entradas' % (ENTRY['idx'], len(d)))
