import numpy as np, numba
from PIL import Image

@numba.njit(cache=True)
def _raster(sx, sy, dz, tri, tcol, W, H, img, zb):
    for t in range(tri.shape[0]):
        a, b, c = tri[t, 0], tri[t, 1], tri[t, 2]
        x0, y0, x1, y1, x2, y2 = sx[a], sy[a], sx[b], sy[b], sx[c], sy[c]
        minx = max(int(np.floor(min(x0, x1, x2))), 0); maxx = min(int(np.ceil(max(x0, x1, x2))), W - 1)
        miny = max(int(np.floor(min(y0, y1, y2))), 0); maxy = min(int(np.ceil(max(y0, y1, y2))), H - 1)
        den = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if abs(den) < 1e-9: continue
        for py in range(miny, maxy + 1):
            for px in range(minx, maxx + 1):
                fx, fy = px + 0.5, py + 0.5
                l0 = ((y1 - y2) * (fx - x2) + (x2 - x1) * (fy - y2)) / den
                l1 = ((y2 - y0) * (fx - x2) + (x0 - x2) * (fy - y2)) / den
                l2 = 1.0 - l0 - l1
                if l0 < -1e-6 or l1 < -1e-6 or l2 < -1e-6: continue
                z = l0 * dz[a] + l1 * dz[b] + l2 * dz[c]
                if z > zb[py, px]:
                    zb[py, px] = z
                    img[py, px, 0] = tcol[t, 0]; img[py, px, 1] = tcol[t, 1]; img[py, px, 2] = tcol[t, 2]

def render(meshes, ylim, elev, azim, out, size=1500, margin=0.04, ss=2):
    e, a = np.radians(elev), np.radians(azim)
    d = np.array([np.cos(e) * np.cos(a), np.cos(e) * np.sin(a), np.sin(e)])
    r = np.array([-np.sin(a), np.cos(a), 0.0])
    u = np.array([-np.sin(e) * np.cos(a), -np.sin(e) * np.sin(a), np.cos(e)])
    Lg = d * 0.55 + u * 0.55 - r * 0.35; Lg /= np.linalg.norm(Lg)
    V, T, C = [], [], []; off = 0
    for v, tr, col, al in meshes:
        P = np.column_stack([v[:, 0], -v[:, 2], v[:, 1]])
        lo, hi = P.min(0), P.max(0)
        if hi[2] < ylim[0] or lo[2] > ylim[1]: continue
        if lo[2] < ylim[0] - 5 or hi[2] > ylim[1] + 5: continue
        Tt = P[tr]
        n = np.cross(Tt[:, 1] - Tt[:, 0], Tt[:, 2] - Tt[:, 0]); n /= (np.linalg.norm(n, axis=1, keepdims=True) + 1e-12)
        n = np.where((n @ d)[:, None] < 0, -n, n)
        sh = 0.42 + 0.58 * np.clip(n @ Lg, 0, 1)
        V.append(P); T.append(tr + off); off += len(P)
        C.append(np.clip(np.array(col)[None, :] * sh[:, None], 0, 1))
    V = np.vstack(V); T = np.vstack(T); C = np.vstack(C)
    sx = V @ r; sy = V @ u; dz = V @ d
    W = int(size * ss); mx = sx.max() - sx.min(); my = sy.max() - sy.min()
    scale = (W * (1 - 2 * margin)) / max(mx, my * W / (size * ss) * 1.0) if False else (W * (1 - 2 * margin)) / mx
    H = int(my * scale + W * 2 * margin)
    px = (sx - sx.min()) * scale + W * margin; py = (sy.max() - sy) * scale + W * margin
    img = np.ones((H, W, 3), np.float32); zb = np.full((H, W), -1e18, np.float64)
    _raster(px.astype(np.float64), py.astype(np.float64), dz.astype(np.float64), T.astype(np.int64), C.astype(np.float32), W, H, img, zb)
    im = Image.fromarray((img * 255).astype(np.uint8)).resize((W // ss, H // ss), Image.LANCZOS)
    im.save(out); return im
