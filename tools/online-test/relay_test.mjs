import './transports.js';
const T = NETKIT_TRANSPORTS;
const urls = ['ws://127.0.0.1:18871/mqtt', 'ws://127.0.0.1:18872/mqtt', 'ws://127.0.0.1:18879/mqtt']; // last one is down
const tp = T.mqttRelay(urls);
const sleep = ms => new Promise(r => setTimeout(r, ms));
const A = await tp.join('pn-test01'); const dA = window.__netDiag;
const B = await tp.join('pn-test01'); const dB = window.__netDiag;
const C = await tp.join('pn-other9');   // different room must not see them
let gotB = [], gotA = [];
B.on('nk', m => gotB.push(m)); A.on('nk', m => gotA.push(m));
await A.presence({ n: 'Alder', h: 1 }); await B.presence({ n: 'Birch' });
await sleep(2500);
const names = r => r.peers().map(p => p.presence.n || '?').sort().join(',');
console.log('A sees', names(A), '| B sees', names(B), '| C sees', names(C));
console.log('diag A', JSON.stringify(dA()), 'diag B', JSON.stringify(dB()));
await A.emit('nk', { hello: 'from A', big: 'x'.repeat(5000) });
await sleep(800);
console.log('B got', gotB.filter(m => !m.isMe).map(m => m.data.hello + ' ' + m.data.big.length));
await B.leave(); await sleep(1500);
console.log('after B leaves, A sees', names(A));
const ok = names(A) === 'Alder' && gotB.some(m => !m.isMe && m.data.big.length === 5000) && C.peers().length === 1;
console.log(ok ? 'RELAY OK' : 'RELAY FAIL'); process.exit(ok ? 0 : 1);
