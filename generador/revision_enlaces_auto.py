# -*- coding: utf-8 -*-
"""Revisión automática de enlaces al abrir el Mac (la lanza el agente briefing-sync).

Creado el 14-dic-2026 (N27). Regla del usuario: «siempre hay que hacer la comprobación de enlaces;
en cuanto se abra el Mac, si tiene que ser en Chrome, pues lo haces». La nube NO puede hacerla (su red
bloquea jacc.org, doi.org y las revistas), así que deja `n<n>_linkcheck_pendiente.json` y este script
la cierra en el Mac sin que nadie tenga que pedirlo:

  1. revisar_enlaces_chrome.py <n> --arregla  → abre TODOS los enlaces en Chrome (ventana propia),
     manda a ScienceDirect los de Elsevier que den «Page Not Found», regenera y escribe
     n<n>_linkcheck_hecho.json.
  2. git commit + push de lo regenerado (GitHub Pages) para que la web y las copias queden iguales.
  3. Un aviso al usuario con el resultado. En la siguiente pasada, sync.py copia los HTML a las tres
     ubicaciones y avisa «Ya puedes compartirlo».

Uso: python3 generador/revision_enlaces_auto.py <n>
Nunca usa rm, reset ni push --force (reglas del pipeline).
"""
import os, subprocess, sys, json, datetime

G = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(G)
LOG = os.path.expanduser("~/Library/Logs/briefing-sync.log")


def log(m):
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(f"{datetime.datetime.now():%Y-%m-%d %H:%M:%S} [enlaces] {m}\n")


def notifica(sub, txt):
    s = lambda x: x.replace('"', "'")
    subprocess.run(["osascript", "-e",
                    f'display notification "{s(txt)}" with title "Briefing Cardiovascular" subtitle "{s(sub)}"'])


def git(*a):
    return subprocess.run(["git", *a], cwd=REPO, capture_output=True, text=True)


def main():
    n = int(sys.argv[1])
    if os.path.exists(os.path.join(G, f"n{n}_linkcheck_hecho.json")):
        return 0
    log(f"N{n}: empieza la revisión de enlaces en Chrome")
    r = subprocess.run([sys.executable, os.path.join(G, "revisar_enlaces_chrome.py"), str(n), "--arregla"],
                       cwd=REPO, capture_output=True, text=True, timeout=3600)
    log(r.stdout[-1500:] + (("\nERR " + r.stderr[-800:]) if r.returncode not in (0, 2) else ""))
    if not os.path.exists(os.path.join(G, f"n{n}_linkcheck_hecho.json")):
        notifica(f"N{n} · enlaces sin revisar", "No se pudo completar la revisión en Chrome. Se reintentará.")
        return 1
    hecho = json.load(open(os.path.join(G, f"n{n}_linkcheck_hecho.json"), encoding="utf-8"))
    pend = os.path.join(G, f"n{n}_linkcheck_pendiente.json")
    if os.path.exists(pend):
        os.makedirs(os.path.join(G, "historico"), exist_ok=True)
        os.replace(pend, os.path.join(G, "historico", os.path.basename(pend)))
    git("add", "-A", "generador", f"n{n}")
    sd = hecho.get("rotos_a_sciencedirect") or []
    msg = (f"N{n}: revisión de enlaces en Chrome ({hecho.get('total')} enlaces"
           + (f", {len(sd)} a ScienceDirect: {' '.join(sd)}" if sd else ", todos correctos") + ")\n\n"
           "Hecha automáticamente al abrir el Mac (revision_enlaces_auto.py).\n\n"
           "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>")
    c = git("commit", "-q", "-m", msg)
    p = git("push", "-q")
    log(f"commit rc={c.returncode} push rc={p.returncode} {p.stderr.strip()[-300:]}")
    pendu = hecho.get("pendientes_usuario") or []
    if pendu:
        notifica(f"N{n} · revisa estos enlaces", "No abren y no tienen alternativa: " + " ".join(pendu))
    return 0


if __name__ == "__main__":
    sys.exit(main())
