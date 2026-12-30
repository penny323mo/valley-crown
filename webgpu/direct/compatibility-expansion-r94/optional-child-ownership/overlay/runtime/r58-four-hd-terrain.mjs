import {sequentialOwned,makeStartupRollback} from "./r93-startup-lifetime.mjs";
import {loadFourGround,disposeHDTextures} from "./r58-four-hd-loader.mjs";
import {isAdmittedSpacingFrame,isSpacingRendererHostAdmitted} from "./r83-startup-admission.mjs";
/** Private live current-only actual source terrain material; no static world
 * baked snapshot. Actual additive authority packet required from model.
 * Caller owns existing R181 known terrain mesh/current-vs-explored groups.
 */
import * as T from 'three/webgpu';
import {createNativeTopologyProjection} from './compatibility-native-terrain-projection-r8.mjs';
import {validateNativeGroundArt,exactMapCount} from './compatibility-native-ground-r7.mjs';
import {createArchitectureContactTexture} from './compatibility-castle-contact-host-r6.mjs';
import {createCurrentWoodlandFloor} from './compatibility-forest-floor-r38.mjs';
import {nativeRoadMaterialR20} from './compatibility-earthwork-r44.mjs';
import {r25ReliefNodes} from './compatibility-land-relief-r25.mjs';
import {landscapeFields,habitatNodes} from './landscape-fields-r39.mjs';
import {r46GroundcoverMaterial} from './compatibility-groundcover-material-r46.mjs';
import {positionWorld,uniform,vec2,vec3,float,texture,step,mix,smoothstep,sin,cos,dot,clamp,color,normalMap,floor,fract,textureLoad,ivec2,attribute} from 'three/tsl';
const N=112,SOURCE='f46867a2b765e0797defb9d6b32b86b5c29fa54d23f112a39b4b71c742f3de8b';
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
const decoded=s=>{const b=atob(s),a=new Uint8Array(b.length);for(let i=0;i<b.length;i++)a[i]=b.charCodeAt(i);return a;};
function current(t,x,z){
 const r=t.radius;if(Math.max(Math.abs(x),Math.abs(z))>=r)return false;
 const i=(z+r)*t.width+x+r;return t.current[i]>0&&t.explored[i]>0&&[1,2,3].includes(t.known[i]);
}
function validated(s,candidateTopologyPort=false){
 const p=s.terrain_art_current,t=s.terrain;
 if(candidateTopologyPort){
  const receipt=validateNativeGroundArt(s,exactMapCount(s)),[ox,oz,w,h]=receipt.crop;
  return {ox,oz,w,h,d:decoded(p.design_b64),a:decoded(p.authority_b64),r:decoded(p.road_b64),c:decoded(p.court_b64),counts:receipt.counts,noncurrent:w*h-receipt.counts[0]};
 }
 if(!s.active||s.seat!==0||!isAdmittedSpacingFrame(s)||t.hex||t.width!==257||t.radius!==128||Math.abs(t.cell_m-.85)>1e-6||p?.schema!=='vc-current-terrain-art/1'||!p.eligible||p.source_shader_sha!==SOURCE||!p.gate_downsample_2x2_within_current_cell)throw Error('HOLD exact current art authority unavailable');
 const [ox,oz]=p.origin,[w,h]=p.size;if(![ox,oz,w,h].every(Number.isSafeInteger)||w<1||h<1||w>N||h>N||w*h*80>1000000||Math.abs(p.cell_m-t.cell_m)>1e-6)throw Error('HOLD actual crop bounds');
 const d=decoded(p.design_b64),a=decoded(p.authority_b64),r=decoded(p.road_b64),c=decoded(p.court_b64);
 if(d.length!==w*h*4||a.length!==d.length||r.length!==w*h*36||c.length!==r.length)throw Error('HOLD actual crop byte count');
 let counts=[0,0,0,0],noncurrent=0;
 for(let z=0;z<h;z++)for(let x=0;x<w;x++){
  const i=(z*w+x)*4,a0=a[i],a1=a[i+1],a2=a[i+2],a3=a[i+3],known=a0===255;
  // Identical authority checks without allocating a 4-byte array at each
  // source cell and each of its nine detail texels.
  if((a0!==0&&a0!==255)||(a1!==0&&a1!==255)||(a2!==0&&a2!==255)||(a3!==0&&a3!==255)||known&&!current(t,ox+x,oz+z)||!known&&(a1||a2||a3||d[i]||d[i+1]||d[i+2]||d[i+3]))throw Error('HOLD hidden current authority payload');
  if(!known)noncurrent++;else{counts[0]++;counts[1]+=a1===255?1:0;counts[2]+=a2===255?1:0;counts[3]+=a3===255?1:0}
  for(let dz=0;dz<3;dz++)for(let dx=0;dx<3;dx++){const j=((z*3+dz)*w*3+x*3+dx)*4;
   if(!a1&&(r[j]||r[j+1]||r[j+2]||r[j+3])||!a2&&(c[j]||c[j+1])||!a3&&(c[j+2]||c[j+3]))throw Error('HOLD source detail outside real authority');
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
export async function createCurrentTerrainPbr({renderer,sharedCourtPool=null,assetBase,r58HDMode,hdAssetBase,candidateArchitectureContact=false,candidateNaturalCurrentMeadow=false,privateActualWoodlandFloorSource=null,candidateTopologyPort=false}){
 if(typeof candidateTopologyPort!=="boolean"||candidateTopologyPort&&(candidateArchitectureContact||candidateNaturalCurrentMeadow||privateActualWoodlandFloorSource))throw Error("HOLD native topology source-only: architecture contact, woodland and alternate land material remain 4P qualified only");
 if(renderer.backend?.isWebGPUBackend!==true&&renderer.backend?.isWebGLBackend!==true)throw Error('actual explicit Three backend required');
 const rollback=makeStartupRollback();try{
 const groundHD=await loadFourGround(T,hdAssetBase,r58HDMode);rollback.own("ground source photos",()=>disposeHDTextures(groundHD.textures));
 const leases=await sequentialOwned(["court_diff","court_normal","court_arm"].map(k=>async()=>{const p=pins[k];if(sharedCourtPool)return sharedCourtPool.acquire({name:p.name,sha:p.sha,bytes:p.bytes,color:p.color,load:()=>realTexture(assetBase,p)});const texture=await realTexture(assetBase,p);return {texture,release:()=>texture.dispose()};}),v=>v.release());
 rollback.own("shared court consumer leases",()=>{for(const v of leases)v.release();});
 const [stone,norm,orm]=leases.map(x=>x.texture),shoreTrack=await realTexture(assetBase,pins.track_photo);rollback.own("shore track texture",()=>shoreTrack.dispose());
 const [meadow,track,grassNorm,earthNorm]=groundHD.textures;
 if(typeof candidateNaturalCurrentMeadow!=="boolean")throw Error("HOLD explicit natural current meadow candidate");
 if(candidateNaturalCurrentMeadow&&(renderer.backend?.isWebGLBackend!==true||!(isSpacingRendererHostAdmitted(window))||!candidateArchitectureContact))throw Error("HOLD actual private WebGL2 natural current meadow");
 if(typeof candidateArchitectureContact!=="boolean")throw Error("HOLD explicit contact candidate");
 const contact=candidateArchitectureContact?createArchitectureContactTexture({renderer}):null;
 if(contact)rollback.own("contact",()=>contact.dispose());
 const woodland=privateActualWoodlandFloorSource?await createCurrentWoodlandFloor({renderer,photoBase:privateActualWoodlandFloorSource.base,explicitPrivateWebGL2:privateActualWoodlandFloorSource.explicitPrivateWebGL2===true}):null;
 if(woodland)rollback.own("woodland floor",()=>woodland.dispose());
 const design=dataTex(N,false),auth=dataTex(N,true),road=dataTex(N*3,false),court=dataTex(N*3,false);for(const t of [design,auth,road,court])rollback.own("native current data material",()=>t.dispose());
 const origin=uniform(new T.Vector2()),extent=uniform(new T.Vector2()),active=uniform(0);
 const topologyPort=candidateTopologyPort?createNativeTopologyProjection(T,{origin,extent,design,auth,road,court}):null;
 const P=positionWorld.xz,local=topologyPort?.local??P.div(.85).sub(origin).add(.5),uv=topologyPort?.uv??local.div(N),A=topologyPort?.A??texture(auth,uv),D=topologyPort?.D??texture(design,uv),R=topologyPort?.R??texture(road,uv),C=topologyPort?.C??texture(court,uv);
 const bounds=topologyPort?.bounds??step(0,local.x).mul(step(local.x,extent.x.sub(.0001))).mul(step(0,local.y)).mul(step(local.y,extent.y.sub(.0001))),valid=step(.5,A.r).mul(bounds).mul(active);
 const rot=vec2(P.x.mul(.9063).sub(P.y.mul(.4226)),P.x.mul(.4226).add(P.y.mul(.9063)));
 // Three source photo color is linearized by sRGB texture; artist-authored
 // broad pasture palette + real two-frequency detail prevent repeated brown
 // tiling. Real source meadow B/fallow A establish field zones at actual
 // terrain scale. No noise-driven new geometry, road or hidden field.
 // R207: retain actual photo chroma, not just luminance. Blend two irregular
 // broad-scale colour fields with the source-authoritative wet/fallow channels.
 // These are purely surface material patterns inside the admitted current cell.
 const q=vec2(P.x.mul(.7518).add(P.y.mul(.6594)),P.y.mul(.7518).sub(P.x.mul(.6594)));
 const midUv=rot.mul(.16).add(vec2(.19,.41)),macroUv=q.mul(.036).add(vec2(.37,.64));
 // Spatial low-pass of the same licensed meadow source, at two materially
 // different world scales. Broad grass fields must read at the RTS camera,
 // not resolve as a high-frequency mottled photo carpet.
 const ph=texture(meadow,midUv).bias(float(1.4)).rgb;
 const broad=texture(meadow,macroUv).bias(float(2.6)).rgb;
 const lum=dot(ph,vec3(.23,.68,.09)),lumB=dot(broad,vec3(.23,.68,.09));
 // R276: long-form pasture composition, not a high-frequency photo carpet.
 // Existing texel-filtered meadow samples carry texture; the world-scale
 // domain warp makes irregular grazed/open/wetter patches without any extra
 // data dependencies, extra fetches or implied new resource polygons.
 const lush=color(new T.Color().setRGB(.198,.348,.194,T.SRGBColorSpace));
 const open=color(new T.Color().setRGB(.386,.465,.276,T.SRGBColorSpace));
 const dry=color(new T.Color().setRGB(.478,.454,.304,T.SRGBColorSpace));
 const bend=sin(q.y.mul(.118)).mul(1.8).add(cos(q.x.mul(.071)).mul(.8));
 const low=sin(q.x.mul(.174).add(bend)).mul(.50)
    .add(cos(q.y.mul(.141).add(sin(q.x.mul(.097)).mul(1.55))).mul(.34))
    .add(sin(q.x.mul(.081).add(q.y.mul(.109))).mul(.16));
 const macroField=clamp(low.mul(.50).add(.50).add(clamp(lumB.sub(.22).mul(1.45),-.09,.09)),0,1);
 // Native wet/fallow authoring remains the primary terrain choice. Soft
 // overlap means there is no invented hard line, tile, footprint or route.
 const wet=smoothstep(.18,.80,D.b.mul(.58).add(float(1).sub(macroField).mul(.59)));
 const fallow=smoothstep(.35,.89,D.a.mul(.52).add(macroField.mul(.54))).mul(float(1).sub(wet.mul(.78)));
 let field=mix(mix(open,lush,wet.mul(.94)),dry,fallow.mul(.80));
 // Non-neutral source chroma is present, but existing low-pass frequencies
 // retain R269b's softened mobile grass rather than noisy grain shimmer.
 const realChroma=ph.mul(vec3(.43,.73,.54)),broaderChroma=broad.mul(vec3(.47,.76,.57));
 field=mix(field,mix(realChroma,broaderChroma,.82),.18);
 const mid=clamp(lum.sub(.24).mul(1.35),-.15,.15),patch=clamp(lumB.sub(.24).mul(2.0),-.22,.22);
 field=field.mul(float(1).add(mid.mul(.19)).add(patch.mul(.56)));
 // Actual bed/rut/verge/wheel channels constrain every appearance term.
 const reserved=step(.5,A.g),bed=R.r.mul(reserved),rut=R.g.mul(reserved),verge=R.b.mul(reserved),wheel=R.a.mul(reserved);
 const phTrack=texture(track,rot.mul(.31).add(vec2(.29,.71))).rgb;
 const shoulderTrack=texture(track,q.mul(.67).add(vec2(.71,.19))).rgb;
 const trackLum=dot(phTrack,vec3(.25,.65,.10)),shoulderLum=dot(shoulderTrack,vec3(.25,.65,.10));
 const dirt=mix(color(new T.Color().setRGB(.407,.348,.260,T.SRGBColorSpace)),phTrack.mul(vec3(.79,.75,.67)),.58);
 // Abraded actual sub-cell edge: licensed source detail breaks only the
 // admitted shoulder, never extends or invents a road or wheel track.
 const erosion=smoothstep(.10,.40,shoulderLum),th=float(.07).add(float(1).sub(erosion).mul(.23));
 const bedCore=smoothstep(th,.72,bed),sideCov=smoothstep(.07,.74,verge).mul(float(.24).add(erosion.mul(.56)));
 const worn=mix(dirt.mul(vec3(.91,.90,.83)),dirt.mul(vec3(1.06,1.04,1.00)),smoothstep(.12,.37,trackLum));
 const wheelCov=smoothstep(.10,.66,wheel.max(rut.mul(.85))).mul(bedCore.max(wheel.mul(.68)));
 // Actual compressed cart-track cross-section: a coherent old ochre road,
 // not the source photograph tiled as a noisy strip. Three real native
 // bed/rut/verge/wheel channels still exclusively govern its footprint.
 const roadBroadUv=q.mul(.125).add(vec2(.19,.53));
 const roadBroad=texture(track,roadBroadUv).bias(float(2.6)).rgb;
 const roadLum=dot(roadBroad,vec3(.25,.65,.10));
 const ochre=color(new T.Color().setRGB(.52,.448,.339,T.SRGBColorSpace));
 const pale=color(new T.Color().setRGB(.628,.574,.455,T.SRGBColorSpace));
 const packed=color(new T.Color().setRGB(.236,.196,.139,T.SRGBColorSpace));
 const broadDust=smoothstep(.105,.32,roadLum);
 const fineGrit=clamp(trackLum.sub(roadLum).mul(.58),-.055,.055);
 const roadSurface=mix(ochre,pale,broadDust.mul(.58));
 const photoBody=mix(roadBroad,phTrack,.18).mul(vec3(.75,.70,.61));
 const wornCenter=mix(roadSurface,photoBody,.38).mul(float(1).add(fineGrit.mul(1.6)));
 const rutCov=smoothstep(.12,.77,rut).mul(bedCore.max(rut.mul(.70)));
 const rimCov=clamp(rutCov.sub(wheelCov.mul(.67)),0,1);
 // Raised dusty bed and lighter compacted rut shoulder framing genuinely
 // authored dark wheel recesses; no procedural parallel lane invention.
 const rutSoil=mix(packed,roadBroad.mul(vec3(.58,.53,.46)),.22);
 const dustyRim=mix(wornCenter,roadBroad.mul(vec3(.93,.87,.75)),.55);
 const wheelSoil=mix(rutSoil,wornCenter,.29);
 const wetClay=color(new T.Color().setRGB(.255,.204,.155,T.SRGBColorSpace));
 const laneWeather=smoothstep(.20,.78,D.b.mul(.54).add(roadLum.mul(.66)).sub(D.a.mul(.16)));
 // R2: preserve the actual paired rut structure but recover the original
 // licensed earth granularity. The fine and mid bands are existing photo
 // samples; the edge varies only inside the native reserved channels.
 const vergeGrain=smoothstep(.08,.37,shoulderLum).mul(.54)
    .add(smoothstep(.10,.36,roadLum).mul(.46));
 const raggedness=smoothstep(.10,.37,shoulderLum.mul(.72).add(trackLum.mul(.28)));
 const edgeBand=bedCore.mul(float(1).sub(bedCore)).mul(4);
 // Use real photo grains as compacted gravel and naturally ragged turf.
 // No coverage extends outside the native measured road-cross-section.
 const scuffedBed=bedCore.mul(float(1).sub(edgeBand.mul(float(1).sub(raggedness)).mul(.58)));
 const turfEdge=sideCov.mul(float(.16).add(vergeGrain.mul(.63))).mul(float(1).sub(scuffedBed.mul(.83)));
 const dryTurf=mix(field.mul(vec3(.89,.96,.85)),wornCenter,.22);
 let tone=mix(field,dryTurf,turfEdge);
 const packedGravel=mix(wornCenter,phTrack.mul(vec3(1.10,.99,.83)),.62);
 tone=mix(tone,packedGravel,scuffedBed.mul(.97));
 // Cart lanes excavate the existing tread profile, leaving a mineral
 // granular crown and intermittent compacted fines, in the native bed only.
 const gravelCrown=bedCore.mul(float(1).sub(rutCov.max(wheelCov)));
 const gritPatch=smoothstep(.16,.39,trackLum.mul(.46).add(roadLum.mul(.54)));
 tone=mix(tone,mix(pale,wornCenter,.42),gravelCrown.mul(gritPatch).mul(.73));
 // Native cart shoulders degrade into rough intermittent light gravel and
 // root-side grass. Photo grains interrupt the painted edge without moving it.
 const rimBreak=smoothstep(.06,.35,shoulderLum.mul(.56).add(roadLum.mul(.44)));
 tone=mix(tone,dustyRim,rimCov.mul(float(.36).add(raggedness.mul(.32)).add(rimBreak.mul(.17))));
 tone=mix(tone,wheelSoil,wheelCov.mul(float(.87).add(raggedness.mul(.13))));
 tone=mix(tone,mix(wetClay,phTrack.mul(vec3(.56,.49,.37)),.16),wheelCov.mul(laneWeather).mul(.70));
 // Shallow grass roots return at the weathered edge; entirely native verge.
 const erodedMargin=sideCov.mul(float(1).sub(bedCore)).mul(smoothstep(.065,.34,shoulderLum));
 tone=mix(tone,field.mul(vec3(.87,.97,.62)),erodedMargin.mul(.71));
 // Reintroduce 30% of the exact original road color pipeline, not a new
 // repeating noise field. The original field is the same in both arms.
 let sourceTexture=mix(field,mix(field,dirt,.47),sideCov.mul(.58));
 sourceTexture=mix(sourceTexture,worn,bedCore.mul(.86));
 sourceTexture=mix(sourceTexture,worn.mul(vec3(.69,.71,.65)),wheelCov.mul(.90));
 tone=mix(tone,sourceTexture,reserved.mul(.095));
 // Local gravel clumps retain stronger contrast at normal camera distance;
 // taper to exactly zero at the native support edge. No extra texture reads.
 const aggregate=clamp(trackLum.sub(roadLum).mul(1.47).add(shoulderLum.sub(trackLum).mul(.96)),-.23,.26);
 const gravelCov=bedCore.max(sideCov.mul(.52)).mul(reserved).mul(float(1).sub(wheelCov.mul(.48)));
 tone=tone.mul(float(1).add(aggregate.mul(gravelCov)));
 // Photo-sourced high-frequency flecks: brighten sparse exposed grit and
 // deepen compacted fines instead of making a smooth monochrome dirt strip.
 const lightGrit=smoothstep(.055,.245,aggregate).mul(gravelCov).mul(.32);
 const darkGrit=smoothstep(.045,.23,float(0).sub(aggregate)).mul(gravelCov).mul(.30);
 tone=mix(tone,mix(pale,packedGravel,.49),lightGrit);
 tone=tone.mul(float(1).sub(darkGrit));
 // R20: recompose the exact native road channel material as a real
 // gravel bed, dry scuffed crown and compacted clays. This is after
 // original edge breakup and before the original paid/gate overlays.
 const r20Road=nativeRoadMaterialR20({tone,bedCore,scuffedBed,sideCov,rutCov,wheelCov,reserved,valid,trackLum,roadLum,shoulderLum,roadBroad,phTrack,laneWeather});
 tone=r20Road.tone;
 // R26 gradual scuff and lodged grass along the measured cart-way edge.
 // The native reserved/valid verge is the only additional blend support.
 const livingShoulder=sideCov.mul(reserved).mul(valid).mul(float(1).sub(bedCore)).mul(float(1).sub(wheelCov.max(rutCov)));
 const vergeLoam=mix(field.mul(vec3(.95,1.01,.83)),mix(wornCenter,phTrack.mul(vec3(.94,.87,.75)),.57),smoothstep(.07,.45,shoulderLum));
 tone=mix(tone,vergeLoam,livingShoulder.mul(.77));
 // Finite difference of the exact native road profile, metre-scaled to
 // original 3x subcell samples. Neighbour current/fog guards suppress
 // derivatives across unknown cells. This is surface relief only, not
 // collision/terrain mesh displacement or route widening.
 const roadHeight=(r,res)=>r.r.mul(.054).add(r.b.mul(.010)).sub(r.g.mul(.035)).sub(r.a.mul(.043)).mul(res);
 const h0=roadHeight(R,reserved),dUV=float(1/(N*3));
 const sampleHeight=u=>{
  const k=u.mul(N),m=texture(auth,u),ok=step(.5,m.r)
   .mul(step(0,k.x)).mul(step(k.x,extent.x.sub(.0001))).mul(step(0,k.y)).mul(step(k.y,extent.y.sub(.0001)));
  return mix(h0,roadHeight(texture(road,u),step(.5,m.g)),ok);
 };
 // Port must not sample another cell's slope; the existing underlying
 // licensed normal map provides relief until native axial derivatives qualify.
 const xSlope=topologyPort?float(0):sampleHeight(uv.add(vec2(dUV,0))).sub(sampleHeight(uv.sub(vec2(dUV,0)))).mul(3/(2*.85));
 const zSlope=topologyPort?float(0):sampleHeight(uv.add(vec2(0,dUV))).sub(sampleHeight(uv.sub(vec2(0,dUV)))).mul(3/(2*.85));
 const paid=step(.5,A.b),gate=step(.5,A.a),stoneCoverage=C.r.mul(paid).max(C.a.mul(gate)),earthCoverage=C.g.mul(paid).max(C.b.mul(gate));
 const stoneWeight=smoothstep(.06,.86,stoneCoverage),earthWeight=smoothstep(.06,.86,earthCoverage),sUV=P.div(2.4),scan=texture(stone,sUV).rgb;
 tone=mix(tone,mix(dirt,phTrack.mul(vec3(.88,.80,.66)),.26),earthWeight.mul(.90));
 const masonryLum=dot(scan,vec3(.25,.62,.13));
 const mortar=smoothstep(.12,.32,masonryLum);
 const stoneColor=mix(scan.mul(vec3(.80,.84,.87)),scan.mul(vec3(1.08,1.04,.91)),mortar);
 tone=mix(tone,stoneColor,stoneWeight.mul(.96));
 const contactAmount=contact?texture(contact.texture,uv).r.mul(valid):float(0);
 // Ground immediately beside actual admitted wall/foundation triangles
 // wears to earth rather than floating as a dark stamp. This is only the
 // existing .47m contact raster: no expansion of native reserved/court
 // masks, no new alpha/object, no hidden geometry. Keep stone and wheel
 // surfaces intact; only grass inside that existing contact signal blends.
 const contactSoil=smoothstep(.14,.81,contactAmount).mul(float(1).sub(stoneWeight.max(bedCore.max(earthWeight))));
 tone=mix(tone,worn.mul(vec3(.84,.83,.76)),contactSoil.mul(.64));
 tone=tone.mul(float(1).sub(contactAmount.mul(.11)));
 // Native district contact sets the paid authority bit on *all* wood stock cells.
 // Do not mistake a permitted cell for painted terrain: use the actual native
 // roads/court subcell coverage, which is zero across the old bare squares.
 const nativePaint=bedCore.max(sideCov).max(rutCov).max(wheelCov).max(stoneWeight).max(earthWeight).max(contactAmount);
 let naturalScuff=float(0),naturalGate=float(0),naturalPhotoDetail=float(0),naturalRoughness=float(.97),ridgeToePastureField=field,landSlopeX=float(0),landSlopeZ=float(0);
 if(candidateNaturalCurrentMeadow){
  // Low upland pasture: close irregular green swards, straw nap, brown
  // roots and bruised grazing soil at metre-to-submetre scales. Avoid vast
  // solid ochre lobes: retain native wet/fallow signal but sharpen edges
  // with the same pinned photo's real luminance/chroma structure.
  // Six deterministic value-noise fields and four original-path texture
  // reads as before; no additional samplers, new cells or route painting.
  const habitatFields=landscapeFields(q),{warp,broadWet,midWet,smallWet,grazeScuff}=habitatFields;
  const habitat=habitatNodes(habitatFields,D.b,D.a);
  // R23: an actual native wet/fallow district is the primary broad
  // texture family, but grass forms interlocking swards with soft boundaries.
  // Preserve native rainfall bands rather than abrupt yellow photo islands.
  const moisture=habitat.moisture;
  // Tilted and transposed tiled source coordinates decorrelate repetitive
  // colour patterns while hardware filtering handles distant grass.
  const photoMid=texture(meadow,rot.mul(.31).add(warp.mul(.047))).rgb,photoBroad=texture(meadow,q.mul(.123).add(warp.mul(.035))).rgb;
  const photoClump=texture(meadow,q.mul(.61).add(warp.mul(.030))).rgb,photoFine=texture(meadow,rot.mul(1.24).add(warp.mul(.020))).rgb;
  const greenLum=c=>dot(c,vec3(.23,.68,.09));
  const clumpDetail=clamp(greenLum(photoClump).sub(greenLum(photoBroad)).mul(3.25),-.30,.30),fineDetail=clamp(greenLum(photoFine).sub(greenLum(photoClump)).mul(2.70),-.25,.26);
  const detail=clumpDetail.mul(.62).add(fineDetail.mul(.38));
  const edge=smallWet.sub(.5).mul(.135).add(detail.mul(.32));
  const damp=smoothstep(.25,.67,moisture.add(edge));
  const dry=smoothstep(.36,.82,float(1).sub(moisture).add(edge).add(D.a.mul(.09))).mul(float(1).sub(damp.mul(.88)));
  const moss=color(new T.Color().setRGB(.155,.285,.145,T.SRGBColorSpace));
  const graze=color(new T.Color().setRGB(.37,.475,.252,T.SRGBColorSpace));
  const straw=color(new T.Color().setRGB(.49,.48,.32,T.SRGBColorSpace));
  const heath=color(new T.Color().setRGB(.42,.37,.20,T.SRGBColorSpace));
  // The same source wet/fallow controls now select genuinely different
  // swards. Broad moist ribbons become coherent cool grass banks, with
  // sunlit short grass and tan dried patches; no false terrain or pathways.
  const marshGrass=color(new T.Color().setRGB(.24,.47,.245,T.SRGBColorSpace));
  const lowland=smoothstep(.38,.73,broadWet.mul(.82).add(midWet.mul(.18))).mul(damp);
  let pasture=mix(mix(graze,moss,damp.mul(.92)),straw,dry.mul(.96));
  pasture=mix(pasture,marshGrass,lowland.mul(.71));
  const heathCov=smoothstep(.45,.73,midWet.mul(.45).add(smallWet.mul(.55)).add(detail.mul(.31))).mul(dry);
  pasture=mix(pasture,heath,heathCov.mul(.28));
  // R35: use real source chroma as body material rather than washing it
  // into macro tint. Coarser body variation and original detailed root/leaf
  // color at complementary scales; all samples are the original photo.
  const photoHue=mix(mix(photoMid,photoBroad,.19),mix(photoClump,photoFine,.26),.58).mul(vec3(.73,1.03,.60));
  // Integrate broad low-varying greens and sunburnt banks instead
  // of uniform pin-prick texture. Same photos and native wet/fallow map.
  const basin=smoothstep(.27,.74,broadWet.mul(.76).add(midWet.mul(.24))).mul(float(.42).add(smoothstep(.20,.68,D.b).mul(.58)));
  const dryCrest=smoothstep(.25,.77,float(1).sub(broadWet.mul(.78).add(midWet.mul(.22)))).mul(float(.49).add(D.a.mul(.51))).mul(float(1).sub(basin.mul(.69)));
  pasture=mix(pasture,color(new T.Color().setRGB(.22,.365,.207,T.SRGBColorSpace)),basin.mul(.28));
  pasture=mix(pasture,color(new T.Color().setRGB(.56,.497,.302,T.SRGBColorSpace)),dryCrest.mul(.32));
  // Continuous substrate underneath the same world-scale decorative geometry.
  // Wet sheltered banks and dry grazed shoulders have a coherent texture
  // family; sunlight-facing leaf tops remain green-gold rather than vast
  // solid ochre fields. Native wet/fallow remains part of every blend.
  pasture=mix(pasture,photoHue,.43);
  const r46Groundcover=r46GroundcoverMaterial({pasture,graze,photoHue,photoClump,photoBroad,habitat,detail});
  pasture=r46Groundcover.tone;
  const grain=clamp(greenLum(photoMid).sub(.22).mul(1.65),-.22,.22);
  naturalPhotoDetail=clamp(clumpDetail.mul(.75).add(fineDetail.mul(.64)),-.31,.31);
  // R22: retain photo detail but de-emphasize noisy fine speckle at
  // ordinary RTS zoom. Form a coherent low-profile weathered sward instead.
  pasture=pasture.mul(float(1).add(grain.mul(.68)).add(clumpDetail.mul(.92)).add(fineDetail.mul(.16)));
  // Contrasting grass bases vs sunlit grass tops, using already sampled real
  // meadow textures. Damp root clusters stay cool while sunlight catches
  // short straw at their margins: no extra terrain class or texture sample.
  const leafBase=smoothstep(.040,.24,float(0).sub(clumpDetail)).mul(damp);
  const leafHead=smoothstep(.02,.24,clumpDetail).mul(float(1).sub(damp.mul(.62)));
  pasture=mix(pasture,pasture.mul(vec3(.76,.88,.75)),leafBase.mul(.53));
  pasture=mix(pasture,pasture.mul(vec3(1.16,1.12,.89)),leafHead.mul(.45));
  // R25: curved low shelves and crossing short natural turf ridges.
  // Only the material normal/colour changes, not native geometry/height.
  // Existing native wet/fallow channels select amplitude and hue; ordinary
  // current grass alone is admitted by the exact old paint and fog gate.
  const nativeWet=smoothstep(.20,.68,D.b);
  const nativeFallow=smoothstep(.26,.72,D.a).mul(float(1).sub(nativeWet.mul(.72)));
  const relief=r25ReliefNodes(P,nativeWet,nativeFallow);
  landSlopeX=relief.dx;landSlopeZ=relief.dz;
  const shadySlope=smoothstep(.015,.24,float(0).sub(relief.aspect));
  const sunSlope=smoothstep(.015,.24,relief.aspect);
  const lowerShelf=smoothstep(.10,.84,float(0).sub(relief.broadProfile));
  // Direction matches actual rig horizontal direction (-28,+19).
  // Damp low banks retain cool root humus; sun-facing grass reveals nap.
  pasture=mix(pasture,pasture.mul(vec3(.71,.81,.72)),shadySlope.mul(.92));
  pasture=mix(pasture,pasture.mul(vec3(1.23,1.18,.98)),sunSlope.mul(.89));
  pasture=mix(pasture,pasture.mul(vec3(.83,.92,.82)),lowerShelf.mul(damp).mul(.46));
  // Small scuffs between living swards: bare ground appears in ragged
  // intermittent root pockets instead of painting entire brown fields.
  // R36 grazed-pocket field comes from the shared phases above.
  naturalScuff=smoothstep(.54,.80,dry.mul(.43).add(grazeScuff.mul(.44)).add(smallWet.mul(.12)).add(clumpDetail.mul(.25))).mul(.86);
  const exposedSoil=mix(color(new T.Color().setRGB(.46,.335,.196,T.SRGBColorSpace)),phTrack.mul(vec3(.97,.78,.56)),.61);
  // R21: emphasize actual native fallow and wet field districts; these
  // are colored grass, never a new road, elevation or resource footprint.
  // Read the same D and licensed meadow samples already bound above.

  const shortGold=mix(color(new T.Color().setRGB(.53,.51,.32,T.SRGBColorSpace)),photoHue.mul(vec3(1.16,1.05,.78)),.50);
  const deepGrass=mix(color(new T.Color().setRGB(.21,.38,.20,T.SRGBColorSpace)),photoHue.mul(vec3(.54,.90,.52)),.33);
  const weathered=smoothstep(.18,.65,midWet.mul(.50).add(smallWet.mul(.34)).add(broadWet.mul(.16)));
  pasture=mix(pasture,deepGrass,nativeWet.mul(.48).mul(float(.72).add(weathered.mul(.28))));
  pasture=mix(pasture,shortGold,nativeFallow.mul(.40).mul(float(.65).add(weathered.mul(.35))));
  pasture=mix(pasture,exposedSoil,naturalScuff.mul(.66));
  const mossClump=smoothstep(.40,.74,smallWet.mul(.73).add(midWet.mul(.27)).add(fineDetail.mul(.34))).mul(damp);
  pasture=mix(pasture,pasture.mul(vec3(.72,.85,.58)),mossClump.mul(.37));
  // Fine straw nap catches light over underlying green meadow while dark
  // root contrast gives grass clumps a less blurry texture at game zoom.
  const grassThatch=smoothstep(.37,.69,clumpDetail.mul(.51).add(smallWet.mul(.49)).add(dry.mul(.24)));
  pasture=mix(pasture,pasture.mul(vec3(1.25,1.13,.79)),grassThatch.mul(.42));
  const rootBank=smoothstep(.35,.70,midWet.mul(.40).add(smallWet.mul(.60))).mul(damp).mul(smoothstep(.025,.20,float(0).sub(clumpDetail)));
  pasture=mix(pasture,pasture.mul(vec3(.77,.89,.70)),rootBank.mul(.42));
  // Blend continuously into *unpainted* portions of native road/paid/gate
  // masks; all strong authored surface material remains untouched. Exact
  // current known grass is still mandatory via material group and valid.
  // This eliminates square green patches under woodland because the native
  // district authority includes all stock cells, not only contact pixels.
  naturalGate=valid.mul(float(1).sub(smoothstep(.002,.38,nativePaint)));
  tone=mix(tone,pasture,naturalGate.mul(.97));
  ridgeToePastureField=mix(field,pasture,naturalGate.mul(.93));
  naturalRoughness=clamp(float(.96).sub(naturalScuff.mul(.12)).add(naturalPhotoDetail.mul(.12)),.82,.992);
 }
 // True hydrological transitions on ordinary native grass, only in the
 // unpainted material portion. Distance on current grass comes from the
 // exact current water boundary; absent water implies zero treatment.
 // Dark mineral mud near the bank, lush sedge behind, and softened edges.
 const bankDistance=attribute('vcBankDistance','float');
 const saturatedBank=float(1).sub(smoothstep(.08,.96,bankDistance)).mul(naturalGate);
 const sedgeBank=smoothstep(.17,.83,bankDistance).mul(float(1).sub(smoothstep(1.15,2.125,bankDistance))).mul(naturalGate);
 const wetBankClay=mix(color(new T.Color().setRGB(.255,.185,.111,T.SRGBColorSpace)),phTrack.mul(vec3(.69,.54,.36)),.61);
 const bankSedge=mix(color(new T.Color().setRGB(.21,.45,.185,T.SRGBColorSpace)),ph.mul(vec3(.74,.92,.56)),.43);
 tone=mix(tone,bankSedge.mul(vec3(.83,1.07,.76)),sedgeBank.mul(.92));
 tone=mix(tone,wetBankClay.mul(vec3(.81,.88,.82)),saturatedBank.mul(.97));
 // The original single coverage binding now carries separately
 // authored litter drift, canopy shade, and trunk/root humus. Every
 // channel is multiplied by the same nearest native current/grass
 // authority and the native painted-surface protection as before.
 const woodlandChannels=woodland?texture(woodland.coverage,uv).rgb:vec3(0);
 const woodlandAuthority=woodland?textureLoad(woodland.coverage,ivec2(clamp(uv.mul(336),0,335)),0).a.mul(valid).mul(float(1).sub(step(.000001,stoneCoverage.max(earthCoverage).max(contactAmount)))).mul(float(1).sub(reserved.max(gate))):float(0);
 const woodlandWeight=woodlandChannels.r.mul(woodlandAuthority);
 const woodlandShade=woodlandChannels.g.mul(woodlandAuthority);
 const woodlandRoots=woodlandChannels.b.mul(woodlandAuthority);
 if(woodland){
  // Two existing reads of the licensed forest-ground photograph. Coarse
  // leaf forms and fine root grain are independent from the canopy field;
  // leaf ochre/decomposed needles emerge from their measured photo values.
  const W=texture(woodland.photo,P.div(2.25)).rgb,WB=texture(woodland.photo,rot.div(4.85).add(vec2(.31,.63))).rgb;
  const lum=c=>dot(c,vec3(.27,.64,.09));
  const leafDetail=clamp(lum(W).sub(lum(WB)).mul(2.75),-.25,.33);
  const photoLitter=mix(W,WB,.28);
  const dryLeaf=color(new T.Color().setRGB(.61,.435,.259,T.SRGBColorSpace));
  const humus=color(new T.Color().setRGB(.16,.13,.085,T.SRGBColorSpace));
  const decomposed=smoothstep(.065,.29,lum(WB));
  const ochre=smoothstep(.035,.24,leafDetail).mul(decomposed);
  const coarseLitter=mix(photoLitter.mul(vec3(1.08,.95,.73)),humus,.38);
  let litter=mix(coarseLitter,dryLeaf,ochre.mul(.59));
  litter=litter.mul(float(1).add(leafDetail.mul(.86)));
  // Canopy fringes remain green and diffuse, while dry leaf drifts
  // occupy small patches down to darker soil and true root collars.
  // This avoids uniform circular "mud disks" below every grove.
  const mossFringe=woodlandShade.mul(float(1).sub(smoothstep(.15,.70,woodlandRoots))).mul(smoothstep(.025,.58,woodlandWeight));
  const fernMoss=tone.mul(vec3(.47,.76,.49));
  const litterCov=smoothstep(.08,.84,woodlandWeight).mul(.89).mul(smoothstep(.028,.25,lum(W)).mul(.43).add(.57));
  const rootCov=smoothstep(.11,.83,woodlandRoots);
  const rootHumus=mix(litter.mul(vec3(.43,.49,.39)),litter.mul(vec3(.97,.83,.60)),decomposed);
  const dapple=smoothstep(.075,.28,lum(W)).mul(.33).add(.67);
  tone=mix(tone,fernMoss,mossFringe.mul(.73));
  tone=mix(tone,litter,litterCov.mul(float(.76).add(smoothstep(-.06,.18,leafDetail).mul(.24))));
  tone=mix(tone,rootHumus,rootCov.mul(.91));
  // R24: stronger but bounded localized actual crown contact, not a painted stock circle.
  tone=mix(tone,tone.mul(vec3(.46,.58,.50)),woodlandShade.mul(dapple).mul(.89)).mul(float(1).sub(rootCov.mul(.17)));
 }
 const stoneData=texture(orm,sUV),baseColor=mix(color(new T.Color().setRGB(.065,.088,.084,T.SRGBColorSpace)),tone,valid),soilWeight=bedCore.mul(.55).max(wheelCov).max(earthWeight).max(contactSoil.mul(.67)).max(naturalScuff.mul(naturalGate).mul(.55)).max(woodlandWeight.mul(.62)).max(woodlandRoots.mul(.91)).max(saturatedBank.mul(.74));
 const grassN=texture(grassNorm,P.mul(candidateNaturalCurrentMeadow ? .67 : .36)).xyz,earthN=texture(earthNorm,P.mul(.83)).xyz,interiorN=mix(grassN,earthN,soilWeight);
 const reliefWeight=valid.mul(reserved).mul(bedCore.max(sideCov)).mul(float(1).sub(stoneWeight.max(earthWeight)));
 const shapedN=vec3(clamp(interiorN.x.sub(xSlope.mul(.48).mul(reliefWeight)),0,1),clamp(interiorN.y.sub(zSlope.mul(.48).mul(reliefWeight)),0,1),interiorN.z);
 // Confine virtual relief to admitted unpainted known current grass.
 const pastureRelief=naturalGate.mul(float(1).sub(woodlandRoots.mul(.65))).mul(float(1).sub(saturatedBank.mul(.62)));
 const reliefN=vec3(clamp(shapedN.x.sub(clamp(landSlopeX.mul(.78),-.25,.25).mul(pastureRelief)),0,1),clamp(shapedN.y.sub(clamp(landSlopeZ.mul(.78),-.25,.25).mul(pastureRelief)),0,1),shapedN.z);
 const finalN=mix(reliefN,texture(norm,sUV).xyz,stoneWeight);
 const material=new T.MeshStandardNodeMaterial({name:'VC_CURRENT_RUTTED_MEADOW_PBR_PRIVATE',side:T.DoubleSide});material.colorNode=baseColor;material.roughnessNode=mix(mix(mix(mix(mix(float(.97),mix(float(.94),float(.76),wheelCov),soilWeight),mix(float(.89),mix(float(.76),float(.58),laneWeather),wheelCov),reliefWeight.mul(.72)),stoneData.g,stoneWeight.mul(valid)),naturalRoughness,naturalGate.mul(.75)),mix(float(.98),float(.87),woodlandRoots),woodlandWeight.mul(.72));material.roughnessNode=mix(material.roughnessNode,float(.81),saturatedBank.mul(.65));material.roughnessNode=mix(material.roughnessNode,clamp(float(.93).sub(r20Road.tread.mul(.24)).add(r20Road.grain.mul(.18)),.62,.99),r20Road.coverage.mul(float(1).sub(stoneWeight.max(earthWeight))).mul(.72));material.metalnessNode=stoneData.b.mul(stoneWeight).mul(valid);material.aoNode=mix(float(1),stoneData.r,stoneWeight.mul(valid)).mul(float(1).sub(contactAmount.mul(.40))).mul(float(1).sub(wheelCov.mul(valid).mul(.06))).mul(float(1).sub(rutCov.mul(reliefWeight).mul(.09))).mul(float(1).sub(woodlandShade.mul(.17).add(woodlandRoots.mul(.10))));const normalStrength=clamp(mix(float(.51),float(.90),soilWeight.max(stoneWeight)).mul(valid).add(naturalGate.mul(float(.29).add(naturalPhotoDetail.mul(.22)))),0,.90);material.normalNode=normalMap(finalN,vec2(normalStrength,normalStrength));
 rollback.own("terrain material",()=>material.dispose());
 let lastSession=null,lastSequence=0,lastArt=null,lastFog=null,lastValidated=null,lastUploadArt=null,currentValidated=null;
 const actualRidgeToePastureSource=Object.freeze({schema:"vc-current-r193-native-pasture-toe/1",field:ridgeToePastureField,valid,actualExactCurrentPbrField:true,actualSameNativeCropAuth:true});
 const actualR47ShoreSedimentSource=Object.freeze({schema:'vc-r47-shared-pbr-track-photo/1',sha256:pins.track_photo.sha,bytes:pins.track_photo.bytes,borrowedExistingVerifiedTexture:true,photo:shoreTrack});
 rollback.commit(); return {material,actualRidgeToePastureSource,actualR47ShoreSedimentSource,update(s){
  if(s?.session!==lastSession){lastSession=s?.session;lastSequence=0;active.value=0;lastArt=null;lastFog=null;lastValidated=null;lastUploadArt=null;currentValidated=null;woodland?.clear();contact?.clear();}
  if(s?.sequence<=lastSequence)return {status:'IGNORED_STALE_CURRENT_ART'};
  lastSequence=s?.sequence??0;
  try{
   const currentArt=s.terrain_art_current,t=s.terrain,delta=typeof s.terrain_art_digest==="string"&&Object.isFrozen(currentArt);
   const fog=[t.current_b64,t.explored_b64,t.known_terrain_b64],reuse=delta&&currentArt===lastArt&&lastValidated&&lastFog&&fog.every((x,i)=>x===lastFog[i]);
   const q=reuse?lastValidated:validated(s,candidateTopologyPort);currentValidated=q;if(!reuse)woodland?.clear();
   const topologyReceipt=topologyPort?.update(s)??null;
   lastValidated=delta?q:null;lastArt=delta?currentArt:null;lastFog=delta?fog:null;
   let uploaded=true;if(delta&&currentArt===lastUploadArt){uploaded=false;}else{
    origin.value.set(q.ox,q.oz);extent.value.set(q.w,q.h);upload(design,q.d,q.w,q.h,1);upload(auth,q.a,q.w,q.h,1);upload(road,q.r,q.w,q.h,3);upload(court,q.c,q.w,q.h,3);lastUploadArt=delta?currentArt:null;
   }
   active.value=1;
   return {status:'PRIVATE_LIVE_CURRENT_PBR_TERRAIN',actualR58FourHDGround:{...groundHD.proof,mode:r58HDMode,actualBoundNativeCurrentTSLTextures:true,unchangedNativeMasksAndUVExpressions:true,retainedExactR47ShoreAndCourtMaps:true,scope:"Current terrain material only; explored/fog/water/other art unchanged"},...(topologyReceipt?{actualNativeTopologySourcePort:topologyReceipt}:{}),current:q.counts[0],reserved:q.counts[1],paid:q.counts[2],gate:q.counts[3],unknown_or_noncurrent_zero:q.noncurrent,inherited_source_shader_sha:SOURCE,actualR58ChangedTextureBindings:true,source_shader_sha:SOURCE,actualR3NativeRoadMaterial:{actualR44LimestoneAndWheelClay:{schema:'vc-r44-limestone-cartway/1',actualPhotoBodyWeight:.43,actualPhotoTreadWeight:.23,actualNativeCrownAndMeasuredTread:true,actualSameNativeCurrentReservedMask:true,actualSameExactLicensedPhotoBindings:false,actualNoNewSamplerDrawGeometryOrGameplay:true,actualSameCrossSectionAlpha:true,visualAdmission:false},actualR33NativeMineralCartway:true,actualR33HighContrastExistingNativeTreadAndAggregate:false,actualR33SoftActualAuthorityEdge:true,actualR33NoInventedRoadOrWheelAxis:true,actualR23RoadWashedAggregateAndClayCrown:true,actualR20GravelClayStrata:true,actualR20ExistingLicensedTrackOnly:true,photoGranularity:true,nativeReservedUnusedMarginBlending:true,nativeBedRutVergeWheelOnly:true,preserveNativeAuthorityAndCollision:true,noAddedSampler:true},art_revalidated:!reuse,art_gpu_uploaded:uploaded,crop:[q.ox,q.oz,q.w,q.h],all_hidden_payload_zero:true,visual_admission:false,...(candidateNaturalCurrentMeadow?{actualNaturalCurrentMeadow:{schema:'vc-current-natural-pasture-erosion/1',actualExistingExactPhotoAndPbrNormals:false,actualNoAddedSampler:true,actualExactCurrentNonRoadNonCourtNonContactOnly:true,actualSourceNativeWetFallowPreserved:true,noGeometryOrCollisionOrResourceChanges:true,actualPhotoDetailRefinement:{actualSameLicensedMeadowPhoto:false,actualSourceMidAndFineVariation:true,actualPhotoDerivedFieldEdgeBreakup:true,actualR4LandscapeContrast:true,actualPhotoWeight:.43,actualR38GroveMaterial:{actualProjectedSourceCrownShade:true,actualPhysicalSunDirection:[28,-19],actualTwoSoftCanopyLobesAndCoolRootShade:true,actualNearestCurrentGrassAndNativePaintRetained:true,actualSameLicensedGroundAndForestPhotos:false,actualNoNewTextureSamplerGeometryOrDraw:true,actualRealLightShadowNotClaimed:true},actualR46ConnectedGroundcover:{schema:"vc-r46-connected-groundcover/1",actualExistingLicensedMeadowPhotoSHA:groundHD.pins[0].sha256,actualFourExistingPhotoReadsOnly:true,actualCoherentNativeHabitatRootAndCrownCarpets:true,actualUnchangedNativePaintAndCurrentGate:true,actualNoNewTextureDrawGeometryOrGameplay:true,visualAdmission:false},actualR39SharedHabitat:{actualMetreSpaceFieldSharedWithDecorativeMeadow:true,actualWetWeight:.58,actualFallowWeight:.23,actualWorldWarpedBroadAndMidHabitat:true,actualConnectedRootAndLeafSubstrate:true,actualObliqueSunAspectWithExistingNormalMap:true,actualCurrentOrdinaryUnpaintedOnly:true,actualNoNewTextureSamplerGeometryOrDraw:true},actualR37ValleyTerrain:{actualBroadInterlockedLowlandPhases:[.081,.126],actualNativeWetWeight:.58,actualPhotoBodyWeight:.43,actualSourceExplicitBiasFilteredPhotoNodes:[1.4,2.6,2.6],actualLowPassImageReadsBefore:10,actualLowPassImageReadsAfter:3,actualSixValueNoiseHashesBefore:24,actualSharedTrigonometricPhasesAfter:10,actualAnalyticFieldsOnlyDecorative:true,actualDeepOliveBasinsGoldenCrestsAndSaturatedBanks:true,actualAmplifiedNormalAndSunAspectMaterialOnly:true,actualSourcePhotoNormalsAndNativePaintGateUnchanged:false,actualNoNewGeometrySamplerOrDraw:true,actualPerformanceUnmeasured:true},actualR23InterlockedMutedMeadowDrifts:true,actualR23LicensedPhotoDrivenLeafRootContrast:true,actualR26CoherentBasinAndDryCrestPalette:true,actualR26SamePhotosAndNativePaintGate:false,actualR26MeasuredLivingShoulderBlend:true,actualR25CurvedCrossRidgeMaterialRelief:true,actualR25SunAspectAndWetShelfContrast:true,actualR25NoNativeHeightChange:true,actualR24LayeredActualGroveContact:true,actualR23IrregularForestFloorLitter:true,actualR22AnalyticTurfSlope:true,actualR22RootAndWetBankReliefGuard:true,actualR22NoTerrainDisplacementOrAddedSampler:true,actualR22LessFinePhotoSpeckle:true,actualR21NativeWetFallowDistricts:true,actualR21PhotoTintAndForestLitterContrast:true,actualR21NoNewSamplerOrAuthority:true,actualR20Landscape:{actualNativeGravelClayRoadStrata:true,actualOnlyValidReservedBedAndVerge:true,actualPaintedCourtyardAndGateStillOverlay:true,actualSourceTrackPhotoAndExistingRoadChannelReads:true,actualConnectedSwardPalette:true,actualWetterGreenAndDryGoldHeath:true,actualNoNewSamplerDrawGeometryOrGameplay:true},actualR19Landscape:{actualMeasuredNativeCurrentWaterBank:true,actualBankMaxMetres:2.125,actualProtectedPaintAndFog:true,actualBankColorsAndRoughness:true,actualDeepSkyReflectionAndSiltWater:true,actualBroaderWetDryFieldContrast:true,actualNoNewSamplerOrDraw:true,actualNoGeometryOrCollisionChange:true},actualR17Landscape:{actualWorldScaleConnectedSward:true,actualBroadAnisotropicFieldScales:[.075,.115],actualNativeCartGravelCrownAndCompactWheelRuts:true,actualNativeOnlyRoadRelief:true,actualConnectedRealWoodlandSkirt:true,actualSamePhotoAndNativePaintMasks:false,noNewTextureReads:true,noDisplacement:true},actualR16Landscape:{actualRebalancedGrassAndStraw:true,actualSameNativePaintMasksAndPhotoReads:false},actualR15Landscape:{actualSharedMutedPasturePalette:true,actualWetDryBlendWidths:[.64,.70],actualInterlockedFieldScales:[.143,.40,1.08],actualSourceLuminanceModulatesForestLitter:true,actualRelativeMossTintNoPaintedHalo:true,actualSamePhotoReadsNoiseFieldsGeometryAndAuthority:false},actualR14Landscape:{actualConnectedWetGreenAndGoldenDrySward:true,actualBroadAndIntermediateFieldScales:[.102,.31],actualWarmWoodlandLitterAndCoolMossEdge:true,actualSameFourMeadowReadsAndSixValueNoiseFields:false,actualNoNewTextureOrGeometry:true,actualNativePaintAndFogGatesRetained:true},actualR12Landscape:{actualGreenerMoistSwardsAndWarmDryIslands:true,actualInterlockingMicroRootBanks:true,actualSourcePhotoRetained:false,actualNoAddedSamplerOrVertexDisplacement:true,actualOriginalNativeWetFallowAndPaintGuard:true},actualR10Landscape:{actualPinnedPhotoTactileRootAndStraw:true,actualFineInterlockingSwards:true,actualReducedSolidOchreFields:true,actualMutedRoadRimsAndEarthPhotoDetail:true,actualExistingSixNoiseEvaluationsAndFourMeadowReads:false,actualCurrentMasksRetained:true,actualNoExtraSampler:true,noWorldDisplacement:true},actualR9Landscape:{actualThreeCoherentUplandMaterials:true,actualAmberHeathAndPatchyGrazing:true,actualContrastNativeLimestoneAndClayCartTracks:true,actualShelteredWoodlandLitter:true,actualSixValueNoiseCallsInNaturalMeadow:false,actualNoExtraSampler:true,actualNativeCurrentMasksRetained:true,noWorldDisplacement:true},actualR8Landscape:{actualNativeWeatheredClayRuts:true,actualNativePavingStoneChroma:true,actualPastureRootsAndNap:true,actualWoodlandHumusLeafLitter:true,actualCurrentOnlyMaterialCoverage:true,noAddedSampler:true,noWorldDisplacement:true},actualR7Landscape:{actualThreeCoherentPastureMaterials:true,actualMutedPaleMineralCartCrown:true,actualPairedDarkRutsExistingPaint:true,actualDeeperWoodlandHumus:true,actualPbrMaterialReliefOnly:true,actualExactNativeVisibilityAndCollision:true,noAddedSampler:true},actualR6Landscape:{actualPBRGroundChroma:true,actualPhotoDrivenThatchAndHummocks:true,actualCartRutShoulderBlend:true,actualTerrainAuthorityUnchanged:true,noAddedSampler:true},actualExistingNormalAndRoughnessCurrentOpenMeadowOnly:true,actualNoAddedSampler:true},public:false}}:{})};
  }catch(e){active.value=0;topologyPort?.clear();lastArt=null;lastFog=null;lastValidated=null;lastUploadArt=null;currentValidated=null;woodland?.clear();contact?.clear();return {status:'HOLD_CURRENT_TERRAIN',error:String(e),visual_admission:false}}
 },updateWoodlandFloor(s,woods){return woodland?.update(s,currentValidated,woods)??null;},updateArchitectureContact(s,group,rows){if(!contact)return null;try{return contact.update(s,currentValidated,group,rows)}catch(e){contact.clear();return {status:"HOLD_CURRENT_ARCHITECTURE_CONTACT",error:String(e),public:false}}},dispose(){active.value=0;topologyPort?.clear();woodland?.dispose();contact?.dispose();material.dispose();for(const t of [shoreTrack,design,auth,road,court])t.dispose();for(const v of leases)v.release();disposeHDTextures(groundHD.textures)}};
 }catch(e){rollback.rollback(e);throw e;}
}
