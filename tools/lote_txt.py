"""Convierte un lote en texto corto a tools/respuestas/bNN.json (mismo formato que b1 a b6).
Uso: python3 tools/lote_txt.py tools/didactico/b07.txt
Formato: @id letra_correcta / a: ... / b: ... / ! Truco / (sin profe)"""
import json, glob, re, sys, os
src = sys.argv[1]
D = {}
for f in glob.glob('data/tema*.js'):
    t = open(f, encoding='utf-8').read()
    m = re.match(r"(window\.BANCO = window\.BANCO \|\| \[\];\nwindow\.BANCO\.push\()(.*)(\);\s*)$", t, re.S)
    for p in json.loads(m.group(2))['preguntas']: D[p['id']] = p
out = {}; cur = None
for line in open(src, encoding='utf-8'):
    line = line.rstrip('\n')
    if not line.strip(): continue
    m = re.match(r'@(\S+) ([a-e])$', line)
    if m:
        k, c = m.group(1), 'abcde'.index(m.group(2))
        assert k in D, 'id desconocido ' + k
        if D[k]['correcta'] != c: print('AVISO: cambia la correcta en', k)
        cur = out[k] = {'j': [None] * len(D[k]['opciones']), 'truco': ''}
        continue
    if line.startswith('! '): cur['truco'] = line[2:]; continue
    m = re.match(r'([a-e]): (.*)$', line)
    assert m and cur, 'línea rara: ' + line
    cur['j']['abcde'.index(m.group(1))] = m.group(2)
for k, v in out.items():
    assert all(v['j']), 'faltan opciones en ' + k
    assert all('—' not in j and '–' not in j for j in v['j'] + [v['truco']]), 'raya en ' + k
n = re.search(r'b(\d+)', os.path.basename(src)).group(1)
json.dump(out, open(f'tools/respuestas/b{int(n)}.json', 'w'), ensure_ascii=False, indent=1)
print('b' + n, len(out), 'preguntas')
