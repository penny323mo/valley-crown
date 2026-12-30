/** Detached synthetic field contract, no actual native data, browser or game. */
import assert from 'node:assert/strict';
import {createDuelAuthority,PROFILE,GEOMETRY,MODEL,SAVE_MODE,PROTOCOL} from './duel-authority-r48.mjs';
import {assertDuelManifest} from './duel-pack-admission-r48.mjs';
import {installDuelHost} from './duel-host-r48.mjs';
const W=197,R=98,N=W*W,idx=([x,y])=>(y+R)*W+x+R,b64=a=>Buffer.from(a).toString('base64'),dec=s=>Uint8Array.from(Buffer.from(s,'base64'));
const world=c=>[.85*c[0],0,.85*c[1]];
function packet(){
 const cc=new Uint8Array(N),ee=new Uint8Array(N),kk=new Uint8Array(N),road=new Uint8Array(N);
 for(let i=0;i<N;i++)if(Math.max(Math.abs(i%W-R),Math.abs(Math.floor(i/W)-R))>=R)kk[i]=255;
 for(let q=-4;q<=4;q++)for(let r=-4;r<=4;r++){const i=idx([q,r]);cc[i]=ee[i]=255;kk[i]=1;}
 ee[idx([5,0])]=255;kk[idx([5,0])]=3;road[idx([0,-1])]=1;kk[idx([1,1])]=3;
 const kcell=[0,0],scell=[-3,-3],wcell=[3,3],fcell=[3,-3];
 const rows=[{id:0,kind:1,left:120,owner:0,cell:wcell,world:world(wcell)},{id:1,kind:0,left:75,owner:-1,cell:fcell,world:world(fcell)}];
 const keep={id:0,team:0,cell:kcell,world:world(kcell),yaw:0,alive:true};
 const site={id:0,owner:0,team:0,kind:'housing',cell:scell,world:world(scell),yaw:0,done:true,selected:false,footprint:[scell,[-3,-2]]};
 return {schema:PROTOCOL,session:1,sequence:2,active:true,lineage:47,tick:2,seat:0,paused:false,input_allowed:true,winner:-1,
 two_authority:{profile:PROFILE,count:2,geometry:GEOMETRY,model:MODEL,coordinate_space:'square_xz',cell_basis_world_xz:[[.85,0],[0,.85]],native_direct_scene:true,host_native_draw_lease:false,native_current_only_art:true,renderer_art_scope:'core_fog_road_and_current_models_only',terrain_pbr_admitted:false,save_mode:SAVE_MODE},
 view:{logical_rect:[0,0,1200,800],position:[0,30,30],focus:[0,0,0],basis:[[1,0,0],[0,1,0],[0,0,1]],orthographic_size:31,near:0.05,far:100,keep_aspect:1},
 terrain:{width:W,radius:R,hex:false,cell_m:.85,current_b64:b64(cc),explored_b64:b64(ee),known_terrain_b64:b64(kk),terrain_codes:{unknown:0,grass:1,water:2,highland:3,off_map:255}},
 actors:[{id:0,kind:'worker',seat:0,team:0,cell:[1,0],world:world([1,0]),yaw:0,selected:true,hp:50,mode:'idle',cargo_amount:0}],
 sites:[site],stocks:rows,keeps:[keep],flags:[],
 hud:{bank:[115,110,24],selected:[0],facility:-1},
 settlement_authority:{schema:'vc-r183-settlement-authority/1',eligible:true,no_new_model_geometry:true,no_paid_workcourt_exported_yet:true,road_current_b64:b64(road),road_encoding:{none_or_not_current:0,actual_current_reserved_artery:1},rows:[{id:0,key:'keep:0',kind:'town_center',team:0,cell:kcell,cells:[kcell],pose:{world:world(kcell),yaw:0},complete:true},{id:0,key:'site:0',kind:'housing',team:0,cell:scell,cells:site.footprint,pose:{world:world(scell),yaw:0},complete:true}]},
 stock_art_current:{schema:'vc-r188-current-stock-art/1',rows:[{...rows[0],cells:[wcell,[3,2]]}]},
 nonwood_stock_art_current:{schema:'vc-r210-current-nonwood-stock-art/1',rows:[{...rows[1],cells:[fcell,[4,-3]]}]}};
}
const result=[],check=(name,f)=>{f();result.push(name)},reject=(name,mut)=>check(name,()=>{let p=packet();mut(p);assert.throws(()=>createDuelAuthority().validate(p),/HOLD_R48_DUEL/)});
check('synthetic current-only square core summary',()=>{const v=createDuelAuthority().validate(packet());assert.equal(v.exactFogBytes,N);assert.equal(v.actualMapCount,2);assert.equal(v.currentCells,81);assert.equal(v.knownCells,82);assert.equal(v.currentHighlands,1);assert.equal(v.knownHighlands,2);assert.equal(v.actualRoadCells,1);assert.equal(v.woodSourceRows,1);assert.equal(v.nonwoodSourceRows,1);assert.equal(v.settlementRows,2);assert.equal(v.rendererCreated,false);assert.equal(v.nativeDrawLease,false);assert.equal(v.terrainPbrAdmitted,false)});
reject('legacy count denied',p=>p.two_authority.count=4);
reject('legacy lineage denied',p=>p.lineage=3);
reject('parallel scope denied',p=>p.two_authority.profile='vc-r46-parallel-fronts-six/1');
reject('wrong geometry denied',p=>p.two_authority.geometry='v15_civic_crossroads_4p_geometry_v1');
reject('wrong model denied',p=>p.two_authority.model='v17_civic_crossroads_timber_model_4p_v1');
reject('axial basis denied',p=>p.two_authority.cell_basis_world_xz=[[.85,0],[.425,.736]]);
reject('square dimensions denied',p=>p.terrain.width=257);
reject('art atlas promotion denied',p=>p.two_authority.terrain_pbr_admitted=true);
reject('foreign atlas denied',p=>p.terrain_art_current={eligible:true});
reject('lease field denied',p=>p.native_draw_budget={state:'held'});
reject('save codec alias denied',p=>p.two_authority.save_mode='old');
reject('hidden actor cell denied',p=>p.actors[0].cell=[5,0]);
reject('foreign enemy private row denied',p=>{p.actors[0].seat=p.actors[0].team=1;p.actors[0].selected=false;p.hud.selected=[]});
reject('hidden stock current mask denied',p=>p.stock_art_current.rows[0].cells.push([5,0]));
reject('forged stock amount denied',p=>p.stock_art_current.rows[0].left++);
reject('duplicate stock mask denied',p=>p.stock_art_current.rows[0].cells.push([3,3]));
reject('settlement footprint mismatch denied',p=>p.settlement_authority.rows[1].cells=[[-3,-3]]);
reject('road outside current denied',p=>{let a=dec(p.settlement_authority.road_current_b64);a[idx([5,0])]=1;p.settlement_authority.road_current_b64=b64(a)});
reject('off-map base64 disclosure denied',p=>{let a=dec(p.terrain.current_b64);a[0]=255;p.terrain.current_b64=b64(a)});
reject('same static world wrong denied',p=>p.stocks[0].world[0]+=.5);
reject('wrong selected actor denied',p=>p.hud.selected=[99]);
check('stale and same session replay on return to title denied',()=>{const a=createDuelAuthority(),p=packet();a.validate(p);assert.throws(()=>a.validate(p));a.validate({schema:PROTOCOL,active:false,session:0,sequence:3});assert.throws(()=>a.validate({...p,sequence:4}));assert.equal(a.validate({...p,session:2,sequence:1,tick:0}).session,2)});
check('inactive cannot carry hidden rows',()=>assert.throws(()=>createDuelAuthority().validate({schema:PROTOCOL,active:false,session:0,sequence:1,actors:[]})));
check('unfrozen manifest/host fail closed',()=>{assert.throws(()=>assertDuelManifest({}));assert.throws(()=>installDuelHost({},{}))});
console.log(JSON.stringify({pass:true,checks:result.length,cases:result,scope:'explicit synthetic 197 square current-only contract; no native packet, browser, export, actual renderer or phone'}));
