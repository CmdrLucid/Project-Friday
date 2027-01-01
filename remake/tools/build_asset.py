#!/usr/bin/env python3
"""Builds one remake asset with Blender (headless): python3 remake/tools/build_asset.py hut   ->  ~/.landstalker_remake/assets/<name>/ (GLB + preview PNGs, local, never in git)."""
import os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__)); name = sys.argv[1]
out = os.path.join(os.environ.get("LANDSTALKER_REMAKE_ASSETS") or os.path.join(os.path.expanduser("~"), ".landstalker_remake", "assets"), name)      # another folder = a trial beside the running game; os.makedirs(out, exist_ok=True)
env = dict(os.environ); env["R_OUT"] = out; fl = ["--env=%s=%s" % (k, env[k]) for k in ("ONLY", "WIDE", "TURN", "ROOM", "ROOMS", "LOOK", "LAND", "SHUT") if k in env]
import slot; place = slot.take("blender")      # two at a time on this machine (tools/slot.py)
r = subprocess.run(["flatpak", "run"] + fl + ["--command=blender", "org.blender.Blender", "-b", "-P", os.path.join(here, "..", "recipes", name + ".py")], env=env, capture_output=True, text=True)
t = r.stdout + r.stderr; print("\n".join(l for l in t.splitlines() if l.startswith("PROP") or "rror" in l)); print(t[-1500:]); sys.exit(r.returncode)
