import json,re,glob,sys
P=[]
for f in sorted(glob.glob('data/tema*.js')):
    t=open(f,encoding='utf-8').read(); m=re.match(r"(window\.BANCO = window\.BANCO \|\| \[\];\nwindow\.BANCO\.push\()(.*)(\);\s*)$",t,re.S)
    P+=json.loads(m.group(2))['preguntas']
a,z=int(sys.argv[1]),int(sys.argv[2])
for p in P[a:z]:
    print(p['id'],'|',p['enunciado'][:140].replace('\n',' '),'=>',p['opciones'][p['correcta']][:100],'| T:',(p.get('truco') or '')[:170])
