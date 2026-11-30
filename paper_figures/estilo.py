"""Estilo comum das figuras do artigo (v16): fonte Times (TeX Gyre Termes, a mesma família do corpo do texto) e a paleta dos slides."""
import os, matplotlib
matplotlib.use("Agg")
import matplotlib.font_manager as fm
_DIRS = ("/usr/share/texmf/fonts/opentype/public/tex-gyre", os.path.join(os.environ.get("ET261400_BASE", "."), "data/fonts"))
for _f in ("texgyretermes-regular.otf", "texgyretermes-bold.otf", "texgyretermes-italic.otf", "texgyretermes-bolditalic.otf"):
    for _d in _DIRS:
        if os.path.exists(f"{_d}/{_f}"): fm.fontManager.addfont(f"{_d}/{_f}"); break
_nomes = {f.name for f in fm.fontManager.ttflist}
FONTE = next((n for n in ("TeX Gyre Termes", "Liberation Serif", "Times New Roman", "DejaVu Serif") if n in _nomes), "serif")
matplotlib.rcParams.update({"font.family": FONTE, "mathtext.fontset": "stix", "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#7A8089",
                            "axes.linewidth": 0.7, "xtick.color": "#16191C", "ytick.color": "#16191C", "pdf.fonttype": 42})
INK, MUTE, FAINT, GRID, TEAL, CLAY, GOLD = "#16191C", "#5A606A", "#C9CCD1", "#E6E8EB", "#1F8A7E", "#BD4B2C", "#B07A16"
REDE, OUTRAS, UF_FACE, UF_EDGE = "#3D5878", "#9AA7B6", "#ECEEF1", "#FFFFFF"
CLARO = {4: "#EBA59C", 3: "#F5C493", 2: "#F8E39A", 1: "#A9D8AF", 0: "#FFFFFF"}     # VH, H, M, L, fora das faixas (as cores do slide 6)
