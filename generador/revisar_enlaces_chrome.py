# -*- coding: utf-8 -*-
"""Revisión REAL de todos los enlaces de un número en el Chrome del usuario, sin intervención.

Creado el 14-dic-2026 (N27). Por qué: la nube no puede abrir jacc.org, doi.org ni las webs de las
revistas (su red los bloquea), y curl/Chrome headless reciben el muro de Cloudflare idéntico para un
enlace bueno y uno roto. Hace falta un navegador REAL. Este script maneja el Chrome del usuario por
AppleScript (lo mismo que hace Control_Chrome), en una VENTANA PROPIA que cierra al terminar:

  1. Saca los enlaces finales del número con revisar_enlaces.py (misma precedencia que el generador).
  2. Los abre de 4 en 4 (con 5 a la vez Chrome se ha llegado a cerrar), espera y lee el <title>.
     «Just a moment...» es Cloudflare a medias: se espera y se relee; si persiste, se recarga.
  3. Roto = «Page Not Found» / «404» / «Not Found».
  4. Con --arregla: los rotos de Elsevier (familia JACC y demás) pasan a ScienceDirect con
     enlaces_directos.py --pii, se regeneran briefing, Cardio al día y auditoría y se escribe
     n<n>_linkcheck_hecho.json. Los rotos que no son de Elsevier se dejan anotados para el usuario.

Uso:  python3 generador/revisar_enlaces_chrome.py 27 [--arregla] [--solo a1 a2 ...]
Salida: generador/n<n>_linkcheck_chrome.json con el título leído de cada enlace.
"""
import json, os, re, subprocess, sys, time, datetime

G = os.path.dirname(os.path.abspath(__file__))
TANDA, ESPERA, ESPERA_EXTRA = 4, 18, 12
ROTO = re.compile(r"page not found|^404\b|\b404\b.*not found|not found\s*$", re.I)
RETO = re.compile(r"just a moment|un momento|attention required|checking your browser", re.I)


def osa(script):
    r = subprocess.run(["osascript", "-e", script], capture_output=True, text=True, timeout=90)
    if r.returncode != 0:
        raise RuntimeError(r.stderr.strip())
    return r.stdout.strip()


def q(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def enlaces(n):
    out = subprocess.run([sys.executable, os.path.join(G, "revisar_enlaces.py"), str(n)],
                         capture_output=True, text=True).stdout
    res = []
    for line in out.splitlines():
        m = re.match(r"\s+(a\d+)\s+(.+?)\s+(https?://\S+)(?:\s.*)?$", line)
        if m:
            res.append(dict(clave=m.group(1), revista=m.group(2).strip(), url=m.group(3)))
    return res


def nueva_ventana():
    return osa('tell application "Google Chrome"\n'
               '  set w to make new window\n'
               '  return id of w\n'
               'end tell')


def abre(wid, url, primera):
    if primera:   # la ventana nueva ya trae una pestaña vacía: se reutiliza
        return osa('tell application "Google Chrome"\n'
                   f'  set w to window id {wid}\n'
                   f'  set URL of active tab of w to {q(url)}\n'
                   '  return id of active tab of w\n'
                   'end tell')
    return osa('tell application "Google Chrome"\n'
               f'  set w to window id {wid}\n'
               f'  set t to make new tab at end of tabs of w with properties {{URL:{q(url)}}}\n'
               '  return id of t\n'
               'end tell')


def lee(wid, tid):
    # OJO: «repeat with t in tabs … if id of t is N» NO casa nunca (probado el 14-dic-2026: los 41
    # salieron vacíos). Se recorre por índice y se compara como texto.
    return osa('tell application "Google Chrome"\n'
               f'  set w to window id {wid}\n'
               '  repeat with i from 1 to (count of tabs of w)\n'
               f'    if ((id of tab i of w) as text) is "{tid}" then return (title of tab i of w) & "|||" & (URL of tab i of w)\n'
               '  end repeat\n'
               '  return ""\n'
               'end tell')


def recarga(wid, tid):
    osa('tell application "Google Chrome"\n'
        f'  set w to window id {wid}\n'
        '  repeat with i from 1 to (count of tabs of w)\n'
        f'    if ((id of tab i of w) as text) is "{tid}" then reload tab i of w\n'
        '  end repeat\n'
        'end tell')


def cierra_pestanas(wid, dejar_una=True):
    osa('tell application "Google Chrome"\n'
        f'  set w to window id {wid}\n'
        '  set n to count of tabs of w\n'
        '  repeat with i from n to 2 by -1\n'
        '    close tab i of w\n'
        '  end repeat\n'
        '  set URL of tab 1 of w to "about:blank"\n'
        'end tell')


def cierra_ventana(wid):
    try:
        osa(f'tell application "Google Chrome" to close window id {wid}')
    except Exception:
        pass


def revisa(lista, tanda_max=TANDA):
    wid = nueva_ventana()
    res = []
    try:
        for i in range(0, len(lista), tanda_max):
            tanda = lista[i:i + tanda_max]
            tids = [abre(wid, e["url"], j == 0) for j, e in enumerate(tanda)]
            time.sleep(ESPERA)
            for e, tid in zip(tanda, tids):
                titulo, final = "", ""
                for intento in range(4):
                    raw = lee(wid, tid)
                    titulo, _, final = raw.partition("|||")
                    titulo = titulo.strip()
                    if titulo and not RETO.search(titulo) and titulo.lower() != "about:blank":
                        break
                    if intento == 1:
                        recarga(wid, tid)
                    time.sleep(ESPERA_EXTRA)
                estado = "roto" if ROTO.search(titulo) else ("dudoso" if (not titulo or RETO.search(titulo)) else "ok")
                res.append(dict(e, titulo=titulo, final=final, estado=estado))
                print(f"  {e['clave']:<4} {estado:<6} {e['revista'][:22]:<22} {titulo[:70]}", flush=True)
            cierra_pestanas(wid)
    finally:
        cierra_ventana(wid)
    return res


def main():
    args = sys.argv[1:]
    n = int(args[0])
    arregla = "--arregla" in args
    solo = args[args.index("--solo") + 1:] if "--solo" in args else None
    lista = enlaces(n)
    if solo:
        lista = [e for e in lista if e["clave"] in solo]
    print(f"N{n} · {len(lista)} enlaces · revisión en Chrome real, de {TANDA} en {TANDA}", flush=True)
    res = revisa(lista)
    out = os.path.join(G, f"n{n}_linkcheck_chrome.json")
    previo = {}
    if solo and os.path.exists(out):
        previo = {r["clave"]: r for r in json.load(open(out, encoding="utf-8")).get("resultados", [])}
    for r in res:
        previo[r["clave"]] = r
    todos = sorted(previo.values(), key=lambda r: int(r["clave"][1:]))
    json.dump(dict(numero=f"n{n}", fecha=datetime.datetime.now().isoformat(timespec="seconds"),
                   resultados=todos), open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    rotos = [r for r in todos if r["estado"] == "roto"]
    dudosos = [r for r in todos if r["estado"] == "dudoso"]
    print(f"\nok {sum(r['estado']=='ok' for r in todos)} · rotos {len(rotos)} · dudosos {len(dudosos)}")
    for r in rotos + dudosos:
        print(f"  {r['estado'].upper()} {r['clave']} {r['url']}")
    if not arregla:
        return 0 if not (rotos or dudosos) else 1

    # --- arreglo: Elsevier roto -> ScienceDirect por PII; lo demás se anota ---
    data = json.load(open(os.path.join(G, f"n{n}_data.json"), encoding="utf-8"))
    elsevier = [r["clave"] for r in rotos if (data.get(r["clave"], {}).get("doi") or "").startswith("10.1016/")]
    otros = [r["clave"] for r in rotos if r["clave"] not in elsevier]
    if elsevier:
        subprocess.run([sys.executable, os.path.join(G, "enlaces_directos.py"), str(n), "--pii"] + elsevier, check=True)
        # se comprueba que ScienceDirect abre de verdad
        # ScienceDirect, DE UNO EN UNO: con 4 a la vez saca «Are you a robot?» (14-dic-2026).
        # Si aun así sale captcha, quedan «dudoso»: se pide UN clic al usuario y se relee.
        nuevos = revisa([e for e in enlaces(n) if e["clave"] in elsevier], tanda_max=1)
        for r in nuevos:
            previo[r["clave"]] = dict(r, antes="Page Not Found en la web de la sociedad")
        json.dump(dict(numero=f"n{n}", fecha=datetime.datetime.now().isoformat(timespec="seconds"),
                       resultados=sorted(previo.values(), key=lambda r: int(r["clave"][1:]))),
                  open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        siguen = [r["clave"] for r in nuevos if r["estado"] != "ok"]
    else:
        siguen = []
    subprocess.run([sys.executable, os.path.join(G, "gen_bilingue.py"), f"n{n}"], check=True)
    ga = os.path.join(G, f"gen_audit_N{n}.py")
    if os.path.exists(ga):
        subprocess.run([sys.executable, ga], check=True)
    pendientes = otros + siguen + [r["clave"] for r in dudosos]
    hecho = dict(numero=f"n{n}", fecha=datetime.datetime.now().isoformat(timespec="seconds"),
                 metodo="revisar_enlaces_chrome.py: Chrome real del usuario por AppleScript, de 4 en 4",
                 total=len(todos), rotos_a_sciencedirect=elsevier, pendientes_usuario=pendientes)
    json.dump(hecho, open(os.path.join(G, f"n{n}_linkcheck_hecho.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print(f"\nA ScienceDirect: {elsevier or 'ninguno'} · pendientes para el usuario: {pendientes or 'ninguno'}")
    return 0 if not pendientes else 2


if __name__ == "__main__":
    sys.exit(main())
