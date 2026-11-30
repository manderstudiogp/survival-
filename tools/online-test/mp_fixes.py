"""Headless two-player checks for the multiplayer fixes (Ember Hollow, no internet needed).

Covers: host-only Time/Weather tabs, the host's look (colour grade, aurora, lighthouse) on guests,
the lighthouse beam in step, other players drawn as the real hiker model with their animation,
sounds other players make, one shared van (drive, ride, take the wheel, unstick), camp boxes in the
van by hand only, feeding someone else's fire, waking up at the last camp visited, a guest taming
their own wolf, and shared map pins with kinds.

Usage:  python3 tools/online-test/mp_fixes.py [three.min.js] [GLTFLoader.js]   (same setup as two_hikers.py)
"""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(__file__))
import two_hikers as th
from playwright.sync_api import sync_playwright

check, results = th.check, th.results

def main():
    srv = th.serve(); html, dev_hash = th.patched_html()
    three, gltf = open(th.THREE, 'rb').read(), open(th.GLTF, 'rb').read()
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path='/usr/bin/google-chrome', headless=True,
            args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--use-gl=angle', '--disable-background-timer-throttling',
                  '--disable-renderer-backgrounding', '--disable-backgrounding-occluded-windows', '--autoplay-policy=no-user-gesture-required'])
        ctx = br.new_context(viewport={'width': 360, 'height': 225})
        def route(r):
            u = r.request.url
            if u.startswith(th.BASE): return r.fulfill(status=200, content_type='text/html; charset=utf-8', body=html)
            if 'three.min.js' in u and 'localhost' not in u: return r.fulfill(status=200, content_type='application/javascript', body=three)
            if 'GLTFLoader' in u and 'localhost' not in u: return r.fulfill(status=200, content_type='application/javascript', body=gltf)
            if 'localhost' in u or u.startswith('data:') or u.startswith('blob:'): return r.continue_()
            return r.abort()
        ctx.route('**/*', route)
        errs = {}
        def open_player(tag, url, dev):
            p = ctx.new_page(); errs[tag] = []
            p.on('pageerror', lambda e: errs[tag].append(str(e)[:300]))
            p.add_init_script(f"""window.__TEST_LOCAL=1;{{const g=Storage.prototype.getItem;
              Storage.prototype.getItem=function(k){{if(k==='plw-dev')return {json.dumps(dev_hash) if dev else 'null'};return g.call(this,k);}};}}""")
            p.goto(url, wait_until='load', timeout=180000)
            p.wait_for_function('typeof window.__E==="function"', timeout=180000)
            p.evaluate("()=>{const i=document.getElementById('rwIntro');if(i)i.remove();const b=document.getElementById('startBtn');if(b)b.click();}")
            return p
        E = lambda p, js: p.evaluate('s=>window.__E(s)', js)
        J = lambda p, js: json.loads(E(p, 'JSON.stringify(' + js + ')'))
        vis = lambda p, sel: p.evaluate(f"()=>{{const e=document.querySelector({json.dumps(sel)});return !!e&&getComputedStyle(e).display!=='none';}}")
        TOASTS = "{const t0=toast;toast=(m,d)=>{(window.__toasts=window.__toasts||[]).push(m);t0(m,d);};}"

        A = open_player('A', th.BASE + '#hollow', True); E(A, TOASTS)
        E(A, "NET.name='Alder';$('onName').value='Alder';$('onHost').click()")
        A.wait_for_function('()=>window.__E("NETKIT.inSession()")', timeout=10000)
        B = open_player('B', th.BASE + '#hollow.' + E(A, 'NETKIT.code()'), False); E(B, TOASTS)
        E(B, "$('onName').value='Birch';$('onName').dispatchEvent(new Event('change'))"); time.sleep(1.2)
        E(B, "$('onJoin').click()")
        B.wait_for_function('()=>window.__E("NETKIT.inSession()&&NETKIT.players().length===2")', timeout=30000)
        E(A, 'setMenu(false)'); E(B, 'setMenu(false)'); time.sleep(3)
        aid, bid = E(A, 'NETKIT.me()'), E(B, 'NETKIT.me()')

        # ---- 1. host-only clock and weather
        check('guest has no Weather/Time tabs or Weather dock button', not any(vis(B, s) for s in ['#gmTabs [data-t=wp]', '#gmTabs [data-t=tp]', '#dock [data-k=wp]']))
        check('guest keeps Camera & Light and Settings', vis(B, '#gmTabs [data-t=lp]') and vis(B, '#gmTabs [data-t=set]'))
        check('host still has Weather and Time', vis(A, '#gmTabs [data-t=wp]') and vis(A, '#gmTabs [data-t=tp]'))

        # ---- 2. the host's look reaches the guest; aurora; lighthouse beam
        E(A, "L.contrast=1.41;L.bloom=0.33;NG.dev.aur=1;NG.dev.aurK=2.5;LHC.turn=20;st.t=0.9;NET.lookT=0")
        time.sleep(5)
        la, lb = J(A, '{c:L.contrast,b:L.bloom,aur:NG.dev.aur,k:NG.dev.aurK,turn:LHC.turn,cam:L.camDist}'), J(B, '{c:L.contrast,b:L.bloom,aur:NG.dev.aur,k:NG.dev.aurK,turn:LHC.turn,cam:L.camDist}')
        check('guest gets the host\'s colour grade, night-sky and lighthouse settings', all(la[k] == lb[k] for k in ('c', 'b', 'aur', 'k', 'turn')), f'A {la} B {lb}')
        na, nb = J(A, '{t:st.t,aur:NG.aur}'), J(B, '{t:st.t,aur:NG.aur}')
        check('aurora shows for host and guest alike', na['aur'] > 0.05 and abs(na['aur'] - nb['aur']) < 0.05, f'A {na} B {nb}')
        d = J(A, 'LHB.ang') - J(B, 'LHB.ang'); import math; d = abs((d + math.pi) % (2 * math.pi) - math.pi)
        check('lighthouse beam points the same way for both', d < 0.5, f'{d:.2f} rad apart')

        # ---- 3. the real hiker model and its animation
        check('host draws the guest as the hiker model', E(A, '!![...NET.others.values()][0].m3') and E(B, '!![...NET.others.values()][0].m3'))
        B.bring_to_front(); B.keyboard.down('KeyW'); an = 'idle'
        for _ in range(8):
            time.sleep(1); an = E(A, '[...NET.others.values()][0].an')
            if an in ('walk', 'run'): break
        B.keyboard.up('KeyW')
        check('guest\'s walk animation shows on the host', an in ('walk', 'run'), an)

        # ---- 4. sounds other players make
        E(A, "window.__sfx=[];NETKIT.on('sfx',d=>window.__sfx.push(d.n))")
        E(B, "sndOne('chop2',player.x,player.y+1,player.z,0.9)"); time.sleep(1.5)
        check('host hears the guest chopping', 'chop2' in J(A, 'window.__sfx'), J(A, 'window.__sfx'))

        # ---- 5. one shared van
        E(B, 'player.x=car.x+2.4;player.z=car.z;'); time.sleep(0.5); E(B, 'enterCar()')
        # software rendering runs ~1.5 frames/s, far too slow to drive with the keys: move the van as its driver would
        c0 = J(B, '[car.x,car.z]'); time.sleep(1.5); E(B, 'unstickVan();car.x+=Math.sin(car.rot)*0.01'); E(B, '{const x=car.x+Math.sin(car.rot)*2.5,z=car.z+Math.cos(car.rot)*2.5;if(!carBlocked(x,z,car.rot)){car.x=x;car.z=z;}else{car.x+=2;}carSync();}'); time.sleep(6)
        for _ in range(8):   # the pages draw ~1.5 frames/s here, so the host's copy glides in slowly
            cb, ca = J(B, '[car.x,car.z,car.rot]'), J(A, '[car.x,car.z,car.rot]')
            moved = math.hypot(cb[0] - c0[0], cb[1] - c0[1]); gap = math.hypot(cb[0] - ca[0], cb[1] - ca[1])
            if gap < 0.6: break
            time.sleep(1.5)
        check('guest drives the van and the host sees it move', moved > 0.5 and gap < 0.6, f'drove {moved:.2f} m, gap {gap:.2f} m')
        E(A, 'player.x=car.x+2.4;player.z=car.z;'); time.sleep(0.5); E(A, 'enterCar()'); time.sleep(3)
        check('host gets in as a passenger while the guest drives', J(A, '[car.occupied,!!car.ride]') == [True, True])
        E(B, 'exitCar()'); time.sleep(7)
        check('when the driver gets out, the passenger takes the wheel', J(A, '[car.occupied,!!car.ride]') == [True, False] and J(B, 'car.occupied') is False)
        E(A, 'exitCar()'); time.sleep(0.5)
        E(B, 'player.x=car.x+3;player.z=car.z+3;'); E(B, 'unstickVan()'); time.sleep(3)
        ca, cb = J(A, '[car.x,car.z]'), J(B, '[car.x,car.z]')
        check('unstick: everyone sees the van in the same place', math.hypot(ca[0] - cb[0], ca[1] - cb[1]) < 0.3, f'A {ca} B {cb}')

        # ---- 6. camp boxes go in the van only by hand
        check('guest\'s packed camp is carried, not in the van', E(B, 'CAMP.state') == 'carried', E(B, 'CAMP.state'))
        E(B, 'player.x=car.x+2.4;player.z=car.z;'); time.sleep(0.5); E(B, 'openInv()'); time.sleep(0.4)
        B.evaluate("()=>{const b=document.querySelector('#invBody [data-campvan]');if(b)b.click();}"); time.sleep(3)
        for _ in range(6):
            if E(A, 'vanCamps()') == 1: break
            time.sleep(1.5)
        check('guest loads the camp box into the van by hand; host counts it', E(B, 'CAMP.state') == 'van' and E(A, 'vanCamps()') == 1, f"B {E(B,'CAMP.state')} A counts {E(A,'vanCamps()')}")
        E(B, 'paintInv()'); B.evaluate("()=>{const b=document.querySelector('#invBody [data-campout]');if(b)b.click();}"); time.sleep(0.4)
        check('...and takes it out again', E(B, 'CAMP.state') == 'carried'); E(B, 'setMenu(false)')

        # ---- 7. anyone's fire; wake at the last camp visited
        E(A, 'player.x=CAMP.home.fx-3;player.z=CAMP.home.fz+2;st.fuel=0.2'); time.sleep(1)
        E(B, 'st.sticks=4;player.x=FIRE.x===9999?CAMP.home.fx+1.2:player.x;player.z=CAMP.home.fz+1.2;'); time.sleep(1.5)
        f0 = E(A, 'st.fuel')
        lab = E(B, "(inter.find(i=>i.on()&&/Alder’s fire/.test(i.label()))||{label:()=>''}).label()")
        E(B, "{const i=inter.find(i=>i.on()&&/Alder’s fire/.test(i.label()));if(i)i.act();}"); time.sleep(1.5)
        f1 = E(A, 'st.fuel')
        check('guest feeds the host\'s fire', f1 > f0 + 0.3 and E(B, 'st.sticks') == 0, f'{lab!r}: fuel {f0:.2f} -> {f1:.2f}')
        check('guest checked in at the host\'s camp', 'Alder' in E(B, 'RESP.who'), E(B, 'RESP.who'))
        E(B, 'player.x+=14;player.z+=4;'); time.sleep(0.5); E(B, "ko('tired')"); time.sleep(6)
        dd = E(B, 'hyp(player.x-CAMP.home.fx,player.z-CAMP.home.fz)')
        check('after a knockout the guest wakes up by that camp', dd < 9.5, f'{dd:.1f} m from the fire')

        # ---- 8. a guest's own wolf companion
        wi = E(A, "animals.indexOf(wolves.find(w=>w.g.visible&&!w.role&&w.state!=='lunge'))")
        if wi < 0:
            E(A, 'visitor=startVisit()'); time.sleep(1); wi = E(A, "animals.indexOf(wolves.find(w=>w.g.visible&&w.role!=='pet'))")
        ok = False
        if wi >= 0:
            for _ in range(3):
                E(B, f'st.fish=2;{{const w=wolves.filter(w=>w.g.visible).sort((a,b)=>hyp(a.x-player.x,a.z-player.z)-hyp(b.x-player.x,b.z-player.z))[0]||animals[{wi}];player.x=w.x+1.2;player.z=w.z;player.level="rim";}}'); time.sleep(1.2)
                E(B, "{const i=inter.find(i=>i.on()&&/wolf a fish/.test(i.label()));if(i)i.act();}"); time.sleep(2)
                wi2 = E(A, f'animals.findIndex(w=>w.owner==={json.dumps(bid)})')
                if wi2 >= 0: ok = True; wi = wi2; break
        check('guest tames a wolf of their own (host runs it)', ok and E(B, 'st.fish') == 1 and E(B, '(NET.pets||[]).some(q=>q[1]===NETKIT.me())'),
              f"wolf {wi}, B fish {E(B,'st.fish')}, B heard {J(B,'(window.__toasts||[]).slice(-2)')}")
        if ok:
            E(B, 'player.x+=6;')
            for _ in range(10):
                time.sleep(1.5); d = E(A, f'(()=>{{const w=animals[{wi}],o=[...NET.others.values()][0];return hyp(w.x-o.x,w.z-o.z);}})()')
                if d < 4.5: break
            check('the guest\'s wolf follows the guest', d < 4.5, f'{d:.1f} m')

        # ---- 8b. sitting logs at someone else's camp
        E(A, '{const q=SEATS.find(q=>!q.carried);placeSeat(q,FIRE.x+2.6,FIRE.z+2.2,0.7);}')
        for _ in range(6):
            time.sleep(1.5); ok_s = E(B, 'RSEATS.some(q=>q.me.visible&&q.me.parent&&hyp(q.x-(CAMP.home.fx+2.6),q.z-(CAMP.home.fz+2.2))<0.3)')
            if ok_s: break
        check('guest sees the host\'s moved sitting log', ok_s)
        E(B, 'player.x=CAMP.home.fx+2.6;player.z=CAMP.home.fz+2.9;player.pose=null;'); time.sleep(1)
        E(B, "{const i=inter.find(i=>i.on()&&i.label()==='Sit on the log');if(i)i.act();}"); time.sleep(0.5)
        check('guest can sit on it', E(B, 'player.pose') == 'sit')
        E(B, 'player.pose=null;player.seat=null;player.sitOnLog=false;')

        # ---- 9. pins: kinds, shared, filtered
        E(B, "addPin(player.x+5,player.z,'e');addPin(player.x-5,player.z,'g')"); time.sleep(1.5)
        mk = J(A, "wmMarkers().filter(m=>m.k==='rpin').map(m=>m.t)")
        check('host sees the guest\'s pins with their kinds', sorted(mk) == ['e', 'g'], mk)
        check('"let\'s go here" pin is announced', any('go here' in t for t in J(A, 'window.__toasts||[]')))
        E(A, "WM.lay.pe=0"); mk2 = J(A, "wmMarkers().filter(m=>m.k==='rpin').map(m=>m.t)"); E(A, "WM.lay.pe=1")
        check('pin filter hides a kind', mk2 == ['g'], mk2)

        for t in errs:
            if errs[t]: print(f'page errors on {t}:', errs[t][:5])
        check('no page errors', not errs['A'] and not errs['B'])
        br.close()
    srv.shutdown()
    bad = [r for r in results if not r[1]]
    print(f'\n{len(results)-len(bad)}/{len(results)} checks passed')
    sys.exit(1 if bad else 0)

if __name__ == '__main__':
    main()
