import {realRiverwoodCurrent} from "./riverwood-authority.mjs";
/** Private live current-only actual source terrain material; no static world
 * baked snapshot. Actual additive authority packet required from model.
 * Caller owns existing R181 known terrain mesh/current-vs-explored groups.
 */
import * as T from 'three/webgpu';
import {createArchitectureContactTexture} from './current-architecture-contact.mjs';
import {positionWorld,uniform,vec2,vec3,float,texture,step,mix,smoothstep,sin,cos,dot,clamp,color,normalMap} from 'three/tsl';
const N=112,SOURCE='3b35391a99f7dc22684781a4557d7e7a6890c1ad4d02b29abdbcdb4d03cc3978';
const pins={
 meadow_photo:{name:'meadow_photo.jpg',bytes:176486,sha:'2b33eb01f400b4db7018ebcab0f3dd71e33e442d40dccf3f36479fe4d63a65a2',color:true},
 track_photo:{name:'track_photo.jpg',bytes:157672,sha:'cecd4c0003aecf8d44fd3b837890dc7c205c0b1978261107ad35098dbef5ea08',color:true},
 court_diff:{name:'court_diff.png',bytes:516456,sha:'37f59cb579c4f9bc991a4be85c607cc261c8a541523ad073926fdd91edbfcede',color:true},
 court_normal:{name:'court_normal.png',bytes:534293,sha:'4fb4c8b4df1e34fefe35865e12ffa4c8173238d5ce2196077466cddc56d833ae',color:false},
 court_arm:{name:'court_arm.png',bytes:373002,sha:'775e83ff4dd188fa5ef6cbeeb3718ef09c954e9b9d6a4b18b55bb16b9f822e7b',color:false},
 grass_normal:{name:'stone-keep-compound_grass_normal.jpg',bytes:24983,sha:'354e16625e64b81835504de46e2a4d26f51b71b6b00a8b449a907334808693c3',color:false},
 earth_normal:{name:'stone-keep-compound_earth_normal.jpg',bytes:23534,sha:'4542ecbb84e6d74836fe3707946c72054df2866b4b253ecf805cf4cfca2dc4d8',color:false}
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
 if(!s.active||s.seat!==0||(s.lineage!==3&&!realRiverwoodCurrent(s))||t.hex||t.width!==257||t.radius!==128||Math.abs(t.cell_m-.85)>1e-6||p?.schema!=='vc-current-terrain-art/1'||!p.eligible||p.source_shader_sha!==SOURCE||!p.gate_downsample_2x2_within_current_cell)throw Error('HOLD exact current art authority unavailable');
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
export async function createCurrentTerrainPbr({renderer,assetBase,candidateArchitectureContact=false,candidateLandscapeDefinition=false}){
 if(renderer.backend?.isWebGPUBackend!==true&&renderer.backend?.isWebGLBackend!==true)throw Error('actual explicit Three backend required');
 const [meadow,track,stone,norm,orm,grassNorm,earthNorm]=await Promise.all(Object.values(pins).map(p=>realTexture(assetBase,p)));
 if(typeof candidateArchitectureContact!=="boolean")throw Error("HOLD explicit contact candidate");
 const contact=candidateArchitectureContact?createArchitectureContactTexture({renderer}):null;
 const design=dataTex(N,false),auth=dataTex(N,true),road=dataTex(N*3,false),court=dataTex(N*3,false);
 const origin=uniform(new T.Vector2()),extent=uniform(new T.Vector2()),active=uniform(0);
 const P=positionWorld.xz,local=P.div(.85).sub(origin).add(.5),uv=local.div(N),A=texture(auth,uv),D=texture(design,uv),R=texture(road,uv),C=texture(court,uv);
 const bounds=step(0,local.x).mul(step(local.x,extent.x.sub(.0001))).mul(step(0,local.y)).mul(step(local.y,extent.y.sub(.0001))),valid=step(.5,A.r).mul(bounds).mul(active);
 const rot=vec2(P.x.mul(.9063).sub(P.y.mul(.4226)),P.x.mul(.4226).add(P.y.mul(.9063)));
 // Three source photo color is linearized by sRGB texture; artist-authored
 // broad pasture palette + real two-frequency detail prevent repeated brown
 // tiling. Real source meadow B/fallow A establish field zones at actual
 // terrain scale. No noise-driven new geometry, road or hidden field.
 // R207: retain actual photo chroma, not just luminance. Blend two irregular
 // broad-scale colour fields with the source-authoritative wet/fallow channels.
 // These are purely surface material patterns inside the admitted current cell.
 const q=vec2(P.x.mul(.7518).add(P.y.mul(.6594)),P.y.mul(.7518).sub(P.x.mul(.6594)));
 const ph=texture(meadow,rot.mul(.33).add(vec2(.19,.41))).rgb;
 const broad=texture(meadow,q.mul(.076).add(vec2(.37,.64))).rgb;
 const fine=texture(meadow,rot.mul(.87).add(vec2(.83,.13))).rgb;
 const lum=dot(ph,vec3(.23,.68,.09)),lumB=dot(broad,vec3(.23,.68,.09)),lumS=dot(fine,vec3(.23,.68,.09));
 const lush=color(new T.Color().setRGB(.245,.365,.205,T.SRGBColorSpace));
 const open=color(new T.Color().setRGB(.392,.458,.270,T.SRGBColorSpace));
 const dry=color(new T.Color().setRGB(.50,.435,.29,T.SRGBColorSpace));
 const warmPatch=sin(q.x.mul(.39).add(sin(q.y.mul(.13)).mul(1.8))).mul(.35)
    .add(sin(q.y.mul(.27).add(cos(q.x.mul(.11)).mul(2.1))).mul(.28))
    .add(float(.47)).add(lumB.sub(.22).mul(.65));
 const wet=smoothstep(.13,.77,D.b.mul(.82).add(float(1).sub(warmPatch).mul(.32))),fallow=smoothstep(.23,.88,D.a.mul(.46).add(warmPatch.mul(.58))).mul(.86);
 let field=mix(mix(open,lush,wet.mul(.91)),dry,fallow.mul(float(1).sub(wet.mul(.66))));
 // Colour-correct the licensed source's dry olive/brown into the chosen
 // mature pasture palette, retaining local actual red/green/chroma differences.
 const realChroma=ph.mul(vec3(.43,.73,.54));
 field=mix(field,realChroma,.41);
 const mid=clamp(lum.sub(.24).mul(2.15),-.29,.29),patch=clamp(lumB.sub(.24).mul(2.0),-.25,.25),small=clamp(lumS.sub(.24).mul(1.8),-.22,.22);
 field=field.mul(float(1).add(mid.mul(.95)).add(patch.mul(.68)).add(small.mul(.44)));
 // Original actual atlas channel semantics: r=bed, g=ruts, b=verge, a=wheel.
 const reserved=step(.5,A.g),bed=R.r.mul(reserved),rut=R.g.mul(reserved),verge=R.b.mul(reserved),wheel=R.a.mul(reserved);
 const phTrack=texture(track,rot.mul(.43).add(vec2(.29,.71))).rgb,trackLum=dot(phTrack,vec3(.25,.65,.10));
 const dirt=mix(color(new T.Color().setRGB(.365,.305,.235,T.SRGBColorSpace)),phTrack.mul(vec3(.72,.69,.64)),.62);
 // No decorative road extension: all mask terms multiplied by exact nearest authority.
 const erosion=clamp(trackLum.mul(1.8),.12,.88),th=float(.07).add(float(1).sub(erosion).mul(.16));
 const bedCore=smoothstep(th,.68,bed),sideCov=smoothstep(.06,.72,verge).mul(float(.45).add(erosion.mul(.35))),wheelCov=smoothstep(.12,.73,wheel.max(rut.mul(.75))).mul(bedCore.max(wheel.mul(.65)));
 let tone=mix(field,mix(field,dirt,.56),sideCov.mul(.45));tone=mix(tone,dirt,bedCore.mul(.68));tone=mix(tone,dirt.mul(vec3(.78,.80,.74)),wheelCov.mul(.96));
 if(candidateLandscapeDefinition){
  // Preserve exact atlas reserved-road mask; materially distinguish bed,
  // worn wheel route and irregular shoulder without extending it.
  const broadDefinition=smoothstep(.17,.68,warmPatch.mul(.57).add(D.a.mul(.35)).add(lumB.mul(.42)));
  const fieldTexture=mix(field.mul(vec3(.78,.92,.72)),field.mul(vec3(1.12,1.02,.71)),broadDefinition);
  const actualEarth=texture(track,rot.mul(1.12)).rgb.mul(vec3(.80,.77,.66));
  const worn=mix(dirt,actualEarth,.42);
  const mainRoad=mix(fieldTexture,worn,bedCore.mul(.89));
  const hardTrack=mix(mainRoad,worn.mul(vec3(.72,.75,.67)),wheelCov.mul(.90));
  tone=mix(hardTrack,mix(fieldTexture,worn,.61),sideCov.mul(.32));
 }
 const paid=step(.5,A.b),gate=step(.5,A.a),stoneCoverage=C.r.mul(paid).max(C.a.mul(gate)),earthCoverage=C.g.mul(paid).max(C.b.mul(gate));
 const stoneWeight=smoothstep(.06,.86,stoneCoverage),earthWeight=smoothstep(.06,.86,earthCoverage),sUV=P.div(2.4),scan=texture(stone,sUV).rgb;
 tone=mix(tone,dirt,earthWeight.mul(.82));tone=mix(tone,scan,stoneWeight.mul(.88));
 if(candidateLandscapeDefinition){
  // Actual paid/keep stencil only: broader masonry-ground material detail,
  // no newly occupied geometry and no roads outside the existing authority.
  const stoneDetail=texture(stone,sUV.mul(1.75)).rgb,earthDetail=texture(track,rot.mul(.92)).rgb;
  tone=mix(tone,mix(dirt,earthDetail.mul(vec3(.76,.73,.63)),.44),earthWeight.mul(.42));
  tone=mix(tone,mix(scan,stoneDetail,.42),stoneWeight.mul(.46));
 }
 const contactAmount=contact?texture(contact.texture,uv).r.mul(valid):float(0);
 tone=tone.mul(float(1).sub(contactAmount.mul(.16)));
 const stoneData=texture(orm,sUV),baseColor=mix(color(new T.Color().setRGB(.065,.088,.084,T.SRGBColorSpace)),tone,valid),soilWeight=bedCore.mul(.55).max(wheelCov).max(earthWeight);
 const grassN=texture(grassNorm,P.mul(.87)).xyz,earthN=texture(earthNorm,P.mul(.83)).xyz,interiorN=mix(grassN,earthN,soilWeight),finalN=mix(interiorN,texture(norm,sUV).xyz,stoneWeight);
 const material=new T.MeshStandardNodeMaterial({name:'VC_R207_CURRENT_PHOTO_CHROMA_PASTURE',side:T.DoubleSide});material.colorNode=baseColor;material.roughnessNode=mix(mix(float(.96),float(.85),soilWeight),stoneData.g,stoneWeight.mul(valid));material.metalnessNode=stoneData.b.mul(stoneWeight).mul(valid);material.aoNode=mix(float(1),stoneData.r,stoneWeight.mul(valid)).mul(float(1).sub(contactAmount.mul(.40)));material.normalNode=normalMap(finalN,vec2(.83,.83).mul(valid));
 let lastSession=null,lastSequence=0,lastArt=null,lastFog=null,lastValidated=null,lastUploadArt=null,currentValidated=null;
 return {material,update(s){
  if(s?.session!==lastSession){lastSession=s?.session;lastSequence=0;active.value=0;lastArt=null;lastFog=null;lastValidated=null;lastUploadArt=null;currentValidated=null;contact?.clear();}
  if(s?.sequence<=lastSequence)return {status:'IGNORED_STALE_CURRENT_ART'};
  lastSequence=s?.sequence??0;
  try{
   const currentArt=s.terrain_art_current,t=s.terrain,delta=typeof s.terrain_art_digest==="string"&&Object.isFrozen(currentArt);
   const fog=[t.current_b64,t.explored_b64,t.known_terrain_b64],reuse=delta&&currentArt===lastArt&&lastValidated&&lastFog&&fog.every((x,i)=>x===lastFog[i]);
   const q=reuse?lastValidated:validated(s);currentValidated=q;
   lastValidated=delta?q:null;lastArt=delta?currentArt:null;lastFog=delta?fog:null;
   let uploaded=true;if(delta&&currentArt===lastUploadArt){uploaded=false;}else{
    origin.value.set(q.ox,q.oz);extent.value.set(q.w,q.h);upload(design,q.d,q.w,q.h,1);upload(auth,q.a,q.w,q.h,1);upload(road,q.r,q.w,q.h,3);upload(court,q.c,q.w,q.h,3);lastUploadArt=delta?currentArt:null;
   }
   active.value=1;
   return {status:'PRIVATE_LIVE_CURRENT_PBR_TERRAIN',current:q.counts[0],reserved:q.counts[1],paid:q.counts[2],gate:q.counts[3],unknown_or_noncurrent_zero:q.noncurrent,source_shader_sha:SOURCE,actualLandscapeDefinition:candidateLandscapeDefinition,art_revalidated:!reuse,art_gpu_uploaded:uploaded,crop:[q.ox,q.oz,q.w,q.h],all_hidden_payload_zero:true,visual_admission:false};
  }catch(e){active.value=0;lastArt=null;lastFog=null;lastValidated=null;lastUploadArt=null;currentValidated=null;contact?.clear();return {status:'HOLD_CURRENT_TERRAIN',error:String(e),visual_admission:false}}
 },updateArchitectureContact(s,group,rows){if(!contact)return null;try{return contact.update(s,currentValidated,group,rows)}catch(e){contact.clear();return {status:"HOLD_CURRENT_ARCHITECTURE_CONTACT",error:String(e),public:false}}},dispose(){active.value=0;contact?.dispose();material.dispose();for(const t of [meadow,track,stone,norm,orm,grassNorm,earthNorm,design,auth,road,court])t.dispose()}};
}
