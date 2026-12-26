/** Private live current-only actual source terrain material; no static world
 * baked snapshot. Actual additive authority packet required from model.
 * Caller owns existing R181 known terrain mesh/current-vs-explored groups.
 */
import * as T from 'three/webgpu';
import {positionWorld,uniform,vec2,vec3,vec4,float,dFdx,dFdy,texture,step,mix,smoothstep,sin,cos,dot,clamp,color,normalMap,attribute} from 'three/tsl';
import {validateCountAwareArt} from './current-terrain-authority.mjs';
import {sampleCenters,SUPPORT} from './same-cell-detail.mjs';
import {buildCurrentRoadContinuity,roadPolygonLocal,ROAD_BOUNDARY_STRIDE} from './current-physical-connected-road-continuity.mjs';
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
 const boundary=new T.DataTexture(new Uint8Array(N*N*ROAD_BOUNDARY_STRIDE*4),N*ROAD_BOUNDARY_STRIDE,N,T.RGBAFormat,T.UnsignedByteType);
 boundary.wrapS=boundary.wrapT=T.ClampToEdgeWrapping;boundary.colorSpace=T.NoColorSpace;boundary.flipY=false;boundary.generateMipmaps=false;boundary.minFilter=boundary.magFilter=T.NearestFilter;boundary.needsUpdate=true;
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
 // Existing original same-cell photo atlas remains authoritative in the
 // interior. The boundary is a shared CPU value from adjacent genuine
 // current native occupied road source cells (never a GPU neighbor read).
 const nativeRoad=R.div(total.max(.000001));const physicalLocal=vec2(x,z),poly=roadPolygonLocal(hex);
 let radial=float(0),edgeValue=vec4(0);
 const contactSample=i=>texture(boundary,vec2(base.x.mul(ROAD_BOUNDARY_STRIDE).add(i+.5).div(N*ROAD_BOUNDARY_STRIDE),base.y.add(.5).div(N)));
 for(let i=0;i<poly.length;i++){
  const a=poly[i],b=poly[(i+1)%poly.length],tx=b[0]-a[0],tz=b[1]-a[1],edgeLen2=tx*tx+tz*tz;
  const nx=(a[0]+b[0])*.5,nz=(a[1]+b[1])*.5,nn=Math.hypot(nx,nz),face=dot(physicalLocal,vec2(nx/nn,nz/nn)).div(.5);
  const hit=physicalLocal.div(face.max(.000001)),u=clamp(dot(hit.sub(vec2(...a)),vec2(tx,tz)).div(edgeLen2),0,1);
  const va=contactSample(2*i),vm=contactSample(2*i+1),vb=contactSample(2*((i+1)%poly.length)),left=mix(va,vm,clamp(u.mul(2),0,1)),right=mix(vm,vb,clamp(u.mul(2).sub(1),0,1)),value=mix(left,right,step(.5,u));
  const take=step(radial,face);edgeValue=mix(edgeValue,value,take);radial=radial.max(face);
 }
 // At a real common edge the shared midpoint/vertex interpolation is exact;
 // at an exterior edge it is zero. Only the existing current cell polygon
 // is drawn, with a numerical tolerance of two parts per million for its
 // mathematically shared edge. Courts retain their old independent mask.
 R=mix(nativeRoad,edgeValue,smoothstep(.64,1,radial)).mul(step(radial,1.000002));C=C.div(total.max(.000001)).mul(inside);
 const bounds=step(0,local.x).mul(step(local.x,extent.x.sub(.0001))).mul(step(0,local.y)).mul(step(local.y,extent.y.sub(.0001))),valid=step(.5,A.r).mul(bounds).mul(active);
 const rot=vec2(P.x.mul(.9063).sub(P.y.mul(.4226)),P.x.mul(.4226).add(P.y.mul(.9063)));
 // R215: retain actual photo chroma, not just luminance. Blend two irregular
 // broad-scale colour fields with the source-authoritative wet/fallow channels.
 // These are purely surface material patterns inside the admitted current cell.
 const rot2=vec2(P.x.mul(.7518).add(P.y.mul(.6594)),P.y.mul(.7518).sub(P.x.mul(.6594)));
 const ph=texture(meadow,rot.mul(.33).add(vec2(.19,.41))).rgb;
 const broad=texture(meadow,rot2.mul(.076).add(vec2(.37,.64))).rgb;
 const fine=texture(meadow,rot.mul(.87).add(vec2(.83,.13))).rgb;
 const lum=dot(ph,vec3(.23,.68,.09)),lumB=dot(broad,vec3(.23,.68,.09)),lumS=dot(fine,vec3(.23,.68,.09));
 const lush=color(new T.Color().setRGB(.245,.365,.205,T.SRGBColorSpace));
 const open=color(new T.Color().setRGB(.392,.458,.270,T.SRGBColorSpace));
 const dry=color(new T.Color().setRGB(.50,.435,.29,T.SRGBColorSpace));
 const warmPatch=sin(rot2.x.mul(.39).add(sin(rot2.y.mul(.13)).mul(1.8))).mul(.35)
    .add(sin(rot2.y.mul(.27).add(cos(rot2.x.mul(.11)).mul(2.1))).mul(.28))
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
 const paid=step(.5,A.b),gate=step(.5,A.a),stoneCoverage=C.r.mul(paid).max(C.a.mul(gate)),earthCoverage=C.g.mul(paid).max(C.b.mul(gate));
 const stoneWeight=smoothstep(.06,.86,stoneCoverage),earthWeight=smoothstep(.06,.86,earthCoverage),sUV=P.div(2.4),scan=texture(stone,sUV).rgb;
 tone=mix(tone,dirt,earthWeight.mul(.82));tone=mix(tone,scan,stoneWeight.mul(.88));
 const stoneData=texture(orm,sUV),baseColor=mix(color(new T.Color().setRGB(.065,.088,.084,T.SRGBColorSpace)),tone,valid),soilWeight=bedCore.mul(.55).max(wheelCov).max(earthWeight);
 const grassN=texture(grassNorm,P.mul(.87)).xyz,earthN=texture(earthNorm,P.mul(.83)).xyz,interiorN=mix(grassN,earthN,soilWeight);
 // Fragment derivative of the continuous current-only physical road profile;
 // invert the screen-to-world XZ Jacobian rather than treating axial axes as
 // metres. Exact admitted 4P height coefficients, explicitly bounded bump,
 // no displacement/collision or neighbor model reads.
 const rel=dot(R,vec4(.040,-.029,.012,-.036)).mul(reserved).mul(valid),dx=dFdx(P),dy=dFdy(P),hx=dFdx(rel),hy=dFdy(rel),det=dx.x.mul(dy.y).sub(dx.y.mul(dy.x)),den=det.abs().max(.000001).mul(step(0,det).mul(2).sub(1));
 const slopeX=clamp(hx.mul(dy.y).sub(hy.mul(dx.y)).div(den),-.18,.18),slopeZ=clamp(dx.x.mul(hy).sub(dy.x.mul(hx)).div(den),-.18,.18);
 const reliefWeight=valid.mul(reserved).mul(bedCore.max(sideCov)).mul(float(1).sub(stoneWeight.max(earthWeight)));
 const shapedN=vec3(clamp(interiorN.x.sub(slopeX.mul(.48).mul(reliefWeight)),0,1),clamp(interiorN.y.sub(slopeZ.mul(.48).mul(reliefWeight)),0,1),interiorN.z);
 const finalN=mix(shapedN,texture(norm,sUV).xyz,stoneWeight);
 const material=new T.MeshStandardNodeMaterial({name:'VC_CURRENT_PHYSICAL_CONNECTED_ROAD_CONTINUITY',side:T.DoubleSide});material.colorNode=baseColor;material.roughnessNode=mix(mix(float(.96),float(.85),soilWeight),stoneData.g,stoneWeight.mul(valid));material.metalnessNode=stoneData.b.mul(stoneWeight).mul(valid);material.aoNode=mix(float(1),stoneData.r,stoneWeight.mul(valid));material.normalNode=normalMap(finalN,vec2(.83,.83).mul(valid));
 let lastSession=null,lastSequence=0,lastArt=null,lastFog=null,lastValidated=null,lastUploadArt=null,roadContinuity=null;
 return {material,update(s){
  if(s?.session!==lastSession){lastSession=s?.session;lastSequence=0;active.value=0;lastArt=null;lastFog=null;lastValidated=null;lastUploadArt=null;roadContinuity=null;}
  if(s?.sequence<=lastSequence)return {status:'IGNORED_STALE_CURRENT_ART'};
  lastSequence=s?.sequence??0;
  try{
   const currentArt=s.terrain_art_current,t=s.terrain,delta=typeof s.terrain_art_digest==="string"&&Object.isFrozen(currentArt);
   const fog=[t.current_b64,t.explored_b64,t.known_terrain_b64],reuse=delta&&currentArt===lastArt&&lastValidated&&lastFog&&fog.every((x,i)=>x===lastFog[i]);
   const q=reuse?lastValidated:validateCountAwareArt(s,mapCount);
   lastValidated=delta?q:null;lastArt=delta?currentArt:null;lastFog=delta?fog:null;
   let uploaded=true;if(delta&&currentArt===lastUploadArt){uploaded=false;}else{
    origin.value.set(q.ox,q.oz);extent.value.set(q.w,q.h);upload(design,q.d,q.w,q.h,1);upload(auth,q.a,q.w,q.h,1);upload(road,q.r,q.w,q.h,3);upload(court,q.c,q.w,q.h,3);const built=buildCurrentRoadContinuity(q);boundary.image.data.set(built.data);boundary.needsUpdate=true;roadContinuity=built.receipt;lastUploadArt=delta?currentArt:null;
   }
   active.value=1;
   return {status:'PRIVATE_LIVE_CURRENT_PBR_TERRAIN',actualConnectedRoadContinuity:true,roadContinuity,actualRoadSourceGrainOriginal:true,current:q.counts[0],reserved:q.counts[1],paid:q.counts[2],gate:q.counts[3],unknown_or_noncurrent_zero:q.noncurrent,source_shader_sha:SOURCE,art_revalidated:!reuse,art_gpu_uploaded:uploaded,explicit_map_count:mapCount,actual_hex:hex,per_cell_detail_nearest:false,per_cell_weighted_source_detail:true,weighted_source_samples:hex?7:9,crop:[q.ox,q.oz,q.w,q.h],all_hidden_payload_zero:true,visual_admission:false};
  }catch(e){active.value=0;lastArt=null;lastFog=null;lastValidated=null;lastUploadArt=null;roadContinuity=null;return {status:'HOLD_CURRENT_TERRAIN',error:String(e),visual_admission:false}}
 },dispose(){active.value=0;material.dispose();for(const t of [meadow,track,stone,norm,orm,grassNorm,earthNorm,design,auth,road,court,boundary])t.dispose()}};
}
