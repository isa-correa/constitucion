"""Uso: python3 tools/truco_patch.py tools/didactico/t01.txt  (líneas 'id | truco'); actualiza el truco en tools/respuestas/b*.json y reaplica."""
import json,glob,sys,subprocess
new={}
for l in open(sys.argv[1],encoding='utf-8'):
    l=l.strip()
    if not l: continue
    k,t=l.split(' | ',1); assert '—' not in t and '–' not in t,k; new[k.strip()]=t.strip()
n=0
for f in glob.glob('tools/respuestas/b*.json'):
    d=json.load(open(f)); ch=False
    for k in d:
        if k in new: d[k]['truco']=new[k]; ch=True; n+=1
    if ch: json.dump(d,open(f,'w'),ensure_ascii=False,indent=1)
print('actualizados',n,'de',len(new))
subprocess.run(['python3','tools/reescribir_respuestas.py'])
