import sys,http.server,socketserver,threading,base64
from playwright.sync_api import sync_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
    def translate_path(s,p):p=p.split('?')[0];return p if p.startswith('/home') else '/home/claude/nr'+p
socketserver.TCPServer.allow_reuse_address=True;sv=socketserver.ThreadingTCPServer(('127.0.0.1',8791),Q);threading.Thread(target=sv.serve_forever,daemon=True).start()
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',headless=True,args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--use-gl=angle','--ignore-gpu-blocklist']);p=b.new_page(viewport=dict(width=1600,height=1000));p.on('console',lambda m:print('C',m.text[:300]));p.on('pageerror',lambda e:print('E',str(e)[:400]));p.goto('http://127.0.0.1:8791/test.html');p.wait_for_function('window.OK',timeout=60000)
    for i,js in enumerate(open(sys.argv[1]).read().split('//--')):
        r=p.evaluate('()=>{'+js+'}')
        if r:print(r)
        p.screenshot(path='/home/claude/nr/%s_%d.jpg'%(sys.argv[1][:-3],i),type='jpeg',quality=85)
    if len(sys.argv)>2:
        import os;os.makedirs('fr',exist_ok=True)
        for i in range(int(sys.argv[2])):open('fr/%04d.jpg'%i,'wb').write(base64.b64decode(p.evaluate('step()').split(',')[1]))
    b.close()
