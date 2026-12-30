import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
import {pathToFileURL} from 'node:url';
const base=process.argv[2]??'/tmp/vc-r40-candidate/package',src=path.dirname(new URL(import.meta.url).pathname);
const tmp=fs.mkdtempSync('/tmp/vc-r40-resource-fixture-');
for(const n of ['console-contract.mjs','compatibility-native-map-topology-r6.mjs','actual-topology.mjs'])fs.copyFileSync(path.join(base,'runtime',n),path.join(tmp,n));
fs.copyFileSync(path.join(src,'compatibility-resource-orders-r41.mjs'),path.join(tmp,'compatibility-resource-orders-r41.mjs'));
const {resourceOrderTarget,resourceOrderReceipt,observedCargo,resourceOrderPreview}=await import(pathToFileURL(path.join(tmp,'compatibility-resource-orders-r41.mjs')));
const terrain={width:257,radius:128,hex:false,cell_m:.85,current:new Uint8Array(257*257).fill(1),explored:new Uint8Array(257*257).fill(1),known:new Uint8Array(257*257).fill(1)};
const view={basis:[[.707106828689575,0,.707106828689575],[.499999970197678,.707106828689575,-.499999970197678],[-.5,.70710676908493,.5]],far:360,focus:[60.3111534118652,0,-6.3281888961792],keep_aspect:1,logical_rect:[0,0,1168,540],near:.05,orthographic_size:29,position:[34.1482009887695,37,19.8347625732422]};
const worker={id:3,seat:0,team:0,kind:'worker',mode:'gather',selected:true,hp:20,cell:[65,0],world:[55.25,0,0],cargo_amount:0,cargo_material:-1,has_cargo:false};
const stock={id:2,kind:2,owner:0,cell:[58,-9],world:[49.3,0,-7.65],left:112};
const S={active:true,session:1,sequence:30,tick:7,lineage:3,seat:0,paused:false,input_allowed:true,terrain,view,settlement_authority:{schema:'vc-r183-settlement-authority/1',eligible:true},hud:{facility:-1,pending:'',rally:false,lifecycle_state:'battle',selected:[3],commands:[],world_input_exclusions:[],status:''},actors:[worker],stocks:[stock],sites:[],keeps:[]};
const E={status:'PRIVATE_PLAYABLE_RENDERER_RESEARCH',actual_backend:'webgl2',session:1,sequence:30,missing:[],actors:[{id:3,kind:'worker',team:0,position:worker.world}],staticRows:[{id:'stock:2',kind:'actual-r210-current-nonwood'}]};
const rect={left:0,top:0,width:844,height:390},hit=()=>true;
let cases=[];
function check(n,q){assert(q,n);cases.push(n);}
const target=(a=S,b=S,e=E,h=hit,k=2)=>resourceOrderTarget(a,b,e,rect,h,k);
// Load exact original R40 implementation with only projection call counting.
const original=fs.readFileSync(path.join(base,'runtime','compatibility-resource-orders-r40.mjs'),'utf8');
fs.writeFileSync(path.join(tmp,'count-project.mjs'),"import {project as impl} from './console-contract.mjs';export let calls=0;export function reset(){calls=0;}export function project(...args){calls++;return impl(...args);}");
fs.writeFileSync(path.join(tmp,'legacy.mjs'),original.replace("from './console-contract.mjs'","from './count-project.mjs'"));
const {resourceOrderTarget:legacy}=await import(pathToFileURL(path.join(tmp,'legacy.mjs')));
const count=await import(pathToFileURL(path.join(tmp,'count-project.mjs')));
function samePreview(n,a,b,e,h=hit){
 count.reset();const all=[0,1,2].map(k=>legacy(a,b,e,rect,h,k)),previous=count.calls;
 const {targets,stats}=resourceOrderPreview(a,b,e,rect,h);
 assert.deepEqual(targets,all,n);cases.push(n);
 return {previous,now:stats.stock_projections+stats.projected_obstacles,stats};
}

const t=target();check('actual-safe-iron-center',t?.stock_id===2&&t.kind===2&&t.selected_ids[0]===3&&t.eligible_empty_ids[0]===3&&pt(t.at));
function pt(a){return Array.isArray(a)&&a.every(Number.isFinite);}
check('wrong-material',!target(S,S,E,hit,1));
check('blocked-dom',!target(S,S,E,()=>false));
check('stale-render',!target(S,S,{...E,sequence:29}));
check('missing-stock-art',!target(S,S,{...E,staticRows:[]}));
check('wrong-stock-owner',!target({...S,stocks:[{...stock,owner:1}]},S));
check('stock depleted',!target(S,{...S,stocks:[{...stock,left:0}]}));
check('changed stock cell',!target(S,{...S,stocks:[{...stock,cell:[59,-9]}]}));
check('paid construction protected',!target({...S,actors:[{...worker,mode:'build'}]}));
check('rally protected',!target({...S,hud:{...S.hud,rally:true}}));
check('mixed selection refused',!target({...S,hud:{...S.hud,selected:[3,4]},actors:[worker,{...worker,id:4,kind:'spear'}]}));
check('stale camera',!target(S,{...S,view:{...S.view,orthographic_size:30}}));
check('no empty worker',!target({...S,actors:[{...worker,has_cargo:true,cargo_amount:1,cargo_material:2}]}));
check('native actor obstruction',!target({...S,actors:[worker,{...worker,id:4,selected:false,world:stock.world,cell:stock.cell}]}));
check('native keep obstruction',!target({...S,keeps:[{id:0,alive:true,cell:stock.cell,world:stock.world}]}));
check('native exclusion',!target({...S,hud:{...S.hud,world_input_exclusions:[[t.at[0]-3,t.at[1]-3,6,6]]}}));
const q={...t,request_id:7};
const replyState={...S,sequence:32,tick:9,hud:{...S.hud,status:'村民已出發採集鐵礦。'}};
const ack={request_id:7,session:1,accepted:true,snapshot:{...replyState,terrain:{...terrain,current:undefined,explored:undefined,known:undefined}}};
const rr=resourceOrderReceipt(ack,q,replyState);
check('native ACK exact',rr?.gather_ack_confirmed===true&&rr.target_verified===false&&rr.stock_id_intended===2);
check('wrong native ACK status',resourceOrderReceipt({...ack,snapshot:{...replyState,hud:{...S.hud,status:'已落移動指令。'}}},q,{...replyState,hud:{...S.hud,status:'已落移動指令。'}})?.gather_ack_confirmed===false);
check('wrong request',!resourceOrderReceipt({...ack,request_id:8},q,replyState));
check('stale live ACK',!resourceOrderReceipt(ack,q,S));
const hauling={...worker,has_cargo:true,cargo_amount:8,cargo_material:2},later={...replyState,sequence:35,tick:11,actors:[hauling]};
const cargo=observedCargo(later,later,{...E,sequence:35},q,rr);
check('later visible native cargo isolated',cargo.length===1&&cargo[0].actor_id===3&&cargo[0].amount===8&&!cargo[0].assignment_causality_verified&&!cargo[0].deposit_verified);
check('wrong native material denied',observedCargo({...later,actors:[{...hauling,cargo_material:1}]},later,{...E,sequence:35},q,rr).length===0);
check('missing current rendered actor denied',observedCargo(later,later,{...E,sequence:35,actors:[]},q,rr).length===0);

samePreview('preview parity one stock',S,S,E);
samePreview('preview parity blocked DOM',S,S,E,()=>false);
samePreview('preview parity stale render',S,S,{...E,sequence:29});
samePreview('preview parity no stock art',S,S,{...E,staticRows:[]});
samePreview('preview parity stale camera',S,{...S,view:{...view,orthographic_size:30}},E);
samePreview('preview parity depleted stock',S,{...S,stocks:[{...stock,left:0}]},E);
samePreview('preview parity stale selection',S,{...S,hud:{...S.hud,selected:[]}},E);
samePreview('preview parity duplicate stocks',S,{...S,stocks:[stock,stock]},E);
samePreview('preview parity duplicate art',S,S,{...E,staticRows:[...E.staticRows,...E.staticRows]});
samePreview('preview parity actor obstruction',S,{...S,actors:[worker,{...worker,id:4,selected:false,world:stock.world,cell:stock.cell}]},E);
samePreview('preview parity keep obstruction',S,{...S,keeps:[{id:0,alive:true,cell:stock.cell,world:stock.world}]},E);
samePreview('preview parity site obstruction',S,{...S,sites:[{id:0,cell:stock.cell,world:stock.world,footprint:[stock.cell]}]},E);
samePreview('preview parity HUD exclusion',S,{...S,hud:{...S.hud,world_input_exclusions:[[t.at[0]-3,t.at[1]-3,6,6]]}},E);
samePreview('preview parity fog',S,{...S,terrain:{...terrain,current:new Uint8Array(257*257)}},E);
samePreview('preview parity construction protected',S,{...S,actors:[{...worker,mode:'build'}]},E);
const stocks=Array.from({length:30},(_,i)=>({
 id:10+i,kind:i%3,owner:0,cell:[61+(i%5),-12+(i%6)],world:[(61+(i%5))*.85,0,(-12+(i%6))*.85],left:100
}));
const actors=[worker,...Array.from({length:24},(_,i)=>({...worker,id:30+i,selected:false,cell:[30,i-11],world:[25.5,0,(i-11)*.85]}))];
const mixed={...S,stocks,actors},mixedLive={...mixed,sequence:31};
const evidence={...E,staticRows:stocks.map(a=>({id:'stock:'+a.id,kind:a.kind===1?'actual-tevy-current-woods':'actual-r210-current-nonwood'}))};
const multi=samePreview('preview parity 30 mixed stocks 25 actors',mixed,mixedLive,evidence);
check('three material matching batched once',multi.stats.shared_input_matches===1);
check('same frame obstacle projection reduced',multi.now<multi.previous/3);
check('diagnostic scalars finite',Object.entries(multi.stats).filter(([k,v])=>k.endsWith('_ms')).every(([k,v])=>Number.isFinite(v)&&v>=0));
const next={...mixedLive,actors:[worker,{...worker,id:90,selected:false,world:stocks[0].world,cell:stocks[0].cell}]};
samePreview('next frame recomputes obstacles, no cache',mixed,next,evidence);
console.log(JSON.stringify({pass:true,checks:cases.length,cases,comparison:{legacy_projection_calls:multi.previous,new_projection_calls:multi.now,relative_reduction:1-multi.now/multi.previous,stats:multi.stats},scope:'detached fixture exact R40 old action compared to R41 preview; no browser/timing attribution'},null,2));
