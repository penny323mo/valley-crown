/** Private live current-only actual source terrain material; no static world
 * baked snapshot. Actual additive authority packet required from model.
 * Caller owns existing R181 known terrain mesh/current-vs-explored groups.
 */
import * as T from 'three/webgpu';
import {positionWorld,uniform,vec2,vec3,float,texture,step,mix,smoothstep,sin,cos,dot,clamp,color,normalMap,attribute} from 'three/tsl';
import {validateCountAwareArt} from './current-terrain-authority.mjs';
import {sampleCenters,SUPPORT} from './same-cell-detail.mjs';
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
function upload(t,raw,w,h,F){
 const bytes=t.image.data,side=N*F;bytes.fill(0);
 for(let z=0;z<h*F;z++)bytes.set(raw.subarray(z*w*F*4,(z+1)*w*F*4),z*side*4);
 t.needsUpdate=true;
}
export async function createCurrentTerrainPbrR199({renderer,assetBase,mapCount}){
 if(![2,6].includes(mapCount))throw Error('HOLD exact R199 count2/6 only');
 const hex=mapCount===6;
 if(renderer.backend?.isWebGPUBackend!==true&&renderer.backend?.isWebGLBackend!==true)throw Error('actual explicit Three backend required');
 const [meadow,track,stone,norm,orm,grassNorm,earthNorm]=await Promise.all(Object.values(pins).map(p=>realTexture(assetBase,p)));
 const design=dataTex(N,true),auth=dataTex(N,true),road=dataTex(N*3,true),court=dataTex(N*3,true);
 const origin=uniform(new T.Vector2()),extent=uniform(new T.Vector2()),active=uniform(0);
 const P=positionWorld.xz,cell=attribute('vcCell','vec2'),base=cell.sub(origin),local=base.add(.5),uv=local.div(N);
 const A=texture(auth,uv),D=texture(design,uv),fr=P.y.div(.85*(hex?Math.sqrt(3)*.5:1)),fq=P.x.div(.85).sub(hex?fr.mul(.5):float(0)),q=fq.sub(cell.x),r=fr.sub(cell.y);
 const x=q.add(hex?r.mul(.5):float(0)),z=r.mul(hex?Math.sqrt(3)*.5:1);
 const inside=hex?step(x.abs(),.4999999).mul(step(x.mul(.5).add(z.mul(Math.sqrt(3)*.5)).abs(),.4999999)).mul(step(x.mul(-.5).add(z.mul(Math.sqrt(3)*.5)).abs(),.4999999)):step(q.abs(),.4999999).mul(step(r.abs(),.4999999));
 // Smooth only seven valid true axial (or nine square) source samples within
 // immutable vcCell. Compact nonnegative physical radial weights, no neighbor
 // texture reads or hidden detail. Near physical boundary the local field
 // stays continuous, not alternating hard square holes. Outside = exact zero.
 let R=null,C=null,total=float(0);
 for(const t of sampleCenters(hex)){
  const dx=q.sub(t.q),dr=r.sub(t.r),xx=dx.add(hex?dr.mul(.5):float(0)),zz=dr.mul(hex?Math.sqrt(3)*.5:1);
  const w=float(1).sub(xx.mul(xx).add(zz.mul(zz)).div(SUPPORT*SUPPORT)).max(0);const weight=w.mul(w),sample=base.mul(3).add(vec2(t.ix+.5,t.iy+.5)).div(N*3);
  const roadSample=texture(road,sample).mul(weight),courtSample=texture(court,sample).mul(weight);R=R===null?roadSample:R.add(roadSample);C=C===null?courtSample:C.add(courtSample);total=total.add(weight);
 }
 R=R.div(total.max(.000001)).mul(inside);C=C.div(total.max(.000001)).mul(inside);
 const bounds=step(0,local.x).mul(step(local.x,extent.x.sub(.0001))).mul(step(0,local.y)).mul(step(local.y,extent.y.sub(.0001))),valid=step(.5,A.r).mul(bounds).mul(active);
 const rot=vec2(P.x.mul(.9063).sub(P.y.mul(.4226)),P.x.mul(.4226).add(P.y.mul(.9063)));
 // Three source photo color is linearized by sRGB texture; artist-authored
 // broad pasture palette + real two-frequency detail prevent repeated brown
 // tiling. Real source meadow B/fallow A establish field zones at actual
 // terrain scale. No noise-driven new geometry, road or hidden field.
 const ph=texture(meadow,P.mul(.57)).rgb,broad=texture(meadow,rot.mul(.116).add(vec2(.37,.64))).rgb,small=texture(meadow,rot.mul(1.22).add(vec2(.83,.13))).rgb;
 const lum=dot(ph,vec3(.22,.70,.08)),lumB=dot(broad,vec3(.22,.70,.08)),lumS=dot(small,vec3(.22,.70,.08));
 const lush=color(new T.Color().setRGB(.30,.405,.235,T.SRGBColorSpace)),open=color(new T.Color().setRGB(.388,.470,.292,T.SRGBColorSpace)),dry=color(new T.Color().setRGB(.431,.421,.303,T.SRGBColorSpace));
 const wet=smoothstep(.02,.84,D.b).mul(.45),fallow=smoothstep(.04,.85,D.a.mul(float(1).sub(D.b.mul(.7)))).mul(.43);
 let field=mix(mix(open,lush,wet),dry,fallow);
 const mid=clamp(lum.sub(.23).mul(1.7),-.24,.23),patch=clamp(lumB.sub(.23).mul(1.6),-.20,.18),fine=clamp(lumS.sub(.23).mul(1.35),-.16,.16);
 field=field.mul(float(1).add(mid.mul(.75)).add(patch.mul(.48)).add(fine.mul(.35)));
 // Original actual atlas channel semantics: r=bed, g=ruts, b=verge, a=wheel.
 const reserved=step(.5,A.g),bed=R.r.mul(reserved),rut=R.g.mul(reserved),verge=R.b.mul(reserved),wheel=R.a.mul(reserved);
 const phTrack=texture(track,rot.mul(.43).add(vec2(.29,.71))).rgb,trackLum=dot(phTrack,vec3(.25,.65,.10));
 const dirt=mix(color(new T.Color().setRGB(.365,.305,.235,T.SRGBColorSpace)),phTrack.mul(vec3(.72,.69,.64)),.62);
 // No decorative road extension: all mask terms multiplied by exact nearest authority.
 const erosion=clamp(trackLum.mul(1.8),.12,.88),th=float(.07).add(float(1).sub(erosion).mul(.16));
 const bedCore=smoothstep(th,.68,bed),sideCov=smoothstep(.06,.72,verge).mul(float(.45).add(erosion.mul(.35))),wheelCov=smoothstep(.12,.73,wheel.max(rut.mul(.75))).mul(bedCore.max(wheel.mul(.65)));
 let tone=mix(field,mix(field,dirt,.56),sideCov.mul(.45));tone=mix(tone,dirt,bedCore.mul(.46));tone=mix(tone,dirt.mul(vec3(.80,.82,.76)),wheelCov.mul(.93));
 const paid=step(.5,A.b),gate=step(.5,A.a),stoneCoverage=C.r.mul(paid).max(C.a.mul(gate)),earthCoverage=C.g.mul(paid).max(C.b.mul(gate));
 const stoneWeight=smoothstep(.06,.86,stoneCoverage),earthWeight=smoothstep(.06,.86,earthCoverage),sUV=P.div(2.4),scan=texture(stone,sUV).rgb;
 tone=mix(tone,dirt,earthWeight.mul(.82));tone=mix(tone,scan,stoneWeight.mul(.88));
 const stoneData=texture(orm,sUV),baseColor=mix(color(new T.Color().setRGB(.065,.088,.084,T.SRGBColorSpace)),tone,valid),soilWeight=bedCore.mul(.55).max(wheelCov).max(earthWeight);
 const grassN=texture(grassNorm,P.mul(.87)).xyz,earthN=texture(earthNorm,P.mul(.83)).xyz,interiorN=mix(grassN,earthN,soilWeight),finalN=mix(interiorN,texture(norm,sUV).xyz,stoneWeight);
 const material=new T.MeshStandardNodeMaterial({name:'VC_R199_COUNT_CONTINUOUS_AUTHORIZED_TERRAIN',side:T.DoubleSide});material.colorNode=baseColor;material.roughnessNode=mix(mix(float(.96),float(.85),soilWeight),stoneData.g,stoneWeight.mul(valid));material.metalnessNode=stoneData.b.mul(stoneWeight).mul(valid);material.aoNode=mix(float(1),stoneData.r,stoneWeight.mul(valid));material.normalNode=normalMap(finalN,vec2(.58,.58).mul(valid));
 let lastSession=null,lastSequence=0,lastArt=null,lastFog=null,lastValidated=null,lastUploadArt=null;
 return {material,update(s){
  if(s?.session!==lastSession){lastSession=s?.session;lastSequence=0;active.value=0;lastArt=null;lastFog=null;lastValidated=null;lastUploadArt=null;}
  if(s?.sequence<=lastSequence)return {status:'IGNORED_STALE_CURRENT_ART'};
  lastSequence=s?.sequence??0;
  try{
   const currentArt=s.terrain_art_current,t=s.terrain,delta=typeof s.terrain_art_digest==="string"&&Object.isFrozen(currentArt);
   const fog=[t.current_b64,t.explored_b64,t.known_terrain_b64],reuse=delta&&currentArt===lastArt&&lastValidated&&lastFog&&fog.every((x,i)=>x===lastFog[i]);
   const q=reuse?lastValidated:validateCountAwareArt(s,mapCount);
   lastValidated=delta?q:null;lastArt=delta?currentArt:null;lastFog=delta?fog:null;
   let uploaded=true;if(delta&&currentArt===lastUploadArt){uploaded=false;}else{
    origin.value.set(q.ox,q.oz);extent.value.set(q.w,q.h);upload(design,q.d,q.w,q.h,1);upload(auth,q.a,q.w,q.h,1);upload(road,q.r,q.w,q.h,3);upload(court,q.c,q.w,q.h,3);lastUploadArt=delta?currentArt:null;
   }
   active.value=1;
   return {status:'PRIVATE_LIVE_CURRENT_PBR_TERRAIN',current:q.counts[0],reserved:q.counts[1],paid:q.counts[2],gate:q.counts[3],unknown_or_noncurrent_zero:q.noncurrent,source_shader_sha:SOURCE,art_revalidated:!reuse,art_gpu_uploaded:uploaded,explicit_map_count:mapCount,actual_hex:hex,per_cell_detail_nearest:false,per_cell_weighted_source_detail:true,weighted_source_samples:hex?7:9,crop:[q.ox,q.oz,q.w,q.h],all_hidden_payload_zero:true,visual_admission:false};
  }catch(e){active.value=0;lastArt=null;lastFog=null;lastValidated=null;lastUploadArt=null;return {status:'HOLD_CURRENT_TERRAIN',error:String(e),visual_admission:false}}
 },dispose(){active.value=0;material.dispose();for(const t of [meadow,track,stone,norm,orm,grassNorm,earthNorm,design,auth,road,court])t.dispose()}};
}
