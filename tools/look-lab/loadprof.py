"""python3 prof.py [secs]: what the first minute of ?play costs in JavaScript (phone layout, tiny window)"""
import http.server,json,os,re,socketserver,sys,threading,time,collections
from playwright.sync_api import sync_playwright
REPO=os.environ.get('ROOT_','/home/claude/survival-');T='/home/claude/threejs';SECS=int(sys.argv[1]) if len(sys.argv)>1 else 60
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k):super().__init__(*a,directory=REPO,**k)
    def log_message(s,*a):pass
socketserver.TCPServer.allow_reuse_address=True;srv=socketserver.ThreadingTCPServer(('127.0.0.1',8777),Q);threading.Thread(target=srv.serve_forever,daemon=True).start()
src=open(REPO+'/index.html',encoding='utf-8').read();i=src.rfind('hud();requestAnimationFrame(frame);');html=src[:i]+'window.__E=s=>eval(s);'+src[i:]
three,gltf=open(T+'/build/three.min.js','rb').read(),open(T+'/examples/js/loaders/GLTFLoader.js','rb').read();base='http://localhost:8777/index.html'
with sync_playwright() as pw:
    br=pw.chromium.launch(executable_path='/usr/bin/google-chrome',headless=True,args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--use-gl=angle','--ignore-gpu-blocklist'])
    cx=br.new_context(viewport={'width':int(os.environ.get('PW','200')),'height':int(os.environ.get('PH','120'))},has_touch=True,is_mobile=True)
    def route(r):
        u=r.request.url
        if u.startswith(base):return r.fulfill(status=200,content_type='text/html; charset=utf-8',body=html)
        if 'three.min.js' in u and 'localhost' not in u:return r.fulfill(status=200,content_type='application/javascript',body=three)
        if 'GLTFLoader' in u and 'localhost' not in u:return r.fulfill(status=200,content_type='application/javascript',body=gltf)
        if 'localhost' in u or u.startswith('data:') or u.startswith('blob:'):return r.continue_()
        return r.abort()
    cx.route('**/*',route);p=cx.new_page();p.add_init_script(open(''+os.path.dirname(os.path.abspath(__file__))+'/proghook.js').read());p.add_init_script("window.__LT=[];new PerformanceObserver(l=>{for(const e of l.getEntries())window.__LT.push([Math.round(e.startTime),Math.round(e.duration)])}).observe({entryTypes:['longtask']});")
    c=cx.new_cdp_session(p);c.send('Profiler.enable');c.send('Profiler.setSamplingInterval',{'interval':1000});c.send('Profiler.start');t0=time.time()
    p.goto(base+(os.environ.get('Q') or '?play&nointro&autostart'),wait_until='commit',timeout=180000);[(p.wait_for_timeout(SECS*100),p.screenshot(path=f'/home/claude/work/cov{k}.png',timeout=60000)) if os.environ.get('PIC') else p.wait_for_timeout(SECS*100) for k in range(10)];pr=c.send('Profiler.stop')['profile'];print('wall',round(time.time()-t0))
    nodes={n['id']:n for n in pr['nodes']};par={}
    for n in pr['nodes']:
        for k in n.get('children',[]):par[k]=n['id']
    dt=pr['timeDeltas'];selfT=collections.Counter()
    for s,d in zip(pr['samples'],dt):selfT[s]+=d
    lab=lambda n:(n['callFrame']['functionName'] or '(anon)')+':'+str(n['callFrame']['lineNumber']+1)+':'+str(n['callFrame']['columnNumber'])+('' if 'index' in n['callFrame']['url'] else '@'+n['callFrame']['url'].split('/')[-1][:18])
    S=collections.Counter();I=collections.Counter()
    for k,v in selfT.items():
        S[lab(nodes[k])]+=v;seen=set();q=k
        while q is not None:
            l=lab(nodes[q])
            if l not in seen:seen.add(l);I[l]+=v
            q=par.get(q)
    print('SELF');[print(round(v/1e3),k) for k,v in S.most_common(32)]
    print('INCL');[print(round(v/1e3),k) for k,v in I.most_common(75)]
    print('LONG',p.evaluate('JSON.stringify(window.__LT.filter(e=>e[1]>250))'));print('RES',p.evaluate("(()=>{const r=performance.getEntriesByType('resource');return r.length+' files '+(r.reduce((a,e)=>a+(e.decodedBodySize||0),0)/1048576).toFixed(1)+' MB; '+r.map(e=>[e.name.split('/').pop().slice(0,24),Math.round(e.startTime/100)/10,(e.decodedBodySize/1048576).toFixed(1)].join(' ')).join(', ')})()"))
    print('LQ',p.evaluate('JSON.stringify([LOADQ.n1,LOADQ.g1,LOADQ.all,LOADQ.got,LOADQ.log])'));print('PROG',p.evaluate('JSON.stringify(window.__PG)'))
    open('/home/claude/work/pg.txt','w').write(p.evaluate('s=>window.__E(s)',open(''+os.path.dirname(os.path.abspath(__file__))+'/pgdump.js').read()))
    br.close()
