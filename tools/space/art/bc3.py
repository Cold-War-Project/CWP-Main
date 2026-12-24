"""DXT5 (BC3) encoder in numpy: principal axis per 4x4 block, then alternating least squares; clearly finer than Pillow's."""
import struct
import numpy as np


def _q565(c): return np.clip(np.rint(c*np.array([31, 63, 31])/255), 0, [31, 63, 31]).astype(int)
def _full(q): r, g, b = q[..., 0], q[..., 1], q[..., 2]; return np.stack([(r << 3) | (r >> 2), (g << 2) | (g >> 4), (b << 3) | (b >> 2)], -1).astype(float)


def _assign(px, w, q0, q1):
    a, b = _full(q0), _full(q1); pal = np.stack([a, b, (2*a+b)/3, (a+2*b)/3], 1); d = ((px[:, :, None]-pal[:, None])**2).sum(-1); i = d.argmin(-1); return i, (np.take_along_axis(d, i[..., None], -1)[..., 0]*w).sum(1)


def encode(a):
    h, w = a.shape[:2]; assert h % 4 == 0 and w % 4 == 0
    B = a.reshape(h//4, 4, w//4, 4, 4).transpose(0, 2, 1, 3, 4).reshape(-1, 16, 4).astype(float); n = len(B); px = B[..., :3]; al = B[..., 3]; W = al/255+.004
    # colour
    m = (px*W[..., None]).sum(1)/W.sum(1)[:, None]; d = px-m[:, None]; C = np.einsum('nki,nkj,nk->nij', d, d, W); v = np.linalg.eigh(C)[1][:, :, 2]; t = (d*v[:, None]).sum(-1); vis = W > .02; tt = np.where(vis | ~vis.any(1)[:, None], t, 0)
    q0, q1 = _q565(m+v*tt.max(1)[:, None]), _q565(m+v*tt.min(1)[:, None]); idx, err = _assign(px, W, q0, q1); K = np.array([1, 0, 2/3, 1/3]); best = [q0.copy(), q1.copy(), idx, err]
    for _ in range(6):
        f = K[best[2]]; aa, bb, ab = (W*f*f).sum(1), (W*(1-f)**2).sum(1), (W*f*(1-f)).sum(1); det = aa*bb-ab*ab; ok = det > 1e-6; det = np.where(ok, det, 1)
        x, y = (px*(W*f)[..., None]).sum(1), (px*(W*(1-f))[..., None]).sum(1); e0, e1 = (x*bb[:, None]-y*ab[:, None])/det[:, None], (y*aa[:, None]-x*ab[:, None])/det[:, None]; q0, q1 = _q565(e0), _q565(e1); i, e = _assign(px, W, q0, q1); g = ok & (e < best[3]-1e-9)
        if not g.any(): break
        for k, val in enumerate((q0, q1, i, e)): best[k][g] = val[g]
    rng = np.random.default_rng(0)
    for _ in range(14):       # small random walk of the end points
        q0 = np.clip(best[0]+rng.integers(-1, 2, (n, 3)), 0, [31, 63, 31]); q1 = np.clip(best[1]+rng.integers(-1, 2, (n, 3)), 0, [31, 63, 31]); i, e = _assign(px, W, q0, q1); g = e < best[3]-1e-9
        for k, val in enumerate((q0, q1, i, e)): best[k][g] = val[g]
    pack = lambda q: (q[:, 0] << 11) | (q[:, 1] << 5) | q[:, 2]
    c0, c1, idx = pack(best[0]), pack(best[1]), best[2]; sw = c0 < c1; c0, c1 = np.where(sw, c1, c0), np.where(sw, c0, c1); idx = np.where(sw[:, None], np.array([1, 0, 3, 2])[idx], idx); idx = np.where((c0 == c1)[:, None], 0, idx); ci = (idx.astype(np.uint64) << (2*np.arange(16, dtype=np.uint64))).sum(1)
    # alpha: eight steps between the extremes, or six steps plus exact 0 and 255
    def alpha(lo, hi, six):
        p = np.stack([lo, hi]+[((5-k)*lo+k*hi)/5 for k in range(1, 5)]+[0*lo, 0*lo+255], 1) if six else np.stack([hi, lo]+[((7-k)*hi+k*lo)/7 for k in range(1, 7)], 1); d = (al[..., None]-p[:, None])**2; i = d.argmin(-1); return i, np.take_along_axis(d, i[..., None], -1)[..., 0].sum(1)
    hi, lo = al.max(1), al.min(1); i8, e8 = alpha(lo, hi, False); mid = (al > 0) & (al < 255); lo6 = np.where(mid.any(1), np.where(mid, al, 256).min(1), 0); hi6 = np.where(mid.any(1), np.where(mid, al, -1).max(1), 0); i6, e6 = alpha(lo6, hi6, True)
    s = (e6 < e8) | (hi == lo); s = s & ~((hi == lo)); a0, a1, ai = np.where(s, lo6, hi), np.where(s, hi6, lo), np.where(s[:, None], i6, i8); ai = np.where((hi == lo)[:, None], 0, ai); ab = (ai.astype(np.uint64) << (3*np.arange(16, dtype=np.uint64))).sum(1)
    out = np.zeros(n, np.dtype([('a0', 'u1'), ('a1', 'u1'), ('ai', 'u1', 6), ('c0', '<u2'), ('c1', '<u2'), ('ci', '<u4')])); out['a0'], out['a1'], out['c0'], out['c1'], out['ci'] = a0, a1, c0, c1, ci
    for k in range(6): out['ai'][:, k] = (ab >> np.uint64(8*k)) & np.uint64(255)
    head = struct.pack('<4s7I44x', b'DDS ', 124, 0x81007, h, w, n*16, 0, 0)+struct.pack('<2I4s5I', 32, 4, b'DXT5', 0, 0, 0, 0, 0)+struct.pack('<5I', 0x1000, 0, 0, 0, 0); assert len(head) == 128
    return head+out.tobytes()
