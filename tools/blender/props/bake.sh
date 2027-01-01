while read n t x; do [ -f w/$n.blend ] || timeout 1500 python3 prop.py $n $t $x 2>&1 | grep -v "Fra:\|^$\|Saved\|INFO\|glTF\|Info"; done <<'L'
stone_watcher 22000 2048
unnamed_0022 9000 2048
crypt_door 1800 1024
root_pillar 7000 2048
spider_eggs 3600 1024
memory_wall 4500 2048
tomb 9000 2048
night_moth 6000 1024
lantern_jaw 16000 2048
aquatic 18000 2048
shell_back 16000 2048
eel 9000 1024
diver 18000 2048
anchor 3000 1024
temple_gate 9000 2048
bell 3000 1024
bell_arm 900 1024
king 9000 2048
engine 6000 1024
L
echo ALL
