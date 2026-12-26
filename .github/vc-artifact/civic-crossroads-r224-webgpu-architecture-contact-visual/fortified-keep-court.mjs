/** Opt-in actual Tevy keep compound with coherent original stone enceinte.
 * Existing source mesh and legal native keep geometry preserved in XZ. */
import * as T from 'three/webgpu';
import {createKeepCourtArchitecture,COURT_LAYOUT} from './keep-court-architecture.mjs';
import {courtMasonryGeometry,COURT_MASONRY} from './masonry-court-geometry.mjs';
const STONE={
 diff:['texture-512x512-d76b47bdbc1cebdab9f3d4e0a2702e605aca74cb95fe6d3dad813354b76c0604.png',618075,'0703c22d1e912c7bb7a53b055fffd40c8873421a88e35b934ca9a5fcf887b19d',true],
 normal:['texture-512x512-c9b06df201760153718e835cc8dae7bbd66089b81cd752309b386cbcd70756b9.png',639457,'eee3a3da616b0e712e02466ce07e016fc7b0057d13ee7465988a03a37fbeceb5',false],
 arm:['texture-512x512-eb2cd73e6842f6fb832abb31c9e1c50c8a3498824d026e07ffab791eb8f65749.png',534288,'3fd9b799b7ed6e719924b75d301a277541280a121064b521f67015e4c90d20d3',false]
};
const sha=async b=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),v=>v.toString(16).padStart(2,'0')).join('');
async function exactTexture(base,p){const u=new URL(p[0],base);if(u.origin!==location.origin)throw Error('HOLD exact local stone origin');const r=await fetch(u,{cache:'no-store'});if(!r.ok)throw Error('HOLD actual stone PBR source');const b=await r.arrayBuffer();if(b.byteLength!==p[1]||await sha(b)!==p[2])throw Error('HOLD source stone bytes');const bitmap=await createImageBitmap(new Blob([b],{type:'image/png'}),{colorSpaceConversion:'none',premultiplyAlpha:'none'});if(bitmap.width!==512||bitmap.height!==512)throw Error('HOLD actual stone dimensions');const t=new T.Texture(bitmap);t.colorSpace=p[3]?T.SRGBColorSpace:T.NoColorSpace;t.flipY=false;t.wrapS=t.wrapT=T.RepeatWrapping;t.generateMipmaps=true;t.minFilter=T.LinearMipmapLinearFilter;t.magFilter=T.LinearFilter;t.anisotropy=4;t.needsUpdate=true;return {t,bitmap};}
function geom(a){const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(a.positions,3));g.setAttribute('normal',new T.Float32BufferAttribute(a.normals,3));g.setAttribute('uv',new T.Float32BufferAttribute(a.uv,2));g.setIndex(a.indices);g.computeBoundingBox();return g;}
const THRESHOLD={width:1.98,z0:3.415,z1:3.72,y:.011};
function paving(){const p=[],n=[],uv=[],indices=[];function quad(w,z0,z1,y){const i=p.length/3;for(const a of [[-w/2,y,z0],[-w/2,y,z1],[w/2,y,z1],[w/2,y,z0]]){p.push(...a);n.push(0,1,0);uv.push(a[0]/2.4,a[2]/2.4);}indices.push(i,i+1,i+2,i,i+2,i+3);}const {width,depth,z,y}=COURT_LAYOUT.paving;quad(width,z-depth/2,z+depth/2,y);quad(THRESHOLD.width,THRESHOLD.z0,THRESHOLD.z1,THRESHOLD.y);return geom({positions:p,normals:n,uv,indices});}
export async function createFortifiedKeepCourt({catalog,keepTemplate,terrainAssetBase,barracksBase}){
 const base=await createKeepCourtArchitecture({catalog,keepTemplate,terrainAssetBase});
 const textures=await Promise.all(Object.values(STONE).map(x=>exactTexture(barracksBase,x))),[map,normalMap,orm]=textures.map(x=>x.t),material=new T.MeshStandardMaterial({name:'VC_R223_REAL_DRESSED_STONE_CURTAIN',map,normalMap,roughnessMap:orm,aoMap:orm,roughness:1,metalness:0,normalScale:new T.Vector2(.72,.72),side:T.FrontSide});
 const a=courtMasonryGeometry(),walls=geom(a),pavers=paving(),HEIGHT=1.18;
 return{instantiate(row){
  const q=base.instantiate(row);if(q.qualified_total_triangles!==18816||q.evidence.selectable_entities_added!==0)throw Error('HOLD original court source');
  const root=q.node,keep=root.getObjectByName('keep-court-art:keep'),pave=root.getObjectByName('keep-court-art:paving');if(!keep||!pave||!pave.isMesh)throw Error('HOLD original complete keep art hierarchy');
  keep.scale.y*=HEIGHT;pave.geometry=pavers;const enclosed=new T.Mesh(walls,material);enclosed.name='actual-r223-connected-court-curtain-and-gate-piers';enclosed.castShadow=enclosed.receiveShadow=true;enclosed.userData.keepCourtDecoration=true;root.add(enclosed);root.updateMatrixWorld(true);
  const total=q.qualified_total_triangles+a.triangles+2;if(total!==19606)throw Error('HOLD exact authored fortress triangle budget');
  return{node:root,qualified_source_triangles:q.qualified_source_triangles,qualified_total_triangles:total,evidence:{...q.evidence,fortified_court:{profile:'r223-real-stone-curtain-and-elevated-citadel',original_three_source_parts:true,original_source_triangle_count:18814,licensed_stone_source_manifest:'ee59b1e6318f51d2867bb9bc805dfb4c47f9bd67e9d15bc3563c74bad603c5f9',exact_stone_maps:STONE,original_keep_y_scale_factor:HEIGHT,original_keep_xz_unchanged:true,authored_wall_triangles:a.triangles,authored_wall_parts:a.parts,authored_threshold_triangles:2,gate_clear_m:COURT_MASONRY.gateClear,threshold:THRESHOLD,actual_added_draws:1,actual_footprint_and_native_gameplay_unchanged:true,requires_actual_full_triangle_sat:true,public:false},authored_paving_triangles:4,requiresSameFullTriangleSAT:true}};
 },dispose(){base.dispose();walls.dispose();pavers.dispose();material.dispose();for(const x of textures){x.t.dispose();x.bitmap.close();}}};
}
