"""Dados da figura do teste no tempo (artigo v16): executa o código publicado do notebook 22 (calibra 2011-2020, confere 2021-2025)
e resume as 185 conferências do notebook 21 por desenho. Guarda só o que a figura usa."""
import os, re, pickle, json, time, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
t0 = time.time()
import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _notebook import celulas, RAIZ
exec(celulas("22_artigo_tabelas_figuras", 0, 1))
import tempfile; TAB = tempfile.mkdtemp()       # as tabelas publicadas não são regravadas
def exportar_registros(*a, **k): pass
def display(x): pass
exec(celulas("22_artigo_tabelas_figuras", 1, 2))
from pyproj import Transformer
P = pd.read_csv(f"{PROC}/13_celulas_posicao.csv").set_index("cel_id").loc[C["cel_id"].values]; lon, lat = P["lon"].values, P["lat"].values; ok = np.isfinite(lon)
assert int(ok.sum()) == 18618
s = S["Calibrated (track attributes)"]; _, _, o = curva(s); top = np.zeros(N, bool); top[o[(np.cumsum(LN[o]) / LN.sum()) <= 0.20]] = True
TRF = Transformer.from_crs("EPSG:4674", "+proj=poly +lat_0=0 +lon_0=-54 +ellps=GRS80 +units=m +no_defs", always_xy=True)
X, Y = np.full(N, np.nan), np.full(N, np.nan); X[ok], Y[ok] = TRF.transform(lon[ok], lat[ok])
def proj(coords): xx, yy = TRF.transform(*np.asarray(coords, float).T); return np.column_stack([xx, yy])
UFG = json.load(open(f"{PROC}/antt_uf2026.geojson"))["features"]; LIG = json.load(open(f"{PROC}/antt_linhas2026.geojson"))["features"]
EFC_COD = 3
_e = np.vstack([np.asarray(l, float) for f in LIG if f["properties"]["ferrovia"] == EFC_COD for l in f["geometry"]["coordinates"]])
assert -50.5 < _e[:, 0].min() < -50.0 and -44.6 < _e[:, 0].max() < -44.0 and -6.7 < _e[:, 1].min() < -6.0, "o código 3 não é a EFC"
def trechos(mask):
    segs = []; D = pd.DataFrame({"f": C["ferrovia"].values, "l": C["linha"].values, "km": C["km_a"].values, "x": X, "y": Y, "m": mask})[ok]
    for _, g in D.sort_values(["f", "l", "km"]).groupby(["f", "l"], sort=False):
        x, y_, m = g["x"].values, g["y"].values, g["m"].values
        for i in range(len(g) - 1):
            if m[i] and m[i + 1] and np.hypot(x[i + 1] - x[i], y_[i + 1] - y_[i]) < 3000: segs.append([(x[i], y_[i]), (x[i + 1], y_[i + 1])])
    return segs
T1i = T1.set_index("metodo")
curvas = {m: tuple(np.asarray(v) for v in curva(S[m])[:2]) for m in ("Expert rule (bands)", "Network-rate dummy", "Calibrated (track attributes)", "Calibrated + accident history")}
rot = {}
for f in pd.unique(C["ferrovia"]):
    i = ok & (C["ferrovia"].values == f)
    if i.sum() >= 0.3 * (C["ferrovia"].values == f).sum(): rot[f] = (float(np.median(X[i])), float(np.median(Y[i])))
# 185 conferências do notebook 21, por desenho
V = pd.read_csv(os.path.join(RAIZ, "results/tables/21_validacao_temporal_por_avaliacao.csv"))
assert len(V[V.metodo == "Regra do EAR por faixas"]) == 185
G = V.groupby(["desenho", "metodo"])["auc"].agg(["count", "mean", "min", "max"]).reset_index()
d = dict(X=X, Y=Y, ok=ok, top=top, y=np.asarray(y), N=int(N),
         uf=[proj(r) for f in UFG for r in f["geometry"]["coordinates"] if len(r) > 3],
         outras=[proj(l) for f in LIG if f["properties"]["ferrovia"] != EFC_COD for l in f["geometry"]["coordinates"]],
         efc=[proj(l) for f in LIG if f["properties"]["ferrovia"] == EFC_COD for l in f["geometry"]["coordinates"]],
         rede=trechos(np.ones(N, bool)), rede_top=trechos(top), rot=rot, curvas=curvas,
         auc={m: float(T1i.loc[m, "auc"]) for m in curvas}, topo={m: float(T1i.loc[m, "classe_muito_alta"]) for m in curvas}, desenhos=G,
         efc_pos=int((ok & (C["ferrovia"].values == "EFC")).sum()), efc_n=int((C["ferrovia"].values == "EFC").sum()), efc_hit=int(np.asarray(y)[C["ferrovia"].values == "EFC"].sum()))
pickle.dump(d, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "fig3_dados.pkl"), "wb"))
m1 = ok & (y == 1) & ~top; m2 = ok & (y == 1) & top
print("ok", round(time.time() - t0), "s | km 2021-2025:", int(np.asarray(y).sum()), "| com posição:", int((ok & (y == 1)).sum()), "| dentro", int(m2.sum()), "fora", int(m1.sum()))
print("AUC:", {k: round(v, 4) for k, v in d["auc"].items()}); print("classe muito alta:", {k: round(v, 4) for k, v in d["topo"].items()})
print("EFC: células", d["efc_n"], "posicionadas", d["efc_pos"], "km atingidos 2021-2025", d["efc_hit"]); print(G.round(4).to_string())
