"""Headless screenshots of the game (Look Lab test harness).
Setup once: git clone --depth 1 --branch r128 --filter=blob:none --sparse https://github.com/mrdoob/three.js.git /home/claude/threejs && (cd /home/claude/threejs && git sparse-checkout set build examples/js/loaders)
Env: SEED=n alpine layout seed, SW/SH size (640x360), PRESET look, WU=commit, MOBILE=1 touch tablet, MODELS_OFF=1, NODEV=1 normal player, NOCLICK=1 (lab auto-start)
usage: python3 shot.py <hash> <out_prefix> <steps.json>
steps.json: [{"js": "...", "wait": 1.5, "shot": "name"}, ...]  (shot optional; "save": "name" writes a returned data: URL as <out>_name.jpg)
"""
import http.server, json, os, re, socketserver, sys, threading, time
from playwright.sync_api import sync_playwright

REPO = os.environ.get('REPO') or os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
THREE_DIR = os.environ.get('THREE_DIR', '/home/claude/threejs')
THREE = THREE_DIR + '/build/three.min.js'
GLTF = THREE_DIR + '/examples/js/loaders/GLTFLoader.js'
PORT = 8766
HOOK_AT = 'hud();requestAnimationFrame(frame);'
W, H = int(os.environ.get('SW', 640)), int(os.environ.get('SH', 360))

class Quiet(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=REPO, **k)
    def log_message(s, *a): pass

def main():
    hsh, out, steps = sys.argv[1], sys.argv[2], json.load(open(sys.argv[3]))
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.ThreadingTCPServer(('127.0.0.1', PORT), Quiet)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    src = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
    i = src.rfind(HOOK_AT); assert i > 0
    html = src[:i] + 'window.__E=s=>eval(s);' + src[i:]
    dev = re.search(r"const DEV_HASH='([0-9a-f]{64})'", src).group(1)
    three, gltf = open(THREE, 'rb').read(), open(GLTF, 'rb').read()
    base = f'http://localhost:{PORT}/index.html'
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path='/usr/bin/google-chrome', headless=True,
            args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--use-gl=angle', '--ignore-gpu-blocklist'])
        ctx = br.new_context(viewport={'width': W, 'height': H})
        def route(r):
            u = r.request.url
            if u.startswith(base): return r.fulfill(status=200, content_type='text/html; charset=utf-8', body=html)
            if 'three.min.js' in u and 'localhost' not in u: return r.fulfill(status=200, content_type='application/javascript', body=three)
            if 'GLTFLoader' in u and 'localhost' not in u: return r.fulfill(status=200, content_type='application/javascript', body=gltf)
            if 'localhost' in u or u.startswith('data:') or u.startswith('blob:'): return r.continue_()
            return r.abort()
        ctx.route('**/*', route)
        p = ctx.new_page(); errs = []
        p.on('pageerror', lambda e: (errs.append(str(e)[:300]), print('PAGEERR', str(e)[:600], flush=True)))
        p.on('console', lambda m: (m.type == 'error' and errs.append('console: ' + m.text[:300])) or ('LAB' in m.text and print(m.text, flush=True)))
        p.add_init_script("""window.__nan=[];/*NANHOOK*/const _ce=console.error;console.error=function(...a){if(String(a[0]).includes('NaN')){window.__nan.push(new Error().stack.split('\\n').slice(1,9).join(' <- '));}return _ce.apply(this,a);};""")
        p.add_init_script(f"""{{const g=Storage.prototype.getItem;Storage.prototype.getItem=function(k){{if(k==='plw-dev')return {json.dumps(None if os.environ.get('NODEV') else dev)};if(k==='plw-models'&&{json.dumps(bool(os.environ.get('MODELS_OFF')))})return '0';if(k==='plw-lab-style')return {json.dumps(os.environ.get('PRESET','current'))};if(k==='plw-lab-map2')return {json.dumps(os.environ.get('LABMAP','alpine'))};if(k==='plw-alp-seed'&&{json.dumps(os.environ.get('SEED',''))})return {json.dumps(os.environ.get('SEED',''))};return g.call(this,k);}};}}""")
        p.goto(base + hsh, wait_until=os.environ.get('WU','load'), timeout=180000)
        p.wait_for_function('typeof window.__E==="function"', timeout=180000)
        p.evaluate("()=>{const i=document.getElementById('rwIntro');if(i)i.remove();const b=document.getElementById('startBtn');if(b)b.click();}")
        p.wait_for_timeout(3000)
        for s in steps:
            if s.get('js'):
                try: r = p.evaluate('s=>{const v=window.__E(s);try{return JSON.stringify(v)}catch(e){return String(v)}}', s['js'])
                except Exception as e: r = 'ERR ' + str(e)[:300]
                if s.get('print'): print('>>', str(r)[:2000])
                if s.get('save'):   # the step returned a data: URL (e.g. renderer.domElement.toDataURL()); write it as an image
                    import base64; d = json.loads(r) if r.startswith('"') else r
                    open(f"{out}_{s['save']}.jpg", 'wb').write(base64.b64decode(d.split(',', 1)[1]))
            p.wait_for_timeout(int(1000 * s.get('wait', 0.5)))
            if s.get('shot'): p.screenshot(path=f"{out}_{s['shot']}.png")
        print('errors:', errs[:8])
        br.close()
    srv.shutdown()

main()
