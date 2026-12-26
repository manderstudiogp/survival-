from take import *
import json
J=json.load(open('index.json'))
# number: (kit, name, size, triangles)
S={15:('wood','redwood_round',22,9000),18:('wood','redwood_log',(0,4.4),2600),19:('wood','redwood_stump',(0,2.8),2600),20:('wood','fern',.95,3200),21:('wood','rhodo_pink',1.6,4500),22:('wood','rhodo_purple',1.6,4500),23:('wood','rhodo_white',1.6,4500),31:('wood','dead_tree',(0,7),5500),32:('wood','hollow_log',(0,4.4),5000),
33:('garden','beehive',1.1,3000),34:('garden','berrybush',1.1,4500),35:('garden','daisies',.6,3000),36:('garden','poppies',.55,2600),37:('garden','lupines',.75,2800),38:('garden','mushroom_log',(0,2),2500),39:('garden','driftwood',(0,2),1600),40:('garden','lilypads',(0,2.4),2200),41:('garden','vines',2.2,4000),
42:('rock','stack_a',12,4500),43:('rock','stack_b',12,4500),44:('rock','stack_c',12,4000),45:('rock','stack_d',12,4500),46:('rock','low_rock',(0,8),2500),47:('rock','arch',10,4500),48:('rock','crag_moss',5,3500),49:('rock','crag_snow',5,3500),
50:('ruin','cave_door',(0,6.6),4500),51:('ruin','archway',3.8,4000),52:('ruin','wall',2.4,3500),53:('ruin','shrine',2.3,4500),54:('ruin','rune_a',1.9,2000),55:('ruin','rune_b',1.6,2000),56:('ruin','rune_c',2.5,2000),57:('ruin','crystals',1.6,2200),58:('ruin','shipwreck',(0,7.4),6000),
64:('crystal','purple',1.4,2200),65:('crystal','blue',1.4,2600),66:('crystal','geode',1.3,3000),67:('crystal','pale',1.4,2400),68:('crystal','violet',1.3,2800),69:('crystal','cubes',1.0,2200),70:('crystal','aqua',1.3,2800),71:('crystal','star',1.1,1800),72:('crystal','tall',1.6,2400),
73:('fairy','root',2.45,4500),74:('fairy','toadstool',2.5,4500),75:('fairy','stump',3.1,5500),77:('fairy','lights',2.1,2800),78:('fairy','pot',1.1,3500),79:('fairy','sign',1.35,2000),80:('fairy','table',(0,1.7),2800),81:('fairy','lamp',1.2,1800),
82:('fantasy','tower',6.3,8000),83:('fantasy','treehouse',8.1,9000),84:('fantasy','smokehouse',2.95,4500),85:('fantasy','greenhouse',2.5,9000),86:('fantasy','hammock',(2,3.6),2800),87:('fantasy','chimes',2.35,2600),88:('fantasy','totem',2.7,5000),89:('fantasy','watcher',1.5,3500),
90:('gear','pack',.66,3500),91:('gear','scarf',.45,2400),92:('gear','furhat',.46,2000),93:('gear','widehat',(0,.72),2000),94:('gear','poncho',.6,2400),95:('gear','axe',(0,.74),1400),96:('gear','rod',(2,1.7),2200),
59:('head','head',16.5,12000),60:('foot','foot',13.5,8000),61:('galleon','galleon',(2,30),36000),62:('tower','lighthouse',15,16000),63:('home','cave_home',(0,14),16000)}
if __name__=='__main__':
    sh=['cd /home/claude/bake']
    for i in sorted(S,key=lambda i:(i>=59 and i<=63,J[str(i)][1],i)):
        kit,n,h,t=S[i];_,k,p=J[str(i)];take(k,p,f'{kit}_{n}',h);px=4096 if i==61 else 2048 if i in(59,60,62,63,15,31,32,82,83,85) else 1024
        sh.append(f'python3 rebake2.py hi/{kit}_{n}.npz {t} {max(300,t//(4 if i!=15 else 2))} {px} {12 if i in(61,41,85,31) else 20}')
    open('/home/claude/bake/props.sh','w').write('\n'.join(sh)+'\n')
