"""Minimal MQTT 3.1.1-over-WebSocket broker for local tests (QoS 0 only)."""
import socket, threading, base64, hashlib, struct, sys
GUID='258EAFA5-E914-47DA-95CA-C5AB0DC85B11'
subs={}; lock=threading.Lock(); stats={'pub':0,'conn':0}
def ws_send(c,data):
    n=len(data); h=bytes([0x82])
    h+=bytes([n]) if n<126 else (bytes([126])+struct.pack('>H',n) if n<65536 else bytes([127])+struct.pack('>Q',n))
    try: c.sendall(h+data)
    except OSError: pass
def recv_exact(c,n):
    b=b''
    while len(b)<n:
        x=c.recv(n-len(b))
        if not x: raise EOFError
        b+=x
    return b
def handle(c):
    try: _handle(c)
    except Exception as e:
        import traceback; traceback.print_exc()
def _handle(c):
    req=b''
    while b'\r\n\r\n' not in req:
        x=c.recv(4096)
        if not x: return
        req+=x
    key=[l.split(b':',1)[1].strip() for l in req.split(b'\r\n') if l.lower().startswith(b'sec-websocket-key')][0]
    acc=base64.b64encode(hashlib.sha1(key+GUID.encode()).digest())
    c.sendall(b'HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Accept: '+acc+b'\r\nSec-WebSocket-Protocol: mqtt\r\n\r\n')
    buf=b''; my=set()
    try:
        while True:
            h=recv_exact(c,2); op=h[0]&15; n=h[1]&127
            if n==126: n=struct.unpack('>H',recv_exact(c,2))[0]
            elif n==127: n=struct.unpack('>Q',recv_exact(c,8))[0]
            mask=recv_exact(c,4) if h[1]&128 else b'\0\0\0\0'
            d=bytes(b^mask[i%4] for i,b in enumerate(recv_exact(c,n)))
            if op==8: break
            if op not in (0,2): continue
            buf+=d
            while len(buf)>=2:
                mul,ln,i=1,0,1
                while True:
                    if i>=len(buf): break
                    b=buf[i]; i+=1; ln+=(b&127)*mul; mul*=128
                    if not b&128: break
                else: pass
                if len(buf)<i+ln: break
                t=buf[0]; body=buf[i:i+ln]; raw=buf[:i+ln]; buf=buf[i+ln:]
                k=t&0xf0
                if k==0x10: stats['conn']+=1; ws_send(c,bytes([0x20,2,0,0]))
                elif k==0x80:
                    tl=(body[2]<<8)|body[3]; topic=body[4:4+tl].decode()
                    with lock: subs.setdefault(topic,set()).add(c)
                    my.add(topic); ws_send(c,bytes([0x90,3,body[0],body[1],0]))
                elif k==0x30:
                    tl=(body[0]<<8)|body[1]; topic=body[2:2+tl].decode(); stats['pub']+=1
                    with lock: targets=list(subs.get(topic,()))
                    for s in targets: ws_send(s,raw)
                elif k==0xc0: ws_send(c,bytes([0xd0,0]))
                elif k==0xe0: raise EOFError
    except (EOFError,OSError): pass
    finally:
        with lock:
            for t in my: subs.get(t,set()).discard(c)
        c.close()
def serve(port):
    s=socket.socket(); s.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1); s.bind(('127.0.0.1',port)); s.listen(16)
    def loop():
        while True:
            c,_=s.accept(); stats['acc']=stats.get('acc',0)+1; threading.Thread(target=handle,args=(c,),daemon=True).start()
    threading.Thread(target=loop,daemon=True).start(); return s
