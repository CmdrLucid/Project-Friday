"""The other colours of Codex's figures (2026-12-26): his study.py builds a figure from a list of colours in the same order as our recipe, so each variant = his study with our colours of that variant.
python3 codex_colours.py [NAME ...]   (starts Blender itself; reads ~/.landstalker_remake/assets/monsters/<study folder>/*.py) -> monsters/colours/<Name>.blend in the asset folder (bind pose, no clips); then codex_figures.py."""
import os, re, shutil, subprocess, sys
from pathlib import Path
HOME = Path.home()/'.landstalker_remake/assets/monsters'; base = Path(os.environ.get('LANDSTALKER_REMAKE_ASSETS', Path.home()/'.landstalker_remake/assets'))/'monsters'
HERE = Path(__file__).resolve().parent
FOLDERS = {'Skeleton': 'skeleton01', 'Lizard': 'lizard02', 'Ninja': 'ninja01', 'Spectre': 'spectre01', 'Unicorn': 'review05'}
OLD = {'Skeleton': 'Skeleton_White', 'Lizard': 'Lizard_Green', 'Ninja': 'Ninja_Black', 'Spectre': 'Spectre_Gray', 'Unicorn': 'Unicorn_Blue'}
text = (HERE/'monsters.py').read_text()+(HERE/'creatures.py').read_text()
COLOURS = {m[1]: m[2] for m in re.finditer(r"go\('((?:Skeleton|Lizard|Ninja|Spectre|Unicorn)_\w+)', \w+, ([^)]*)\)", text)}


def build(name):
    kind = name.split('_')[0]; work = base/'colours'/('_'+name); shutil.rmtree(work, ignore_errors=True)
    for d in HOME.iterdir():                                                    # his studies read each other
        if d.is_dir() and (d/'study.py').exists():
            (work/d.name).mkdir(parents=True)
            for f in d.glob('*.py'): shutil.copy(f, work/d.name)
    f = work/FOLDERS[kind]; s = (f/'study.py').read_text(); s, n = re.subn(r"(name='%s'\nr=\w+\(name,)[^\n]*\)" % OLD[kind], lambda m: m[1].replace(OLD[kind], name)+COLOURS[name]+')', s); assert n == 1, name
    s = re.sub(r"^r\.pictures\(.*$", '', s, flags=re.M).replace("'/home/deck/ProjectL/remake/recipes'", repr(str(HERE))).replace("'/home/deck/ProjectL/remake/lib'", repr(str(HERE.parent/'lib'))); (f/'study.py').write_text(s); jobs = [f/'study.py']
    if kind == 'Unicorn':                                                       # his second step: the light one for the game
        q = work/'spectre01/light.py'; q.write_text(re.sub(r"^r\.pictures\(.*$", '', q.read_text().replace(OLD[kind], name), flags=re.M)); jobs.append(q); f = f/'game'
    for j in jobs:
        r = subprocess.run(['flatpak', 'run', 'org.blender.Blender', '-b', '--factory-startup', '--python-exit-code', '1', '-P', str(j)], capture_output=True, text=True, errors='replace')
        if r.returncode: print('FAILED', name, j.name, (r.stdout+r.stderr)[-1500:]); return
    shutil.copy(f/(name+'.blend'), base/'colours'/(name+'.blend')); shutil.rmtree(work); print('colour', name, (base/'colours'/(name+'.blend')).stat().st_size, 'bytes', flush=True)


for n in sys.argv[1:] or [k for k in COLOURS if k not in OLD.values()]: build(n)
