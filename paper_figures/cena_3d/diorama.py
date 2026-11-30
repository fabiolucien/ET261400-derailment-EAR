"""Bloco-diagrama 3D (padrão das propostas: renderizador iso2 com sombra e oclusão) de uma ferrovia de carga em
linha singela com curva reversa, pátio com AMV e desvio, trem com um vagão descarrilado perto do AMV,
dormentes de madeira degradados e um trilho quebrado na via corrida. Ilustrativo, fora de escala no comprimento.
Uso: python3 diorama.py capa|slide"""
import os, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from iso3 import Scene, Camera, render, _n
from PIL import Image

MODO = sys.argv[1] if len(sys.argv) > 1 else "capa"
rng = np.random.default_rng(7)
S = Scene()
X0, X1, Y0, Y1 = 0.0, 112.0, 0.0, 36.0
G, ZB, ZS, ZR = 0.0, 0.56, 0.64, 0.81           # terreno, crista do lastro, topo do dormente, topo do trilho
BIT = 1.60
GRASS, BAL, SOIL1, SOIL2, SOIL3 = "#8DAE6E", "#9A9EA3", "#8A6A4C", "#7A5C42", "#5F4B3B"


# ---------- caminhos ----------
def caminho(p0, h0, segs, ds=0.3):
    """segs: ('L', comprimento) ou ('C', raio, ângulo em graus, +1 esquerda / -1 direita). Retorna pontos, rumos e s."""
    P, Hd = [np.array(p0, float)], [np.radians(h0)]
    for sg in segs:
        if sg[0] == 'L':
            n = max(1, int(round(sg[1] / ds)))
            for _ in range(n):
                h = Hd[-1]; P.append(P[-1] + sg[1] / n * np.array([np.cos(h), np.sin(h)])); Hd.append(h)
        else:
            R, ang, sd = sg[1], np.radians(sg[2]), sg[3]
            n = max(2, int(round(R * ang / ds)))
            for _ in range(n):
                h = Hd[-1]; dh = sd * ang / n
                hm = h + dh / 2; L = 2 * R * np.sin(ang / n / 2)
                P.append(P[-1] + L * np.array([np.cos(hm), np.sin(hm)])); Hd.append(h + dh)
    P = np.array(P); Hd = np.array(Hd); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    return P, Hd, s


def ate_x(P, Hd, s, xmax):
    k = P[:, 0] <= xmax + 1e-9
    return P[k], Hd[k], s[k]


def em(P, Hd, s, sq):
    i = np.clip(np.searchsorted(s, sq), 1, len(s) - 1); t = (sq - s[i - 1]) / max(s[i] - s[i - 1], 1e-9)
    return P[i - 1] + t * (P[i] - P[i - 1]), Hd[i - 1] + t * (Hd[i] - Hd[i - 1])


MAIN = ate_x(*caminho((0, 8.0), 0, [('L', 18), ('C', 32, 35, 1), ('C', 32, 35, -1), ('L', 90)]), X1)
XT = 62.0                                         # início do AMV
_d = caminho((XT, 0), 0, [('C', 50.0, 17.3, 1), ('C', 50.0, 17.3, -1), ('L', 60)])
YM = MAIN[0][-1, 1]
DESV = ate_x(_d[0] + np.array([0, YM]), _d[1], _d[2], X1)
OFF = 4.5


# ---------- primitivas orientadas ----------
def caixa_or(c2, h, z0, z1, L, W, cor, mat=0, roll=0.0, pitch=0.0, centro_z=None, obj=None):
    """Caixa de comprimento L (ao longo do rumo h) e largura W, de z0 a z1, centrada em c2; roll gira em torno do eixo longitudinal."""
    t = np.array([np.cos(h), np.sin(h), 0]); n = np.array([-np.sin(h), np.cos(h), 0]); z = np.array([0, 0, 1.0])
    cz = centro_z if centro_z is not None else (z0 + z1) / 2
    cr, sr = np.cos(roll), np.sin(roll)
    n2 = n * cr + z * sr; z2 = -n * sr + z * cr
    cp, sp = np.cos(pitch), np.sin(pitch)
    t2 = t * cp + z2 * sp; z3 = -t * sp + z2 * cp
    C = np.array([c2[0], c2[1], cz])
    def V(u, v, w): return C + u * t2 + v * n2 + (w - cz) * z3
    u0, u1, v0, v1 = -L / 2, L / 2, -W / 2, W / 2
    o = obj if obj else S.obj()
    F = [[V(u0, v0, z1), V(u1, v0, z1), V(u1, v1, z1), V(u0, v1, z1)], [V(u0, v0, z0), V(u0, v1, z0), V(u1, v1, z0), V(u1, v0, z0)],
         [V(u0, v0, z0), V(u1, v0, z0), V(u1, v0, z1), V(u0, v0, z1)], [V(u0, v1, z0), V(u0, v1, z1), V(u1, v1, z1), V(u1, v1, z0)],
         [V(u0, v0, z0), V(u0, v0, z1), V(u0, v1, z1), V(u0, v1, z0)], [V(u1, v0, z0), V(u1, v1, z0), V(u1, v1, z1), V(u1, v0, z1)]]
    for q in F: S.quad(q, cor, mat, o)
    return o


def lastro(Ptr, Hd, w_top=1.75, w_pe=2.7):
    perf = [(-w_pe, G + 0.01), (-w_top, ZB), (w_top, ZB), (w_pe, G + 0.01)]
    secs = []
    for p, h in zip(Ptr[::2], Hd[::2]):
        n = np.array([-np.sin(h), np.cos(h)])
        secs.append(np.array([[p[0] + v * n[0], p[1] + v * n[1], z] for v, z in perf]))
    o = S.obj()
    for a, b in zip(secs[:-1], secs[1:]):
        for i in range(3):
            S.quad([a[i], b[i], b[i + 1], a[i + 1]], BAL, 2, o)
    S.fan(list(secs[0]), BAL, 2, o)


def trilhos(Ptr, Hd, desde=0, quebra=None):
    o = S.obj()
    for lado in (-1, 1):
        off = lado * (BIT / 2 + 0.036)
        for i in range(desde, len(Ptr) - 1):
            a, b = Ptr[i], Ptr[i + 1]; h = 0.5 * (Hd[i] + Hd[i + 1])
            n = np.array([-np.sin(h), np.cos(h)])
            c = 0.5 * (a + b) + off * n; L = np.linalg.norm(b - a) + 0.01
            cor_a, cor_b = "#4A5056", "#D9DDE1"
            if quebra is not None and lado == quebra[0]:
                d = abs(0.5 * (a[0] + b[0]) - quebra[1])
                if d < 0.35: continue                                       # fenda do trilho quebrado
                if d < 1.4: cor_a = cor_b = "#D23B2B"
            caixa_or(c, h, ZS, ZS + 0.03, L, 0.15, "#3B4046", obj=o)        # patim
            caixa_or(c, h, ZS + 0.03, ZR - 0.05, L, 0.05, cor_a, obj=o)     # alma
            caixa_or(c, h, ZR - 0.05, ZR, L, 0.075, cor_b, 5, obj=o)        # boleto


def dormentes(Ptr, Hd, s, passo=0.62, ext=(-1.4, 1.4), cor="#6E5440", madeira=None, pular=None, estender=None):
    k = 0
    for sq in np.arange(0.35, s[-1] - 0.2, passo):
        p, h = em(Ptr, Hd, s, sq)
        if pular is not None and pular(p): continue
        v0, v1 = ext
        if estender is not None: v1 = max(v1, estender(p))
        n = np.array([-np.sin(h), np.cos(h)]); c = p + 0.5 * (v0 + v1) * n
        cc, hh, zz = cor, h, ZS
        if madeira is not None and madeira[0] <= p[0] <= madeira[1]:
            cc = ["#6E5440", "#5E4735", "#765B45"][k % 3]
            if k % 5 == 2: cc, hh, zz = "#3A2A1F", h + 0.10, ZS - 0.03            # dormente podre e torto
            k += 1
        caixa_or(c, hh, ZB - 0.04, zz, 0.26, v1 - v0, cc)


def roda_par(c2, h, zc, r=0.46, lado_w=BIT / 2 + 0.036, roll=0.0, dz=0.0):
    n = np.array([-np.sin(h), np.cos(h), 0])
    C = np.array([c2[0], c2[1], zc + dz])
    for sd in (-1, 1):
        q = C + sd * lado_w * n
        S.rod(q - 0.07 * n, q + 0.07 * n, r, "#2A2E33", n=12, smooth=True)
    S.rod(C - lado_w * n, C + lado_w * n, 0.08, "#2A2E33", n=6)


def vagao_hopper(c2, h, cor="#80868C", roll=0.0, dz=0.0, pitch=0.0):
    nerv, aro = {"#BD4B2C": ("#8C2F1E", "#7A2716")}.get(cor, ("#62676C", "#55595D"))
    zc = ZR + 0.46 + dz
    base = dict(roll=roll, pitch=pitch, centro_z=zc + 1.2)
    t = np.array([np.cos(h), np.sin(h)])
    for ut in (-5.3, 5.3):                                                   # truques
        ct = c2 + ut * t
        caixa_or(ct, h, zc - 0.25, zc + 0.30, 2.6, 2.5, "#2E3338", **base)
        for ua in (-0.9, 0.9):
            if roll == 0.0: roda_par(ct + ua * t, h, zc)
    caixa_or(c2, h, zc + 0.30, zc + 0.62, 15.0, 2.95, "#2B3036", **base)    # estrado
    caixa_or(c2, h, zc + 0.62, zc + 1.25, 11.0, 2.2, cor, **base)           # tremonhas
    caixa_or(c2, h, zc + 1.25, zc + 3.55, 14.6, 3.05, cor, **base)          # caixa
    for uu in np.linspace(-6.6, 6.6, 9):
        caixa_or(c2 + uu * t, h, zc + 1.3, zc + 3.5, 0.12, 3.17, nerv, **base)
    nn = np.array([-np.sin(h), np.cos(h)])
    for sd in (-1, 1):
        caixa_or(c2 + sd * 1.54 * nn, h, zc + 3.45, zc + 3.68, 14.8, 0.14, aro, **base)
        caixa_or(c2 + sd * 7.33 * t, h, zc + 3.45, zc + 3.68, 0.14, 3.2, aro, **base)
    caixa_or(c2, h, zc + 3.40, zc + 3.62, 14.4, 2.92, "#4E3A33", 2, **base)      # carga de minério
    for sd in (-1, 1):                                                       # engates
        caixa_or(c2 + sd * 7.75 * t, h, zc + 0.35, zc + 0.6, 0.6, 0.35, "#2B3036", **base)


def locomotiva(c2, h):
    zc = ZR + 0.46
    t = np.array([np.cos(h), np.sin(h)])
    for ut in (-7.0, 7.0):
        ct = c2 + ut * t
        caixa_or(ct, h, zc - 0.25, zc + 0.35, 4.2, 2.6, "#2E3338")
        for ua in (-1.6, 0.0, 1.6): roda_par(ct + ua * t, h, zc)
    caixa_or(c2, h, zc - 0.55, zc + 0.15, 6.0, 2.4, "#3C434A")               # tanque
    caixa_or(c2, h, zc + 0.35, zc + 0.75, 21.5, 3.05, "#262B30")             # estrado
    caixa_or(c2 - 1.6 * t, h, zc + 0.75, zc + 3.45, 14.6, 2.25, "#2F4C6A")   # capô longo
    caixa_or(c2 - 1.6 * t, h, zc + 3.45, zc + 3.62, 13.6, 1.6, "#22384F")    # radiadores
    for sd in (-1, 1):
        caixa_or(c2 - 1.6 * t + sd * 1.15 * np.array([-np.sin(h), np.cos(h)]), h, zc + 1.95, zc + 2.25, 14.6, 0.04, "#E3B23C")
    ccab = c2 + 7.3 * t
    caixa_or(ccab, h, zc + 0.75, zc + 3.85, 3.2, 3.0, "#2F4C6A")             # cabine
    caixa_or(ccab, h, zc + 3.85, zc + 4.02, 3.4, 3.1, "#22384F")
    caixa_or(ccab + 1.25 * t, h, zc + 2.55, zc + 3.55, 0.75, 2.6, "#9FC3DA", 4)   # para-brisa
    caixa_or(ccab, h, zc + 2.55, zc + 3.45, 2.2, 3.04, "#9FC3DA", 4)              # janelas laterais
    caixa_or(c2 + 9.85 * t, h, zc + 0.75, zc + 2.35, 1.9, 2.5, "#2F4C6A")    # nariz
    for sd in (-1, 1):
        caixa_or(c2 + 9.85 * t + sd * 1.26 * np.array([-np.sin(h), np.cos(h)]), h, zc + 1.2, zc + 1.45, 1.9, 0.04, "#E3B23C")
    caixa_or(c2 + 10.82 * t, h, zc + 1.9, zc + 2.15, 0.08, 0.5, "#FFF3C4", 5)    # farol


def arvore(x, y, z=0.0, esc=1.0):
    S.rod((x, y, z), (x, y, z + 2.2 * esc), 0.22 * esc, "#6B4E37", n=7)
    cor = ["#3F6B34", "#4C7A3C", "#56843F"][rng.integers(3)]
    S.sphere((x, y, z + 3.3 * esc), 1.55 * esc, cor, nu=12, nv=8, squash=1.05, jitter=0.18, rng=rng)
    S.sphere((x + 0.6 * esc, y - 0.4 * esc, z + 2.9 * esc), 1.05 * esc, cor, nu=10, nv=6, jitter=0.2, rng=rng)


def arbusto(x, y, z=0.0, r=0.7):
    S.sphere((x, y, z + r * 0.55), r, ["#5C8A45", "#4F7D3C"][rng.integers(2)], nu=9, nv=5, squash=0.7, jitter=0.25, rng=rng)


# ---------- terreno ----------
YS0, YS1, ZT = 29.0, Y1, 4.5                       # corte (talude) ao fundo
og, os_, ot, ov = S.obj(), S.obj(), S.obj(), S.obj()
for xa in np.arange(X0, X1, 8.0):
    xb = min(xa + 8.0, X1)
    for ya in np.arange(Y0, YS0 - 0.9, 7.0):
        yb = min(ya + 7.0, YS0 - 0.9)
        S.quad([(xa, ya, G), (xb, ya, G), (xb, yb, G), (xa, yb, G)], GRASS, 1, og)
    S.quad([(xa, YS0 - 0.9, G - 0.12), (xb, YS0 - 0.9, G - 0.12), (xb, YS0, G - 0.12), (xa, YS0, G - 0.12)], "#B7B2A6", 0, ov)
    S.quad([(xa, YS0, G), (xb, YS0, G), (xb, YS0 + 3.6, ZT), (xa, YS0 + 3.6, ZT)], "#9DB97F", 1, os_)
    S.quad([(xa, YS0 + 3.6, ZT), (xb, YS0 + 3.6, ZT), (xb, YS1, ZT), (xa, YS1, ZT)], GRASS, 1, ot)
# faces do bloco com estratos (frente y = 0 e lado x = 0)
cam_dummy = None
camadas = [(G, -1.1, SOIL1), (-1.1, -2.6, SOIL2), (-2.6, -4.4, SOIL3)]
for z0, z1, cor in camadas:
    oc = S.obj()
    for xa in np.arange(X0, X1, 8.0):
        S.quad([(xa, Y0, z1), (min(xa + 8, X1), Y0, z1), (min(xa + 8, X1), Y0, z0), (xa, Y0, z0)], cor, 3, oc)
    S.quad([(X0, Y0, z1), (X0, YS0, z1), (X0, YS0, z0), (X0, Y0, z0)], cor, 3)
    S.quad([(X0, YS0, z1), (X0, Y1, z1), (X0, Y1, z0), (X0, YS0, z0)], cor, 3)
S.fan([(X0, YS0, G), (X0, YS0 + 3.6, ZT), (X0, Y1, ZT), (X0, Y1, G)], SOIL1, 3)
S.quad([(X0, YS0, G), (X0, Y1, G), (X0, Y1, -1.1), (X0, YS0, -1.1)], SOIL1, 3)

# ---------- via ----------
Pm, Hm, sm = MAIN; Pd, Hdv, sd_ = DESV
lastro(Pm, Hm); lastro(Pd, Hdv)
yd = lambda x: np.interp(x, Pd[:, 0], Pd[:, 1]) - YM
dormentes(Pm, Hm, sm, madeira=None,
          estender=lambda p: (yd(p[0]) + 1.4) if (XT <= p[0] and yd(p[0]) < 3.0) else 1.4)
dormentes(Pd, Hdv, sd_, pular=lambda p: yd(p[0]) < 3.0)
trilhos(Pm, Hm, quebra=(-1, 9.5))
trilhos(Pd, Hdv)

# ---------- trem ----------
def no_trilho(s_c, comp):
    p1, _ = em(Pm, Hm, sm, s_c - comp / 2 + 1.5); p2, _ = em(Pm, Hm, sm, s_c + comp / 2 - 1.5)
    return 0.5 * (p1 + p2), np.arctan2(p2[1] - p1[1], p2[0] - p1[0])

s0 = 28.0                                         # frente da locomotiva, na primeira curva
c, h = no_trilho(s0 + 11.0, 22.0); locomotiva(c, h + np.pi)
sv = s0 + 22.0 + 1.0
for _ in range(2):
    c, h = no_trilho(sv + 7.5, 15.0); vagao_hopper(c, h, cor="#BD4B2C"); sv += 16.0
# descarrilamento logo depois do AMV: um vagão tombado de lado (carga derramada) e outro inclinado
pX = 86.0
vagao_hopper(np.array([pX, YM - 4.3]), np.radians(-19), cor="#BD4B2C", roll=np.radians(86), dz=-0.80)
vagao_hopper(np.array([pX + 14.0, YM - 2.2]), np.radians(24), cor="#BD4B2C", roll=np.radians(34), dz=-0.55, pitch=np.radians(-4))
MIN = "#4A3832"
for k in range(26):                               # minério derramado à frente do vagão tombado, em leque
    u = rng.uniform(-6.5, 6.5); d = rng.uniform(0.0, 3.2)
    x0 = pX + u * np.cos(np.radians(-19)) + d * np.sin(np.radians(-19)); y0 = YM - 7.6 + u * np.sin(np.radians(-19)) - d * np.cos(np.radians(-19)) + 1.6
    S.sphere((x0, y0, 0.02), 0.7 + 0.6 * rng.random(), MIN, nu=9, nv=4, mat=2, squash=0.32, jitter=0.35, rng=rng)
for (wx, wy, ang) in ((pX - 3.0, YM - 9.6, 20), (pX + 4.5, YM - 9.9, -35)):   # rodeiros soltos no chão
    a = np.radians(ang); n3 = np.array([-np.sin(a), np.cos(a), 0.0]); c0 = np.array([wx, wy, 0.46])
    for sd in (-1, 1):
        q = c0 + sd * 0.8 * n3; S.rod(q - 0.07 * n3, q + 0.07 * n3, 0.46, "#2A2E33", n=12)
    S.rod(c0 - 0.8 * n3, c0 + 0.8 * n3, 0.08, "#2A2E33", n=6)
for k in range(8):                                # lastro revolvido
    S.sphere((pX - 2 + 2.2 * k + rng.normal(0, 0.4), YM - 0.6 + rng.normal(0, 0.6), ZB - 0.1), 0.6 + 0.2 * rng.random(), "#8E9296", nu=8, nv=4, mat=2, squash=0.45, jitter=0.3, rng=rng)
for k in range(5):                                # dormentes arrancados
    caixa_or((pX - 4 + 2.6 * k, YM - 1.2 - 0.35 * k), np.radians(60 + 17 * k), ZB - 0.05, ZB + 0.15, 0.26, 2.6, "#A9ADB1")
# trilho arrancado e torto
S.rod((pX + 2, YM - 0.8, ZR), (pX + 9, YM - 2.6, ZR + 0.1), 0.07, "#4A5056", n=6)
# vagão parado no desvio


# ---------- estrada de serviço, viatura, equipe e postes ----------
Pe, He, se = caminho((45.0, 0.0), 90, [('L', 0.8), ('C', 11.0, 90, -1), ('L', 60)])
Pe, He, se = ate_x(Pe, He, se, X1)
oe = S.obj(); secs = []
for p, h in zip(Pe, He):
    n = np.array([-np.sin(h), np.cos(h)])
    secs.append([(p[0] - 1.75 * n[0], p[1] - 1.75 * n[1], G + 0.03), (p[0] + 1.75 * n[0], p[1] + 1.75 * n[1], G + 0.03)])
for a_, b_ in zip(secs[:-1], secs[1:]):
    S.quad([a_[0], b_[0], b_[1], a_[1]], "#CDBB95", 6, oe)

def pessoa(x, y, h=0.0, colete="#F28C28"):
    caixa_or((x, y), h, G, 0.85, 0.22, 0.34, "#2F3A48")
    caixa_or((x, y), h, 0.85, 1.48, 0.26, 0.46, colete)
    S.sphere((x, y, 1.62), 0.13, "#B98560", nu=8, nv=5)
    S.sphere((x, y, 1.70), 0.15, "#F4F4F0", nu=8, nv=5, squash=0.6)

def viatura(x, y, h=0.0):
    t = np.array([np.cos(h), np.sin(h)]); nn = np.array([-np.sin(h), np.cos(h)])
    for ua in (-1.5, 1.5):
        for sd in (-1, 1):
            q = np.array([*(np.array([x, y]) + ua * t + sd * 0.8 * nn), 0.38]); n3 = np.array([*nn, 0])
            S.rod(q - 0.12 * n3, q + 0.12 * n3, 0.38, "#25292D", n=10)
    caixa_or((x, y), h, 0.45, 1.25, 5.0, 1.9, "#F2F2EE")
    caixa_or(np.array([x, y]) + 0.9 * t, h, 1.25, 1.95, 2.0, 1.86, "#F2F2EE")
    caixa_or(np.array([x, y]) + 0.9 * t, h, 1.35, 1.85, 2.02, 1.9, "#7FA3BC", 4)
    caixa_or(np.array([x, y]) + 0.9 * t, h, 1.95, 2.1, 0.5, 0.3, "#F29A1F")

viatura(57.0, 11.8, 0.0)
pessoa(66.5, 13.6, 0.3); pessoa(68.2, 12.9, 0.9, "#E8D23A"); pessoa(64.0, 13.2, -0.2)

# postes ao longo da faixa, com fio
tops = []
for xp in np.arange(4.0, X1 - 2, 13.0):
    S.rod((xp, 27.4, G), (xp, 27.4, 7.2), 0.12, "#7A6A58", n=8)
    S.rod((xp, 26.6, 6.8), (xp, 28.2, 6.8), 0.06, "#5A4E42", n=6)
    tops.append(xp)
for a_, b_ in zip(tops[:-1], tops[1:]):
    for yy in (26.8, 28.0):
        S.rod((a_, yy, 6.88), (b_, yy, 6.88), 0.025, "#2E3236", n=4, caps=False)

# ---------- vegetação ----------
for x in np.arange(5, 110, 8.5):
    arvore(x + rng.uniform(-1.8, 1.8), rng.uniform(33.0, 34.8), ZT, rng.uniform(0.85, 1.15))
for x in (8, 26, 44, 70, 96):
    arbusto(x + rng.uniform(-2, 2), YS0 - 2.0 + rng.uniform(-0.5, 0.3))
for (x, y) in ((33, 2.5), (37, 4.0), (58, 3.0), (98, 3.0), (106, 5.0), (74, 2.0), (88, 6.5)):
    arbusto(x, y, r=rng.uniform(0.6, 0.95))
arvore(40, 3.2, 0, 0.9); arvore(104, 6.5, 0, 1.0); arvore(92, 4.0, 0, 0.85)


# ---------- textura e render ----------
def _hash(P, q, k=(12.9898, 78.233, 37.719)):
    Q = np.floor(P / q)
    v = np.sin(Q[..., 0] * k[0] + Q[..., 1] * k[1] + Q[..., 2] * k[2]) * 43758.5453
    return v - np.floor(v)

def textura(alb, mat, Pw, n):
    out = alb.copy()
    g = mat == 1
    if g.any():
        P = Pw[g]
        f = 1 + 0.06 * np.sin(0.31 * P[:, 0] + 0.17 * P[:, 1]) + 0.05 * np.sin(0.09 * P[:, 0] - 0.43 * P[:, 1] + 1.1)
        f *= 0.86 + 0.26 * _hash(P, 0.11)
        out[g] = np.clip(alb[g] * f[:, None], 0, 1)
    b = mat == 2
    if b.any():
        P = Pw[b]; f = 0.72 + 0.50 * _hash(P, 0.085)
        out[b] = np.clip(alb[b] * f[:, None], 0, 1)
    s3 = mat == 3
    if s3.any():
        P = Pw[s3]; f = 0.9 + 0.18 * _hash(P, 0.12) + 0.04 * np.sin(5.0 * P[:, 2] + 0.2 * P[:, 0])
        out[s3] = np.clip(alb[s3] * f[:, None], 0, 1)
    return out

AZ = float(sys.argv[3]) if len(sys.argv) > 3 else -118.0
cam = Camera(azim=AZ, elev=31.0)
CORN = np.array([[x, y, z] for x in (X0, X1) for y in (Y0, Y1) for z in (-4.4, ZT + 6.0)])
q = cam.to(CORN)
pad = 1.5
bounds = (q[:, 0].min() - pad, q[:, 0].max() + pad, q[:, 1].min() - pad, q[:, 1].max() + pad)
PPM = float(sys.argv[2]) if len(sys.argv) > 2 else 30.0
if MODO == "zoom2":
    CZ = np.array([[x, y, z] for x in (68.0, X1) for y in (3.0, 32.0) for z in (-2.0, 6.0)]); qz = cam.to(CZ)
    bounds = (qz[:, 0].min() - 0.5, qz[:, 0].max() + 0.5, qz[:, 1].min() - 0.5, qz[:, 1].max() + 0.5)
if MODO == "zoom":
    CZ = np.array([[x, y, z] for x in (60.0, X1) for y in (4.0, Y1) for z in (-4.4, 6.0)]); qz = cam.to(CZ)
    bounds = (qz[:, 0].min() - 1, qz[:, 0].max() + 1, qz[:, 1].min() - 1, qz[:, 1].max() + 1)
img, alpha, proj = render(S, None, cam, light=(-0.55, 0.30, 0.70), bounds=bounds, ppm=PPM, ss=2, texture=textura, ao=True, outline=0.88, amb0=0.38, kdif=0.74, ao_str=0.7)
rgba = np.dstack([img, alpha]); Image.fromarray((np.clip(rgba, 0, 1) * 255).astype(np.uint8), "RGBA").save(os.path.join(os.path.dirname(os.path.abspath(__file__)), f"diorama_{MODO}.png"))
# pontos para os marcadores numerados (posição em pixels da imagem final)
pts = {1: (21.5, 8.3, ZR + 0.3), 2: (pX + 13.0, YM - 1.2, 3.0), 3: (13.5, 8.0, ZS), 4: (9.5, 8.0 - 0.84, ZR + 0.3), 5: (pX, YM - 3.4, 2.0)}
import json
json.dump({k: [float(v) for v in proj(np.array(p))] for k, p in pts.items()} | {"W": int(img.shape[1]), "H": int(img.shape[0])},
          open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f"diorama_{MODO}_pts.json"), "w"))
print("ok", img.shape, len(S.T), "triângulos")
