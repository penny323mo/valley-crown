/** Private live current-only actual source terrain material; no static world
 * baked snapshot. Actual additive authority packet required from model.
 * Caller owns existing R181 known terrain mesh/current-vs-explored groups.
 */
import * as T from 'three/webgpu';
import {createArchitectureContactTexture} from './current-architecture-contact-r287.mjs';
import {createCurrentWoodlandFloor} from './current-woodland-mature-grove-floor.mjs';
import {positionWorld,uniform,vec2,vec3,float,texture,step,mix,smoothstep,sin,cos,dot,clamp,color,normalMap,floor,fract,textureLoad,ivec2} from 'three/tsl';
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
const decoded=s=>{const b=atob(s),a=new Uint8Array(b.length);for(let i=0;i<b.length;i++)a[i]=b.charCodeAt(i);return a;};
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
export async function createCurrentTerrainPbr({renderer,assetBase,candidateArchitectureContact=false,candidateNaturalCurrentMeadow=false,candidateSettledPrecinct=false,privateActualWoodlandFloorSource=null}){
 if(renderer.backend?.isWebGPUBackend!==true&&renderer.backend?.isWebGLBackend!==true)throw Error('actual explicit Three backend required');
 const [meadow,track,stone,norm,orm,grassNorm,earthNorm]=await Promise.all(Object.values(pins).map(p=>realTexture(assetBase,p)));
 if(typeof candidateNaturalCurrentMeadow!=="boolean")throw Error("HOLD explicit natural current meadow candidate");
 if(candidateNaturalCurrentMeadow&&renderer.backend?.isWebGPUBackend!==true)throw Error("HOLD actual private WebGPU natural current meadow");
 if(typeof candidateArchitectureContact!=="boolean")throw Error("HOLD explicit contact candidate");
 if(typeof candidateSettledPrecinct!=='boolean'||candidateSettledPrecinct&&(!candidateArchitectureContact||!candidateNaturalCurrentMeadow||renderer.backend?.isWebGPUBackend!==true))throw Error('HOLD explicit private settlement precinct');const contact=candidateArchitectureContact?createArchitectureContactTexture({renderer,candidateSettledPrecinct}):null;
 const woodland=privateActualWoodlandFloorSource?await createCurrentWoodlandFloor({renderer,photoBase:privateActualWoodlandFloorSource.base}):null;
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
 const midUv=rot.mul(.16).add(vec2(.19,.41)),macroUv=q.mul(.036).add(vec2(.37,.64));
 // Spatial low-pass of the same licensed meadow source, at two materially
 // different world scales. Broad grass fields must read at the RTS camera,
 // not resolve as a high-frequency mottled photo carpet.
 const ph=texture(meadow,midUv.add(vec2(.041,.027))).rgb.add(texture(meadow,midUv.sub(vec2(.041,.027))).rgb).mul(.5);
 const broad=texture(meadow,macroUv.add(vec2(.075,.041))).rgb
    .add(texture(meadow,macroUv.add(vec2(-.061,.079))).rgb)
    .add(texture(meadow,macroUv.add(vec2(.047,-.073))).rgb)
    .add(texture(meadow,macroUv.add(vec2(-.086,-.052))).rgb).mul(.25);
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
 const roadBroad=texture(track,roadBroadUv.add(vec2(.071,.034))).rgb
    .add(texture(track,roadBroadUv.add(vec2(-.063,.076))).rgb)
    .add(texture(track,roadBroadUv.add(vec2(.052,-.078))).rgb)
    .add(texture(track,roadBroadUv.add(vec2(-.083,-.048))).rgb).mul(.25);
 const roadLum=dot(roadBroad,vec3(.25,.65,.10));
 const ochre=color(new T.Color().setRGB(.49,.399,.286,T.SRGBColorSpace));
 const pale=color(new T.Color().setRGB(.574,.491,.365,T.SRGBColorSpace));
 const packed=color(new T.Color().setRGB(.317,.264,.196,T.SRGBColorSpace));
 const broadDust=smoothstep(.105,.32,roadLum);
 const fineGrit=clamp(trackLum.sub(roadLum).mul(.58),-.055,.055);
 const roadSurface=mix(ochre,pale,broadDust.mul(.62));
 const photoBody=mix(roadBroad,phTrack,.18).mul(vec3(.75,.70,.61));
 const wornCenter=mix(roadSurface,photoBody,.22).mul(float(1).add(fineGrit));
 const rutCov=smoothstep(.12,.77,rut).mul(bedCore.max(rut.mul(.70)));
 const rimCov=clamp(rutCov.sub(wheelCov.mul(.67)),0,1);
 // Raised dusty bed and lighter compacted rut shoulder framing genuinely
 // authored dark wheel recesses; no procedural parallel lane invention.
 const rutSoil=mix(packed,roadBroad.mul(vec3(.58,.53,.46)),.22);
 const dustyRim=mix(wornCenter,pale,.32);
 const wheelSoil=mix(rutSoil,wornCenter,.16);
 // R2: preserve the actual paired rut structure but recover the original
 // licensed earth granularity. The fine and mid bands are existing photo
 // samples; the edge varies only inside the native reserved channels.
 const vergeGrain=smoothstep(.08,.37,shoulderLum).mul(.54)
    .add(smoothstep(.10,.36,roadLum).mul(.46));
 const raggedness=smoothstep(.10,.37,shoulderLum.mul(.72).add(trackLum.mul(.28)));
 const edgeBand=bedCore.mul(float(1).sub(bedCore)).mul(4);
 const scuffedBed=bedCore.mul(float(1).sub(edgeBand.mul(float(1).sub(raggedness)).mul(.36)));
 const turfEdge=sideCov.mul(float(.25).add(vergeGrain.mul(.66))).mul(float(1).sub(scuffedBed.mul(.72)));
 let tone=mix(field,mix(field,wornCenter,.64),turfEdge);
 tone=mix(tone,wornCenter,scuffedBed.mul(.94));tone=mix(tone,dustyRim,rimCov.mul(float(.39).add(raggedness.mul(.22))));
 tone=mix(tone,wheelSoil,wheelCov.mul(.87));
 // Reintroduce 30% of the exact original road color pipeline, not a new
 // repeating noise field. The original field is the same in both arms.
 let sourceTexture=mix(field,mix(field,dirt,.47),sideCov.mul(.58));
 sourceTexture=mix(sourceTexture,worn,bedCore.mul(.86));
 sourceTexture=mix(sourceTexture,worn.mul(vec3(.69,.71,.65)),wheelCov.mul(.90));
 tone=mix(tone,sourceTexture,reserved.mul(.30));
 // Local gravel clumps retain stronger contrast at normal camera distance;
 // taper to exactly zero at the native support edge. No extra texture reads.
 const aggregate=clamp(trackLum.sub(roadLum).mul(.92).add(shoulderLum.sub(trackLum).mul(.48)),-.16,.16);
 const gravelCov=bedCore.max(sideCov.mul(.52)).mul(reserved).mul(float(1).sub(wheelCov.mul(.38)));
 tone=tone.mul(float(1).add(aggregate.mul(gravelCov)));
 // Finite difference of the exact native road profile, metre-scaled to
 // original 3x subcell samples. Neighbour current/fog guards suppress
 // derivatives across unknown cells. This is surface relief only, not
 // collision/terrain mesh displacement or route widening.
 const roadHeight=(r,res)=>r.r.mul(.040).add(r.b.mul(.012)).sub(r.g.mul(.029)).sub(r.a.mul(.036)).mul(res);
 const h0=roadHeight(R,reserved),dUV=float(1/(N*3));
 const sampleHeight=u=>{
  const k=u.mul(N),m=texture(auth,u),ok=step(.5,m.r)
   .mul(step(0,k.x)).mul(step(k.x,extent.x.sub(.0001))).mul(step(0,k.y)).mul(step(k.y,extent.y.sub(.0001)));
  return mix(h0,roadHeight(texture(road,u),step(.5,m.g)),ok);
 };
 const xSlope=sampleHeight(uv.add(vec2(dUV,0))).sub(sampleHeight(uv.sub(vec2(dUV,0)))).mul(3/(2*.85));
 const zSlope=sampleHeight(uv.add(vec2(0,dUV))).sub(sampleHeight(uv.sub(vec2(0,dUV)))).mul(3/(2*.85));
 const paid=step(.5,A.b),gate=step(.5,A.a),stoneCoverage=C.r.mul(paid).max(C.a.mul(gate)),earthCoverage=C.g.mul(paid).max(C.b.mul(gate));
 const stoneWeight=smoothstep(.06,.86,stoneCoverage),earthWeight=smoothstep(.06,.86,earthCoverage),sUV=P.div(2.4),scan=texture(stone,sUV).rgb;
 tone=mix(tone,dirt,earthWeight.mul(.82));tone=mix(tone,scan,stoneWeight.mul(.88));
 const contactSample=contact?texture(contact.texture,uv):null;const contactAmount=contactSample?contactSample.r.mul(valid):float(0);
 // Ground immediately beside actual admitted wall/foundation triangles
 // wears to earth rather than floating as a dark stamp. This is only the
 // existing .47m contact raster: no expansion of native reserved/court
 // masks, no new alpha/object, no hidden geometry. Keep stone and wheel
 // surfaces intact; only grass inside that existing contact signal blends.
 const contactSoil=smoothstep(.14,.81,contactAmount).mul(float(1).sub(stoneWeight.max(bedCore.max(earthWeight))));
 tone=mix(tone,worn.mul(vec3(.84,.83,.76)),contactSoil.mul(.64));
 tone=tone.mul(float(1).sub(contactAmount.mul(.11)));
 let naturalScuff=float(0),naturalGate=float(0),naturalPhotoDetail=float(0),naturalRoughness=float(.97),ridgeToePastureField=field;
 if(candidateNaturalCurrentMeadow){
  // Nonperiodic, world-metre irregular pasture materials. Large coherent
  // 4–10m moisture and coarse grass patches plus smaller erosion scuffs;
  // original meadow/earth photos and ground normals supply actual texture.
  // No new sampler; no zoning, geometry, collision, resource or route.
  const h=p=>fract(sin(dot(p,vec2(127.1,311.7))).mul(43758.5453123));
  const n=p=>{const i=floor(p),f=fract(p),u=f.mul(f).mul(vec2(3).sub(f.mul(2)));return mix(mix(h(i),h(i.add(vec2(1,0))),u.x),mix(h(i.add(vec2(0,1))),h(i.add(vec2(1,1))),u.x),u.y);};
  const warp=vec2(n(q.mul(.067).add(vec2(7.2,3.1))),n(q.mul(.069).add(vec2(2.3,15.7)))).sub(.5).mul(3.0);
  const w=q.add(warp),broadWet=n(w.mul(.118).add(vec2(8.9,1.7))),midWet=n(w.mul(.275).add(vec2(3.3,9.1))),smallWet=n(w.mul(.54).add(vec2(13.7,8.2)));
  const moisture=clamp(broadWet.mul(.58).add(midWet.mul(.29)).add(smallWet.mul(.13)).add(D.b.mul(.32)).sub(D.a.mul(.26)),0,1);
  // The same licensed meadow photograph at broad, middle and fine
  // world scales introduces irregular grass/soil islands at the actual
  // field interface; avoid smooth airbrush-like boundaries, no new masks.
  const photoMid=texture(meadow,rot.mul(.23).add(warp.mul(.033))).rgb,photoBroad=texture(meadow,q.mul(.077).add(warp.mul(.026))).rgb;
  const photoClump=texture(meadow,q.mul(.39).add(warp.mul(.020))).rgb,photoFine=texture(meadow,rot.mul(.71).add(warp.mul(.014))).rgb;
  const greenLum=c=>dot(c,vec3(.23,.68,.09));
  const clumpDetail=clamp(greenLum(photoClump).sub(greenLum(photoBroad)).mul(2.3),-.24,.24),fineDetail=clamp(greenLum(photoFine).sub(greenLum(photoClump)).mul(2.1),-.23,.23);
  const photoEdge=clumpDetail.mul(.36).add(fineDetail.mul(.22));
  const dryPatch=smoothstep(.30,.78,float(1).sub(moisture).mul(.62).add(n(w.mul(.24).add(vec2(20.3,13.4))).mul(.32)).add(D.a.mul(.28)).add(photoEdge));
  const lushPatch=smoothstep(.37,.82,moisture.sub(photoEdge.mul(.65))).mul(float(1).sub(dryPatch.mul(.62)));
  const darkGrass=color(new T.Color().setRGB(.232,.366,.214,T.SRGBColorSpace)),springGrass=color(new T.Color().setRGB(.355,.468,.256,T.SRGBColorSpace)),sunGrass=color(new T.Color().setRGB(.526,.514,.325,T.SRGBColorSpace));
  let pasture=mix(mix(springGrass,darkGrass,lushPatch.mul(.91)),sunGrass,dryPatch.mul(.92));
  // Genuine photographic chroma/texture, warped repeats instead of tiled
  // strips. Soil patches are compact irregular material scuffs, not rails.
  // Preserve the original broad moisture composition while recovering
  // the exact photograph's irregular mid/detail contrast and fine grain.
  const photoHue=mix(mix(photoMid,photoBroad,.52),photoClump,.27).mul(vec3(.58,.81,.55));
  pasture=mix(pasture,photoHue,.22); // exact prior R1 broad photo weight; retain R2 photo-derived mid/fine material
  const grain=clamp(greenLum(photoMid).sub(.22).mul(1.3),-.18,.20);
  naturalPhotoDetail=clamp(clumpDetail.mul(.62).add(fineDetail.mul(.48)),-.24,.24);
  pasture=pasture.mul(float(1).add(grain.mul(.35)).add(clumpDetail.mul(.52)).add(fineDetail.mul(.35)));
  const scuffCluster=n(w.mul(.52).add(vec2(14.2,6.1))),scuffBreak=n(w.mul(1.12).add(vec2(2.6,27.1)));
  naturalScuff=smoothstep(.50,.86,dryPatch.mul(.59).add(scuffCluster.mul(.41)).add(clumpDetail.mul(.20))).mul(smoothstep(.28,.79,scuffBreak.add(fineDetail.mul(.32)))).mul(float(.56).add(D.a.mul(.27))).mul(.72);
  const exposedSoil=mix(color(new T.Color().setRGB(.482,.416,.282,T.SRGBColorSpace)),phTrack.mul(vec3(.78,.72,.58)),.42);
  pasture=mix(pasture,exposedSoil,naturalScuff);
  // Only exact known/current open non-reserved, non-paid, non-gate
  // ground. Actual road/yard/court/architecture contact remains identical.
  naturalGate=valid.mul(float(1).sub(reserved.max(paid).max(gate))).mul(float(1).sub(step(.000001,contactAmount)));
  tone=mix(tone,pasture,naturalGate.mul(.93));
  ridgeToePastureField=mix(field,pasture,naturalGate.mul(.93));
  naturalRoughness=clamp(float(.96).sub(naturalScuff.mul(.12)).add(naturalPhotoDetail.mul(.12)),.82,.992);
 }
 const woodlandWeight=woodland?texture(woodland.coverage,uv).r.mul(textureLoad(woodland.coverage,ivec2(clamp(uv.mul(336),0,335)),0).a).mul(valid).mul(float(1).sub(reserved.max(paid).max(gate))).mul(float(1).sub(step(.000001,contactAmount))):float(0);
 if(woodland){
  const W=texture(woodland.photo,P.div(3.2)).rgb,WB=texture(woodland.photo,rot.div(5.7).add(vec2(.31,.63))).rgb;
  const humus=mix(mix(W,WB,.28),ridgeToePastureField,.12);
  tone=mix(tone,humus,woodlandWeight.mul(.92));
 }
 let precinctGround=float(0),precinctGrit=float(0),precinctStoneN=null,precinctRoughness=float(.92),precinctAO=float(1);
 if(candidateSettledPrecinct){
  // Existing photo material only. Broad wear is real source contact and
  // native occupied footprint, never a new road or collision footprint.
  // The exact reserved/current/paid/gate channels mask every addition.
  const openGate=valid.mul(float(1).sub(reserved.max(paid).max(gate))).mul(float(1).sub(step(.000001,woodlandWeight)));
  const broadContact=contactSample.g.mul(openGate),nativeFoot=contactSample.b.mul(openGate);
  const soilBlend=smoothstep(.04,.85,broadContact).mul(.80).max(nativeFoot.mul(.39));
  const gravelUv=q.mul(.87).add(vec2(.17,.69)),gravel=texture(stone,gravelUv).rgb,gritNorm=texture(norm,gravelUv).xyz;
  const grain=smoothstep(.13,.53,dot(gravel,vec3(.25,.65,.10)).mul(.65).add(shoulderLum.mul(.35)));
  const compacted=mix(wornCenter.mul(vec3(.82,.79,.73)),dirt.mul(vec3(1.02,.96,.84)),grain);
  // Weathered compacted soil and scattered native source stone around
  // actual wall bases; irregularity derives from licensed photo, not
  // a fake paved polygon or painted road on grass.
  const packedStone=mix(compacted,gravel.mul(vec3(.78,.77,.70)),grain.mul(.44).mul(nativeFoot.max(broadContact.mul(.56))));
  tone=mix(tone,packedStone,soilBlend);
  precinctGround=soilBlend;precinctAO=float(1).sub(broadContact.mul(.16)).sub(contactAmount.mul(.08));
  // Natural worn cart road: small exposed material aggregate only
  // inside existing exact native bed/rut/verge support, never widen.
  const rim=bedCore.mul(float(1).sub(bedCore)).mul(4).max(rimCov).max(sideCov.mul(.64));
  precinctGrit=valid.mul(reserved).mul(rim).mul(float(1).sub(wheelCov.mul(.74))).mul(grain).mul(.44).mul(float(1).sub(stoneWeight.max(earthWeight)));
  tone=mix(tone,gravel.mul(vec3(.83,.76,.65)),precinctGrit);
  precinctStoneN=gritNorm;precinctRoughness=clamp(float(.94).sub(grain.mul(.13)),.78,.96);
 }
 const stoneData=texture(orm,sUV),baseColor=mix(color(new T.Color().setRGB(.065,.088,.084,T.SRGBColorSpace)),tone,valid),soilWeight=bedCore.mul(.55).max(wheelCov).max(earthWeight).max(contactSoil.mul(.67)).max(naturalScuff.mul(naturalGate).mul(.55)).max(woodlandWeight.mul(.82)).max(precinctGround.mul(.82));
 const grassN=texture(grassNorm,P.mul(.36)).xyz,earthN=texture(earthNorm,P.mul(.83)).xyz,interiorN=mix(grassN,earthN,soilWeight);
 const reliefWeight=valid.mul(reserved).mul(bedCore.max(sideCov)).mul(float(1).sub(stoneWeight.max(earthWeight)));
 const shapedN=vec3(clamp(interiorN.x.sub(xSlope.mul(.48).mul(reliefWeight)),0,1),clamp(interiorN.y.sub(zSlope.mul(.48).mul(reliefWeight)),0,1),interiorN.z);
 const finalN=mix(candidateSettledPrecinct?mix(shapedN,precinctStoneN,precinctGrit.mul(.55).max(precinctGround.mul(.16))):shapedN,texture(norm,sUV).xyz,stoneWeight);
 const material=new T.MeshStandardNodeMaterial({name:'VC_CURRENT_RUTTED_MEADOW_PBR_PRIVATE',side:T.DoubleSide});material.colorNode=baseColor;material.roughnessNode=mix(mix(mix(mix(float(.97),mix(float(.94),float(.76),wheelCov),soilWeight),mix(float(.88),float(.74),wheelCov),reliefWeight.mul(.72)),stoneData.g,stoneWeight.mul(valid)),naturalRoughness,naturalGate.mul(.75));if(candidateSettledPrecinct)material.roughnessNode=mix(material.roughnessNode,precinctRoughness,precinctGround.max(precinctGrit).mul(.82));material.metalnessNode=stoneData.b.mul(stoneWeight).mul(valid);material.aoNode=mix(float(1),stoneData.r,stoneWeight.mul(valid)).mul(float(1).sub(contactAmount.mul(.40))).mul(float(1).sub(wheelCov.mul(valid).mul(.06))).mul(float(1).sub(rutCov.mul(reliefWeight).mul(.09))).mul(precinctAO);const normalStrength=clamp(mix(float(.46),float(.90),soilWeight.max(stoneWeight)).mul(valid).add(naturalGate.mul(float(.13).add(naturalPhotoDetail.mul(.14)))),0,.90);material.normalNode=normalMap(finalN,vec2(normalStrength,normalStrength));
 let lastSession=null,lastSequence=0,lastArt=null,lastFog=null,lastValidated=null,lastUploadArt=null,currentValidated=null;
 const actualRidgeToePastureSource=Object.freeze({schema:"vc-current-r193-native-pasture-toe/1",field:ridgeToePastureField,valid,actualExactCurrentPbrField:true,actualSameNativeCropAuth:true});
 return {material,actualRidgeToePastureSource,update(s){
  if(s?.session!==lastSession){lastSession=s?.session;lastSequence=0;active.value=0;lastArt=null;lastFog=null;lastValidated=null;lastUploadArt=null;currentValidated=null;contact?.clear();}
  if(s?.sequence<=lastSequence)return {status:'IGNORED_STALE_CURRENT_ART'};
  lastSequence=s?.sequence??0;woodland?.clear();
  try{
   const currentArt=s.terrain_art_current,t=s.terrain,delta=typeof s.terrain_art_digest==="string"&&Object.isFrozen(currentArt);
   const fog=[t.current_b64,t.explored_b64,t.known_terrain_b64],reuse=delta&&currentArt===lastArt&&lastValidated&&lastFog&&fog.every((x,i)=>x===lastFog[i]);
   const q=reuse?lastValidated:validated(s);currentValidated=q;
   lastValidated=delta?q:null;lastArt=delta?currentArt:null;lastFog=delta?fog:null;
   let uploaded=true;if(delta&&currentArt===lastUploadArt){uploaded=false;}else{
    origin.value.set(q.ox,q.oz);extent.value.set(q.w,q.h);upload(design,q.d,q.w,q.h,1);upload(auth,q.a,q.w,q.h,1);upload(road,q.r,q.w,q.h,3);upload(court,q.c,q.w,q.h,3);lastUploadArt=delta?currentArt:null;
   }
   active.value=1;
   return {status:'PRIVATE_LIVE_CURRENT_PBR_TERRAIN',current:q.counts[0],reserved:q.counts[1],paid:q.counts[2],gate:q.counts[3],unknown_or_noncurrent_zero:q.noncurrent,source_shader_sha:SOURCE,art_revalidated:!reuse,art_gpu_uploaded:uploaded,crop:[q.ox,q.oz,q.w,q.h],all_hidden_payload_zero:true,visual_admission:false,...(candidateSettledPrecinct?{actualSettledPrecinctMaterial:{actualOnlyCurrentNativeGroundAndExistingRoad:true,actualRealNearSourceGroundContact:true,actualExistingStoneEarthMeadowPhotosAndNormals:true,actualNoNewSamplerBinding:true,actualNoGeometryOrCollisionOrResourceChanges:true,actualNoNewRoadOrYardAuthority:true,public:false}}:{}),...(candidateNaturalCurrentMeadow?{actualNaturalCurrentMeadow:{schema:'vc-current-natural-pasture-erosion/1',actualExistingExactPhotoAndPbrNormals:true,actualNoAddedSampler:true,actualExactCurrentNonRoadNonCourtNonContactOnly:true,actualSourceNativeWetFallowPreserved:true,noGeometryOrCollisionOrResourceChanges:true,actualPhotoDetailRefinement:{actualSameLicensedMeadowPhoto:true,actualSourceMidAndFineVariation:true,actualPhotoDerivedFieldEdgeBreakup:true,actualOriginalR1BroadPhotoWeightRestored:true,actualExistingNormalAndRoughnessCurrentOpenMeadowOnly:true,actualNoAddedSampler:true},public:false}}:{})};
  }catch(e){active.value=0;lastArt=null;lastFog=null;lastValidated=null;lastUploadArt=null;currentValidated=null;contact?.clear();return {status:'HOLD_CURRENT_TERRAIN',error:String(e),visual_admission:false}}
 },updateWoodlandFloor(s,woods){return woodland?.update(s,currentValidated,woods)??null;},updateArchitectureContact(s,group,rows){if(!contact)return null;try{return contact.update(s,currentValidated,group,rows)}catch(e){contact.clear();return {status:"HOLD_CURRENT_ARCHITECTURE_CONTACT",error:String(e),public:false}}},dispose(){active.value=0;woodland?.dispose();contact?.dispose();material.dispose();for(const t of [meadow,track,stone,norm,orm,grassNorm,earthNorm,design,auth,road,court])t.dispose()}};
}
