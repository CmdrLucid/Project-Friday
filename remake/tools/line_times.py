#!/usr/bin/env python3
"""line_times.py SCRIPT ARGS..   -- runs landscape.py and prints which lines of it take the time (looks every 20 ms, weight = real time); before making something faster, measure"""
import os, sys, threading, time, collections, runpy, atexit
script = sys.argv[1]; sys.argv = sys.argv[1:]; main_id = threading.get_ident(); T = collections.Counter(); t0 = time.time(); stop = False
def look():
    last = time.time()
    while not stop:
        time.sleep(.02); f = sys._current_frames().get(main_id); now = time.time(); best = None
        while f:
            if f.f_code.co_filename.endswith(os.path.basename(script)) and f.f_code.co_name != "<module>": best = f.f_lineno
            f = f.f_back
        T[best] += now - last; last = now
def out():
    global stop; stop = True; src = open(script).read().split("\n"); print("== total %.0f s" % (time.time() - t0))
    for n, s in T.most_common(45): print("%7.1f s  line %s  %s" % (s, n, src[n - 1].strip()[:150] if n else "-"))
atexit.register(out); threading.Thread(target=look, daemon=True).start(); runpy.run_path(script, run_name="__main__")
