"""Figura 1 do artigo (v16): ilustração 3D (fora de escala) dos elementos que o EAR pontua e do desfecho estudado.
Usa a cena já renderizada para os slides (apresentacao/capa3d/diorama_capa.png, gerada por diorama.py) e acrescenta rótulos em inglês."""
import os, json, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(AQUI, "estilo.py")).read())
import matplotlib.pyplot as plt, matplotlib.patheffects as pe
from PIL import Image
D3 = os.environ.get("CENA3D", os.path.join(AQUI, "cena_3d") + os.sep)
im = Image.open(D3 + "diorama_capa.png"); P = json.load(open(D3 + "diorama_capa_pts.json"))
al = np.array(im)[..., 3]; ys, xs = np.where(al > 8); x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
cap = im.crop((x0, y0, x1, y1)); bg = Image.new("RGBA", cap.size, (255, 255, 255, 255)); bg.alpha_composite(cap)
PADX, PADT, PADB = 40, 60, 40
PADR = 420
arr = np.pad(np.array(bg.convert("RGB")), ((PADT, PADB), (PADX, PADR), (0, 0)), constant_values=255); H, W = arr.shape[:2]
fig = plt.figure(figsize=(W / 300, H / 300), dpi=300); ax = fig.add_axes([0, 0, 1, 1]); ax.imshow(arr); ax.set_xlim(0, W); ax.set_ylim(H, 0); ax.axis("off")
def pt(k): return P[str(k)][0] - x0 + PADX, P[str(k)][1] - y0 + PADT
def rotulo(k, tx, ty, titulo, sub, cor, ha="left"):
    px, py = pt(k) if not isinstance(k, tuple) else k
    ax.plot([px, tx], [py, ty], color=cor, lw=1.6, solid_capstyle="round", zorder=5)
    ax.scatter([px], [py], s=46, color=cor, edgecolors="white", linewidths=1.1, zorder=6)
    hal = "left" if ha == "left" else "right"; dx = 14 if ha == "left" else -14
    st = [pe.withStroke(linewidth=3.2, foreground="white")]
    ax.text(tx + dx, ty - 6, titulo, fontsize=15.5, fontweight="bold", color=cor, ha=hal, va="bottom", zorder=7, path_effects=st)
    ax.text(tx + dx, ty + 12, sub, fontsize=13.5, color=INK, ha=hal, va="top", zorder=7, path_effects=st, linespacing=1.1)
print("pontos:", {k: tuple(round(v) for v in pt(k)) for k in (1, 2, 3, 4, 5)}, "| tamanho", W, H)
rotulo(1, 1240, 1490, "Curve", "scored by radius class", TEAL)
rotulo(2, 2560, 160, "Yard and turnout", "scored by distance bands", "#14324F")
rotulo(5, 2420, 1150, "Track-caused derailment", "the outcome checked,\nper 1 km cell", CLAY)
out = os.environ.get("SAIDA_FIG", os.path.join(AQUI, "fig1_3d.jpg"))
fig.savefig(out, dpi=300, facecolor="white", pil_kwargs={"quality": 92}); print("ok", out)
