"""The game's portrait shader on the CPU (numba): rasteriser, lights, cubemap, shadows, SSAO, tone curve.

Follows jomini/portrait.shader, portrait_accessory_variation.fxh, cw/lighting.fxh, cw/shadow.fxh,
jomini/ssao.shader and restorescene.shader. World space as in the game: x to the viewer's right,
y up, z away from the viewer (the character looks at -z), left-handed, centimetres.
"""
import math

import threads  # before numba
import numba as nb
import numpy as np

FAST = dict(cache=True, fastmath=True)


# ---------------------------------------------------------------- raster
@nb.njit(parallel=True, **FAST)
def raster(sx, sy, iw, tri, mat, alpha_tex, uv, tex, toff, tdim, w, h, bands, lod_bias):
    """Nearest triangle and barycentrics per sample. iw = 1/view depth. alpha_tex[mat] >= 0 cuts holes."""
    ids = np.full((h, w), -1, np.int32)
    zb = np.zeros((h, w), np.float32)
    b0 = np.zeros((h, w), np.float32)
    b1 = np.zeros((h, w), np.float32)
    nt = tri.shape[0]
    for band in nb.prange(bands):
        y_lo, y_hi = band * h // bands, (band + 1) * h // bands
        for t in range(nt):
            i, j, k = tri[t, 0], tri[t, 1], tri[t, 2]
            if iw[i] <= 0 or iw[j] <= 0 or iw[k] <= 0:
                continue
            x0, y0, x1, y1, x2, y2 = sx[i], sy[i], sx[j], sy[j], sx[k], sy[k]
            ymin, ymax = min(y0, y1, y2), max(y0, y1, y2)
            if ymax < y_lo or ymin > y_hi:
                continue
            area = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
            if area == 0:
                continue
            m = mat[t]
            if area < 0 and alpha_tex[m] < 0:     # back face (screen y runs down)
                continue
            xmin, xmax = min(x0, x1, x2), max(x0, x1, x2)
            xa, xb = max(0, int(math.floor(xmin))), min(w - 1, int(math.ceil(xmax)))
            ya, yb = max(y_lo, int(math.floor(ymin))), min(y_hi - 1, int(math.ceil(ymax)))
            inv = 1.0 / area
            for y in range(ya, yb + 1):
                py = y + 0.5
                for x in range(xa, xb + 1):
                    px = x + 0.5
                    l0 = ((x1 - px) * (y2 - py) - (x2 - px) * (y1 - py)) * inv
                    l1 = ((x2 - px) * (y0 - py) - (x0 - px) * (y2 - py)) * inv
                    l2 = 1.0 - l0 - l1
                    if l0 < 0 or l1 < 0 or l2 < 0:
                        continue
                    z = l0 * iw[i] + l1 * iw[j] + l2 * iw[k]
                    if z <= zb[y, x]:
                        continue
                    p0, p1 = l0 * iw[i] / z, l1 * iw[j] / z
                    if alpha_tex[m] >= 0:
                        u = uv[i, 0] * p0 + uv[j, 0] * p1 + uv[k, 0] * (1 - p0 - p1)
                        v = uv[i, 1] * p0 + uv[j, 1] * p1 + uv[k, 1] * (1 - p0 - p1)
                        a = _texel(tex, toff, tdim, alpha_tex[m], u, v, 0.0, 3)
                        if a < 0.5:
                            continue
                    zb[y, x] = z
                    ids[y, x] = t
                    b0[y, x], b1[y, x] = p0, p1
    return ids, zb, b0, b1


@nb.njit(parallel=True, **FAST)
def depth_only(sx, sy, d, tri, w, h, bands):
    """Shadow map: smallest linear depth per texel."""
    zb = np.full((h, w), 1e9, np.float32)
    for band in nb.prange(bands):
        y_lo, y_hi = band * h // bands, (band + 1) * h // bands
        for t in range(tri.shape[0]):
            i, j, k = tri[t, 0], tri[t, 1], tri[t, 2]
            x0, y0, x1, y1, x2, y2 = sx[i], sy[i], sx[j], sy[j], sx[k], sy[k]
            ymin, ymax = min(y0, y1, y2), max(y0, y1, y2)
            if ymax < y_lo or ymin > y_hi:
                continue
            area = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
            if area <= 0:
                continue
            inv = 1.0 / area
            for y in range(max(y_lo, int(ymin)), min(y_hi - 1, int(ymax) + 1) + 1):
                for x in range(max(0, int(min(x0, x1, x2))), min(w - 1, int(max(x0, x1, x2)) + 1) + 1):
                    px, py = x + 0.5, y + 0.5
                    l0 = ((x1 - px) * (y2 - py) - (x2 - px) * (y1 - py)) * inv
                    l1 = ((x2 - px) * (y0 - py) - (x0 - px) * (y2 - py)) * inv
                    l2 = 1.0 - l0 - l1
                    if l0 < 0 or l1 < 0 or l2 < 0:
                        continue
                    z = l0 * d[i] + l1 * d[j] + l2 * d[k]
                    if z < zb[y, x]:
                        zb[y, x] = z
    return zb


# ---------------------------------------------------------------- textures
@nb.njit(inline="always", **FAST)
def _fetch(tex, off, w, h, x, y, c):
    x %= w
    y %= h
    return tex[off + (y * w + x) * 4 + c]


@nb.njit(**FAST)
def _bilinear(tex, off, w, h, u, v, c):
    x, y = u * w - 0.5, v * h - 0.5
    x0, y0 = math.floor(x), math.floor(y)
    fx, fy = x - x0, y - y0
    i, j = int(x0), int(y0)
    a = _fetch(tex, off, w, h, i, j, c) * (1 - fx) + _fetch(tex, off, w, h, i + 1, j, c) * fx
    b = _fetch(tex, off, w, h, i, j + 1, c) * (1 - fx) + _fetch(tex, off, w, h, i + 1, j + 1, c) * fx
    return a * (1 - fy) + b * fy


@nb.njit(**FAST)
def _texel(tex, toff, tdim, t, u, v, lod, c):
    n = tdim[t, 2]
    lod = min(max(lod, 0.0), n - 1.0)
    a = int(lod)
    f = lod - a
    r = _bilinear(tex, toff[t, a], max(1, tdim[t, 0] >> a), max(1, tdim[t, 1] >> a), u, v, c)
    if f > 0 and a + 1 < n:
        r = r * (1 - f) + f * _bilinear(tex, toff[t, a + 1], max(1, tdim[t, 0] >> (a + 1)), max(1, tdim[t, 1] >> (a + 1)), u, v, c)
    return r


@nb.njit(**FAST)
def _sample4(tex, toff, tdim, t, u, v, lod, out):
    for c in range(4):
        out[c] = _texel(tex, toff, tdim, t, u, v, lod, c)


@nb.njit(**FAST)
def _cube_face(x, y, z):
    ax, ay, az = abs(x), abs(y), abs(z)
    if ax >= ay and ax >= az:
        return (0, -z / ax, -y / ax) if x > 0 else (1, z / ax, -y / ax)
    if ay >= az:
        return (2, x / ay, z / ay) if y > 0 else (3, x / ay, -z / ay)
    return (4, x / az, -y / az) if z > 0 else (5, -x / az, -y / az)


@nb.njit(**FAST)
def _cube_dir(f, s, t):
    if f == 0:
        return 1.0, -t, -s
    if f == 1:
        return -1.0, -t, s
    if f == 2:
        return s, 1.0, t
    if f == 3:
        return s, -1.0, -t
    if f == 4:
        return s, -t, 1.0
    return -s, -t, -1.0


@nb.njit(**FAST)
def _cube_fetch(cube, coff, n, f, i, j, c):
    if not (0 <= i < n and 0 <= j < n):       # across an edge: seamless filtering
        x, y, z = _cube_dir(f, 2 * (i + 0.5) / n - 1, 2 * (j + 0.5) / n - 1)
        f, s, t = _cube_face(x, y, z)
        i = min(n - 1, max(0, int((s + 1) * 0.5 * n)))
        j = min(n - 1, max(0, int((t + 1) * 0.5 * n)))
    return cube[coff + ((f * n + j) * n + i) * 3 + c]


@nb.njit(**FAST)
def _cube_level(cube, coffs, size, lev, x, y, z, c):
    n = max(1, size >> lev)
    f, s, t = _cube_face(x, y, z)
    u, v = (s + 1) * 0.5 * n - 0.5, (t + 1) * 0.5 * n - 0.5
    i, j = int(math.floor(u)), int(math.floor(v))
    fx, fy = u - i, v - j
    o = coffs[lev]
    return ((_cube_fetch(cube, o, n, f, i, j, c) * (1 - fx) + _cube_fetch(cube, o, n, f, i + 1, j, c) * fx) * (1 - fy)
            + (_cube_fetch(cube, o, n, f, i, j + 1, c) * (1 - fx) + _cube_fetch(cube, o, n, f, i + 1, j + 1, c) * fx) * fy)


@nb.njit(**FAST)
def _cube(cube, coffs, size, x, y, z, lod, c):
    a = int(lod)
    f = lod - a
    r = _cube_level(cube, coffs, size, a, x, y, z, c)
    if f > 1e-4:
        r = r * (1 - f) + f * _cube_level(cube, coffs, size, a + 1, x, y, z, c)
    return r


# ---------------------------------------------------------------- shading
@nb.njit(**FAST)
def _light(alb, spec, rough, n, v, lx, ly, lz, ir, ig, ib, out):
    """CalculateLightingFromLight with PDX_SimpleLighting."""
    hx, hy, hz = v[0] + lx, v[1] + ly, v[2] + lz
    q = 1 / math.sqrt(hx * hx + hy * hy + hz * hz)
    hx, hy, hz = hx * q, hy * q, hz * q
    ndl = min(1.0, max(0.0, n[0] * lx + n[1] * ly + n[2] * lz)) + 1e-5
    ndh = min(1.0, max(0.0, n[0] * hx + n[1] * hy + n[2] * hz))
    ldh = min(1.0, max(0.0, lx * hx + ly * hy + lz * hz))
    al = 0.03 + 0.97 * rough
    a2 = al * al
    f = (ndh * a2 - ndh) * ndh + 1.0
    d = a2 / (math.pi * f * f)
    k = rough * 0.5
    k2 = k * k
    vis = 0.25 / (ldh * ldh * (1 - k2) + k2)
    p5 = (1 - ldh) ** 5
    inten = (ir, ig, ib)
    for c in range(3):
        fr = spec[c] + (1 - spec[c]) * p5
        out[c] += (alb[c] / math.pi + d * vis * fr) * inten[c] * ndl


@nb.njit(parallel=True, **FAST)
def shade(ids, b0, b1, pos, nor, tan, bit, uv0, uv1, tri, mat, mtex, mkind, mpal, mint, pat, patrow, tlod0, tlod1,
          tex, toff, tdim, cube, coffs, csize, cint, cam, lights, shadow, sview, sproj, sfade, show):
    """Radiance per sample. mtex[m] = diffuse, normal, properties, ssao colour, pattern mask;
    mkind: 0 attachment, 1 skin, 2 hair, 3 eye. pat[m, slot] = scale, rotation, offset x, y, colour mask, normal,
    properties (texture numbers), use opacity. patrow[m, 16, 3] = palette row (linear)."""
    h, w = ids.shape
    out = np.zeros((h, w, 3), np.float32)
    ssc = np.ones((h, w, 4), np.float32)
    disc = np.empty((24, 2))
    for i in range(24):
        r = math.sqrt((i + 0.5) / 24)
        disc[i, 0], disc[i, 1] = r * math.cos(i * 2.39996), r * math.sin(i * 2.39996)
    sn = shadow.shape[0]
    for y in nb.prange(h):
        dif, prp, nrm, msk, pcm, ppr, pno = (np.empty(4), np.empty(4), np.empty(4), np.empty(4), np.empty(4), np.empty(4), np.empty(4))
        P, N, T, B, V, n = np.empty(3), np.empty(3), np.empty(3), np.empty(3), np.empty(3), np.empty(3)
        alb, spec, rad = np.empty(3), np.empty(3), np.empty(3)
        for x in range(w):
            t = ids[y, x]
            if t < 0:
                continue
            i, j, k = tri[t, 0], tri[t, 1], tri[t, 2]
            p0, p1 = b0[y, x], b1[y, x]
            p2 = 1 - p0 - p1
            m = mat[t]
            for c in range(3):
                P[c] = pos[i, c] * p0 + pos[j, c] * p1 + pos[k, c] * p2
                N[c] = nor[i, c] * p0 + nor[j, c] * p1 + nor[k, c] * p2
                T[c] = tan[i, c] * p0 + tan[j, c] * p1 + tan[k, c] * p2
                B[c] = bit[i, c] * p0 + bit[j, c] * p1 + bit[k, c] * p2
            u = uv0[i, 0] * p0 + uv0[j, 0] * p1 + uv0[k, 0] * p2
            v = uv0[i, 1] * p0 + uv0[j, 1] * p1 + uv0[k, 1] * p2
            for q in (N, T, B):
                s = 1 / math.sqrt(q[0] ** 2 + q[1] ** 2 + q[2] ** 2 + 1e-20)
                q[0] *= s
                q[1] *= s
                q[2] *= s
            lod = tlod0[t]
            _sample4(tex, toff, tdim, mtex[m, 0], u, v, lod + 0.5 * math.log2(tdim[mtex[m, 0], 0] * tdim[mtex[m, 0], 1]), dif)
            _sample4(tex, toff, tdim, mtex[m, 1], u, v, lod + 0.5 * math.log2(tdim[mtex[m, 1], 0] * tdim[mtex[m, 1], 1]), nrm)
            _sample4(tex, toff, tdim, mtex[m, 2], u, v, lod + 0.5 * math.log2(tdim[mtex[m, 2], 0] * tdim[mtex[m, 2], 1]), prp)
            nx, ny = nrm[1] * 2 - 1, -(nrm[3] * 2 - 1)
            nz = math.sqrt(max(0.0, 1 - nx * nx - ny * ny))
            sss = 0.0
            if mkind[m] == 0:
                prp[0] = 1.0
                if mtex[m, 4] >= 0:                   # ApplyVariationPatterns
                    _sample4(tex, toff, tdim, mtex[m, 4], min(max(u, 0.0), 1.0), min(max(v, 0.0), 1.0), lod + 0.5 * math.log2(tdim[mtex[m, 4], 0] * tdim[mtex[m, 4], 1]), msk)
                    uu = uv1[i, 0] * p0 + uv1[j, 0] * p1 + uv1[k, 0] * p2
                    vv = uv1[i, 1] * p0 + uv1[j, 1] * p1 + uv1[k, 1] * p2
                    d0, d1, d2, d3 = 1.0, 1.0, 1.0, 1.0
                    n0, n1, n2 = 0.0, 0.0, 1.0
                    q0, q1, q2, q3 = prp[0], prp[1], prp[2], prp[3]
                    for s_ in range(4):
                        a = msk[s_]
                        if a <= 0:
                            continue
                        sc, ro = pat[m, s_, 0], pat[m, s_, 1]
                        co, si = math.cos(ro), math.sin(ro)
                        a0, a1 = uu - 0.5, vv - 0.5
                        a0, a1 = a0 * co - a1 * si, a0 * si + a1 * co
                        a0, a1 = a0 / sc + 0.5 + pat[m, s_, 2], a1 / sc + 0.5 + pat[m, s_, 3]
                        t0, t1, t2 = int(pat[m, s_, 4]), int(pat[m, s_, 5]), int(pat[m, s_, 6])
                        l1 = tlod1[t] - math.log2(abs(sc)) + math.log2(tdim[t0, 0])
                        _sample4(tex, toff, tdim, t0, a0, a1, l1, pcm)
                        _sample4(tex, toff, tdim, t1, a0, a1, l1, pno)
                        _sample4(tex, toff, tdim, t2, a0, a1, l1, ppr)
                        c0, c1, c2, ca = 1.0, 1.0, 1.0, 0.0
                        for e in range(4):
                            if pcm[e] > 0:
                                c0 += (patrow[m, s_ * 4 + e, 0] - c0) * pcm[e]
                                c1 += (patrow[m, s_ * 4 + e, 1] - c1) * pcm[e]
                                c2 += (patrow[m, s_ * 4 + e, 2] - c2) * pcm[e]
                                ca = max(ca, pcm[e])
                        ea = pno[2] if pat[m, s_, 7] > 0 else 1.0
                        gx, gy = pno[1] * 2 - 1, -(pno[3] * 2 - 1)
                        g = gx * gx + gy * gy
                        f = min(max((g - 0.0004) / 0.0025, 0.0), 1.0)
                        f = f * f * (3 - 2 * f) * ca
                        gx, gy = gx * f, gy * f
                        gz = math.sqrt(max(0.0, 1 - gx * gx - gy * gy))
                        d0, d1, d2, d3 = d0 + (c0 - d0) * a, d1 + (c1 - d1) * a, d2 + (c2 - d2) * a, d3 + (ea - d3) * a
                        n0, n1, n2 = n0 + (gx - n0) * a, n1 + (gy - n1) * a, n2 + (gz - n2) * a
                        q0, q1, q2, q3 = q0 + (ppr[0] - q0) * a, q1 + (ppr[1] - q1) * a, q2 + (ppr[2] - q2) * a, q3 + (ppr[3] - q3) * a
                    dif[0], dif[1], dif[2], dif[3] = dif[0] * d0 * q0, dif[1] * d1 * q0, dif[2] * d2 * q0, dif[3] * d3
                    nx, ny, nz = nx + n0, ny + n1, nz * n2
                    s = 1 / math.sqrt(nx * nx + ny * ny + nz * nz)
                    nx, ny, nz = nx * s, ny * s, nz * s
                    prp[0], prp[1], prp[2], prp[3] = q0, q1, q2, q3
                ssc[y, x, 0] = ssc[y, x, 1] = ssc[y, x, 2] = 0.0
            else:
                blend = nrm[2] if mkind[m] == 2 else dif[3]
                if blend != 0:
                    e = mint[m, 0] + blend * (mint[m, 1] - mint[m, 0])
                    for c in range(3):
                        dif[c] += (dif[c] * mpal[m, c] - dif[c]) * e
                if mkind[m] == 1:
                    sss = prp[0]
                if mtex[m, 3] >= 0:
                    _sample4(tex, toff, tdim, mtex[m, 3], u, v, lod + 0.5 * math.log2(tdim[mtex[m, 3], 0] * tdim[mtex[m, 3], 1]), msk)
                    for c in range(3):
                        ssc[y, x, c] = msk[c] * mpal[m, c]
                    ssc[y, x, 3] = msk[3]
            s = 0.0
            for c in range(3):
                n[c] = nx * T[c] + ny * B[c] + nz * N[c]
                V[c] = cam[c] - P[c]
            s = 1 / math.sqrt(n[0] ** 2 + n[1] ** 2 + n[2] ** 2)
            q = 1 / math.sqrt(V[0] ** 2 + V[1] ** 2 + V[2] ** 2)
            for c in range(3):
                n[c] *= s
                V[c] *= q
            pr = min(max(prp[3], 0.0), 1.0)
            if show == 1:                             # shape only
                dif[0] = dif[1] = dif[2] = 0.13
                prp[1], prp[2] = 0.25, 0.0
                pr = 0.7
            elif show == 2:                           # shape without normal map
                dif[0] = dif[1] = dif[2] = 0.13
                prp[1], prp[2] = 0.25, 0.0
                pr = 0.7
                for c in range(3):
                    n[c] = N[c]
            elif show == 3:
                for c in range(3):
                    out[y, x, c] = dif[c]
                continue
            ro = pr * pr
            for c in range(3):
                alb[c] = dif[c] * (1 - prp[2])
                spec[c] = 0.25 * prp[1] * (1 - prp[2]) + dif[c] * prp[2]
                rad[c] = 0.0
            # cubemap
            ndv = n[0] * V[0] + n[1] * V[1] + n[2] * V[2]
            r0, r1, r2 = 2 * ndv * n[0] - V[0], 2 * ndv * n[1] - V[1], 2 * ndv * n[2] - V[2]
            sm = min(max(1 - ro, 0.0), 1.0)
            lf = sm * (math.sqrt(sm) + ro)
            d0, d1, d2 = n[0] + (r0 - n[0]) * lf, n[1] + (r1 - n[1]) * lf, n[2] + (r2 - n[2]) * lf
            s = 1 / math.sqrt(d0 * d0 + d1 * d1 + d2 * d2)
            d0, d1, d2 = d0 * s, d1 * s, d2 * s
            ndr = min(1.0, max(0.0, n[0] * d0 + n[1] * d1 + n[2] * d2))
            fade = 1 / (ro * ro + 1)
            mip = pr * (1.7 - 0.7 * pr) * 7.0
            for c in range(3):
                rad[c] += _cube(cube, coffs, csize, n[0], n[1], n[2], 7.0, c) * cint * alb[c]
                fr = spec[c] + (1 - spec[c]) * (1 - ndr) ** 5
                rad[c] += _cube(cube, coffs, csize, d0, d1, d2, mip, c) * cint * fade * fr
            # shadow term (PCF disc; more taps than the game, which adds noise instead)
            sh = 1.0
            if sn > 1:
                sx = sview[0, 0] * P[0] + sview[0, 1] * P[1] + sview[0, 2] * P[2] + sview[0, 3]
                sy = sview[1, 0] * P[0] + sview[1, 1] * P[1] + sview[1, 2] * P[2] + sview[1, 3]
                sz = sview[2, 0] * P[0] + sview[2, 1] * P[1] + sview[2, 2] * P[2] + sview[2, 3]
                if sz > 1:
                    su, sv = (0.5 + 0.5 * sproj * sx / sz) * sn, (0.5 - 0.5 * sproj * sy / sz) * sn
                    lit = 0.0
                    ndl = abs(N[0] * lights[0, 3] + N[1] * lights[0, 4] + N[2] * lights[0, 5])
                    bias = 0.25 + 0.5 * math.sqrt(max(0.0, 1 - ndl * ndl)) / max(ndl, 0.2)
                    for e in range(24):
                        a0, a1 = int(su + disc[e, 0] * 4.0), int(sv + disc[e, 1] * 4.0)
                        if 0 <= a0 < sn and 0 <= a1 < sn:
                            lit += 1.0 if sz - bias <= shadow[a1, a0] else 0.0
                        else:
                            lit += 1.0
                    sh = 1 + (lit / 24 - 1) * sfade
            for e in range(lights.shape[0]):          # kind, shadowed, -, dir xyz, colour rgb, pos xyz, radius, falloff, inner, outer
                L = lights[e]
                if L[0] == 0:
                    continue
                g = sh if L[1] > 0.5 else 1.0
                if L[0] == 1:
                    _light(alb, spec, ro, n, V, L[3], L[4], L[5], L[6] * g, L[7] * g, L[8] * g, rad)
                else:
                    l0, l1, l2 = L[9] - P[0], L[10] - P[1], L[11] - P[2]
                    d = math.sqrt(l0 * l0 + l1 * l1 + l2 * l2)
                    l0, l1, l2 = l0 / d, l1 / d, l2 / d
                    a = min(1.0, max(0.0, (L[12] - d) / L[13])) if L[13] != 0 else 1.0
                    if L[0] == 2:
                        pdl = l0 * L[3] + l1 * L[4] + l2 * L[5]
                        f = min(1.0, max(0.0, (pdl - L[15]) / (L[14] - L[15])))
                        a *= f * f * (3 - 2 * f)
                    if a > 0:
                        a *= g
                        _light(alb, spec, ro, n, V, l0, l1, l2, L[6] * a, L[7] * a, L[8] * a, rad)
            if sss > 0:                               # FAKE_SSS_EMISSIVE
                mx, mn = max(dif[0], dif[1], dif[2]), 0.0
                if mx > 0:
                    for c in range(3):
                        rad[c] += dif[c] / mx * sss * 0.5 * alb[c]
            for c in range(3):
                out[y, x, c] = rad[c]
    return out, ssc


@nb.njit(parallel=True, **FAST)
def ssao(depth, radius, max_radius, depth_distance, max_depth, bias, power, samples):
    """depth: view depth per pixel (1e9 = background)."""
    h, w = depth.shape
    out = np.ones((h, w), np.float32)
    for y in nb.prange(h):
        for x in range(w):
            d = depth[y, x]
            if d > 1e8:
                continue
            a = ((x * 73856093) ^ (y * 19349663)) % 1024 / 1024 * 2 * math.pi
            r = min(radius / d, max_radius) * h
            ao = 0.5
            for i in range(samples):
                q = math.sqrt((i + 0.5) / samples)
                sx, sy = x + math.cos(a + i * 2.39996) * q * r, y + math.sin(a + i * 2.39996) * q * r
                e = depth[min(h - 1, max(0, int(sy + 0.5))), min(w - 1, max(0, int(sx + 0.5)))]
                diff = d - e
                sphere = math.sqrt(max(1e-4, 1 - q * q)) * depth_distance
                o = min(1.0, max(0.0, diff / sphere + 0.5))
                ao += o * min(1.0, max(0.0, (max_depth - diff) / max_depth))
            ao = 1 - ao / (samples + 1)
            out[y, x] = min(1.0, max(0.0, ao + bias) ** power)
    return out


def tone(c, p):
    """Uncharted 2 curve with the portraits' own numbers, then saturation, value, colour balance."""
    a, b, cc, d, e, f, white = p
    g = lambda x: (x * (a * x + cc * b) + d * e) / (x * (a * x + b) + d * f) - e / f
    c = np.clip(g(2.0 * c) / g(white), 0, 1) ** (1 / 2.2)
    mx, mn = c.max(-1, keepdims=True), c.min(-1, keepdims=True)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-9), 0)
    new = np.clip(sat * 1.05, 0, 1)
    c = mx - (mx - c) * np.where(sat > 0, new / np.maximum(sat, 1e-9), 1)
    return np.clip(np.clip(c * 1.05, 0, 1) * np.array([0.95, 1.0, 1.0]), 0, 1)
