/** Private live current-only actual source terrain material; no static world
 * baked snapshot. Actual additive authority packet required from model.
 * Caller owns existing R181 known terrain mesh/current-vs-explored groups.
 */
import * as T from 'three/webgpu';
import {positionWorld,uniform,vec2,vec3,float,texture,step,mix,smoothstep,sin,cos,dot,clamp,color,normalMap,attribute} from 'three/tsl';
import {validateCountAwareArt} from './current-terrain-authority.mjs';
const N=112,SOURCE='3b35391a99f7dc22684781a4557d7e7a6890c1ad4d02b29abdbcdb4d03cc3978';
const pins={
 meadow_photo:{name:'meadow_photo.jpg',bytes:176486,sha:'2b33eb01f400b4db7018ebcab0f3dd71e33e442d40dccf3f36479fe4d63a65a2',color:true},
 track_photo:{name:'track_photo.jpg',bytes:157672,sha:'cecd4c0003aecf8d44fd3b837890dc7c205c0b1978261107ad35098dbef5ea08',color:true},
 court_diff:{name:'court_diff.png',bytes:516456,sha:'37f59cb579c4f9bc991a4be85c607cc261c8a541523ad073926fdd91edbfcede',color:true},
 court_normal:{name:'court_normal.png',bytes:534293,sha:'4fb4c8b4df1e34fefe35865e12ffa4c8173238d5ce2196077466cddc56d833ae',color:false},
 court_arm:{name:'court_arm.png',bytes:373002,sha:'775e83ff4dd188fa5ef6cbeeb3718ef09c954e9b9d6a4b18b55bb16b9f822e7b',color:false}
};
const hash=async b=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),v=>v.toString(16).padStart(2,'0')).join('');
async function realTexture(base,p){
 const u=new URL(p.name,base);if(u.origin!==location.origin)throw Error('external terrain texture');
 const r=await fetch(u,{cache:'no-store'});if(!r.ok)throw Error('actual texture unavailable');
 const b=await r.arrayBuffer();if(b.byteLength!==p.bytes||await hash(b)!==p.sha)throw Error('actual terrain source byte identity');
 const o=URL.createObjectURL(new Blob([b]));let t;
 try{t=await new T.TextureLoader().loadAsync(o)}finally{URL.revokeObjectURL(o)}
 t.colorSpace=p.color?T.SRGBColorSpace:T.NoColorSpace;t.wrapS=t.wrapT=T.RepeatWrapping;t.anisotropy=4;t.generateMipmaps=true;t.minFilter=T.LinearMipmapLinearFilter;t.magFilter=T.LinearFilter;t.needsUpdate=true;return t;
}
function dataTex(n,nearest){
 const data=new Uint8Array(n*n*4),t=new T.DataTexture(data,n,n,T.RGBAFormat,T.UnsignedByteType);
 t.wrapS=t.wrapT=T.ClampToEdgeWrapping;t.colorSpace=T.NoColorSpace;t.flipY=false;t.generateMipmaps=false;t.minFilter=t.magFilter=nearest?T.NearestFilter:T.LinearFilter;t.needsUpdate=true;return t
}
const decoded=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0));
function current(t,x,z){
 const r=t.radius;if(Math.max(Math.abs(x),Math.abs(z))>=r)return false;
 const i=(z+r)*t.width+x+r;return t.current[i]>0&&t.explored[i]>0&&[1,2,3].includes(t.known[i]);
}
function validated(s){
 const p=s.terrain_art_current,t=s.terrain;
 if(!s.active||s.seat!==0||s.lineage!==3||t.hex||t.width!==257||t.radius!==128||Math.abs(t.cell_m-.85)>1e-6||p?.schema!=='vc-current-terrain-art/1'||!p.eligible||p.source_shader_sha!==SOURCE||!p.gate_downsample_2x2_within_current_cell)throw Error('HOLD exact current art authority unavailable');
 const [ox,oz]=p.origin,[w,h]=p.size;if(![ox,oz,w,h].every(Number.isSafeInteger)||w<1||h<1||w>N||h>N||w*h*80>1000000||Math.abs(p.cell_m-t.cell_m)>1e-6)throw Error('HOLD actual crop bounds');
 const d=decoded(p.design_b64),a=decoded(p.authority_b64),r=decoded(p.road_b64),c=decoded(p.court_b64);
 if(d.length!==w*h*4||a.length!==d.length||r.length!==w*h*36||c.length!==r.length)throw Error('HOLD actual crop byte count');
 let counts=[0,0,0,0],noncurrent=0;
 for(let z=0;z<h;z++)for(let x=0;x<w;x++){
  const i=(z*w+x)*4,A=a.slice(i,i+4),known=A[0]===255;
  if(A.some(v=>v!==0&&v!==255)||known&&!current(t,ox+x,oz+z)||!known&&(A[1]||A[2]||A[3]||d.slice(i,i+4).some(Boolean)))throw Error('HOLD hidden current authority payload');
  if(!known)noncurrent++;else{counts[0]++;for(let j=1;j<4;j++)counts[j]+=A[j]===255?1:0}
  for(let dz=0;dz<3;dz++)for(let dx=0;dx<3;dx++){const j=((z*3+dz)*w*3+x*3+dx)*4;
   if(!A[1]&&r.slice(j,j+4).some(Boolean)||!A[2]&&(c[j]||c[j+1])||!A[3]&&(c[j+2]||c[j+3]))throw Error('HOLD source detail outside real authority');
  }
 }
 if(counts[0]!==p.current_count||counts[1]!==p.reserved_count||counts[2]!==p.paid_count||counts[3]!==p.gate_count||counts[0]<=0)throw Error('HOLD authority counts differ');
 return {ox,oz,w,h,d,a,r,c,counts,noncurrent}
}
function upload(t,raw,w,h,F){
 const bytes=t.image.data,side=N*F;bytes.fill(0);
 for(let z=0;z<h*F;z++)bytes.set(raw.subarray(z*w*F*4,(z+1)*w*F*4),z*side*4);
 t.needsUpdate=true;
}
export async function createCurrentTerrainPbr({renderer,assetBase,mapCount=4}){
 if(![2,4,6].includes(mapCount))throw Error('HOLD explicit map count');
 const countAware=mapCount!==4,hex=mapCount===6;
 if(renderer.backend?.isWebGPUBackend!==true&&renderer.backend?.isWebGLBackend!==true)throw Error('actual explicit Three backend required');
 const [meadow,track,stone,norm,orm]=await Promise.all(Object.values(pins).map(p=>realTexture(assetBase,p)));
 const design=dataTex(N,countAware),auth=dataTex(N,true),road=dataTex(N*3,countAware),court=dataTex(N*3,countAware);
 const origin=uniform(new T.Vector2()),extent=uniform(new T.Vector2()),active=uniform(0);
 const P=positionWorld.xz;
 let local,uv,detailUV,detailValid=float(1);
 if(!countAware){
  // Previous square 4P rendering branch retained exactly in effect.
  local=P.div(.85).sub(origin).add(.5);uv=local.div(N);detailUV=uv;
 }else{
  // Per-triangle vcCell remains constant even where a Voronoi hex reaches
  // beyond its rectangular axial envelope. Never derive the coarse texel
  // by rounding fragment world coordinates, and never interpolate between
  // neighboring detail cells. The mesh supplies actual authorized cells.
  const cell=attribute('vcCell','vec2'),base=cell.sub(origin);
  local=base.add(.5);uv=local.div(N);
  const fr=P.y.div(.85*(hex?Math.sqrt(3)*.5:1)),fq=P.x.div(.85).sub(hex?fr.mul(.5):float(0));
  const q=fq.sub(cell.x),r=fr.sub(cell.y),ax=vec2(q,r);
  const rectangle=step(q.abs(),.4999999).mul(step(r.abs(),.4999999));
  const sub=clamp(ax.add(.5).mul(3).floor(),0,2),sample=sub.add(.5).div(3).sub(.5);
  // TSL same physical nearest-center Voronoi inequalities as actual native
  // source. Both pixel and selected source 3x texel center must be strict.
  const inside=(a,b)=>{if(!hex)return step(a.abs(),.4999999).mul(step(b.abs(),.4999999));
   const x=a.add(b.mul(.5)),z=b.mul(Math.sqrt(3)*.5);
   return step(x.abs(),.4999999).mul(step(x.mul(.5).add(z.mul(Math.sqrt(3)*.5)).abs(),.4999999)).mul(step(x.mul(-.5).add(z.mul(Math.sqrt(3)*.5)).abs(),.4999999));};
  detailValid=rectangle.mul(inside(q,r)).mul(inside(sample.x,sample.y));
  detailUV=base.mul(3).add(sub).add(.5).div(N*3);
 }
 const A=texture(auth,uv),D=texture(design,uv),R0=texture(road,detailUV),C0=texture(court,detailUV),R=countAware?R0.mul(detailValid):R0,C=countAware?C0.mul(detailValid):C0;
 const bounds=step(0,local.x).mul(step(local.x,extent.x.sub(.0001))).mul(step(0,local.y)).mul(step(local.y,extent.y.sub(.0001))),valid=step(.5,A.r).mul(bounds).mul(active);
 const rot=vec2(P.x.mul(.9063).sub(P.y.mul(.4226)),P.x.mul(.4226).add(P.y.mul(.9063)));
 // Three source photo color is linearized by sRGB texture; artist-authored
 // broad pasture palette + real two-frequency detail prevent repeated brown
 // tiling. Real source meadow B/fallow A establish field zones at actual
 // terrain scale. No noise-driven new geometry, road or hidden field.
 const ph=texture(meadow,P.mul(.32)).rgb,broad=texture(meadow,rot.mul(.123).add(vec2(.37,.64))).rgb;
 const lum=dot(ph,vec3(.22,.70,.08)),lumB=dot(broad,vec3(.22,.70,.08));
 const lush=color(new T.Color().setRGB(.257,.382,.205,T.SRGBColorSpace)),open=color(new T.Color().setRGB(.339,.425,.245,T.SRGBColorSpace)),dry=color(new T.Color().setRGB(.376,.372,.25,T.SRGBColorSpace));
 const wet=smoothstep(.02,.84,D.b),fallow=smoothstep(.04,.85,D.a.mul(float(1).sub(D.b.mul(.7)))).mul(.62);
 let field=mix(mix(open,lush,wet),dry,fallow);
 const band=clamp(lum.sub(.23).mul(1.8),-.22,.20),patch=clamp(lumB.sub(.23).mul(2.1),-.24,.21);
 field=field.mul(float(1).add(band.mul(.7)).add(patch.mul(.75)));
 // Actual reserved road source atlas, repeated photo not painted stripe.
 const reserved=step(.5,A.g),bed=R.r.mul(reserved),verge=R.b.mul(reserved),wheel=R.a.mul(reserved);
 const phTrack=texture(track,rot.mul(.27).add(vec2(.29,.71))).rgb;
 const dirt=mix(color(new T.Color().setRGB(.43,.365,.28,T.SRGBColorSpace)),phTrack.mul(vec3(.83,.82,.80)),.69);
 const bedCov=smoothstep(.025,.54,bed),edge=mix(field,dirt,.68);
 let tone=mix(field,edge,smoothstep(.02,.68,verge).mul(.62));
 tone=mix(tone,dirt,bedCov.mul(.78));tone=mix(tone,dirt.mul(vec3(.79,.81,.76)),smoothstep(.12,.72,wheel).mul(bedCov).mul(.74));
 // Real authorized paid and Timber gate workcourts. Source gate downsample
 // is wholly inside actual current cell; nearest authority re-gates bilinear.
 const paid=step(.5,A.b),gate=step(.5,A.a),stoneCoverage=C.r.mul(paid).max(C.a.mul(gate)),earthCoverage=C.g.mul(paid).max(C.b.mul(gate));
 const stoneWeight=smoothstep(.06,.86,stoneCoverage),earthWeight=smoothstep(.06,.86,earthCoverage);
 const sUV=P.div(2.4),scan=texture(stone,sUV).rgb;
 tone=mix(tone,dirt,earthWeight.mul(.83));tone=mix(tone,scan,stoneWeight.mul(.88));
 const stoneData=texture(orm,sUV),baseColor=mix(color(new T.Color().setRGB(.065,.088,.084,T.SRGBColorSpace)),tone,valid);
 const material=new T.MeshStandardNodeMaterial({name:'VC_LIVE_CURRENT_AUTHORIZED_PBR_TERRAIN',side:T.DoubleSide});
 material.colorNode=baseColor;material.roughnessNode=mix(float(.94),stoneData.g,stoneWeight.mul(valid));material.metalnessNode=stoneData.b.mul(stoneWeight).mul(valid);material.aoNode=mix(float(1),stoneData.r,stoneWeight.mul(valid));
 // Exact source OpenGL tangent normal; blending scale vanishes outside real
 // currently visible stone coverage. Three r188 actual shader compile gate.
 material.normalNode=normalMap(texture(norm,sUV).xyz,vec2(.75,.75).mul(stoneWeight).mul(valid));
 let lastSession=null,lastSequence=0,lastArt=null,lastFog=null,lastValidated=null,lastUploadArt=null;
 return {material,update(s){
  if(s?.session!==lastSession){lastSession=s?.session;lastSequence=0;active.value=0;lastArt=null;lastFog=null;lastValidated=null;lastUploadArt=null;}
  if(s?.sequence<=lastSequence)return {status:'IGNORED_STALE_CURRENT_ART'};
  lastSequence=s?.sequence??0;
  try{
   const currentArt=s.terrain_art_current,t=s.terrain,delta=typeof s.terrain_art_digest==="string"&&Object.isFrozen(currentArt);
   const fog=[t.current_b64,t.explored_b64,t.known_terrain_b64],reuse=delta&&currentArt===lastArt&&lastValidated&&lastFog&&fog.every((x,i)=>x===lastFog[i]);
   const q=reuse?lastValidated:(countAware?validateCountAwareArt(s,mapCount):validated(s));
   lastValidated=delta?q:null;lastArt=delta?currentArt:null;lastFog=delta?fog:null;
   let uploaded=true;if(delta&&currentArt===lastUploadArt){uploaded=false;}else{
    origin.value.set(q.ox,q.oz);extent.value.set(q.w,q.h);upload(design,q.d,q.w,q.h,1);upload(auth,q.a,q.w,q.h,1);upload(road,q.r,q.w,q.h,3);upload(court,q.c,q.w,q.h,3);lastUploadArt=delta?currentArt:null;
   }
   active.value=1;
   return {status:'PRIVATE_LIVE_CURRENT_PBR_TERRAIN',current:q.counts[0],reserved:q.counts[1],paid:q.counts[2],gate:q.counts[3],unknown_or_noncurrent_zero:q.noncurrent,source_shader_sha:SOURCE,art_revalidated:!reuse,art_gpu_uploaded:uploaded,explicit_map_count:mapCount,actual_hex:hex,per_cell_detail_nearest:countAware,crop:[q.ox,q.oz,q.w,q.h],all_hidden_payload_zero:true,visual_admission:false};
  }catch(e){active.value=0;lastArt=null;lastFog=null;lastValidated=null;lastUploadArt=null;return {status:'HOLD_CURRENT_TERRAIN',error:String(e),visual_admission:false}}
 },dispose(){active.value=0;material.dispose();for(const t of [meadow,track,stone,norm,orm,design,auth,road,court])t.dispose()}};
}
