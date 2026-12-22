"""vasepot.py - outline and painted clay of the vase Nigel lifts (entity type 17, sprite graphic $59), shared by the whole pot (recipes/massan_household.py) and its shards (recipes/vase_shards.py)."""
import math
import numpy as np
from gameprop import Paint
tau = math.tau
OUTSIDE = [(4.6, 0.0), (5.6, 0.35), (6.7, 1.5), (7.5, 3.4), (7.8, 5.6), (7.5, 7.7), (6.6, 9.6), (5.2, 11.2), (4.25, 12.2), (4.05, 12.9), (4.5, 13.8), (5.1, 14.7), (5.35, 15.4)]
LIP = [(5.32, 15.9), (4.95, 16.1), (4.55, 15.9), (4.3, 15.2)]
INSIDE = [(3.7, 13.6), (3.4, 12.8), (4.4, 10.6), (5.4, 8.5), (3.0, 6.0), (0.05, 5.8)]
TOP = 16.5          # texture v = z / TOP
def clay():
    n = 512; v, u = np.mgrid[0:n, 0:n] / n; z = v * TOP; p = Paint(16, 16, (206, 136, 58), 32, 0.06, 9); c = p.c[:n, :n]; a = tau * u; soft = lambda d, w=0.22: np.clip(0.5 - d / w, 0, 1)[..., None]
    base = np.array([206., 136., 58.]); sh = c / base; out = [c.copy()]
    def put(m, col): out[0] = out[0] * (1 - m) + np.array(col, float) * sh * m
    rag = 3.7 + 0.7 * np.abs((u * 16 % 1) * 2 - 1) + 0.35 * np.sin(5 * a) + 0.2 * np.sin(23 * a)
    put(soft(z - rag), (128, 124, 120)); put(soft(z - rag + 2.2), (84, 82, 84)); put(soft(np.abs(z - 9.3 - 0.15 * np.sin(4 * a)) - 0.55) * 0.55, (232, 172, 84))
    dash = np.where((u * 13 % 1) < 0.72, 0.0, 9.0) + np.abs(z - 6.9 - 0.45 * np.sign(np.sin(13 * tau * u * 0.5)) - 0.12 * np.sin(7 * a)) - 0.27; put(soft(dash, 0.18), (46, 26, 16))
    put(soft(np.abs(z - 11.3) - 0.35) * 0.7, (120, 66, 26)); put(soft(15.0 - z, 0.5) * 0.6, (236, 182, 96)); out[0] *= (1 + 0.03 * np.sin(z * 10 + 0.6 * np.sin(3 * a)))[..., None]
    return out[0]
