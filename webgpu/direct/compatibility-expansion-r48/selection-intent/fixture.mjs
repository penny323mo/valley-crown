import fs from 'node:fs';
import assert from 'node:assert/strict';
import {createSelectionProvenance} from './detached/runtime/compatibility-selection-provenance-r48.mjs';
const actual=JSON.parse(fs.readFileSync(new URL('./actual-r45-overlap-excerpt.json',import.meta.url)));
const aim=actual.selection_aim,passive=actual.actual_passive_at_pointer_edges[0],view=actual.exact_current_same_camera_view_from_live;
const rect={width:actual.canvas[2],height:actual.canvas[3]},at=passive.logical;
const [priorStamp,eventStamp,handlerStamp]=[aim.readiness.last_visible_lease.wall,actual.trusted_pointer_edges.down.eventTimestamp,actual.trusted_pointer_edges.down.at];
const width=257,radius=128;
const floors={width,radius,current:new Uint8Array(width*width).fill(1),explored:new Uint8Array(width*width).fill(1),known:new Uint8Array(width*width).fill(1)};
const actor=a=>({id:a.id,kind:a.kind??'worker',seat:a.seat??0,hp:10,world:[...a.world],cell:[Math.round(a.world[0]/.85),Math.round(a.world[2]/.85)]});
const one=actor(aim);
const overlap=passive.actors.map(actor); // exact observed positions/IDs; hp/cell/terrain fixture-only
const context=(sequence,tick,actors,opts={})=>({session:aim.session,sequence,tick,seat:0,active:true,paused:false,input_allowed:true,view,terrain:floors,actors,hud:{lifecycle_state:'battle',selected:[],facility:-1,pending:'',rally:false},...opts});
const e=s=>({session:s.session,sequence:s.sequence,status:'PRIVATE_PLAYABLE_RENDERER_RESEARCH',actual_backend:'webgl2',missing:[],actors:s.actors.map(a=>({id:a.id,kind:a.kind,position:a.world}))});
const prior=context(aim.sequence,aim.tick,[one]); // NOT actual full old frame: actual isolated aim proves candidate, other actors omitted by fixture.
const cur=context(passive.sequence,passive.tick,overlap);
const tests=[];
const check=(label,fn)=>{fn();tests.push(label);};
function mk(s=prior){const g=createSelectionProvenance();g.observe(s,e(s),priorStamp,true);return g;}
function begin(g,s=cur,l=s,E=e(s),t=eventStamp,now=handlerStamp){return g.begin(s,l,E,at,rect,t,now,true);}
const raw={at,corrected:false};
check('actual passive evidence shows #1 and #3 at identical native world point',()=>{assert.equal(actual.native_ack.selected[0],1);assert.equal(aim.id,3);assert.deepEqual(overlap[0].world,overlap[1].world);assert.equal(overlap[0].id,1);assert.equal(overlap[1].id,3);});
check('exact R45 derived overlap held before raw native tap',()=>{const g=mk();const w=begin(g);assert.equal(w.reason,'ambiguous_worker_contact');assert.equal(w.hold,true);assert.equal(g.admit(w,raw).at,null);assert.equal(w.physical_display_claim,false);assert.equal(w.native_id_command,false);});
check('actual overlap held even if event witness is absent',()=>{const g=createSelectionProvenance();assert.equal(begin(g).reason,'ambiguous_worker_contact');});
const stable=context(passive.sequence,passive.tick,[one]);
check('delayed but unique same exact worker and pose preserves existing exact resolver only',()=>{const g=mk(),w=begin(g,stable);assert.equal(w.hold,false);assert.equal(w.actorId,3);assert.deepEqual(g.admit(w,{at:w.routePoint,actorId:3,corrected:true}).at,w.routePoint);assert.equal(g.admit(w,{at:w.routePoint,actorId:1}).at,null);assert.equal(g.admit(w,raw).reason,'r48_existing_actor_resolver_not_exact');});
check('same exact world occupied by different sole worker held',()=>{const s=context(passive.sequence,passive.tick,[{...one,id:1}]);assert.equal(begin(mk(),s).reason,'worker_identity_or_pose_changed');});
check('worker vacates contact by pointer handler held',()=>{const s=context(passive.sequence,passive.tick,[]);assert.equal(begin(mk(),s).reason,'worker_contact_changed');});
check('no prior rendering witness cannot guess delayed current worker',()=>{assert.equal(begin(createSelectionProvenance(),stable).reason,'no_event_time_render_witness');});
check('source timestamp later than original event never used as earlier display',()=>{const g=createSelectionProvenance();g.observe(prior,e(prior),eventStamp+1,true);assert.equal(begin(g,stable).reason,'no_event_time_render_witness');});
check('worker identity same but changed pose cannot redirect',()=>{const m={...one,world:[one.world[0]+.01,one.world[1],one.world[2]]},s=context(passive.sequence,passive.tick,[m]);assert.equal(begin(mk(),s).reason,'worker_identity_or_pose_changed');});
check('live and displayed worker IDs disagree',()=>{const s=context(passive.sequence,passive.tick,[{...one,id:1}]);const w=begin(mk(),stable,s);assert.equal(w.reason,'worker_identity_or_pose_changed');});
check('visible own current worker whose exact rendered row is absent held',()=>{assert.equal(begin(mk(),stable,stable,{...e(stable),actors:[]}).reason,'worker_contact_changed');});
check('old current worker but scene hold not native request',()=>{assert.equal(begin(mk(),stable,stable,{...e(stable),status:'HOLD'}).reason,'current_render_or_native_scope_changed');});
check('timestamp too old or invalid fails closed on current own worker',()=>{const g=mk();assert.equal(begin(g,stable,stable,e(stable),eventStamp,handlerStamp+1000).reason,'event_timestamp_outside_bound');assert.equal(begin(g,stable,stable,e(stable),NaN).reason,'event_timestamp_outside_bound');});
check('future timestamp invalid on current worker',()=>{assert.equal(begin(mk(),stable,stable,e(stable),handlerStamp+100).reason,'event_timestamp_outside_bound');});
check('fresh exact event frame available allows current same worker',()=>{const g=createSelectionProvenance();g.observe(stable,e(stable),handlerStamp-10,true);const w=begin(g,stable,stable,e(stable),handlerStamp-5,handlerStamp);assert.equal(w.actorId,3);assert.equal(w.hold,false);});
check('same unique candidate at both pointer edges remains exact',()=>{const g=mk(),down=begin(g,stable),up=g.finish(down,stable,stable,e(stable),at,rect,eventStamp+.1,handlerStamp+4,true);assert.equal(up.hold,false);assert.equal(up.actorId,3);});
check('one pointer edge becomes overlapping after admitted down',()=>{const g=mk(),down=begin(g,stable),up=g.finish(down,cur,cur,e(cur),at,rect,eventStamp+.1,handlerStamp+4,true);assert.equal(up.reason,'ambiguous_worker_contact');assert.equal(g.admit(up,raw).at,null);});
check('selected worker direct ore path outside first selection scope',()=>{const s={...stable,hud:{...stable.hud,selected:[3]}};const g=mk();assert.equal(begin(g,s),null);assert.deepEqual(g.admit(null,{...raw,directIron:{stock:3}}),{...raw,directIron:{stock:3}});});
check('military selected contextual path, building pending, rally remain untouched',()=>{for(const h of [{selected:[8]},{pending:'housing'},{rally:true},{facility:3}]){const s={...stable,hud:{...stable.hud,...h}};assert.equal(begin(mk(),s),null);}});
check('ordinary no-worker contact remains raw, no guessed actor',()=>{const d=context(passive.sequence,passive.tick,[]);const g=createSelectionProvenance();g.observe(d,e(d),eventStamp-1,true);const w=begin(g,d);assert.equal(w.contact,false);assert.equal(w.hold,false);assert.deepEqual(g.admit(g.finish(w,d,d,e(d),at,rect,eventStamp+.1,handlerStamp+3,true),raw),raw);});
const result={scope:'20 detached proof cases; exact actual R45 compared aim ID and passive event-time handler contacts, synthetic terrain/hp and historical render sample; no browser/Godot/physical display assertion',actual_receipt:actual.raw_receipt_sha256,checks:tests.length,pass:true,cases:tests};
fs.writeFileSync(new URL('./fixture-result.json',import.meta.url),JSON.stringify(result,null,2)+'\n');
console.log(JSON.stringify(result,null,2));
