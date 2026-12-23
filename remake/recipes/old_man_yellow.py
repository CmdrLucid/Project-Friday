"""The old man in yellow (type 115): the approved old man of old_man.py + old_man_walk.py in the other palette of the game (yellow hair with dark strands, orange tunic, brown trousers).  Writes game/near/townsfolk/Old_Man_Yellow.glb."""
import shutil
import sys
from pathlib import Path
here = Path(__file__).resolve().parent
sys.path[:0] = [str(here), str(here.parent/'lib')]
import old_man as model
model.hair, model.white, model.silver, model.grey = 'e8b83c', 'f6d873', 'c08f24', '8a6418'
model.pine, model.leaf, model.edge = 'c8641c', 'dc7a26', 'eda24a'
model.linen, model.brown, model.tan, model.honey, model.sole = 'f0d9a4', '5e3414', '8a5420', 'c08a3c', '33190a'
model.skin, model.warm, model.shade = 'c98652', 'c0703e', '8a4c28'
model.out = model.base/'old_man_yellow'
model.out.mkdir(parents=True, exist_ok=True)
src = (here/'old_man_walk.py').read_text()
exec(compile(src, str(here/'old_man_walk.py'), 'exec'), {'__name__': '__main__', '__file__': str(here/'old_man_walk.py')})
goal = model.base/'game/near/townsfolk/Old_Man_Yellow.glb'
shutil.copyfile(model.out/'walk01/OldMan.glb', goal)
print(goal, goal.stat().st_size, 'bytes')
