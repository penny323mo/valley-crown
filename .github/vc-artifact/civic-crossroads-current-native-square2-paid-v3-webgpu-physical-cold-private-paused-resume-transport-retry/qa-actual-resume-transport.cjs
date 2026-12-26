const fs=require('node:fs'),assert=require('node:assert/strict'),crypto=require('node:crypto'),path=require('node:path');
const src=fs.readFileSync(path.join(__dirname,'actual-integrated-native-controls-2p.cjs'),'utf8'),prior=JSON.parse(fs.readFileSync(path.join(__dirname,'../web-paid-proof-current-worker-retry/actual-52019081686-hold/actual/receipt.json'),'utf8')),a=prior.actualIntegratedNativeControls.controls.at(-1).actual;
const i=src.indexOf('function pausedResumeTransport('),j=src.indexOf('\n   g.listener',i),fn=Function('domain','action','eq',src.slice(i,j)+'; return pausedResumeTransport;');
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),ok=fn('lifecycle','resume',eq),no=fn('command','barracks',eq);
let checks=0;const ck=x=>{assert(x);checks++};
for(const e of a.events.filter(x=>['pointerdown','pointerup'].includes(x.type))){ck(e.age>10000&&e.age<=20000&&e.trusted&&e.pointerType==='touch');ck(ok(a.plan,e.current));ck(!no(a.plan,e.current));}
for(const mutate of [x=>x.tick++,x=>x.native.bank[0]++,x=>x.native.token+='x',x=>x.shown.pending='barracks',x=>x.native.state='battle',x=>x.native.current='',x=>x.actualFullContextSynchronized=false]){const cur=structuredClone(a.events[0].current);mutate(cur);ck(!ok(a.plan,cur));}
ck(a.requests.length===0&&a.replies.length===0&&a.blocked);
console.log(JSON.stringify({checks,priorActualResumeEndpointAges:a.events.filter(x=>['pointerdown','pointerup'].includes(x.type)).map(e=>e.age),priorActualNativeRequests:0,actualPureFixtureTest:true,paidWorldLimit:10000,pausedResumeOnlyLimit:20000,actualSourceSha256:crypto.createHash('sha256').update(src).digest('hex')}));
