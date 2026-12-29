import assert from 'node:assert/strict';
import {createR31ContextDeck} from './contextual-command-r31.mjs';
const mk=(action,id)=>({token:'button:'+id,method:'presentation_control',action,label:action,rect:[1035,456,116,66]});
const open=mk('deck_open',1),close=mk('deck_close',2);
const train={token:'button:train',method:'command',action:'spear',label:'長槍兵',rect:[536,397,199,127]};
const worker={id:3,kind:'worker',seat:0,selected:true,cell:[65,4],hp:30},actor={id:41,kind:'spear',seat:0,selected:true,cell:[61,-7],hp:95};
const ok=new Uint8Array(257*257).fill(1);
const base={active:true,paused:false,input_allowed:true,session:1,sequence:9,tick:20,seat:0,terrain:{width:257,radius:128,hex:false,current:ok,explored:ok,known:ok},actors:[worker],sites:[],keeps:[{id:0,alive:true,cell:[72,0]}],hud:{lifecycle_state:'battle',selected:[3],facility:-1,pending:'',rally:false,status:'已選取 村民 #3',commands:[open],bank:[140,140,0]}};
function next(s={},state={},hud={}){return {...base,...s,...state,hud:{...base.hud,...s.hud,...hud}};}
function facility(s={},hud={}){return next({}, {actors:[{...worker,selected:false}],sites:[{id:3,kind:'barracks',owner:0,selected:true,done:true,cell:[62,-10]}],...s}, {selected:[],facility:3,commands:[close,train],status:'已選兵營，兵種會喺呢度訓練。',...hud});}
const f=facility(),f2=next(f,{sequence:10,tick:21},{status:'已排入所選兵營訓練。',bank:[110,120,0]});
const receipt={session:1,request_id:11,snapshot:f2,accepted:true};
const w=10000;
function fresh(){let d=createR31ContextDeck();assert.equal(d.observe(f,true,w),null);return d;}
let d=createR31ContextDeck(),i=d.observe(base,true,w);
assert.equal(i.action,'deck_open');assert.equal(i.origin,'r30-native-contextual-deck');assert.deepEqual(d.resolve(base,base,i),open);assert.equal(d.observe(base,true,w),null);
const combat=next(base,{actors:[actor],sequence:11,tick:22},{selected:[41],commands:[close,train]});
i=d.observe(combat,true,w+100);assert.equal(i.action,'deck_close');assert.equal(i.origin,'r31-native-combat-deck-collapse');assert.deepEqual(d.resolve(combat,combat,i),close);
const closed=next(combat,{sequence:12,tick:22},{commands:[open]});assert.equal(d.observe(closed,true,w+200),null);
const reopened=next(combat,{sequence:13,tick:23},{commands:[close]});assert.equal(d.observe(reopened,true,w+300),null,'manual reopen accepted');
d=fresh();d.trackTraining(11,f,train,w);assert.equal(d.reply(receipt,f2,w+20),true);
i=d.observe(f2,true,w+50);assert.equal(i.action,'deck_close');assert.equal(i.origin,'r31-native-training-deck-collapse');assert.equal(i.requestId,11);assert.deepEqual(d.resolve(f2,f2,i),close);assert.equal(d.observe(f2,true,w+55),null);
assert.equal(d.resolve(f2,next(f2,{sequence:11},{commands:[{...close,token:'stale'}]}),i),null);
assert.equal(d.resolve(f2,next(f2,{sequence:11},{rally:true}),i),null);
assert.equal(d.resolve(f2,next(f2,{sequence:11},{pending:'build'}),i),null);
assert.equal(d.resolve(f2,next(f2,{sequence:11},{commands:[close,close]}),i),null);
d.cancel();assert.equal(d.resolve(f2,f2,i),null);
for (const scenario of ['reject','oldStatus','wrongRequest','stale','changedSite','userTouch','hold','expired']) {
 d=fresh();d.trackTraining(11,f,train,w);
 const bad=scenario==='oldStatus'?next(f2,{},{status:f.hud.status}):f2;
 if(scenario==='userTouch')d.cancel();
 if(scenario==='hold')d.observe(next(f2,{paused:true,input_allowed:false}),false,w+10);
 const got=d.reply({...receipt,accepted:scenario!=='reject',request_id:scenario==='wrongRequest'?12:11,snapshot:bad},scenario==='stale'?next(bad,{sequence:12}):scenario==='changedSite'?next(bad,{},{facility:4}):bad,scenario==='expired'?w+7000:w+20);
 assert.equal(got,false,scenario);
 assert.equal(d.observe(bad,true,w+30),null,scenario);
}
const unknownPrice=facility({},{commands:[close,train]});d=fresh();d.trackTraining(11,unknownPrice,train,w);
assert.equal(d.reply(receipt,f2,w+1),true,'fresh exact native queue report when no optional cost, no invented price');
i=d.observe(f2,true,w+2);assert.equal(i.action,'deck_close');
const mixed=next(base,{actors:[worker,actor],sequence:11,tick:22},{selected:[3,41],commands:[close,train]});d=createR31ContextDeck();assert.equal(d.observe(mixed,true,w),null,'mixed group does not collapse from combat policy');
const militaryAlreadyClosed=next(combat,{},{commands:[open]});d=createR31ContextDeck();assert.equal(d.observe(militaryAlreadyClosed,true,w),null,'already closed combat never reopens');
console.log('R31 deck: exact-once context/production, rejected, stale, modal/targeting, user gesture cancellation, no inference, native-only fixture PASS');
