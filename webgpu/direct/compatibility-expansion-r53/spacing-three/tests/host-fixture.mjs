import assert from 'node:assert/strict';
import {decodeSpacingFrame,isAdmittedSpacingFrame,isSpacingRendererHostAdmitted,installSpacingThreeHost,WIRE,BASE,MODEL,GEOMETRY} from '../web/r53-spacing-render-admission.mjs';
const len=257*257,center=128*257+128;
const b=a=>Buffer.from(a).toString('base64');
const current=new Uint8Array(len),explored=new Uint8Array(len),known=new Uint8Array(len),roads=new Uint8Array(len);
for(let i=0;i<len;i++)if(Math.max(Math.abs(i%257-128),Math.abs(Math.floor(i/257)-128))>=128)known[i]=255;
current[center]=explored[center]=known[center]=1;
const packet={schema:WIRE,session:1,sequence:2,active:true,lineage:51,tick:1,seat:0,paused:false,input_allowed:true,winner:-1,
 spacing_authority:{profile:BASE,model:MODEL,native_model_identity:'v17_civic_crossroads_timber_model_4p_v1',geometry:GEOMETRY,count:4,coordinate_space:'square_xy',cell_basis_world_xz:[[.85000002,0],[0,.85000002]],native_direct_scene:true,native_canvas_required:true,host_native_draw_lease:false,save_mode:'fresh_only_codec_unqualified'},
 r53_render_authority:{schema:'vc-r53-current-spacing-art/1',base_scope:BASE,model:MODEL,geometry:GEOMETRY,source_view_script:'res://frontier_r51_spacing_view.gd',actual_terrain_eligible:true,native_canvas_required:true,native_draw_lease:false,native_simulation_mutation:false,public:false},
 view:{logical_rect:[0,0,1168,540],position:[24,40,24],focus:[0,0,0],basis:[[1,0,0],[0,1,0],[0,0,1]],orthographic_size:31,near:.1,far:360,keep_aspect:1},
 terrain:{width:257,radius:128,hex:false,cell_m:.85,current_b64:b(current),explored_b64:b(explored),known_terrain_b64:b(known)},
 actors:[{id:1,kind:'worker',seat:0,team:0,cell:[0,0],cell_world:[0,0,0],world:[0,0,.1],selected:true}],
 sites:[],stocks:[],keeps:[],flags:[],hud:{bank:[115,110,24],selected:[1],facility:-1,lifecycle_state:'battle',commands:[{token:'button:1',action:'train',label:'村民',rect:[0,0,30,30]}],lifecycle_commands:[],world_input_exclusions:[]},
 settlement_authority:{schema:'vc-r183-settlement-authority/1',eligible:true,no_new_model_geometry:true,no_paid_workcourt_exported_yet:true,road_current_b64:b(roads),rows:[]},
 stock_art_current:{schema:'vc-r188-current-stock-art/1',rows:[]},nonwood_stock_art_current:{schema:'vc-r210-current-nonwood-stock-art/1',rows:[]},
 terrain_art_current:{schema:'vc-current-terrain-art/1',eligible:true,source_shader_sha:'3b35391a99f7dc22684781a4557d7e7a6890c1ad4d02b29abdbcdb4d03cc3978',cell_m:.85,origin:[0,0],size:[1,1],gate_downsample_2x2_within_current_cell:true,current_count:1,reserved_count:0,paid_count:0,gate_count:0,design_b64:b([3,1,2,0]),authority_b64:b([255,0,0,0]),road_b64:b(new Uint8Array(36)),court_b64:b(new Uint8Array(36))}}
let count=0;const tests=[];
const test=(name,f)=>{f();count++;tests.push(name)};
const reject=(name,m)=>test(name,()=>{const x=structuredClone(packet);m(x);assert.equal(decodeSpacingFrame(x).ok,false)});
test('new strict frame accepts typed arrays, not admitted for rendering',()=>{const r=decodeSpacingFrame(packet);assert.equal(r.ok,true);assert.equal(r.artReady,true);assert(r.frame.terrain.current instanceof Uint8Array);assert.equal(isAdmittedSpacingFrame(r.frame),false)});
test('native-only or forged host cannot activate',()=>{assert.equal(installSpacingThreeHost({}, {actualSha256:'dc3fd357a9f68442e288cafac11ab4daf75bae593350ad1f7fa24572938dae00'}).ok,false);assert.equal(isSpacingRendererHostAdmitted({ValleyCrownSpacingThreeBridge:{enabled:true}}),false)});
test('inactive actual frame',()=>assert.equal(decodeSpacingFrame({schema:WIRE,session:0,sequence:1,active:false}).ok,true));
reject('old R180 wire',x=>{x.schema='vc-crossroads-render/1';x.lineage=3});
reject('old R51 native wire without new actual art',x=>{x.schema='vc-r51-native-spacing-render/1';delete x.r53_render_authority});
reject('old lineages cannot be aliased',x=>x.lineage=3);
reject('false new model',x=>x.spacing_authority.model='old');
reject('false geometry',x=>x.spacing_authority.geometry='6p');
reject('forged art identity',x=>x.r53_render_authority.model='made up');
reject('old draw lease',x=>x.native_draw_budget={suppressed:true});
reject('canvas disabled',x=>x.spacing_authority.native_canvas_required=false);
reject('hidden entity',x=>x.actors[0].cell=[1,0]);
reject('actor pose not logical cell',x=>x.actors[0].cell_world=[8,0,0]);
reject('hidden traffic data',x=>x.actors[0].traffic_states={});
reject('duplicate actor rows',x=>x.actors.push(x.actors[0]));
reject('selected unknown actor',x=>x.hud.selected=[9]);
reject('old save command',x=>x.hud.lifecycle_commands.push({token:'lifecycle:1',action:'request_save',label:'儲存',rect:[0,0,20,20]}));
reject('hidden terrain',x=>{const bytes=Buffer.from(x.terrain.known_terrain_b64,'base64');bytes[center+1]=2;x.terrain.known_terrain_b64=b(bytes)});
reject('native crop count wrong',x=>x.terrain_art_current.current_count=2);
reject('hide gate texture outside native mask',x=>{const z=new Uint8Array(36);z[2]=5;x.terrain_art_current.court_b64=b(z)});
reject('road pixels outside native artery',x=>{const z=new Uint8Array(36);z[0]=5;x.terrain_art_current.road_b64=b(z)});
reject('native crop hidden design',x=>{x.terrain_art_current.origin=[1,0];x.terrain_art_current.authority_b64=b([0,0,0,0]);x.terrain_art_current.current_count=0});
reject('hidden settlement road',x=>{const z=new Uint8Array(len);z[center+1]=1;x.settlement_authority.road_current_b64=b(z)});
test('terrain source unavailable retained native, no renderer admission',()=>{const x=structuredClone(packet);x.r53_render_authority.actual_terrain_eligible=false;x.terrain_art_current={schema:'vc-current-terrain-art/1',eligible:false,reason:'native art absent'};const r=decodeSpacingFrame(x);assert.equal(r.ok,true);assert.equal(r.artReady,false)});
console.log(JSON.stringify({schema:'vc-r53-source-detached-fixture/1',synthetic_only:true,actual_browser:false,actual_native:false,passed:count,tests},null,2));
