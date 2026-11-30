"""Software renderer v2: orthographic z-buffer, soft shadow map, screen-space ambient occlusion,
translucent water volume, smooth-object outlines and generic primitives (rods, extrusions, lofts, spheres)."""
import numpy as np
from matplotlib.colors import to_rgb


def _n(v):
    v = np.asarray(v, float); return v / (np.linalg.norm(v) + 1e-12)


class Camera:
    def __init__(self, azim, elev):
        a, e = np.radians(azim), np.radians(elev)
        c = np.array([np.cos(e) * np.cos(a), np.cos(e) * np.sin(a), np.sin(e)])
        self.f = -c; self.r = _n(np.cross(self.f, [0, 0, 1])); self.u = np.cross(self.r, self.f)
        self.M = np.stack([self.r, self.u, self.f])

    @classmethod
    def from_dir(cls, forward):
        o = cls.__new__(cls); o.f = _n(forward); o.r = _n(np.cross(o.f, [0, 0, 1])); o.u = np.cross(o.r, o.f)
        o.M = np.stack([o.r, o.u, o.f]); return o

    def to(self, P):
        return np.asarray(P, float) @ self.M.T


class Scene:
    def __init__(self):
        self.T = []; self.C = []; self.M = []; self.O = []; self.SM = []; self.SH = []; self._o = 0

    def obj(self):
        self._o += 1; return self._o

    def tri(self, a, b, c, color, mat=0, obj=None, smooth=False, shadow=True):
        self.T.append([a, b, c]); self.C.append(to_rgb(color)); self.M.append(mat)
        self.O.append(obj if obj else self.obj()); self.SM.append(smooth); self.SH.append(shadow)

    def quad(self, pts, color, mat=0, obj=None, smooth=False, shadow=True):
        o = obj if obj else self.obj()
        self.tri(pts[0], pts[1], pts[2], color, mat, o, smooth, shadow); self.tri(pts[0], pts[2], pts[3], color, mat, o, smooth, shadow)

    def fan(self, pts, color, mat=0, obj=None, smooth=False):
        o = obj if obj else self.obj()
        for i in range(1, len(pts) - 1):
            self.tri(pts[0], pts[i], pts[i + 1], color, mat, o, smooth)

    def box(self, x0, x1, y0, y1, z0, z1, color, mat=0, obj=None, smooth=False, faces='all'):
        o = obj if obj else self.obj(); P = lambda x, y, z: (x, y, z)
        F = {'t': [P(x0, y0, z1), P(x1, y0, z1), P(x1, y1, z1), P(x0, y1, z1)], 'b': [P(x0, y0, z0), P(x1, y0, z0), P(x1, y1, z0), P(x0, y1, z0)],
             'ym': [P(x0, y0, z0), P(x1, y0, z0), P(x1, y0, z1), P(x0, y0, z1)], 'yp': [P(x0, y1, z0), P(x1, y1, z0), P(x1, y1, z1), P(x0, y1, z1)],
             'xm': [P(x0, y0, z0), P(x0, y1, z0), P(x0, y1, z1), P(x0, y0, z1)], 'xp': [P(x1, y0, z0), P(x1, y1, z0), P(x1, y1, z1), P(x1, y0, z1)]}
        for k, q in F.items():
            if faces == 'all' or k in faces:
                self.quad(q, color, mat, o, smooth)
        return o

    def rod(self, p0, p1, r, color, n=6, mat=0, obj=None, caps=True, smooth=True, shadow=True):
        """Prism of n sides along an arbitrary axis (wires, chords, diagonals, columns, wheels)."""
        p0, p1 = np.asarray(p0, float), np.asarray(p1, float); ax = p1 - p0; L = np.linalg.norm(ax)
        if L < 1e-9: return None
        u = ax / L; a = np.array([0, 0, 1.0]) if abs(u[2]) < 0.9 else np.array([1.0, 0, 0])
        e1 = _n(np.cross(u, a)); e2 = np.cross(u, e1)
        o = obj if obj else self.obj(); t = np.linspace(0, 2 * np.pi, n + 1) + np.pi / n
        ring = [e1 * np.cos(q) + e2 * np.sin(q) for q in t]
        for i in range(n):
            self.quad([p0 + r * ring[i], p1 + r * ring[i], p1 + r * ring[i + 1], p0 + r * ring[i + 1]], color, mat, o, smooth, shadow)
        if caps:
            self.fan([p0 + r * ring[i] for i in range(n)][::-1], color, mat, o, smooth)
            self.fan([p1 + r * ring[i] for i in range(n)], color, mat, o, smooth)
        return o

    def cyl(self, xc, yc, r, z0, z1, color, n=16, mat=0, obj=None):
        return self.rod((xc, yc, z0), (xc, yc, z1), r, color, n=n, mat=mat, obj=obj, smooth=True)

    def loft(self, sections, color_fn, mat_fn=lambda c: 0, obj=None, smooth=True, close=True, cap0=False, cap1=False, cap_color=None):
        """sections: list of (N,3) arrays with matching vertex counts. color_fn(centroid, normal) -> colour."""
        o = obj if obj else self.obj(); S = [np.asarray(s, float) for s in sections]; N = len(S[0])
        for a, b in zip(S[:-1], S[1:]):
            for i in range(N if close else N - 1):
                j = (i + 1) % N; q = [a[i], b[i], b[j], a[j]]
                c = np.mean(q, axis=0); nr = _n(np.cross(q[1] - q[0], q[3] - q[0]))
                col = color_fn(c, nr); self.quad(q, col, mat_fn(c), o, smooth)
        if cap0: self.fan(list(S[0])[::-1], cap_color or color_fn(S[0].mean(0), np.zeros(3)), 0, o, smooth)
        if cap1: self.fan(list(S[-1]), cap_color or color_fn(S[-1].mean(0), np.zeros(3)), 0, o, smooth)
        return o

    def sphere(self, c, r, color, nu=10, nv=6, squash=1.0, mat=0, obj=None, jitter=0.0, rng=None):
        o = obj if obj else self.obj(); c = np.asarray(c, float)
        th = np.linspace(0, 2 * np.pi, nu + 1); ph = np.linspace(-np.pi / 2, np.pi / 2, nv + 1)
        P = np.zeros((nv + 1, nu + 1, 3))
        for i, p in enumerate(ph):
            for j, t in enumerate(th):
                k = 1.0 + (jitter * (rng.random() - 0.5) if (rng is not None and 0 < i < nv and j < nu) else 0.0)
                P[i, j] = c + r * k * np.array([np.cos(p) * np.cos(t), np.cos(p) * np.sin(t), squash * np.sin(p)])
            P[i, nu] = P[i, 0]
        for i in range(nv):
            for j in range(nu):
                self.quad([P[i, j], P[i, j + 1], P[i + 1, j + 1], P[i + 1, j]], color, mat, o, True)
        return o

    def arrays(self):
        return (np.array(self.T, float), np.array(self.C, float), np.array(self.M, int), np.array(self.O, int),
                np.array(self.SM, bool), np.array(self.SH, bool))


def raster(S2, W, H):
    zb = np.full((H, W), np.inf, np.float32); ib = np.full((H, W), -1, np.int32)
    for k in range(len(S2)):
        (x0, y0, d0), (x1, y1, d1), (x2, y2, d2) = S2[k]
        ix0 = max(int(np.floor(min(x0, x1, x2))), 0); ix1 = min(int(np.ceil(max(x0, x1, x2))), W - 1)
        iy0 = max(int(np.floor(min(y0, y1, y2))), 0); iy1 = min(int(np.ceil(max(y0, y1, y2))), H - 1)
        if ix1 < ix0 or iy1 < iy0: continue
        area = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
        if abs(area) < 1e-9: continue
        xs = np.arange(ix0, ix1 + 1) + 0.5; ys = (np.arange(iy0, iy1 + 1) + 0.5)[:, None]
        w0 = ((x1 - xs) * (y2 - ys) - (x2 - xs) * (y1 - ys)) / area
        w1 = ((x2 - xs) * (y0 - ys) - (x0 - xs) * (y2 - ys)) / area
        w2 = 1 - w0 - w1
        m = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6)
        if not m.any(): continue
        z = w0 * d0 + w1 * d1 + w2 * d2
        sub = zb[iy0:iy1 + 1, ix0:ix1 + 1]; upd = m & (z < sub)
        sub[upd] = z[upd]; ib[iy0:iy1 + 1, ix0:ix1 + 1][upd] = k
    return ib, zb


def ssao(zb, vis, ppm, radius_m=(0.35, 0.9, 1.8), strength=0.55):
    d = np.where(vis, zb, np.nan).astype(np.float32)
    occ = np.zeros_like(d); cnt = 0
    for rm in radius_m:
        R = max(1, int(rm * ppm))
        for ang in np.linspace(0, 2 * np.pi, 8, endpoint=False) + rm:
            dx, dy = int(round(R * np.cos(ang))), int(round(R * np.sin(ang)))
            nb = np.roll(np.roll(d, dy, 0), dx, 1)
            diff = d - nb                                                      # >0 when the neighbour is closer to the camera
            o = np.clip((diff - 0.04) / (rm * 1.6), 0, 1) * (diff < rm * 3.0)
            occ += np.nan_to_num(o); cnt += 1
    ao = 1 - strength * occ / cnt
    return np.where(vis, ao, 1.0)


def render(scene, water, cam, light, bounds, ppm=28, ss=2, texture=None, ao=True, outline=0.86, sky=(0.80, 0.90, 0.97), amb0=0.46, kdif=0.64, ao_str=0.55):
    T, C, M, O, SM, SH = scene.arrays()
    L = _n(light)
    xmin, xmax, ymin, ymax = bounds
    W = int(np.ceil((xmax - xmin) * ppm)); H = int(np.ceil((ymax - ymin) * ppm))

    def to_px(P):
        q = cam.to(P); out = np.empty_like(q)
        out[..., 0] = (q[..., 0] - xmin) * ppm; out[..., 1] = (ymax - q[..., 1]) * ppm; out[..., 2] = q[..., 2]
        return out
    ib, zb = raster(to_px(T), W, H)
    vis = ib >= 0
    nrm = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); nrm /= (np.linalg.norm(nrm, axis=1, keepdims=True) + 1e-12)
    flip = (nrm @ cam.f) > 0; nrm[flip] *= -1
    jj, ii = np.meshgrid(np.arange(W, dtype=np.float32) + 0.5, np.arange(H, dtype=np.float32) + 0.5)
    sx = jj / ppm + xmin; sy = ymax - ii / ppm

    def world(depth):
        return sx[..., None] * cam.r + sy[..., None] * cam.u + depth[..., None] * cam.f
    lc = Camera.from_dir(-L); TS = T[SH]; TL = lc.to(TS)
    lx0, ly0 = TL[..., 0].min() - 1, TL[..., 1].min() - 1; lx1, ly1 = TL[..., 0].max() + 1, TL[..., 1].max() + 1
    sp = 20.0; SW = int((lx1 - lx0) * sp) + 1; SHh = int((ly1 - ly0) * sp) + 1
    TLp = TL.copy(); TLp[..., 0] = (TL[..., 0] - lx0) * sp; TLp[..., 1] = (ly1 - TL[..., 1]) * sp
    _, zs = raster(TLp, SW, SHh)

    def lit_at(Pw, bias=0.12):
        q = lc.to(Pw); out = np.zeros(q.shape[:-1], np.float32)
        offs = [(0, 0)] + [(1.6 * np.cos(a), 1.6 * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 8, endpoint=False)]
        for dx, dy in offs:
            px = np.clip(((q[..., 0] - lx0) * sp + dx).astype(int), 0, SW - 1); py = np.clip(((ly1 - q[..., 1]) * sp + dy).astype(int), 0, SHh - 1)
            out += (q[..., 2] <= zs[py, px] + bias)
        return out / len(offs)
    img = np.ones((H, W, 3), np.float32)
    Pw = world(np.where(vis, zb, 0.0))
    idx = np.where(vis, ib, 0)
    alb = C[idx].astype(np.float32); n = nrm[idx].astype(np.float32); mat = M[idx]
    if texture is not None:
        alb = texture(alb, mat, Pw, n)
    lit = lit_at(Pw + n * 0.04)
    dif = np.clip(n @ L, 0, None)
    amb = amb0 + 0.10 * n[..., 2]
    occl = ssao(zb, vis, ppm, strength=ao_str) if ao else 1.0
    k = amb * occl + kdif * dif * lit
    col = np.clip(alb * k[..., None], 0, 1)
    gl = mat == 4                                                              # glass: sky reflection
    refl = np.clip(0.30 + 0.25 * n[..., 2], 0, 0.6)
    col[gl] = col[gl] * (1 - refl[gl, None]) + np.array(sky, np.float32) * refl[gl, None] * (0.55 + 0.45 * lit[gl, None])
    img[vis] = col[vis]
    smooth = SM[idx]
    key = O[idx].astype(np.int64) * 64 + (np.round(n[..., 0] * 2) + 2).astype(np.int64) * 25 + (np.round(n[..., 1] * 2) + 2).astype(np.int64) * 5 + (np.round(n[..., 2] * 2) + 2).astype(np.int64)
    key = np.where(smooth, O[idx].astype(np.int64) * 64, key)
    key[~vis] = -1
    e = np.zeros((H, W), bool)
    e[:, 1:] |= key[:, 1:] != key[:, :-1]; e[1:, :] |= key[1:, :] != key[:-1, :]
    zz = np.where(vis, zb, 1e3); dz = np.zeros((H, W), np.float32)
    dz[:, 1:] = np.abs(zz[:, 1:] - zz[:, :-1]); dz[1:, :] = np.maximum(dz[1:, :], np.abs(zz[1:, :] - zz[:-1, :]))
    strong = e & (dz > 0.6)
    img[e] *= outline; img[strong] *= 0.85
    if water:
        WT = []; WK = []
        for pts, kind in water:
            for i in range(1, len(pts) - 1):
                WT.append([pts[0], pts[i], pts[i + 1]]); WK.append(kind)
        WT = np.array(WT, float); wib, wzb = raster(to_px(WT), W, H)
        inw = (wib >= 0) & (wzb < zb)
        with np.errstate(invalid='ignore'):
            t = np.where(inw, zb - wzb, 0.0)
        t[~np.isfinite(t)] = 60; t = np.clip(t, 0, 200)
        istop = np.array([kk == 'top' for kk in WK])[np.where(wib >= 0, wib, 0)] & inw
        Ps = world(np.where(inw, wzb, 0.0))
        deep = np.array([0.10, 0.30, 0.34]); mid = np.array([0.26, 0.48, 0.46])
        tau = np.where(istop, 2.2, 1.6)
        a = 1 - np.exp(-t / tau)
        tint = np.exp(-t[..., None] / np.array([1.6, 4.0, 5.0]))
        under = img * tint
        wcol = mid * (1 - a[..., None]) + deep * a[..., None]
        out = under * (1 - a[..., None]) + wcol * a[..., None]
        x, y = Ps[..., 0], Ps[..., 1]
        rip = (np.sin(1.4 * y + 0.35 * x) + np.sin(0.61 * y - 1.7 * x + 1.3) + 0.6 * np.sin(2.9 * y + 1.1 * x + 0.4)) / 2.6
        topc = out * 0.80 + np.array(sky) * 0.20 + 0.03 * rip[..., None]
        sh = lit_at(Ps + np.array([0, 0, 0.05]))
        topc = topc * (0.70 + 0.30 * sh)[..., None]
        foam = np.exp(-t / 0.12) * 0.35 * (zb < 1e9)
        topc = topc * (1 - foam[..., None]) + foam[..., None] * 0.92
        res = np.where(istop[..., None], topc, out * 0.97)
        img = np.where(inw[..., None], np.clip(res, 0, 1), img)
        ed = np.zeros((H, W), bool); ed[1:, :] = inw[1:, :] & istop[:-1, :] & ~istop[1:, :]
        img[ed] = img[ed] * 0.5 + 0.5
    H2, W2 = H // ss, W // ss
    img = img[:H2 * ss, :W2 * ss].reshape(H2, ss, W2, ss, 3).mean(axis=(1, 3))
    alpha = vis[:H2 * ss, :W2 * ss].reshape(H2, ss, W2, ss).mean(axis=(1, 3))
    if water:
        alpha = np.maximum(alpha, inw[:H2 * ss, :W2 * ss].reshape(H2, ss, W2, ss).mean(axis=(1, 3)))

    def proj(p):
        q = cam.to(np.asarray(p, float)); return np.array([(q[..., 0] - xmin) * ppm / ss, (ymax - q[..., 1]) * ppm / ss]).T
    return img, alpha, proj
