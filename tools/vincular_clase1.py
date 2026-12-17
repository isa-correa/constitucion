"""Enlaza cada pregunta con los esquemas de la clase de repaso nº 1 (r1-01 a r1-30) y los pone ANTES de los que ya tenía.
Parte de data/esquemas.js (ESQ_PREG) y de los temas data/tema*.js; quita lo r1-* de una pasada anterior.
Uso: python3 tools/vincular_clase1.py"""
import json, os, re

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUTA = os.path.join(RAIZ, "data", "esquemas.js")

# esquema antiguo -> esquemas de la clase que tratan lo mismo
VIEJO = {
    "estructura": ["r1-01"], "preliminar": ["r1-03", "r1-04"], "valores-1": ["r1-03", "r1-04"],
    "titulo-1": ["r1-05", "r1-28"], "extranjeros-13": ["r1-06"], "garantias-53": ["r1-08", "r1-07"],
    "suspension-55": ["r1-09"], "estados-116": ["r1-10"], "defensor-54": ["r1-12", "r1-13", "r1-29"],
    "tc-159": ["r1-18", "r1-19", "r1-20"], "tc-recursos": ["r1-21", "r1-22", "r1-23"],
    "reforma-167": ["r1-24", "r1-25", "r1-26"], "sucesion-57": ["r1-14"], "regencia-59": ["r1-15"],
    "funciones-62": ["r1-16"], "refrendo-64": ["r1-17"],
}
# palabras del enunciado que afinan entre los esquemas de un mismo grupo
PALABRAS = {
    "r1-12": r"elig|elecci|eleg|nombr|mayor[ií]a|comisi[oó]n mixta|cinco a[nñ]os|mandato|cese|sustitu|votaci|propone|presenta",
    "r1-13": r"supervis|investig|queja|recurso|inconstitucional|amparo|informe|funci|competen|actuaci|administraci|ministerio fiscal|inmunidad|prerrogativ|gratuit",
    "r1-29": r"tribunal constitucional|constitucional",
    "r1-18": r"magistrad|designa|propuest|doce|12|composici|congreso|senado|consejo general|gobierno",
    "r1-19": r"nueve|mandato|incompatib|renov|tercios|reelecc|presidente|inamovib|independen|cese|duraci",
    "r1-20": r"pleno|sala|secci[oó]n|qu[oó]rum|composici[oó]n del|competencia del pleno",
    "r1-21": r"qu[eé] proceso|cuesti[oó]n de inconstitucionalidad|recurso de amparo|conflicto|inconstitucionalidad|requerimiento|impugnaci|declaraci[oó]n|tratado",
    "r1-22": r"plazo|tres meses|dos meses|treinta d[ií]as|legitimad|legitimaci|50 diputados|cincuenta|interponer|inter[oó]n|quienes|qui[eé]n puede|d[ií]as|meses",
    "r1-23": r"sentencia|efectos|cosa juzgada|vinculant|publicaci[oó]n|bolet[ií]n|voto particular|nulidad",
    "r1-24": r"ordinari|tres quintos|referendo|refer[eé]ndum|diez por ciento|disoluci[oó]n|167",
    "r1-25": r"agravad|dos tercios|preliminar|secci[oó]n 1|168|disoluci[oó]n|principio",
    "r1-26": r"iniciativa|l[ií]mite|166|169|guerra|alarma|excepci[oó]n|sitio|reforma de",
}


def leer():
    t = open(RUTA, encoding="utf-8").read()
    return {n: json.loads(re.search(r"window\.%s = (.*);\n" % n, t).group(1)) for n in ("APUNTES", "ESQUEMAS", "ESQ_PREG")}


def preguntas():
    q = {}
    for i in range(1, 7):
        t = open(os.path.join(RAIZ, "data", "tema%d.js" % i), encoding="utf-8").read()
        for m in re.finditer(r"window\.BANCO\.push\((.*)\);", t):
            for p in json.loads(m.group(1))["preguntas"]:
                q[p["id"]] = p
    return q


def rango(a):
    s = set()
    for parte in a.split(","):
        if "-" in parte:
            x, y = parte.split("-"); s |= set(range(int(x), int(y) + 1))
        elif parte:
            s.add(int(parte))
    return s


def articulos(p):
    s = set()
    for m in re.finditer(r"Art[ií]culos?\s+([\d ,y]+)(?!\s*LOTC)", p.get("precepto", "")):
        s |= {int(n) for n in re.findall(r"\d+", m.group(1))}
    return s if "LOTC" not in p.get("precepto", "") and "LO 3/1981" not in p.get("precepto", "") else set()


def main():
    d = leer(); Q = preguntas()
    cubre = {k: rango(v["a"]) for k, v in d["ESQUEMAS"].items() if k.startswith("r1-")}
    nuevo, total = {}, 0
    for qid, viejos in d["ESQ_PREG"].items():
        viejos = [v for v in viejos if not v.startswith("r1-")]
        cand = []
        for v in viejos:
            cand += [c for c in VIEJO.get(v, []) if c not in cand]
        p = Q.get(qid)
        if p and cand:
            a = articulos(p)
            f = [c for c in cand if cubre[c] & a] if a else []
            if f:
                cand = f
            elif not a:  # LOTC y Defensor: se afina por el enunciado y la respuesta correcta
                texto = (p["enunciado"] + " " + p["opciones"][p["correcta"]]).lower()
                f = [c for c in cand if c in PALABRAS and re.search(PALABRAS[c], texto)]
                if f:
                    cand = f
        nuevo[qid] = cand + viejos
        total += bool(cand)
    d["ESQ_PREG"] = nuevo
    with open(RUTA, "w", encoding="utf-8") as f:
        for k in ("APUNTES", "ESQUEMAS", "ESQ_PREG"):
            f.write("window.%s = %s;\n" % (k, json.dumps(d[k], ensure_ascii=False)))
    print(total, "preguntas enlazadas con la clase de repaso,", len(nuevo), "con apuntes en total")


main()
