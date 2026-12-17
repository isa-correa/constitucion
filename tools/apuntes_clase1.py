"""Añade a la web los 30 esquemas de la clase de repaso nº 1 (carpeta CE_Apuntes) como un bloque nuevo de Apuntes.
No toca los 40 esquemas que ya había ni las preguntas: lee data/esquemas.js, quita lo de una pasada anterior y añade lo nuevo.
Uso: python3 tools/apuntes_clase1.py [carpeta con los PDF por bloques]   (hace falta PyMuPDF y Pillow)."""
import json, os, re, sys, glob
import fitz
from PIL import Image

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FUENTE = sys.argv[1] if len(sys.argv) > 1 else "/Users/isabel.correaurda/Downloads/CE_Apuntes/2_Apuntes_por_bloques"
ANCHO = 2400
BLOQUE_ID = "07"

# número de hoja -> (título, artículos que cubre)
H = {
    1: ("Mapa de la Constitución", ""), 2: ("Los señuelos que más se repiten", ""),
    3: ("Artículos 1 a 9 de un vistazo", "1-9"), 4: ("Tres listas que se confunden", "1,9"),
    5: ("Estructura del título I", "10-55"), 6: ("Españoles y extranjeros", "11-13"),
    7: ("Sección 1.ª: derechos fundamentales", "15-29"), 8: ("El art. 53 en un embudo", "53"),
    9: ("La suspensión de los derechos", "55"), 10: ("Los tres estados, art. 116", "116"),
    11: ("Sección 2.ª y principios rectores", "30-52"), 12: ("Defensor del Pueblo: la elección", "54"),
    13: ("Defensor del Pueblo: qué hace y qué no", "54"),
    14: ("La sucesión en la Corona", "57,58"), 15: ("Regencia frente a tutela", "59,60"),
    16: ("Las funciones del Rey", "62,63"), 17: ("El refrendo", "56,61,64,65"),
    18: ("Los 12 magistrados", "159"), 19: ("El mandato y las incompatibilidades", "159,160"),
    20: ("Pleno, Salas y Secciones", "159-165"), 21: ("¿Qué proceso uso ante el Tribunal?", "161-165"),
    22: ("Plazos y legitimados", "161-165"), 23: ("Las sentencias del Tribunal", "164"),
    24: ("Vía ordinaria y vía agravada", "166-169"), 25: ("¿Por qué vía se reforma?", "168"),
    26: ("Iniciativa, límite y reformas", "166,169"), 27: ("Cifras y mayorías", ""),
    28: ("Qué le pasa a cada artículo del título I", "10-55"), 29: ("El Tribunal frente al Defensor", "54,159-165"),
    30: ("Trampas de test del bloque I", ""),
}
GRUPOS = [("Para empezar", range(1, 3)), ("Preámbulo y título preliminar", range(3, 5)),
          ("Título I: derechos y deberes", range(5, 14)), ("La Corona", range(14, 18)),
          ("Tribunal Constitucional", range(18, 24)), ("Reforma constitucional", range(24, 27)),
          ("Cierre y repaso", range(27, 31))]


def cargar():
    t = open(os.path.join(RAIZ, "data", "esquemas.js"), encoding="utf-8").read()
    out = {}
    for nombre in ("APUNTES", "ESQUEMAS", "ESQ_PREG"):
        m = re.search(r"window\.%s = (.*);\n" % nombre, t)
        out[nombre] = json.loads(m.group(1))
    return out


def main():
    d = cargar()
    d["APUNTES"] = [b for b in d["APUNTES"] if b["id"] != BLOQUE_ID]
    d["ESQUEMAS"] = {k: v for k, v in d["ESQUEMAS"].items() if not k.startswith("r1-")}
    pdfs = {int(os.path.basename(p)[:2]): p for p in glob.glob(os.path.join(FUENTE, "*", "*.pdf"))}
    assert set(pdfs) == set(H), set(pdfs) ^ set(H)
    salida = os.path.join(RAIZ, "img", "esquemas")
    for n, (titulo, arts) in H.items():
        eid = "r1-%02d" % n
        pag = fitz.open(pdfs[n])[0]
        pix = pag.get_pixmap(matrix=fitz.Matrix(ANCHO / pag.rect.width, ANCHO / pag.rect.width))
        img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
        img.save(os.path.join(salida, eid + "-1.webp"), "WEBP", quality=86, method=6)
        d["ESQUEMAS"][eid] = {"titulo": titulo, "paginas": [{"src": "img/esquemas/%s-1.webp" % eid, "w": img.width, "h": img.height}], "a": arts}
    d["APUNTES"].insert(0, {"id": BLOQUE_ID, "nombre": "Clase de repaso nº 1 · Constitución, Bloque I",
                         "desc": "Los esquemas de la clase: título preliminar, derechos, Corona, Tribunal Constitucional, Defensor del Pueblo y reforma, con las trampas de test.",
                         "grupos": [{"nombre": g, "ids": ["r1-%02d" % i for i in r]} for g, r in GRUPOS]})
    with open(os.path.join(RAIZ, "data", "esquemas.js"), "w", encoding="utf-8") as f:
        for k in ("APUNTES", "ESQUEMAS", "ESQ_PREG"):
            f.write("window.%s = %s;\n" % (k, json.dumps(d[k], ensure_ascii=False)))
    print(len(d["ESQUEMAS"]), "esquemas en total")


main()
