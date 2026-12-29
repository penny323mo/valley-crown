import assert from 'node:assert/strict';
import {selectedCommandContext,actualContextOpenIntent,createContextDeckOpening} from './contextual-command-r30.mjs';
const open={token:'button:1:presentation:x',method:'presentation_control',action:'deck_open',label:'指令 +',rect:[1035,456,116,66]};
const close={...open,token:'button:2:presentation:y',action:'deck_close',label:'指令 -'};
const ok=new Uint8Array(257*257).fill(1),f = {active:true,paused:false,input_allowed:true,session:1,sequence:9,tick:20,seat:0,terrain:{width:257,radius:128,hex:false,current:ok,explored:ok,known:ok},actors:[{id:3,kind:'worker',seat:0,selected:true,cell:[65,4],hp:30}],sites:[],keeps:[{id:0,alive:true,cell:[72,0]}],hud:{lifecycle_state:'battle',selected:[3],facility:-1,pending:'',rally:false,status:'已選取 村民 #3',commands:[open]}};
const n=(x={},h={})=>({...f,...x,hud:{...f.hud,...h}});
const k=selectedCommandContext(f);assert.equal(k.kind,'worker');let g=createContextDeckOpening();assert.deepEqual(g.observe(f,true),k);assert.equal(g.observe(n({sequence:10}),true),null);
assert.deepEqual(actualContextOpenIntent(f,n({sequence:10}),k),open);assert.equal(actualContextOpenIntent(f,n({sequence:8}),k),null);assert.equal(actualContextOpenIntent(f,n({}, {commands:[{...open,token:'button:changed'}]}),k),null);
assert.equal(actualContextOpenIntent(f,n({}, {commands:[{...open,display_cost:[0,1,0]}]}),k),null);
assert.equal(actualContextOpenIntent(f,n({}, {commands:[open,open]}),k),null);
assert.equal(actualContextOpenIntent(f,n({}, {pending:'barracks'}),k),null);
assert.equal(actualContextOpenIntent(f,n({}, {rally:true}),k),null);
assert.equal(g.observe(n({paused:true,input_allowed:false},{}),false),null);assert.equal(g.observe(f,true),null); // hold/resume: no reopen
assert.equal(g.observe(n({}, {selected:[],status:'未有選取'}),true),null); assert.deepEqual(g.observe(f,true),k); // new selection legitimately opens
let h=createContextDeckOpening();assert.equal(h.observe(n({}, {commands:[close]}),true),null);assert.equal(h.observe(f,true),null); // manual close doesn't auto re-open
const enemy=n({actors:[{...f.actors[0],seat:1}]});assert.equal(selectedCommandContext(enemy),null);
const unseen=n({terrain:{...f.terrain,current:new Uint8Array(ok.length)}});assert.equal(selectedCommandContext(unseen),null);
const site=n({sites:[{id:3,kind:'barracks',owner:0,selected:true,done:true,cell:[62,-10]}]}, {selected:[],facility:3,status:'已選兵營，兵種會喺呢度訓練。'});assert.equal(selectedCommandContext(site).title,'兵營');assert.equal(selectedCommandContext(site).complete,true);
const keep=n({}, {selected:[],facility:-1,status:'已選主城。'});assert.equal(selectedCommandContext(keep).kind,'keep');assert.equal(selectedCommandContext(n({keeps:[]},keep.hud)),null);assert.equal(selectedCommandContext(n({}, {...keep.hud,status:'已選主城'})),null);
assert.equal(actualContextOpenIntent(f,site,k),null);
console.log('R30 contextual deck: 24 focused source fixtures PASS (synthetic native snapshots, no browser claim)');
