import os,shutil,subprocess,sys
from pathlib import Path
H=Path.home();R=H/'ProjectL/remake/models';L=H/'.landstalker_remake/assets';B=H/'Project-Friday-Test/lktest/sicherung'/sys.argv[1]
jobs=[(Path('neu')/(n+'.glb'),n+'.glb') for n in sys.argv[2:]]
tracked=subprocess.run(['git','-C',str(H/'ProjectL'),'ls-files','remake/models'],capture_output=True,text=True).stdout.split('\n')
for src,n in jobs:
 t=[q for q in tracked if q.endswith('/'+n)];print(n,t)
 for q in t:
  rel=Path(q).relative_to('remake/models');data=src.read_bytes()
  for base,tag in((R,'repo'),(L,'live')):
   d=base/rel
   if not d.parent.exists():print('  kein',d.parent);continue
   if d.exists() and d.resolve()!=src.resolve():
    b=B/tag/rel;b.parent.mkdir(parents=True,exist_ok=True)
    if not b.exists():shutil.copy2(d,b)
   if d.resolve()!=src.resolve():
    tmp=d.with_suffix('.neu');tmp.write_bytes(data);os.replace(tmp,d)
