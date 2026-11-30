"""Lê as células de código dos notebooks publicados (sem copiar o código), para os scripts das figuras do artigo."""
import json, os, gzip, shutil
RAIZ = os.environ.get("ET261400_BASE") or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
os.environ["ET261400_BASE"] = RAIZ
_m = os.path.join(RAIZ, "data", "processed", "11_celulas_1km.csv")
if not os.path.exists(_m) and os.path.exists(_m + ".gz"):          # no GitHub a matriz está compactada
    with gzip.open(_m + ".gz", "rb") as a, open(_m, "wb") as b: shutil.copyfileobj(a, b)
def celulas(nome, de, ate):
    c = [''.join(x["source"]) for x in json.load(open(os.path.join(RAIZ, "notebooks", nome + ".ipynb"), encoding="utf-8"))["cells"] if x["cell_type"] == "code"]
    return "\n\n".join(c[de:ate])
