"""Lista las preguntas que aún no tienen respuesta didáctica en tools/respuestas/b*.json.
Uso: python3 tools/ver_pendientes.py DESDE HASTA   (índices sobre la lista de pendientes)"""
import json, glob, re, sys
hechas = set()
for f in glob.glob('tools/respuestas/b*.json'): hechas |= set(json.load(open(f)))
pend = []
for f in sorted(glob.glob('data/tema*.js')):
    t = open(f, encoding='utf-8').read()
    m = re.match(r"(window\.BANCO = window\.BANCO \|\| \[\];\nwindow\.BANCO\.push\()(.*)(\);\s*)$", t, re.S)
    o = json.loads(m.group(2))
    for p in o['preguntas']:
        if p['id'] not in hechas: pend.append((o['id'], p))
a, z = int(sys.argv[1]), int(sys.argv[2])
print(len(pend), 'pendientes')
for tema, p in pend[a:z]:
    print('##', p['id'], '| tema', tema)
    print(p['enunciado'][:330])
    for i, o in enumerate(p['opciones']):
        print(' ', '*' if i == p['correcta'] else ' ', chr(97 + i) + ')', o[:170])
    for c in p.get('citas', [])[:2]:
        print('   CITA', c['fuente'], ':', c['texto'][:330])
    if p.get('truco'): print('   TRUCO-ACTUAL:', p['truco'][:160])
