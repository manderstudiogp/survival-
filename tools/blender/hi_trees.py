from take import *
import json
J=json.load(open('index.json'));S={10:('redwood_giant',24,9000),11:('redwood_tall',28,8000),12:('redwood_medium',20,7000),13:('redwood_slim',16,6000),14:('redwood_young',9,5000),16:('spruce',10,6500),17:('sapling',4.2,3000),24:('sequoia_flowers',22,10000),25:('redwood_arch',24,10000),26:('oak',10,8500),27:('birch',10.5,8000),28:('maple',10,8500),29:('willow',9.5,9500),30:('flowertree',7.5,8500)}
sh=['cd /home/claude/bake']
for i,(n,h,t) in S.items():
    _,k,p=J[str(i)];take(k,p,'grove_'+n,h);sh.append(f'python3 rebake2.py hi/grove_{n}.npz {t} {t//2} 2048 {20 if n in("oak","birch","maple","willow","flowertree","sequoia_flowers") else 30}')
open('/home/claude/bake/grove.sh','w').write('\n'.join(sh)+'\n')
