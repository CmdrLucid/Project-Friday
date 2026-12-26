"""fastfield.py   -- the heavy steps of landscape.py on all cores, with the SAME numbers to the last bit as the plain numpy / scipy lines they replace (user 2026-12-26: not half an hour before every test).
Proof: `python3 fastfield.py` compares every function with the plain line on random maps.  Threads are enough: scipy lets go of the interpreter while it filters.  Cores: LAND_CORES (default: all but one)."""
import os
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from scipy import ndimage as ND
CORES = int(os.environ.get("LAND_CORES", 0)) or max(1, (os.cpu_count() or 2) - 1)      # how many cores the land build may use
_pool = ThreadPoolExecutor(CORES)
def _bands(n, least=64):
    k = max(1, min(CORES * 2, n // least)); e = [n * i // k for i in range(k + 1)]; return list(zip(e, e[1:]))
def _all(f, jobs): list(_pool.map(lambda j: f(*j), jobs))
def gauss(a, sigma, mode="reflect"):
    """ND.gaussian_filter of a flat map: every line is filtered for itself, so the lines can be shared out"""
    a = np.asarray(a)
    if a.ndim != 2 or a.size < 200000: return ND.gaussian_filter(a, sigma, mode=mode)
    t = a.dtype if a.dtype.kind == "f" else None
    if t is None: return ND.gaussian_filter(a, sigma, mode=mode)      # whole numbers are cut off by scipy, leave that to it
    mid, out = np.empty(a.shape, t), np.empty(a.shape, t)
    _all(lambda p, q: ND.gaussian_filter1d(a[:, p:q], sigma, axis=0, mode=mode, output=mid[:, p:q]), _bands(a.shape[1]))
    _all(lambda p, q: ND.gaussian_filter1d(mid[p:q], sigma, axis=1, mode=mode, output=out[p:q]), _bands(a.shape[0])); return out
def sample(a, rows, cols, order=1, mode="nearest"):
    """ND.map_coordinates(a, [rows, cols]) with rows / cols as whole maps"""
    if order > 1:
        if mode != "nearest": raise ValueError(mode)
        a = np.pad(np.asarray(a, np.float64), 12, mode="edge"); a = ND.spline_filter(a, order, output=np.float64, mode="nearest"); move = 12      # as scipy does it for "nearest"
    else: move = 0
    out = np.empty(rows.shape, np.float64 if order > 1 else np.asarray(a).dtype)
    _all(lambda p, q: ND.map_coordinates(a, [rows[p:q] + move, cols[p:q] + move], order=order, mode=mode, prefilter=False, output=out[p:q]), _bands(rows.shape[0], 16)); return out
def terraces(hn, levels, K, curl, rounder, shore_, SEA, some_round, smooth, TILE=32, PAD=4):
    """the rounded steps of the rooms: for every height the cells at least so high, softened and cut again.  Only near a step does anything change: each tile goes through the heights that occur in it, the ones below are full steps"""
    H, W = hn.shape; out = np.empty((H * K, W * K)); assert PAD * K >= int(4 * 3.4 + .5)
    def one(y, x):
        a0, b0, a1, b1 = max(0, y - PAD), max(0, x - PAD), min(H, y + TILE + PAD), min(W, x + TILE + PAD); c = hn[a0:a1, b0:b1]; w = (slice(a0 * K, a1 * K), slice(b0 * K, b1 * K)); lo, hi = c.min(), c.max()
        cu, ro, sh = curl[w], rounder[w], shore_[w]; hw = np.full(cu.shape, float(levels[0]))
        for a, b in zip(levels, levels[1:]):
            if lo >= b - .01: hw += b - a; continue
            if hi < b - .01: break
            m0 = np.kron(c >= b - .01, np.ones((K, K))); G = ND.gaussian_filter; m = G(m0, 1.35); m = m + (G(m0, 2.6) - m) * ro if some_round else m; m = m + (G(m0, 3.4) - m) * sh if a < SEA <= b else m; m = np.clip(m + .85 * cu * m * (1 - m), 0, 1); step = b - a
            hw += step * (smooth(.20 + .20 * sh, .80 - .20 * sh, m) if a < SEA <= b else smooth(.20, .80, m)) if step <= 40 else step * smooth(.40, .60, m)
        y1, x1 = min(H, y + TILE), min(W, x + TILE); out[y * K:y1 * K, x * K:x1 * K] = hw[(y - a0) * K:(y1 - a0) * K, (x - b0) * K:(x1 - b0) * K]
    _all(one, [(y, x) for y in range(0, H, TILE) for x in range(0, W, TILE)]); return out
if __name__ == "__main__":
    import time
    r = np.random.default_rng(1); bad = 0
    def same(name, a, b, ta, tb):
        global bad; ok = a.dtype == b.dtype and np.array_equal(a, b); bad += not ok
        print("%-34s %s  plain %.2f s, fast %.2f s%s" % (name, "same" if ok else "DIFFERENT", ta, tb, "" if ok else "  largest %.3g" % np.abs(a.astype(float) - b).max()), flush=True)
    def both(name, f, g): t = time.time(); a = f(); u = time.time(); b = g(); same(name, a, b, u - t, time.time() - u)
    S = (1200, 1600); A = r.uniform(-1, 1, S); F = A.astype(np.float32); B = A > .3
    for s in (1.35, 5, 26): both("gauss %s" % s, lambda: ND.gaussian_filter(A, s), lambda: gauss(A, s)); both("gauss %s, float32" % s, lambda: ND.gaussian_filter(F, s), lambda: gauss(F, s))
    both("gauss nearest", lambda: ND.gaussian_filter(F, 6.5, mode="nearest"), lambda: gauss(F, 6.5, "nearest")); both("gauss of yes / no", lambda: ND.gaussian_filter(B, 3), lambda: gauss(B, 3))
    yy, xx = np.meshgrid(np.arange(S[0], dtype=np.int32), np.arange(S[1], dtype=np.int32), indexing="ij"); both("sample order 1", lambda: ND.map_coordinates(F, [yy + 9 * A, xx - 7 * A], order=1, mode="nearest"), lambda: sample(F, yy + 9 * A, xx - 7 * A))
    g = r.uniform(-1, 1, (40, 50)); R, C = np.meshgrid(np.arange(S[0]) / 37.3 + 1, np.arange(S[1]) / 37.3 + 1, indexing="ij"); both("sample order 3", lambda: ND.map_coordinates(g, [R, C], order=3, mode="nearest"), lambda: sample(g, R, C, 3))
    smooth = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); K = 4; H, W = 300, 400
    hn = np.round(ND.zoom(r.uniform(-60, 400, (H // 20, W // 20)), 20, order=0) / 8) * 8.0 - .4; hn[0, 0] = -26.0; lv = sorted(set(np.round(hn.ravel(), 1))); q = lambda s: ND.gaussian_filter(r.uniform(0, 1, (H * K, W * K)), s).astype(np.float32); cu, ro, sh = q(3) - .5, np.clip(q(9) * 4 - 1.5, 0, 1), np.clip(q(9) * 4 - 1.5, 0, 1)
    def plain():
        hw = np.full((H * K, W * K), float(lv[0])); G = ND.gaussian_filter
        for a, b in zip(lv, lv[1:]):
            m0 = np.kron(hn >= b - .01, np.ones((K, K))); m = G(m0, 1.35); m = m + (G(m0, 2.6) - m) * ro; m = m + (G(m0, 3.4) - m) * sh if a < 0 <= b else m; m = np.clip(m + .85 * cu * m * (1 - m), 0, 1); step = b - a; hw += step * (smooth(.20 + .20 * sh, .80 - .20 * sh, m) if a < 0 <= b else smooth(.20, .80, m)) if step <= 40 else step * smooth(.40, .60, m)
        return hw
    both("terraces (%d heights)" % len(lv), plain, lambda: terraces(hn, lv, K, cu, ro, sh, 0.0, True, smooth)); raise SystemExit(bad > 0)
