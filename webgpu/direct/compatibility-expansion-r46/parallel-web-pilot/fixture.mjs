/** Detached synthetic wire ONLY. No engine, DOM/browser or render. */
import {createSixAuthority as parallel,exactPhysicalStockMask,sixGroundBuffers,SIX_PROFILE,SIX_GEOMETRY,SIX_MODEL} from './compatibility-parallel-authority-r46.mjs';
import {createSixAuthority as legacy} from './compatibility-six-authority-r39.mjs';
import {sixGroundPigments} from './compatibility-six-art-r41.mjs';
import {gradeParallelGround} from './parallel-ground-r46.mjs';
import {assertParallelPackAdmission} from './parallel-pack-admission-r46.mjs';
const result={},check=(k,v)=>{result[k]=!!v;if(!v)throw Error(k);};
const denies=(fn)=>{try{fn();return false}catch{return true}};
const R=168,W=337,N=W*W,M=.85,S=Math.sqrt(3)/2;
const index=([q,r])=>(r+R)*W+q+R;
const rad=([q,r])=>Math.max(Math.abs(q),Math.abs(r),Math.abs(q+r));
const area=(c,r)=>{let a=[];for(let x=-r;x<=r;x++)for(let y=-r;y<=r;y++)if(rad([x,y])<=r)a.push([c[0]+x,c[1]+y]);return a;};
const world=([q,r])=>[M*(q+.5*r),0,M*S*r],b64=a=>Buffer.from(a).toString('base64');
const clone=x=>structuredClone(x);
const neutral=[0,0],home=[6,0],ridge=[-5,0],memoryRidge=[-5,1],road=[2,4],unseen=[9,9];
const cur=new Uint8Array(N),seen=new Uint8Array(N),known=new Uint8Array(N),roads=new Uint8Array(N);
for(let r=-R;r<=R;r++)for(let q=-R;q<=R;q++)if(rad([q,r])>=R)known[index([q,r])]=255;
for(const c of [...area(neutral,1),...area(home,2),road]){cur[index(c)]=1;seen[index(c)]=1;known[index(c)]=1;}
for(const c of [ridge,memoryRidge]){seen[index(c)]=1;known[index(c)]=3;}
cur[index(ridge)]=1;roads[index(road)]=1;
const f=(id,kind,owner,c)=>({id,kind,owner,cell:c,world:world(c),left:40});
const p={schema:'vc-crossroads-render/1',active:true,session:1,sequence:1,lineage:46,tick:1,seat:0,paused:false,input_allowed:true,winner:-1,
 six_authority:{profile:SIX_PROFILE,geometry:SIX_GEOMETRY,model:SIX_MODEL,save_mode:'fresh_only_codec_unqualified',native_direct_scene:true,native_current_only_art:true,host_native_draw_lease:false,count:6,coordinate_space:'axial_qr',cell_basis_world_xz:[[M,0],[M*.5,M*S]]},
 view:{logical_rect:[0,0,844,390],position:[10,20,10],focus:[0,0,0],basis:[[1,0,0],[0,1,0],[0,0,1]],orthographic_size:31,keep_aspect:1,near:0.1,far:360},
 terrain:{width:W,radius:R,hex:true,cell_m:M,current_b64:b64(cur),explored_b64:b64(seen),known_terrain_b64:b64(known)},
 actors:[],sites:[],keeps:[],flags:[],stocks:[f(0,2,-1,neutral),f(1,1,0,home)],hud:{bank:[115,110,24],selected:[]},
 settlement_authority:{schema:'vc-r183-settlement-authority/1',eligible:true,rows:[],road_current_b64:b64(roads),road_encoding:{none_or_not_current:0,actual_current_reserved_artery:1}},
 stock_art_current:{schema:'vc-r188-current-stock-art/1',rows:[{...f(1,1,0,home),cells:area(home,2)}]},nonwood_stock_art_current:{schema:'vc-r210-current-nonwood-stock-art/1',rows:[{...f(0,2,-1,neutral),cells:area(neutral,1)}]}};
const a=parallel().validate(p);
check('new_exact_profile_model_geometry',a.proof.model===SIX_MODEL&&a.proof.geometry===SIX_GEOMETRY);
check('legacy_decoder_refuses_new',denies(()=>legacy().validate(p)));
for(const [k,v] of [['profile','vc-r39-food-access-six/1'],['geometry','v35_civic_crossroads_6p_food_access_geometry_v1'],['model','v35_civic_crossroads_food_access_model_6p_v1'],['save_mode','legacy']]){
 const q=clone(p);q.six_authority[k]=v;check('new_decoder_rejects_'+k,denies(()=>parallel().validate(q)));
}
const oldLine=clone(p);oldLine.lineage=39;check('lineage_rejected',denies(()=>parallel().validate(oldLine)));
check('true_radius_masks',a.masks.get('stock:0').length===7&&a.masks.get('stock:1').length===19);
const wrong=clone(p);wrong.nonwood_stock_art_current.rows[0].cells=area(neutral,1).slice(0,6);check('partial_neutral_withheld',!parallel().validate(wrong).masks.has('stock:0'));
check('no_inflated_neutral',!exactPhysicalStockMask(a.terrain,area(home,2),home,-1));
const captured=clone(p);captured.stocks[0].owner=2;captured.nonwood_stock_art_current.rows[0].owner=2;check('captured_native_radius_one',parallel().validate(captured).masks.get('stock:0').length===7);
const r=clone(p);const wrongroad=roads.slice();wrongroad[index(unseen)]=1;r.settlement_authority.road_current_b64=b64(wrongroad);check('hidden_road_rejected',denies(()=>parallel().validate(r)));
const r2=clone(p);const ridgeRoad=roads.slice();ridgeRoad[index(ridge)]=1;r2.settlement_authority.road_current_b64=b64(ridgeRoad);check('blocked_ridge_road_rejected',denies(()=>parallel().validate(r2)));
const fog=clone(p);const badknown=known.slice();badknown[index(unseen)]=3;fog.terrain.known_terrain_b64=b64(badknown);check('unknown_highland_rejected',denies(()=>parallel().validate(fog)));
check('actual_known_and_current_ridges',a.road.highlands===2&&a.road.currentHighlands===1&&a.road.count===1);
const g=sixGroundBuffers(a),base=sixGroundPigments(a,g),original=g.position.slice(),colorBefore=base.colors.slice(),art=gradeParallelGround(a,g,base);
check('native_terrain_triangle_closure',g.triangles===a.terrain.knownCells*6);
check('no_fake_ridge_height_or_added_draws',original.every((x,i)=>x===g.position[i])&&art.receipt.actualR46ParallelGround.nativeHeightInvented===false&&art.receipt.actualR46ParallelGround.addedDrawCalls===0);
check('ridge_road_vertex_counts',art.receipt.actualR46ParallelGround.knownBlockedHighlandVertices===14&&art.receipt.actualR46ParallelGround.currentBlockedHighlandVertices===7&&art.receipt.actualR46ParallelGround.currentReservedRoadVertices===7);
let touched=0;
for(let i=0;i<g.position.length/3;i++){
 const c=[g.vcCell[i*2],g.vcCell[i*2+1]],changed=[0,1,2].some(k=>Math.abs(art.colors[i*3+k]-colorBefore[i*3+k])>1e-6);
 const allowed=c.join(',')===road.join(',')||known[index(c)]===3;
 if(changed)touched++;
 if(changed&&!allowed)throw Error('unexpected touched ground');
}
check('no_pigment_unrelated_ground',touched===21);
check('unfrozen_pack_refuses_anything',denies(()=>assertParallelPackAdmission({private:true,public:false,profile:SIX_PROFILE,geometry:SIX_GEOMETRY,model:SIX_MODEL,loadedPckSha256:'a'.repeat(64),manifestSha256:'b'.repeat(64)})));
const gate=parallel();gate.validate(p);check('stale_native_sequence_rejected',denies(()=>gate.validate(p)));
console.log(JSON.stringify({scope:'detached synthetic wire and actual topology/pigment code only; no engine, browser, actual image, export or packet capture',checks:Object.keys(result).length,result,pass:true}));
