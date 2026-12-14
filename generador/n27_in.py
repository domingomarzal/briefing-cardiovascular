#!/usr/bin/env python3
# Reparte n27_el.json en 5 lotes de cribado: n27_in0..4.json
import json, os, math
B = os.path.dirname(os.path.abspath(__file__))
EL = json.load(open(B+'/n27_el.json'))
n = len(EL); per = math.ceil(n/5)
for b in range(5):
    lot = [dict(idx=i, journal=r['journal'], title=r['title'], ptypes=r['ptypes'],
                abstract=r['abstract'], oblig=r['_oblig'], noabs=r['_noabs'], doi=r['doi'],
                rec=r.get('_rec',''))
           for i, r in enumerate(EL) if b*per <= i < (b+1)*per]
    json.dump(lot, open(B+'/n27_in%d.json'%b,'w'), ensure_ascii=False, indent=1)
    print('n27_in%d.json: %d'%(b, len(lot)))
