#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""PASO 7b (parte automática) — COMPROBACIÓN DE TODOS LOS ENLACES CONTRA CROSSREF.

POR QUÉ EXISTE (30-nov-2026, N25). El usuario compartió el N25 con 5 enlaces rotos
de 43: la revisión en navegador se había quedado pendiente. Y aun haciéndola, Chrome
automatizado no puede leer ScienceDirect ni BMJ: les ponen el reto de Cloudflare
(«Just a moment...» / «Attention Required!») aunque el enlace sea bueno. Este script
cubre lo que se puede verificar SIN navegador, y funciona también en la nube
(api.crossref.org es accesible desde allí):

  · Enlace a ScienceDirect por PII  -> el PII debe estar en `alternative-id` del DOI
    en Crossref. Si casa, la URL es la del artículo: ScienceDirect es el alojamiento
    canónico de Elsevier y una URL /pii/<PII> válida no da «Page Not Found».
  · Cualquier enlace                -> el DOI debe estar registrado en Crossref y su
    título debe casar con el de la ficha (descarta DOI mal copiados).

Lo que NO cubre, y por eso sigue haciendo falta el navegador: que una URL de la web
de la revista (jacc.org, ahajournals.org, heartrhythmjournal.com…) aterrice en el
artículo y no en «Page Not Found». Eso solo lo dice el <title> en el Chrome real.

Uso:  python3 verifica_enlaces.py <n>
Sale con código 1 si algún enlace no supera la comprobación.
"""
import io, json, os, re, sys, time, urllib.request, urllib.error

B = os.path.dirname(os.path.abspath(__file__))
UA = {"User-Agent": "briefing-cardiovascular/1.0"}


def crossref(doi, intentos=4):
    url = "https://api.crossref.org/works/" + doi
    for i in range(intentos):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
                return json.load(r)["message"]
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            time.sleep(2 * (i + 1))            # 429/5xx: Crossref limita la tasa
        except Exception:
            time.sleep(2 * (i + 1))
    raise RuntimeError("Crossref no responde para " + doi)


def norm(t):
    return re.sub(r"[^a-z0-9]", "", (t or "").lower())


def main():
    if len(sys.argv) < 2:
        raise SystemExit("uso: python3 verifica_enlaces.py <n>")
    n = sys.argv[1].lstrip("nN")
    data = json.load(io.open(os.path.join(B, f"n{n}_data.json"), encoding="utf-8"))
    jl_p = os.path.join(B, f"n{n}_jlinks.json")
    jlinks = json.load(io.open(jl_p, encoding="utf-8")) if os.path.exists(jl_p) else {}

    fallos, avisos, ok = [], [], 0
    for k in sorted(data, key=lambda x: int(re.sub(r"\D", "", x) or 0)):
        a = data[k]
        doi = a.get("doi")
        url = jlinks.get(k) or ("https://doi.org/" + doi if doi else None)
        if not doi:
            fallos.append((k, "sin DOI en la ficha", url)); continue
        m = crossref(doi)
        if m is None:
            fallos.append((k, "DOI NO registrado en Crossref", url)); continue
        t_cr = norm((m.get("title") or [""])[0])
        t_fi = norm(a.get("title_en"))
        # Crossref a veces guarda solo el título principal (sin subtítulo): basta
        # con que uno empiece por el otro.
        if not t_cr or not (t_fi.startswith(t_cr[:40]) or t_cr.startswith(t_fi[:40])):
            avisos.append((k, "título distinto en Crossref: " + (m.get("title") or ["?"])[0][:70], url))
        mpii = re.search(r"/pii/([A-Z0-9]+)", url or "")
        if mpii and mpii.group(1) not in (m.get("alternative-id") or []):
            fallos.append((k, f"PII {mpii.group(1)} NO corresponde a este DOI", url)); continue
        ok += 1
        time.sleep(0.3)

    print(f"N{n} · {len(data)} enlaces · {ok} superan la comprobación de Crossref")
    for k, motivo, url in avisos:
        print(f"  AVISO {k}: {motivo}\n         {url}")
    for k, motivo, url in fallos:
        print(f"  FALLO {k}: {motivo}\n         {url}")
    sys.exit(1 if fallos else 0)


if __name__ == "__main__":
    main()
