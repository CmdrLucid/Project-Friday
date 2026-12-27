#!/usr/bin/env python3
"""dungeon_plan.py [MOST]   -- which rooms of the dungeons can be joined without a change of scene, beyond cavern.py GROUPS / INSIDE (user 2026-12-27: 'die Verbindungen generell nochmal fuer die Dungeons nachschauen').
Starts from the groups there are, adds every pair of dungeon_joins.py that fits, as long as no two rooms cover each other, no more than MOST (6) share a cave and none stands between the lens (south east, 36 degrees down)
and the floor of another: a cell counts as hidden when the ground on the line to the lens lies higher than the line.  Prints the new groups in the form of cavern.py."""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import cavern as K, dungeon_joins as J
R = J.R; MOST = int(sys.argv[1]) if len(sys.argv) > 1 else 6; HIDE = .08; GAP = 7
def box(n, by): x, y, w, h, _ = R[n]["box"]; return x + by[0], y + by[1], w, h
def tops(n, by): return {(c[0] + by[0], c[1] + by[1]): 16 * c[2] + by[2] for c in R[n]["cells"] if c[4] != 7}
def hidden(a, pa, b, pb):      # part of the open floor of a that b hides
    B = tops(b, pb); A = [(c[0] + pa[0], c[1] + pa[1], 16 * c[2] + pa[2]) for c in R[a]["cells"] if not c[3] and c[4] != 7]; n = 0
    for x, y, z in A:
        for k in range(1, 26):
            t = B.get((x + k, y + k))
            if t is not None and t > z + 20 + k * 16 * math.sqrt(2) * math.tan(math.radians(36)): n += 1; break
    return n / max(1, len(A))
def fits(g):
    for a in g:
        for b in g:
            if a >= b: continue
            if J.cells(a, g[a][:2]) & J.cells(b, g[b][:2]): return "cover %d %d" % (a, b)
            for p, q in ((a, b), (b, a)):
                h = hidden(p, g[p], q, g[q])
                if h > HIDE: return "%d hides %d%% of %d" % (q, 100 * h, p)
    return ""
NOT_ = {288, 404, 410, 417, 348, 163, 164, 165, 166, 167, 168, 169, 263, 264, 283, 289, 408, 409, 737, 739, 805, 806, 807, 406, 407, 466, 283}      # see cavern.py GROUPS
def between(a, pa, b, pb):      # the cells of our own between two doors that do not meet
    out = None
    for e in R[a]["exits"]:
        if e["to"] != b or int(e.get("stairs", 0)): continue
        d = J.STEP[e["side"]]
        for f in R[b]["exits"]:
            if f["to"] != a or int(f.get("stairs", 0)) or f["side"] != J.BACK[e["side"]]: continue
            p, q = min(map(tuple, e["cells"])), min(map(tuple, f["cells"])); p = (p[0] + pa[0], p[1] + pa[1]); q = (q[0] + pb[0], q[1] + pb[1]); g = (q[0] - p[0]) * d[0] + (q[1] - p[1]) * d[1] - 1
            if (q[0] - p[0]) * d[1] or (q[1] - p[1]) * d[0] or g < 0 or abs(e["z"] + pa[2] - f["z"] - pb[2]) > 16 * (g + 1): continue      # stairs: 16 up or down a cell (user 2026-12-27)
            out = {(c[0] + pa[0] + d[0] * k, c[1] + pa[1] + d[1] * k) for c in e["cells"] for k in range(1, g + 1)}
    return out
def free(N, a, b):
    w = between(a, N[a], b, N[b]); return w is not None and not any(w & J.cells(n, N[n][:2]) for n in N)
def main():
    G = {}; every = []      # MOST counts per cave
    for g in K.GROUPS: every.append(dict(g))
    for g in K.INSIDE: every.append(K.lay(g))
    for g in every:
        for n in g: G[n] = g
    P = []
    for a in sorted(R):
        for b in sorted({e["to"] for e in R[a]["exits"]}):
            if b <= a or b not in R or J.area(a) != J.area(b) or not (K.look_of(a) or 174 <= a <= 182 or 291 <= a <= 354): continue
            if a in NOT_ or b in NOT_ or (K.LOOKS.get(K.look_of(a)) or {}).get("keep"): continue
            at, _ = J.doors(a, b); more = []; e = [e["side"] for e in R[a]["exits"] if e["to"] == b and not int(e.get("stairs", 0))]
            for q in sorted(set(at)):
                for k in range(GAP + 1):
                    m = tuple(q[i] + k * J.STEP[s_][i] if i < 2 else q[2] for i in range(3)) if (s_ := next((x for x in e), None)) else q
                    for m in {m, (m[0], m[1], 0)}:      # with doors at one height, or both rooms on one level and stairs between them
                        if J.area(a) == "falls" and abs(m[2]) > 16: continue      # the shrine stands in one lake
                        if not J.cells(a) & J.cells(b, m) and between(a, (0, 0, 0), b, m) is not None: more.append((k, m))
            at = [m for _, m in sorted(more)]
            if at: P.append((a, b, at))
    P.sort(key=lambda p: len(between(p[0], (0, 0, 0), p[1], p[2][0])))      # those that meet by themselves first
    old = {id(g): sorted(g) for g in every}; no = []
    for a, b, at in P:
        A = G.get(a) or {a: (0, 0, 0)}; B = G.get(b) or {b: (0, 0, 0)}
        if A is B: continue
        why = "more than %d" % MOST
        for by in at:
            if len(A) + len(B) > (8 if J.area(a) == "nole" else MOST): break
            put = tuple(A[a][i] + by[i] for i in range(3)); m = tuple(put[i] - B[b][i] for i in range(3)); N = dict(A); N.update({k: tuple(v[i] + m[i] for i in range(3)) for k, v in B.items()}); why = fits(N) or ("" if free(N, a, b) else "something stands in the way")
            if not why:
                every[:] = [g for g in every if g is not A and g is not B] + [N]
                for n in N: G[n] = N
                break
        if why: no.append((a, b, why))
        elif between(a, G[a][a], b, G[b][b]): print("~ %d - %d: %d cells of our own between them" % (a, b, len(between(a, G[a][a], b, G[b][b]))))
    for g in every:
        k = min(g); o = g[k]; print("%s%-10s %s," % ("  " if sorted(g) in old.values() else "+ ", J.area(k), {n: tuple(v[i] - o[i] for i in range(3)) for n, v in sorted(g.items())}))
    for q in no: print("- %d - %d: %s" % q)
if __name__ == "__main__": main()
