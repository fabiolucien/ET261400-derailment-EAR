"""Figura 2 do artigo (v16): risco relativo por distância ao pátio e por raio, e bloco descarrilado nos EUA.
Mesmos dados do notebook 27 (prep_fig2.py executa as células publicadas); desenho no estilo do slide 6, rótulos em inglês, fonte Times."""
import os, pickle, numpy as np, matplotlib
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "estilo.py")).read())
import matplotlib.pyplot as plt
D = pickle.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "fig2_dados.pkl"), "rb"))
NOME = {4: "VH", 3: "H", 2: "M", 1: "L", 0: "–"}
W_IN, H_IN = 8.4, 4.55
def painel_rr(a, P_, lab, ref, faixas, n_niveis, titulo, xl, ylab=None, fx=9.6, rotulos=True):
    x = np.arange(len(P_)); rr = P_["rr_dentro_malhas"].values; lo = P_["ic_inf"].values; hi = P_["ic_sup"].values
    a.axhline(1.0, color=MUTE, lw=0.9, ls=(0, (4, 3)), zorder=1)
    for i in x:
        if i == ref: a.plot(i, 1.0, "o", ms=7, mfc="white", mec=MUTE, mew=1.2, zorder=4); continue
        a.plot([i, i], [lo[i], hi[i]], color=TEAL, lw=1.8, solid_capstyle="butt", zorder=3); a.plot(i, rr[i], "o", ms=7, color=TEAL, mec="white", mew=1.0, zorder=4)
    a.set_xticks(x); a.set_xticklabels(lab, fontsize=fx, color=INK, linespacing=0.95); a.set_xlim(-0.6, len(P_) - 0.4); a.set_ylim(0, 2.6)
    a.grid(axis="y", color=GRID, lw=0.7); a.set_axisbelow(True); a.tick_params(axis="y", labelsize=10); a.tick_params(axis="x", length=0, pad=3)
    a.set_title(titulo, loc="left", fontsize=12, color=INK, fontweight="bold", pad=7); a.set_xlabel(xl, fontsize=10.5, color=INK, labelpad=3)
    if ylab: a.set_ylabel(ylab, fontsize=10.5, color=INK, labelpad=5)
    h_in = a.get_position().height * H_IN; tr = matplotlib.transforms.blended_transform_factory(a.transData, a.transAxes)
    for j, (nome, cl) in enumerate(zip(("FICO", "FNS", "This study"), faixas)):
        yy = -(0.80 + 0.25 * j) / h_in; hh = 0.205 / h_in
        if rotulos: a.text(-0.72, yy, nome, ha="right", va="center", fontsize=9.6, color=INK, fontweight="bold" if j == 2 else "normal", clip_on=False, transform=tr)
        for i in x:
            v = cl[i] if n_niveis == 4 else cl[i] + 1
            a.add_patch(plt.Rectangle((i - 0.45, yy - hh / 2), 0.9, hh, facecolor=CLARO[v], edgecolor=FAINT if v == 0 else "white", lw=0.7, clip_on=False, zorder=2, transform=tr))
            a.text(i, yy - 0.004, NOME[v], ha="center", va="center", fontsize=9.2, color=INK if v else MUTE, fontweight="bold" if v else "normal", clip_on=False, zorder=3, transform=tr)
fig = plt.figure(figsize=(W_IN, H_IN), dpi=300)
B_AB, T_AB = 1.98 / H_IN, 1 - 0.34 / H_IN
B_C, T_C = 1.98 / H_IN, 1 - 0.90 / H_IN
XA, WA, XB, WB, XC, WC = 1.02, 2.62, 3.80, 2.54, 6.96, 1.32
a = fig.add_axes([XA / W_IN, B_AB, WA / W_IN, T_AB - B_AB]); b = fig.add_axes([XB / W_IN, B_AB, WB / W_IN, T_AB - B_AB]); c = fig.add_axes([XC / W_IN, B_C, WC / W_IN, T_C - B_C])
lp = ["Yard\ncell", "0.25–\n1", "1–\n1.5", "1.5–\n2", "2–\n3", "3–\n5", "5–20\nref.", ">20"]
lr = ["<300", "300–\n400", "400–\n500", "500–\n800", "800–\n1200", "1200–\n2300", ">2300\nref."]
painel_rr(a, D["PP"], lp, D["REF_P"], D["fp"], 4, "(a) Distance to the nearest yard", "Distance class (km)", "Relative risk within networks", fx=9.4, rotulos=True)
painel_rr(b, D["PR"], lr, D["REF_R"], D["fr"], 3, "(b) Minimum curve radius", "Radius class (m)", fx=8.9, rotulos=False)
b.tick_params(axis="y", labelleft=False, length=0)
for v, cor, nome in [(D["fra_all"], INK, "All track causes (n = {n})"), (D["fra_sw"], TEAL, "Turnouts and switches (n = {n})")]:
    c.step(np.concatenate([[0], v]), np.linspace(0, 100, len(v) + 1), where="post", color=cor, lw=1.6, label=nome.format(n=f"{len(v):,}"))
hc_in = (T_C - B_C) * H_IN
for lim, cor, off, nome in [(D["FICO_P"], CLAY, 0.15, "FICO"), (D["FNS_P"], GOLD, 0.36, "FNS")]:
    yy = 100 * (1 + off / hc_in); dy = 100 * 0.065 / hc_in
    c.plot([0, 1800], [yy, yy], color=FAINT, lw=0.7, clip_on=False)
    for v in lim:
        if v <= 1800: c.plot([v, v], [yy - dy, yy + dy], color=cor, lw=1.9, clip_on=False, solid_capstyle="butt")
    c.text(-90, yy, nome, fontsize=9.2, color=cor, va="center", ha="right", clip_on=False, fontweight="bold")
c.set_xlim(0, 1800); c.set_ylim(0, 100); c.set_xticks([0, 500, 1000, 1500]); c.set_xticklabels(["0", "500", "1,000", "1,500"]); c.tick_params(labelsize=10)
c.grid(color=GRID, lw=0.7); c.set_axisbelow(True); c.set_xlabel("Metres (1,690 m design train)", fontsize=10, color=INK, labelpad=3, x=0.36); c.set_ylabel("Derailments (%)", fontsize=10.5, color=INK, labelpad=2)
fig.text((XC - 0.58) / W_IN, T_AB + 7 / 72 / H_IN, "(c) Derailed block (US)", fontsize=12, color=INK, fontweight="bold", ha="left", va="baseline")
h_, l_ = c.get_legend_handles_labels()
fig.legend(h_, l_, frameon=False, fontsize=9.2, loc="upper right", bbox_to_anchor=(1 - 0.06 / W_IN, 1.30 / H_IN), handlelength=1.4, labelspacing=0.4, borderpad=0.0, handletextpad=0.5)
# faixa da legenda das classes, separada por um fio
fig.lines.append(plt.Line2D([0.12 / W_IN, 1 - 0.10 / W_IN], [0.50 / H_IN, 0.50 / H_IN], transform=fig.transFigure, color=FAINT, lw=0.7))
yL = 0.25 / H_IN; xx = 0.12 / W_IN
fig.text(xx, yL, "EAR class", fontsize=10, color=INK, fontweight="bold", ha="left", va="center"); xx += 0.86 / W_IN
for v, t, larg in [(4, "very high", 1.18), (3, "high", 0.86), (2, "moderate", 1.16), (1, "low", 0.80), (0, "outside the bands", 1.5)]:
    fig.patches.append(plt.Rectangle((xx, yL - 0.10 / H_IN), 0.36 / W_IN, 0.20 / H_IN, transform=fig.transFigure, facecolor=CLARO[v], edgecolor=FAINT if v == 0 else "none", lw=0.7))
    fig.text(xx + 0.18 / W_IN, yL - 0.004, NOME[v], fontsize=9.2, fontweight="bold" if v else "normal", color=INK if v else MUTE, ha="center", va="center")
    fig.text(xx + 0.43 / W_IN, yL, t, fontsize=10, color=INK, ha="left", va="center"); xx += larg / W_IN
fig.text(1 - 0.10 / W_IN, yL, "Bars: 95% CI.  ref.: reference class", fontsize=9.4, color=MUTE, ha="right", va="center")
out = os.environ.get("SAIDA_FIG", os.path.join(os.path.dirname(os.path.abspath(__file__)), "fig2_bands.png"))
fig.savefig(out, dpi=300, facecolor="white"); print("ok", out, FONTE)
