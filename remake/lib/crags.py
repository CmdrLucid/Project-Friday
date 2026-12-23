"""crags.py - rock walls of the outdoor rooms: small round ochre stones as drawn in the original, on big broken blocks that stand out and leave mossy shoulders, a band of earth under the turf (both taken over from Massan's rock).
crag(P, faces, ...) works on coarse faces; wall(P, edges, tops) makes them from the map's cell sides."""
import math, os, sys
from random import Random
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "recipes"))
import numpy as np
import massan_homes as home, massan_rock as rock
from gameprop import Paint, material
from joinery import own
from groundkit import tilenoise, grass
from mathutils import Vector as V3

def cells2(x, y, S, s, k):    # round stones side by side (the picture tiles): distance to the next joint 0..1, a number per stone
    m = int(round(S / s)); g = np.random.default_rng(k); J = g.uniform(.12, .88, (m, m, 2)); W = g.uniform(0, 1, (m, m)); X, Y = x * m / S, y * m / S; a, b = np.floor(X).astype(int), np.floor(Y).astype(int); f1 = np.full(x.shape, 9.0); f2 = f1.copy(); w = np.zeros(x.shape)
    for i in range(-1, 2):
        for j in range(-1, 2):
            q = J[(b + j) % m, (a + i) % m]; d = np.hypot(a + i + q[..., 0] - X, b + j + q[..., 1] - Y); new = d < f1; f2 = np.where(new, f1, np.minimum(f2, d)); w = np.where(new, W[(b + j) % m, (a + i) % m], w); f1 = np.where(new, d, f1)
    return np.clip(f2 - f1, 0, 1), w

def rock_mat(P, name="route_rock", k=1.0):
    """ochre rock of small round stones, cream where the light falls, dark joints, moss in the joints and in patches (as drawn)"""
    def make():
        S = 128; p = Paint(S, S, (184, 134, 66), 8, .0, 71); t = tilenoise(p.x, p.y, S); wx, wy = (p.x + 1.6 * t(5, 31)) % S, (p.y + 1.6 * t(5, 32)) % S
        a, wa = cells2(wx, wy, S, 5.8, 33); b, wb = cells2(wx, wy, S, 2.9, 34); f = .82 + .24 * wa + .13 * wb + .15 * t(22, 21) + .06 * t(1, 24); p.c *= f[..., None]
        def lay(m, col): m = np.clip(m, 0, 1)[..., None]; p.c = p.c * (1 - m) + np.array(col, float) * m
        lay((np.clip(a / .45, 0, 1) - .55) * 1.3 * np.clip(wa * 1.6 - .5 + .4 * t(9, 27), 0, 1), (226, 188, 118))
        lay(.60 * np.clip(t(16, 25) * .8 + t(4, 26) * .6 + .02, 0, 1) * (1.15 - np.clip(a / .4, 0, 1) * .5), (104, 112, 44))
        ja, jb = np.exp(-(a / .10) ** 2), np.exp(-(b / .12) ** 2); lay(.24 * jb, (124, 92, 42)); lay(.30 * ja, (92, 74, 34))
        return material(name, p.c * k, .96, normal=(np.clip(a / .4, 0, 1) ** .5 * 1.3 + np.clip(b / .4, 0, 1) ** .5 * .4 + t(1, 24) * .2) * 2.0)
    return own(P, name, make)

def stones(Q, s, seed=0.0, edge=.42, bend=.22):
    """rounded lumps packed in space: (height 0 in the joint .. 1, a number per lump) at the points Q (n x 3); from the place alone, so neighbours fit together"""
    X = Q / np.array(s); X = X + bend * np.sin(X[:, [1, 2, 0]] * 2.1 + 1.0); I = np.floor(X); f1 = np.full(len(X), 9.0); f2 = f1.copy(); w = np.zeros(len(X))
    def hsh(c, k): v = np.sin(c[:, 0] * 127.1 + c[:, 1] * 311.7 + c[:, 2] * 74.7 + k * 53.3 + seed) * 43758.5453; return v - np.floor(v)
    for i in range(-1, 2):
        for j in range(-1, 2):
            for l in range(-1, 2):
                c = I + np.array((i, j, l)); q = c + np.stack([hsh(c, k) for k in (0, 1, 2)], 1) * .8 + .1; d = np.sqrt(((q - X) ** 2).sum(1)); new = d < f1; f2 = np.where(new, f1, np.minimum(f2, d)); f1 = np.where(new, d, f1); w = np.where(new, hsh(c, 5), w)
    return np.clip((f2 - f1) / edge, 0, 1) ** .55, w

def crag(P, T, slot, g_slot, L=4.1, flat=8.5, amp=2.6):
    """T = [(three points anticlockwise, slot or None, z foot, z top, 1 = nobody walks on top)].  Every edge is halved by its own length alone (no gaps), then every point moves outwards; what then looks up becomes turf"""
    key = lambda p: (round(p[0], 2), round(p[1], 2), round(p[2], 2)); Vx = {}; pts = []; info = []; F = []
    def vid(p, zf, zt, so):
        k = key(p); i = Vx.get(k)
        if i is None: i = Vx[k] = len(pts); pts.append(tuple(p)); info.append([zf, zt, so])
        else: info[i][0] = min(info[i][0], zf); info[i][1] = max(info[i][1], zt); info[i][2] = min(info[i][2], so)
        return i
    st = [(tuple(tuple(p) for p in t[0]),) + tuple(t[1:]) for t in T]; long_ = lambda a, b: math.dist(a, b) > (L if abs(a[2] - b[2]) > 1.5 else flat)
    def mid(a, b): a, b = sorted((a, b)); return tuple((u + v) / 2 for u, v in zip(a, b))
    while st:
        (a, b, c), sl, zf, zt, so = st.pop(); e = [long_(a, b), long_(b, c), long_(c, a)]; n = sum(e)
        if not n: F.append(([vid(q, zf, zt, so) for q in (a, b, c)], sl)); continue
        if n == 3: x, y, z = mid(a, b), mid(b, c), mid(c, a); new = ((a, x, z), (x, b, y), (z, y, c), (x, y, z))
        else:
            while not (e[0] and not e[2]): a, b, c = b, c, a; e = e[1:] + e[:1]              # turn: a b is split, c a is not
            x = mid(a, b)
            if n == 1: new = ((a, x, c), (x, b, c))
            else: y = mid(b, c); new = ((x, b, y), (a, x, y), (a, y, c))
        st += [(q, sl, zf, zt, so) for q in new]
    Q = np.array(pts); Z = np.array(info); I = np.array([f[0] for f in F])
    def normals(Q):
        N = np.zeros_like(Q); nn = np.cross(Q[I[:, 1]] - Q[I[:, 0]], Q[I[:, 2]] - Q[I[:, 0]])
        for k in range(3): np.add.at(N, I[:, k], nn)
        return N / np.maximum(1e-6, np.linalg.norm(N, axis=1))[:, None], nn / np.maximum(1e-6, np.linalg.norm(nn, axis=1))[:, None]
    N, _n0 = normals(Q); _n0 = _n0[:, 2]; H = np.maximum(1, Z[:, 1] - Z[:, 0]); t = np.clip((Q[:, 2] - Z[:, 0]) / H, 0, 1); steep = np.clip((.93 - N[:, 2]) / .5, 0, 1); top = np.clip((Z[:, 1] - Q[:, 2]) / 3.0, .12, 1)
    a, _ = stones(Q, (9, 9, 7)); b, _ = stones(Q, (4.6, 4.6, 3.8), 7.0); c, w = stones(Q, (33, 33, 40), 3.0, .16, .30); c2, w2 = stones(Q, (17, 17, 21), 11.0, .2, .30)      # stones, pebbles, big blocks, broken blocks
    soft = Z[:, 2]; Nh = N * np.array((1, 1, 0)); lh = np.linalg.norm(Nh, axis=1); Nh /= np.maximum(1e-6, lh)[:, None]; side = np.clip(lh * 1.45, 0, 1); k = np.clip((H - 20) / 40, 0, 1) * soft
    big = np.clip(H * .15 - .6, 0, 6) * (.7 * c * w + .3 * c2 * w2) * (1.12 - .5 * t); d = steep * top * (.3 + amp * np.clip(H / 20, .55, 1) * (a * .72 + .26 * b) + big); D = N * d[:, None] * np.array((1, 1, .45))
    D -= Nh * (k * side * (10 + 3 * t))[:, None]; D[:, 2] -= k * side * np.clip(t - .7, 0, 1) / .3 * H * (.05 + .10 * w)            # nobody walks on top: the wall steps back and leans, the big blocks of lumps() stand before it
    Q = Q + D; _q, nf = normals(Q)
    for (f, sl), nz in zip(F, nf[:, 2]): q = [V3(Q[i]) for i in f]; P.face(q, [((v.x + v.y) / 128, v.z / 128) for v in q], sl if sl is not None and (sl != g_slot or nz > .6) else slot)
    return len(F)

def runs(E):
    """cell sides in one line with the same heights become one wall: [from, to, edge, axis]"""
    def key(e): d = (e["b"][0] - e["a"][0], e["b"][1] - e["a"][1]); ax = 0 if abs(d[0]) > 1 else 1; return ax, round(d[ax]) > 0, round(e["a"][1 - ax]), round(e["zt"], 1), round(e["zf"], 1), e["soft"], e["plain"]
    D = {}
    for e in E: D.setdefault(key(e), []).append(e)
    out = []
    for k in sorted(D):
        c = k[0]; cur = None
        for e in sorted(D[k], key=lambda e: min(e["a"][c], e["b"][c])):
            lo, hi = sorted((e["a"][c], e["b"][c]))
            if cur and abs(cur[1] - lo) < .5: cur[1] = hi
            else: cur = [lo, hi, e, c]; out.append(cur)
    return out

def lumps(P, E, slot, g_slot, seed=3):
    """the big broken blocks of Massan's rock (recipes/massan_rock.py ledge) before every wall higher than 26, with moss and grass on their shoulders"""
    M = rock.mesh = home.Surface(); rock.shades = []; rock.foliage = set(); rock.caps = set(); rng = Random(seed)
    for lo, hi, e, c in runs(E):
        H = e["zt"] - e["zf"]; L = hi - lo
        if e["plain"] or H < (9 if e["soft"] else 26): continue
        a, b = V3(e["a"]), V3(e["b"]); d_ = (b - a).normalized(); nx, ny = round(d_.y), round(-d_.x); line = a[1 - c]; soft = e["soft"]; w0 = min(27, 7 + H * .2)
        def block(s, w, d, top, out, back, green, foot=0.0):
            m = out - d * 1.1 - back; x, y = (s, line + ny * m) if c == 0 else (line + nx * m, s); u, v = (w, d) if c == 0 else (d, w); q = .18 * rng.uniform(.3, 1) if soft else .08; tilt = (rng.uniform(-q, q), rng.uniform(-q, q)); z = e["zf"] + top
            if not soft: z = min(z, e["zt"] - 2 - abs(tilt[0]) * u - abs(tilt[1]) * v)
            if z - e["zf"] - foot > 5: rock.ledge(x, y, e["zf"] + foot - 1.5, z, u, v, (-nx * back, -ny * back), tilt, rng.randrange(20, 9000), 1, (rng.uniform(0, 6.2), rng.uniform(.80, .97)) if green else None)
        def row(step, w, h, out, green, foot=0.0, gaps=.0):
            k = max(1, round(L / (w0 * step)))
            for i in range(k):
                if rng.random() < gaps: continue
                q = w0 * rng.uniform(*w); q = min(q, L * .62); block(lo + (i + .5 + rng.uniform(-.2, .2)) * L / k, q, q * rng.uniform(.6, .8), H * rng.uniform(*h), rng.uniform(*out) * (min(1, H / 50) if soft else 1), H * .05 if soft else min(2, H * .04), rng.random() < green, foot)
        if soft: row(1.42, (.72, 1.0), (.70, 1.14) if H > 40 else (.6, 1.5), (-5, 6), .55)
        else: row(1.9, (.6, .95), (.55, .95), (4, 6.5), .3, gaps=.15)
        row(1.9, (.5, .8), (.24, .62), (5, 9.5) if soft else (4, 6.5), .6, gaps=.12)
        if H > 70: row(2.6, (.5, .7), (.62, .86), (2, 8) if soft else (4, 6.5), .5, H * .3, .1)
    for i, f in enumerate(M.f): P.face([V3(M.v[k]) for k in f], [((M.v[k].x + M.v[k].y) / 128, M.v[k].z / 128) for k in f], g_slot if i in rock.foliage or i in rock.caps else slot)
    return len(M.f)

def wall(P, E, tops, earth):
    """E = [dict(a, b, zt, zf, soft, plain)]: one cell side each, the LOWER side on the right hand of a -> b; soft = bare rock on top, plain = step in a path (earth only); tops = [(x0, y0, x1, y1, z, turf)] rock seen from above; earth = slot of the band under the turf"""
    # tone of the wall behind the blocks: .62 until 2026-12-23, user: "zu fleckig", two strongly contrasting colours
    r, g = rock_mat(P), grass(P); dark = rock_mat(P, "route_rock_deep", .88) if any(e["soft"] and e["zt"] - e["zf"] > 40 for e in E) else r; T = []; area = sum(16 * (e["zt"] - e["zf"]) for e in E); L = 4.1 if area < 60000 else 5.8 if area < 120000 else 8.0; rock.far = area > 120000; print("rock face", round(area))
    for e in E:
        a, b = V3(e["a"]), V3(e["b"]); zf, zt = e["zf"], e["zt"]
        cut = [zf] + [z for z in range(16 * math.ceil((zf + 4) / 16), int(zt) - 3, 16)] + [zt]        # courses at the steps of the map: neighbours of another height share their points
        if not e["soft"] and zt - zf > 7: cut = [z for z in cut[:-1] if z < zt - 6] + [zt - 3.2, zt]
        for z0, z1 in zip(cut, cut[1:]):
            q = [V3((p.x, p.y, z)) for p, z in ((a, z0), (b, z0), (b, z1), (a, z1))]; sl = earth if e["plain"] or not e["soft"] and z0 == zt - 3.2 else dark if e["soft"] and zt - zf > 40 else None; T += [((q[0], q[1], q[2]), sl, zf, zt, int(e["soft"])), ((q[0], q[2], q[3]), sl, zf, zt, int(e["soft"]))]
    for x0, y0, x1, y1, z, turf in tops: q = [V3(p) for p in ((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z))]; T += [((q[0], q[1], q[2]), g if turf else None, z - 8, z + 8, 1), ((q[0], q[2], q[3]), g if turf else None, z - 8, z + 8, 1)]
    return crag(P, T, r, g, L), lumps(P, E, r, g)
