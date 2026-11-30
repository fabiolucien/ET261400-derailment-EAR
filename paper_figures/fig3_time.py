"""Figura 3 do artigo (v16): teste no tempo. (a) mapa da classe muito alta calibrada em 2011-2020 e km descarrilados em 2021-2025
(desenho do slide 7: malha em cor própria, EFC pelo eixo da ANTT); (b) curvas de taxa de predição; (c) AUC nas 185 conferências, por desenho.
Mesmos dados dos notebooks 22 e 21 (prep_fig3.py executa o código publicado)."""
import os, pickle, numpy as np, matplotlib
AQUI = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(AQUI, "estilo.py")).read())
import matplotlib.pyplot as plt, matplotlib.patheffects as pe
from matplotlib.collections import PolyCollection, LineCollection
from matplotlib.lines import Line2D
D = pickle.load(open(os.path.join(AQUI, "fig3_dados.pkl"), "rb"))
X, Y, ok, top, y, N = D["X"], D["Y"], D["ok"], D["top"], D["y"], D["N"]
W_IN, H_IN = 8.4, 6.2
fig = plt.figure(figsize=(W_IN, H_IN), dpi=300)
a = fig.add_axes([0.0, 0.012, 0.585, 0.925])
a.add_collection(PolyCollection(D["uf"], facecolors=UF_FACE, edgecolors=UF_EDGE, linewidths=0.7, zorder=0))
a.add_collection(LineCollection(D["outras"], colors=OUTRAS, linewidths=0.55, linestyles=(0, (2, 1.5)), zorder=1))
a.add_collection(LineCollection(D["efc"], colors=REDE, linewidths=1.0, zorder=2, capstyle="round"))
a.add_collection(LineCollection(D["rede"], colors=REDE, linewidths=1.0, zorder=2, capstyle="round"))
a.add_collection(LineCollection(D["rede_top"], colors=TEAL, linewidths=2.3, zorder=3, capstyle="round")); a.scatter(X[ok & top], Y[ok & top], s=1.8, color=TEAL, linewidths=0, zorder=3)
m1 = ok & (y == 1) & ~top; m2 = ok & (y == 1) & top
a.scatter(X[m1], Y[m1], s=11, facecolors="white", edgecolors=CLAY, linewidths=0.8, zorder=4)
a.scatter(X[m2], Y[m2], s=15, color=CLAY, edgecolors="white", linewidths=0.4, zorder=5)
POS = {"FTL": (0, 6e4), "FNSTN": (-2.1e5, -4e4), "RMN": (-1.4e5, 0), "RMC": (0, 8e4), "FCA": (1.3e5, 4e4), "EFVM": (1.5e5, 0), "MRS": (1.2e5, -5e4), "RMP": (-1.2e5, 3e4), "RMO": (-1.3e5, 7e4), "RMS": (-1.3e5, -4e4), "EFPO": (-1.6e5, 0), "FTC": (1.2e5, -3e4)}
rot = dict(fontsize=8.2, color=INK, ha="center", va="center", fontweight="bold", zorder=8, path_effects=[pe.withStroke(linewidth=2.4, foreground="white")])
for f, (mx, my) in D["rot"].items():
    dx, dy = POS.get(f, (0, 6e4)); a.text(mx + dx, my + dy, f, **rot)
E_ = np.vstack(D["efc"]); a.text(float(np.median(E_[:, 0])) - 0.3e5, float(np.median(E_[:, 1])) + 1.0e5, "EFC", **rot)
x0, x1 = np.nanmin(X), np.nanmax(X); y0, y1 = np.nanmin(Y), np.nanmax(Y); a.set_xlim(x0 - 6.5e5, x1 + 2.0e5); a.set_ylim(y0 - 1.6e5, y1 + 1.2e5); a.set_aspect("equal"); a.axis("off")
H_ = [Line2D([], [], color=REDE, lw=1.3, label="Network in operation (18,618 km positioned;\nEFC drawn from the ANTT axis)"), Line2D([], [], color=OUTRAS, lw=0.9, ls=(0, (2, 1.5)), label="Other federal lines (ANTT axis)"),
      Line2D([], [], color=TEAL, lw=2.6, label="Top class (20% of track length)"), Line2D([], [], marker="o", ls="", mfc=CLAY, mec="white", mew=0.4, ms=5.4, label=f"Derailed km inside the class ({int(m2.sum())})"),
      Line2D([], [], marker="o", ls="", mfc="white", mec=CLAY, mew=0.9, ms=4.8, label=f"Derailed km outside the class ({int(m1.sum())})")]
a.legend(handles=H_, loc="upper left", bbox_to_anchor=(0.0, 0.775), frameon=True, facecolor="white", edgecolor="none", framealpha=0.94, fontsize=8.0, handlelength=1.8, labelspacing=0.55, borderpad=0.5)
fig.text(0.012, 0.978, "(a) Top class and kilometres derailed in 2021–2025", fontsize=11.5, color=INK, fontweight="bold", ha="left", va="top")
sx, sy = x1 - 5.4e5, y0 - 1.0e5; a.plot([sx, sx + 5e5], [sy, sy], color=INK, lw=1.3, solid_capstyle="butt"); a.text(sx + 2.5e5, sy + 3.5e4, "500 km", ha="center", va="bottom", fontsize=8.2, color=INK)
xn, yn = x0 - 5.6e5, y0 + 0.6e5; a.annotate("", xy=(xn, yn + 1.6e5), xytext=(xn, yn), arrowprops=dict(arrowstyle="-|>,head_width=0.3,head_length=0.6", color=INK, lw=1.1)); a.text(xn, yn + 1.75e5, "N", ha="center", va="bottom", fontsize=9.5, fontweight="bold", color=INK)
a.text(x0 - 6.4e5, y0 - 1.55e5, "Polyconic projection, SIRGAS 2000.\nBoundaries and lines: ANTT geodata", ha="left", va="bottom", fontsize=7.4, color=MUTE, linespacing=1.2)
# (b) curvas de taxa de predição
b = fig.add_axes([0.672, 0.560, 0.318, 0.375])
ROT = {"Expert rule (bands)": "Rule (FICO bands)", "Network-rate dummy": "Network-rate dummy", "Calibrated (track attributes)": "Logistic score", "Calibrated + accident history": "Logistic + history"}
COR = {"Expert rule (bands)": INK, "Network-rate dummy": GOLD, "Calibrated (track attributes)": TEAL, "Calibrated + accident history": CLAY}
LS = {"Expert rule (bands)": (0, (4, 2)), "Network-rate dummy": (0, (1, 1.5)), "Calibrated (track attributes)": "-", "Calibrated + accident history": "-"}
for m in COR:
    x_, y_ = D["curvas"][m]; b.plot(100 * x_, 100 * y_, linestyle=LS[m], color=COR[m], lw=1.8, label=f"{ROT[m]}, {D['auc'][m]:.2f}")
xc, yc = D["curvas"]["Calibrated (track attributes)"]; b.fill_between(100 * xc, 100 * xc, 100 * yc, color=TEAL, alpha=0.10, linewidth=0)
for m, dx, dy in (("Calibrated + accident history", -30, 5), ("Calibrated (track attributes)", 9, -15), ("Expert rule (bands)", 8, -12)):
    v = 100 * D["topo"][m]; b.plot(20, v, "o", ms=6, color=COR[m], mec="white", mew=1.0, zorder=5)
    b.annotate(f"{v:.0f}%", (20, v), xytext=(dx, dy), textcoords="offset points", fontsize=9.2, color=INK, fontweight="bold", path_effects=[pe.withStroke(linewidth=2.6, foreground="white")], zorder=6)
b.plot([0, 100], [0, 100], color=MUTE, lw=0.8); b.axvline(20, color="#B8BEC6", lw=1.0); b.text(22, 97, "top class", fontsize=8.8, color=MUTE, ha="left", va="top")
b.set_xlim(0, 100); b.set_ylim(0, 100); b.grid(color=GRID, lw=0.6); b.set_axisbelow(True); b.tick_params(labelsize=9.4)
b.set_xlabel("Track length, highest score first (%)", fontsize=9.8, color=INK, labelpad=3); b.set_ylabel("Derailed km of 2021–2025 covered (%)", fontsize=9.8, color=INK, labelpad=3)
b.legend(frameon=True, facecolor="white", edgecolor="none", framealpha=0.9, fontsize=8.4, loc="lower right", handlelength=2.0, labelspacing=0.3, borderpad=0.25, borderaxespad=0.35, title="Score, AUC on 2021–2025", title_fontsize=8.4, alignment="left")
b.set_title("(b) Prediction-rate curves", loc="left", fontsize=11.5, color=INK, pad=7, fontweight="bold")
# (c) as 185 conferências no tempo, por desenho
c = fig.add_axes([0.775, 0.085, 0.215, 0.305])
G = D["desenhos"]
DES = [("D1 origem móvel, janela expansiva", "Rolling origin, expanding"), ("D2 origem móvel, janela fixa", "Rolling origin, fixed window"), ("D3 espelho para trás", "Backward mirror"),
       ("D4 validação cruzada em blocos", "Blocked cross-validation"), ("D5 um ano de fora, com lacuna", "Leave-one-year-out")]
MET = [("Regra do EAR por faixas", INK, "D", 0.26), ("Dummy: taxa da malha", GOLD, "s", 0.09), ("EAR calibrado (atributos da via)", TEAL, "o", -0.09), ("EAR calibrado + histórico de acidentes", CLAY, "o", -0.27)]
tot = 0
for i, (chave, nome) in enumerate(DES):
    g = G[G.desenho == chave].set_index("metodo"); n = int(g.loc["Regra do EAR por faixas", "count"]); tot += n
    for met, cor, mk, off in MET:
        if met not in g.index: continue
        yy = -i + off; c.plot([g.loc[met, "min"], g.loc[met, "max"]], [yy, yy], color=cor, lw=1.6, alpha=0.55, solid_capstyle="round", zorder=2)
        c.plot(g.loc[met, "mean"], yy, mk, ms=4.6 if mk != "o" else 5.2, color=cor, mec="white", mew=0.7, zorder=3)
    c.text(0.492, -i, f"{nome} ({n})", ha="right", va="center", fontsize=8.8, color=INK, clip_on=False)
assert tot == 185
c.axvline(0.5, color=MUTE, lw=0.8); c.set_xlim(0.5, 0.86); c.set_ylim(-4.55, 0.55); c.set_yticks([]); c.set_xticks([0.5, 0.6, 0.7, 0.8]); c.tick_params(labelsize=9.4)
c.grid(axis="x", color=GRID, lw=0.6); c.set_axisbelow(True); c.spines["left"].set_visible(False)
c.set_xlabel("AUC: mean (marker) and range (line)", fontsize=9.8, color=INK, labelpad=3, x=0.2)
fig.text(0.598, 0.418, "(c) AUC in 185 temporal evaluations, by design", fontsize=11.5, color=INK, fontweight="bold", ha="left", va="baseline")
out = os.environ.get("SAIDA_FIG", os.path.join(AQUI, "fig3_time.png"))
fig.savefig(out, dpi=300, facecolor="white"); print("ok", out, "| dentro", int(m2.sum()), "fora", int(m1.sum()))
