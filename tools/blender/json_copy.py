"""models/x.glb -> x.json with the binary inlined (the claude.ai Look Lab only serves .json). python3 json_copy.py in.glb out.json"""
import sys, json, base64
d = open(sys.argv[1], 'rb').read(); n = int.from_bytes(d[12:16], 'little'); j = json.loads(d[20:20 + n]); b = d[28 + n:]
j['buffers'][0] = dict(byteLength=j['buffers'][0]['byteLength'], uri='data:application/octet-stream;base64,' + base64.b64encode(b).decode()); json.dump(j, open(sys.argv[2], 'w'), separators=(',', ':'))
