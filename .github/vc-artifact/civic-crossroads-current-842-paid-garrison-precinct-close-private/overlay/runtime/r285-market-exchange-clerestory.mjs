/** Original current paid market R285 slate-and-joinery architecture: actual CC0 Tevy canopy, baskets and bread
 * are retained from exact source triangles/UV. New fitted open trade counter and
 * fully supported smaller awning; no source asset or game mutation. */
import * as T from 'three/webgpu';
import {matureMarketGeometry} from './r285-market-geometry-clerestory.mjs';
const SHA='3356ec1b33c2b2dc45aef050040de2610f4db5628009b7d46175a7ff324eeb82';
const fail=s=>{throw Error('HOLD actual open trade market '+s)};
const RAW={t:[0,1.2634999752044678,.10871773958206177],s:1.2634999752044678};
const pt=(p,i)=>[p.getX(i)*RAW.s+RAW.t[0],p.getY(i)*RAW.s+RAW.t[1],p.getZ(i)*RAW.s+RAW.t[2]];
export function sourceZeroTriangle(a,b,c){const ab=b.map((v,i)=>v-a[i]),ac=c.map((v,i)=>v-a[i]);return ab[1]*ac[2]-ab[2]*ac[1]===0&&ab[2]*ac[0]-ab[0]*ac[2]===0&&ab[0]*ac[1]-ab[1]*ac[0]===0;}
export function retainedMarketComponents(p,index){
 const v=Array.from({length:p.count},(_,i)=>pt(p,i));if(v.length!==1771||index.count!==6546)fail('exact decoded source vertices/indices');
 const ids=Array.from({length:index.count},(_,i)=>index.getX(i)),parent=Array.from({length:2182},(_,i)=>i),seen=new Map();
 function root(i){while(parent[i]!==i){parent[i]=parent[parent[i]];i=parent[i]}return i}
 for(let i=0;i<2182;i++)for(let k=0;k<3;k++){const q=v[ids[i*3+k]].map(x=>Math.round(x*1e4)).join(',');if(seen.has(q))parent[root(i)]=root(seen.get(q));else seen.set(q,i);}
 const groups=new Map();for(let i=0;i<2182;i++){const k=root(i);if(!groups.has(k))groups.set(k,[]);groups.get(k).push(i);}
 const kept=[],counts={canopy:0,basket:0,bread:0,barrel:0,retired:0},parts={canopy:0,basket:0,bread:0,barrel:0};
 for(const triangles of groups.values()){
  const n=triangles.length,xyz=triangles.flatMap(i=>ids.slice(i*3,i*3+3).map(j=>v[j])),lo=[0,1,2].map(k=>Math.min(...xyz.map(q=>q[k]))),hi=[0,1,2].map(k=>Math.max(...xyz.map(q=>q[k])));
  let kind='retired';
  if([64,48].includes(n)&&lo[1]>1.79&&lo[0]<-1.25&&hi[0]>1.25)kind='canopy';
  else if(n===180&&lo[1]>.879&&hi[1]<1.020)kind='basket';
  else if([96,80].includes(n)&&lo[1]>.879&&hi[1]<1.06)kind='bread';
  else if(n===80&&lo[1]<.001&&hi[1]>.47&&hi[1]<.49)kind='barrel';
  counts[kind]+=n;if(kind!=='retired'){parts[kind]++;kept.push({kind,triangles,lo,hi});}
 }
 if(JSON.stringify(counts)!==JSON.stringify({canopy:224,basket:540,bread:1104,barrel:80,retired:234})||JSON.stringify(parts)!==JSON.stringify({canopy:4,basket:3,bread:12,barrel:1}))fail('exact source component inventory '+JSON.stringify({counts,parts}));
 return {v,ids,kept,counts,parts};
}
export const OPEN_TRADE=Object.freeze({canopy:{scale:[.91,.77,.62],translation:[0,.20,.42]},basket:{scale:[.91,1.00,.92],translation:[0,.09,1.24]},bread:{scale:[.91,1.00,.92],translation:[0,.09,1.24]},barrel:{scale:[.91,1.00,.92],translation:[0,.20,1.0]},counter:{x:[-1.14,1.14],z:[1.0,1.55],base:.20,top:.97},supports:{x:[-1.04,1.04],backZ:.13,frontZ:.76,backTop:2.113,frontTop:1.825}});
export function transformMarketPoint(kind,p){const t=OPEN_TRADE[kind];if(!t?.scale)fail('unknown retained component');return p.map((x,i)=>x*t.scale[i]+t.translation[i]);}
export function openTradeArchitectureGeometry(){
 const out=matureMarketGeometry(),rows=out.rows;
 function box(k,x0,x1,y0,y1,z0,z1){if(!(x0<x1&&y0<y1&&z0<z1))fail('authored box extent');const row=rows[k],p=[[x0,y0,z0],[x1,y0,z0],[x1,y0,z1],[x0,y0,z1],[x0,y1,z0],[x1,y1,z0],[x1,y1,z1],[x0,y1,z1]],f=[[[0,1,2,3],[0,-1,0]],[[4,7,6,5],[0,1,0]],[[0,3,7,4],[-1,0,0]],[[1,5,6,2],[1,0,0]],[[0,4,5,1],[0,0,-1]],[[3,2,6,7],[0,0,1]]];for(const [ids,n]of f){const a=p[ids[0]],b=p[ids[1]],c=p[ids[2]],ab=b.map((v,i)=>v-a[i]),ac=c.map((v,i)=>v-a[i]),cr=[ab[1]*ac[2]-ab[2]*ac[1],ab[2]*ac[0]-ab[0]*ac[2],ab[0]*ac[1]-ab[1]*ac[0]];if(cr.reduce((v,x,i)=>v+x*n[i],0)<0)ids.reverse();const o=row.positions.length/3;for(const i of ids){const q=p[i];row.positions.push(...q);row.normals.push(...n);row.uv.push(...(n[1]?[q[0]*1.06,q[2]*1.06]:n[0]?[q[2]*1.06,q[1]*1.06]:[q[0]*1.06,q[1]*1.06]));}row.indices.push(o,o+1,o+2,o,o+2,o+3)}}
 // Existing real stone platform and two-storey hall remain unchanged.
 // New back/front actual timber poles join the retained cloth roof strip.
 for(const x of OPEN_TRADE.supports.x){for(const [z,y] of [[.13,2.113],[.76,1.825]]){box('stone',x-.09,x+.09,.20,.32,z-.085,z+.085);box('oak',x-.045,x+.045,.32,y,z-.045,z+.045);}box('oak',x-.07,x+.07,1.64,1.77,.67,.83);}
 box('oak',-1.12,1.12,2.03,2.113,.085,.175);box('oak',-1.12,1.12,1.73,1.825,.715,.805);
 // Truly open, sunlit display table. Bread remains original Tevy meshes,
 // on physical shelf y=.97 and forward of the canopy front z=.908.
 for(const x of [-1.06,1.06])for(const z of [1.055,1.495])box('oak',x-.055,x+.055,.20,.91,z-.045,z+.045);
 box('wood',-1.14,1.14,.91,.97,1.0,1.55);box('oak',-1.11,1.11,.64,.705,1.025,1.525);
 box('oak',-1.12,1.12,.83,.90,1.505,1.55);box('oak',-1.12,1.12,.83,.90,1.0,1.045);
 for(const x of [-1.11,1.055])box('oak',x,x+.055,.83,.90,1.045,1.505);
 // Small functional shelf supports, not extra capacity or selectable props.
 for(const x of [-.53,.53])box('oak',x-.035,x+.035,.20,.64,1.225,1.305);
 let total=0;for(const r of Object.values(rows)){r.triangles=r.indices.length/3;total+=r.triangles;}return{rows,triangles:total,authored_delta:total-4242,actualMarketClerestory:out.actualMarketClerestory};
}
function geom(r){const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(r.positions,3));g.setAttribute('normal',new T.Float32BufferAttribute(r.normals,3));g.setAttribute('uv',new T.Float32BufferAttribute(r.uv,2));if(r.colors)g.setAttribute('color',new T.Float32BufferAttribute(r.colors,3));g.setAttribute('uv1',new T.Float32BufferAttribute(r.uv,2));g.setIndex(r.indices);g.computeBoundingBox();g.computeBoundingSphere();return g;}
export function createActualOpenTradeMarket({renderer,materialContext,stallTemplate}){
 if(renderer.backend?.isWebGPUBackend!==true||materialContext?.actual_material_donor_sha256!=='af65b1e616111561edc80ac7ec96bc38c48e0fddc0535020fef2692fca3d156d'||stallTemplate?.actual_source_sha!==SHA||stallTemplate?.actual_source_triangles!==2182)fail('actual explicit WebGPU and exact source pins');
 const meshes=[];stallTemplate.wrapper.traverse(n=>{if(n.isMesh)meshes.push(n)});if(meshes.length!==1)fail('exact original one mesh');
 const m=meshes[0],g=m.geometry,p=g.getAttribute('position'),n=g.getAttribute('normal'),uv=g.getAttribute('uv'),color=g.getAttribute('color'),sourceMaterial=m.material;
 if(!p||!n||!uv||!color||color.itemSize!==3||!g.index||!sourceMaterial?.isMeshStandardMaterial||!sourceMaterial.map||!sourceMaterial.normalMap||!sourceMaterial.roughnessMap||!sourceMaterial.aoMap||!sourceMaterial.vertexColors)fail('exact original loaded PBR and attributes');
 const c=retainedMarketComponents(p,g.index),r={positions:[],normals:[],uv:[],colors:[],indices:[]},sourceZero={canopy:0,basket:0,bread:0,barrel:0};const xyz=(a,i)=>[a.getX(i),a.getY(i),a.getZ(i)];
 for(const part of c.kept)for(const i of part.triangles){const original=c.ids.slice(i*3,i*3+3);if(sourceZeroTriangle(...original.map(j=>c.v[j]))){sourceZero[part.kind]++;continue;}for(const j of original){const q=transformMarketPoint(part.kind,c.v[j]),norm=xyz(n,j).map((x,k)=>x/OPEN_TRADE[part.kind].scale[k]),L=Math.hypot(...norm);if(!Number.isFinite(L)||L<1e-6)fail('source normal invalid');r.indices.push(r.positions.length/3);r.positions.push(...q);r.normals.push(...norm.map(x=>x/L));r.uv.push(uv.getX(j),uv.getY(j));r.colors.push(...xyz(color,j));}}
 const authored=openTradeArchitectureGeometry(),parts=Object.entries(authored.rows).map(([k,v])=>{const mat=materialContext.materials.get(k);if(!mat?.isMeshStandardMaterial)fail('exact shared original PBR '+k);return{k,g:geom(v),mat};});
 parts.push({k:'retained-original-cc0-canopy-goods',g:geom(r),mat:sourceMaterial});
 const total=authored.triangles+r.indices.length/3;if(JSON.stringify(sourceZero)!==JSON.stringify({canopy:0,basket:60,bread:192,barrel:16})||r.indices.length/3!==1680||authored.triangles!==4530||authored.authored_delta!==288||total!==6210)fail('exact retained source triangle count');
 return{instantiate(row){if(row.kind!=='market'||row.team!==0||!row.complete||row.cells?.length!==21)fail('actual complete Warden current square market21 only');const node=new T.Group();node.name='original-r285-fortified-trade-exchange';for(const q of parts){const m=new T.Mesh(q.g,q.mat);m.name='actual-open-trade:'+q.k;m.castShadow=m.receiveShadow=true;node.add(m);}node.position.fromArray(row.pose.world);node.rotation.y=row.pose.yaw;node.updateMatrixWorld(true);
 return{node,triangles:total,evidence:{schema:'vc-r285-original-mature-current-market-source/1',actual_original_stall_sha256:SHA,actual_original_source_triangles:2182,actual_retained_original_source_triangles:1948,actual_retained_rendered_source_triangles:1680,actual_exact_zero_area_source_triangles_removed:268,actual_exact_zero_area_source_by_component:sourceZero,actual_retired_source_triangles:234,actual_component_inventory:c.counts,actual_component_parts:c.parts,actual_original_source_pbr_uv_color_reuse:true,actual_original_source_material_donor_sha256:materialContext.actual_material_donor_sha256,actual_prior_market_hall_triangles:1330,actual_authored_market_hall_triangles:4242,actual_authored_support_counter_triangles:authored.authored_delta,actual_physical_overlapping_roof_courses:9,actual_physical_overlapping_roof_tile_pieces:144,actualMarketClerestory:authored.actualMarketClerestory,actual_roof_ridge_pieces:18,actual_bevelled_structural_braces:16,actual_deep_window_mullions:true,actual_original_pbr_materials_unchanged:true,actual_distinct_draw_materials:parts.length,actual_total_triangles:total,actual_no_gameplay_capacity_added:true,actual_open_display_table:true,actual_geometry_replaces_only_completed_market:true,layout:OPEN_TRADE,requires_full_triangle_sat:true,public:false,visual_admission:false,actual_market_clerestory_peak:3.76,actual_old_height:3.27,actual_no_selectable_or_capacity_added:true}};},dispose(){for(const x of parts)x.g.dispose();}};
}
