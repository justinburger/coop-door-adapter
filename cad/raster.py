#!/usr/bin/env python3
"""Small numpy z-buffer rasterizer for CAD-style preview pictures (no OpenGL needed)."""
import numpy as np
from PIL import Image

def _basis(azim, elev):
    a, e = np.radians(azim), np.radians(elev)
    # camera looks along -d (d points from scene toward the camera); world up = +Y
    d = np.array([np.cos(e) * np.sin(a), np.sin(e), np.cos(e) * np.cos(a)])
    up = np.array([0.0, 1.0, 0.0])
    r = np.cross(up, d); r /= np.linalg.norm(r)
    u = np.cross(d, r)
    return r, u, d

def render(items, azim=-30, elev=20, px=1400, pad=0.06, light=(0.4, 0.6, 0.7), outline=True, bg=(255, 255, 255)):
    """items: list of (V (n,3), F (m,3), rgb tuple 0-1, alpha)."""
    r, u, d = _basis(azim, elev)
    allv = np.vstack([it[0] for it in items])
    P = np.c_[allv @ r, allv @ u]
    lo, hi = P.min(0), P.max(0)
    span = (hi - lo).max() * (1 + 2 * pad)
    c = (lo + hi) / 2
    scale = px / span
    W = H = px
    zbuf = np.full((H, W), -np.inf)
    col = np.zeros((H, W, 3)); col[:] = np.array(bg) / 255
    nbuf = np.zeros((H, W, 3)); idbuf = np.full((H, W), -1)
    L = np.array(light, float); L /= np.linalg.norm(L)
    # light in camera space -> world
    Lw = L[0] * r + L[1] * u + L[2] * d
    for obj_id, (V, F, rgb, alpha) in enumerate(items):
        sx = (V @ r - c[0]) * scale + W / 2
        sy = H / 2 - (V @ u - c[1]) * scale
        sz = V @ d
        T = F
        p0, p1, p2 = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
        n = np.cross(p1 - p0, p2 - p0); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
        for i in range(len(T)):
            a, b, cc = T[i]
            xs = np.array([sx[a], sx[b], sx[cc]]); ys = np.array([sy[a], sy[b], sy[cc]]); zs = np.array([sz[a], sz[b], sz[cc]])
            x0, x1 = int(max(0, np.floor(xs.min()))), int(min(W - 1, np.ceil(xs.max())))
            y0, y1 = int(max(0, np.floor(ys.min()))), int(min(H - 1, np.ceil(ys.max())))
            if x1 < x0 or y1 < y0: continue
            gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
            den = (ys[1] - ys[2]) * (xs[0] - xs[2]) + (xs[2] - xs[1]) * (ys[0] - ys[2])
            if abs(den) < 1e-9: continue
            w0 = ((ys[1] - ys[2]) * (gx - xs[2]) + (xs[2] - xs[1]) * (gy - ys[2])) / den
            w1 = ((ys[2] - ys[0]) * (gx - xs[2]) + (xs[0] - xs[2]) * (gy - ys[2])) / den
            w2 = 1 - w0 - w1
            inside = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6)
            if not inside.any(): continue
            z = w0 * zs[0] + w1 * zs[1] + w2 * zs[2]
            sub = zbuf[y0:y1 + 1, x0:x1 + 1]
            upd = inside & (z > sub)
            if not upd.any(): continue
            nn = n[i] if n[i] @ d >= 0 else -n[i]
            shade = 0.35 + 0.65 * max(0.0, float(nn @ Lw))
            rgbv = np.clip(np.array(rgb) * shade + 0.06, 0, 1)
            if alpha < 1:
                cur = col[y0:y1 + 1, x0:x1 + 1]
                cur[upd] = cur[upd] * (1 - alpha) + rgbv * alpha
                # translucent: do not write z (so things behind stay visible)
                continue
            sub[upd] = z[upd]
            col[y0:y1 + 1, x0:x1 + 1][upd] = rgbv
            nbuf[y0:y1 + 1, x0:x1 + 1][upd] = nn
            idbuf[y0:y1 + 1, x0:x1 + 1][upd] = obj_id
    img = col
    if outline:
        fg = np.isfinite(zbuf)
        zb = np.where(fg, zbuf, -1e6)
        edge = np.zeros(zb.shape, bool)
        for sh in [(0, 1), (1, 0), (0, -1), (-1, 0)]:
            z2 = np.roll(zb, sh, axis=(0, 1)); n2 = np.roll(nbuf, sh, axis=(0, 1))
            i2 = np.roll(idbuf, sh, axis=(0, 1)); f2 = np.roll(fg, sh, axis=(0, 1))
            both = fg & f2
            e = both & ((np.abs(zb - z2) > 4.0 / scale) | (1 - np.sum(nbuf * n2, axis=2) > 0.25) | (idbuf != i2))
            e |= fg & ~f2                      # silhouette
            edge |= e & (zb >= z2)             # draw on the nearer side only
        img = img.copy(); img[edge] = img[edge] * 0.35
    return Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))
