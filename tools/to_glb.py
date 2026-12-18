import json,base64,struct,sys,os
for f in sys.argv[1:]:
    d=json.load(open(f));b=d['buffers'];assert len(b)==1 and b[0]['uri'].startswith('data:')
    raw=base64.b64decode(b[0]['uri'].split(',',1)[1]);b[0]={'byteLength':len(raw)}
    js=json.dumps(d,separators=(',',':')).encode();js+=b' '*((4-len(js)%4)%4);raw+=b'\0'*((4-len(raw)%4)%4)
    out=struct.pack('<III',0x46546C67,2,12+8+len(js)+8+len(raw))+struct.pack('<II',len(js),0x4E4F534A)+js+struct.pack('<II',len(raw),0x004E4942)+raw
    o=f[:-5]+'.glb';open(o,'wb').write(out);print(os.path.basename(f),os.path.getsize(f)//1024,'->',len(out)//1024,'KB')
