#!/usr/bin/env python3
"""Aplica tools/respuestas/b*.json a data/tema*.js (justificaciones, truco, profe)."""
import json, glob, os, re
raiz = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
lotes = {}
for f in sorted(glob.glob(os.path.join(raiz, "tools/respuestas/b*.json"))):
    lotes.update(json.load(open(f, encoding="utf-8")))
hechas = set()
for f in sorted(glob.glob(os.path.join(raiz, "data/tema*.js"))):
    txt = open(f, encoding="utf-8").read()
    m = re.match(r"(window\.BANCO = window\.BANCO \|\| \[\];\nwindow\.BANCO\.push\()(.*)(\);\s*)$", txt, re.S)
    if not m:
        print("formato inesperado", f); continue
    obj = json.loads(m.group(2))
    for p in obj["preguntas"] if "preguntas" in obj else []:
        n = lotes.get(p["id"])
        if not n: continue
        p["justificaciones"] = n["j"]
        p["truco"] = n["truco"]
        if n.get("profe"): p["profe"] = n["profe"]
        else: p.pop("profe", None)
        hechas.add(p["id"])
    open(f, "w", encoding="utf-8").write(m.group(1) + json.dumps(obj, ensure_ascii=False) + m.group(3))
falta = set(lotes) - hechas
print("reescritas:", len(hechas), "sin encontrar:", sorted(falta))
