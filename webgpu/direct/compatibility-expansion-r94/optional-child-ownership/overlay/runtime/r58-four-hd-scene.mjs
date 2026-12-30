import {createCurrentCourtTexturePool} from "./r94-private-art-ownership.mjs";
import {currentRoleRows,preflightOpening,PRIVATE_RESEARCH_CAPS} from "./r90-optional-resource-budget.mjs";
import {makeStartupRollback,sequentialOwned,disposeBitmapTexture,disposeOptionalContext} from "./r93-startup-lifetime.mjs";
import {attestActualLeaseFrame} from './r65-frame-attest.mjs';
import {isAdmittedSpacingFrame,isSpacingRendererHostAdmitted} from "./r83-startup-admission.mjs";
import {validateMountedPoseRows,PROFILE as CURRENT_MOUNT_PROFILE} from "./current-mounted-arm-source-authority.mjs";
import {currentArmourRoleRows,authorizeCurrentArmour,validateCurrentArmourScope} from './current-live-armour-authority.mjs';
import {loadCurrentCompletedStorehouse} from './compatibility-r12-storehouse-parallel.mjs';
import {actualFlagFamilyCatalog,actualCurrentFlagPresentation} from "./current-flag-family.mjs";
import {createActualLiveAshPilot} from "./actual-live-ash-pilot.mjs";
import {createCurrentOutpostStockPilot} from "./current-outpost-stock-pilot.mjs";
import {createNativeConstructionSourceArt} from './compatibility-r12-stage-parallel.mjs';
import {createNativeConstructionStageArt} from './current-native-construction-stage.mjs';
/** Reusable role/catalog-based live Three WebGPU presentation.
 * No captured world scene, no hidden source data, no fake units or gameplay.
 * Current source assets and real assembled role exports must pass actual
 * independent catalog admission first. Godot simulation remains authoritative.
 */
import * as T from "three/webgpu";
import {raycastCurrentIron} from "./compatibility-direct-iron-r43.mjs";
import {createNativeDutySelectionBatches as createActualSelectionBatches} from "./compatibility-native-selection-duty-r37.mjs";
import {prepareR35Body,resetR35Body,observeR35Body,advanceR35Body,confirmR35Body,createR35CargoSupport} from "./compatibility-native-worker-cargo-motion-r35.mjs";
import {restoreNativePose,commitNativePose,advanceNativePose,resetNativePose,confirmNativePoseFrame} from "./compatibility-native-motion-r13.mjs";
import {fieldAtelier,disposeFieldAtelier,applyR23CivilianWardrobe} from "./compatibility-role-livery-r31.mjs";
import {applyR26NaturalWardrobe,disposeR26NaturalWardrobe} from "./compatibility-native-workwardrobe-r34.mjs";
import {createR25ActorContact} from "./compatibility-actor-contact-r32.mjs";
import {dressR24Weapon,disposeR24Weapon} from "./compatibility-r24-native-weapons.mjs";
import {dressArcherCoif,disposeArcherCoif} from "./compatibility-archer-coif-r16.mjs";
import {dressR17FieldGear,disposeR17FieldGear} from "./compatibility-field-gear-r17.mjs";
import {dressR18Helm,disposeR18Helm} from "./compatibility-infantry-helms-r18.mjs";
import {dressR19Quiver,disposeR19Quiver} from "./compatibility-archer-quiver-r19.mjs";
import {dressR20NativeWorkwear,disposeR20NativeWorkwear} from "./compatibility-native-worker-workwear-r20.mjs";
import {dressR21FieldKit,disposeR21FieldKit} from "./compatibility-native-field-kit-r21.mjs";
import {dressR22WorkerKit,disposeR22WorkerKit} from "./compatibility-native-worker-kit-r22.mjs";
const r9AtelierPins=Object.freeze({"actor:worker:0":"0d25c89517bcfdf80aeb561b5a64a3a3f31cc3e4480d4cb2c474cf9d4ed0a7c7","actor:worker:1":"bf2948299c0248160a45cddf0e5e4ef70170e5b8cceda262a321cd9cc6c91f66","actor:spear:0":"10dcae42c6db954836e04a70c06eaee579ff099d918fb42ed0cfa629f2eeb293","actor:spear:1":"738b6ca113d568d7e7212f382b0fc00dbc575e3ec280445aaaa2de65c91954b1","actor:bow:0":"4d73e8ddb4518c1b74ee39f389bd2481ddc43eb5bbe4c907a6bfa88998353075","actor:bow:1":"886e9369c5a5adc71f3098fad2f17ad78218d3469c3707e4e7177b10f41c941f"});
import {actualEquipmentArt,disposeActualEquipmentArt} from "./compatibility-role-equipment-r8.mjs";
import {matureRoleSurfaces,disposeMatureRoleSurfaces} from "./compatibility-unit-materials-r14.mjs";
import {createR20GroundCache} from "./compatibility-r42-native-ground-cache.mjs";
import {createR21ShoreUpdater} from "./compatibility-r21-sparse-shore.mjs";
import {createR22StaticBounds,createR22ActorRetirement,createR22PinnedAssetReader} from "./compatibility-r22-live-resource-ownership.mjs";
import {createR23OriginalRoleOwnership} from "./compatibility-r23-original-role-ownership.mjs";
import {loadPublicSafeMountedSources,createPublicSafeMountedActor} from "./current-public-safe-mounted-role.mjs";
import {loadActualCurrentStable,mountCurrentStable,verifyCurrentStableFit} from "./current-paid-stable-source.mjs";
import {createR47StableLane} from "./compatibility-paid-stable-r47.mjs";
import {createCurrentBarracksPilot} from "./compatibility-r38-garrison-pilot.mjs";
import {createCurrentNonwoodStockPilot} from './compatibility-r33-sat-resource-pilot.mjs';
import {createTevySettlementPilot} from "./r58-four-hd-settlement.mjs";
import {classifyCurrentWardenMarket} from "./current-warden-market-authority.mjs";
import {createCurrentTerrainPbr} from "./current-terrain-pbr.mjs";
import {createCurrentTerrainPbr as createR193Terrain} from "./r58-four-hd-terrain.mjs";
import {createR12CurrentWaterMaterial} from "./compatibility-native-water-r39.mjs";
import {createR47CurrentWaterMaterial,validR47SedimentSource,R47_WATER_SCHEMA} from "./compatibility-water-material-r47.mjs";
import {createR47WaterEvidence,hasR47NativeCurrentWater} from "./compatibility-water-evidence-r47.mjs";
import {createCurrentFogVeil} from "./compatibility-r26-atmosphere-incremental.mjs";
import {createCurrentTufts} from "./compatibility-ecological-verges-r46.mjs";
import {createCurrentWoodsPilot} from "./compatibility-r34-woodland-cached.mjs";
import {createActualLiveNativeRidge} from "./current-native-ridge-live.mjs";
import {createExploredTerrainMemoryMaterials} from "./current-explored-terrain-memory.mjs";
import {createLiveDirectedDaylight} from "./compatibility-daylight-r40.mjs";
import {softwareGraphicsProfile,actualGraphicsReceipt} from "./compatibility-software-quality-r28b.mjs";
import {createMeasuredRasterBudget} from "./compatibility-measured-raster-r43.mjs";
import {createR29SoftwareFrameGate} from "./compatibility-software-frame-gate-r30.mjs";
import {GLTFLoader} from "three/addons/loaders/GLTFLoader.js";
import {createR38GroundViewSubset} from "./compatibility-r38-ground-view-subset.mjs";
import {createR37WoodlandViewCull} from "./compatibility-r37-woodland-view-cull.mjs";
import {createR36CurrentVegetationCull} from "./compatibility-r36-current-vegetation-cull.mjs";
import {runR18SourcePipeline,shareExactStaticFlag,cloneExactStaticFlag} from "./compatibility-r18-source-pipeline.mjs";
import {createR19RoleImageCache,runR19RoleQueue} from "./compatibility-r19-role-image-pipeline.mjs";
import {clone as cloneSkeleton} from "three/addons/utils/SkeletonUtils.js";
import {attribute,positionLocal,float,step,mix,smoothstep,sin,cos,fwidth} from "three/tsl";
const digest=async b=>Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256",b)),v=>v.toString(16).padStart(2,"0")).join("");
const r22PinnedAssetReader=createR22PinnedAssetReader({fetcher:(u,o)=>fetch(u,o),digest,getOrigin:()=>location.origin});
async function pinned(base,row){return r22PinnedAssetReader.read(base,row);}
function camera(cam,v){
 const [x,y,w,h]=v.logical_rect,ratio=w/h,height=v.keep_aspect===1?v.orthographic_size:v.orthographic_size/ratio;
 cam.left=-height*ratio/2;cam.right=height*ratio/2;cam.top=height/2;cam.bottom=-height/2;cam.near=v.near;cam.far=v.far;
 cam.matrix.fromArray([...v.basis[0],0,...v.basis[1],0,...v.basis[2],0,...v.position,1]);cam.matrixWorldNeedsUpdate=true;cam.updateProjectionMatrix();cam.updateMatrixWorld(true);
}
function visible(s,c){const [x,z]=c,t=s.terrain,r=t.radius;if(t.hex||Math.max(Math.abs(x),Math.abs(z))>=r)return false;const i=(z+r)*t.width+x+r;return t.current[i]>0&&t.explored[i]>0&&[1,2,3].includes(t.known[i]);}
function exactCurrentWoodlandProjection(s,woodsArt,small=false){
 const rows=s.stock_art_current?.rows;
 if(!Array.isArray(rows)||woodsArt?.status!=="PRIVATE_CURRENT_WOODS"||woodsArt.held.length||woodsArt.canopyBudgetFallback?.length)return {valid:false,reason:"actual woodland authority or source coverage HOLD"};
 const v=s.view,[,,w,h]=v.logical_rect,aspect=w/h,height=v.keep_aspect===1?v.orthographic_size:v.orthographic_size/aspect,expected=[],culled=[],seen=new Set();
 for(const row of rows){const native=s.stocks.find(a=>a.id===row.id);if(!Number.isSafeInteger(row.id)||seen.has(row.id)||row.kind!==1||row.left<=0||!native||native.kind!==1||native.left!==row.left||native.owner!==row.owner||JSON.stringify(native.cell)!==JSON.stringify(row.cell)||JSON.stringify(native.world)!==JSON.stringify(row.world)||!Array.isArray(row.cells)||!row.cells.length||new Set(row.cells.map(q=>q.join(","))).size!==row.cells.length||!row.cells.every(c=>visible(s,c)))return {valid:false,reason:"actual current finite woodland identity/mask"};seen.add(row.id);
  const d=row.world.map((a,i)=>a-v.position[i]),dot=b=>b.reduce((n,x,i)=>n+x*d[i],0);if(Math.abs(dot(v.basis[0]))<=height*aspect/2+5&&Math.abs(dot(v.basis[1]))<=height/2+5)expected.push(row);else culled.push(row);
 }
 const actual=woodsArt.rendered,expectedIds=expected.map(x=>x.id).sort((a,b)=>a-b),actualIds=actual.map(x=>x.stock).sort((a,b)=>a-b);
 const valid=JSON.stringify(expectedIds)===JSON.stringify(actualIds)&&woodsArt.outOfView===culled.length&&actual.every(r=>{const q=expected.find(x=>x.id===r.stock);return q&&r.id==="stock:"+q.id&&r.wood_left===q.left&&r.cells===q.cells.length&&r.all_source_geometry_inside_actual_mask&&(r.cells===25&&r.trees.length===5||small&&r.cells===9&&r.trees.length===3&&r.actualSmallCurrentGrove===true);});
 return {valid,actual_near_source_ids:expectedIds,actual_rendered_ids:actualIds,actual_offcamera_culled_source_ids:culled.map(x=>x.id).sort((a,b)=>a-b),actual_source_count:rows.length,no_forced_grove:true,actual_unchanged_native_stock_identity:true};
}
function currentScope(s){return s?.active&&isAdmittedSpacingFrame(s)&&s.seat===0&&!s.terrain.hex&&s.terrain.radius===128&&s.terrain.width===257&&Math.abs(s.terrain.cell_m-.85)<1e-6;}
function cameraVisible(v,p){
 const [x,y,w,h]=v.logical_rect,d=p.map((z,i)=>z-v.position[i]),dot=a=>a.reduce((n,b,i)=>n+b*d[i],0);
 const ratio=w/h,height=v.keep_aspect===1?v.orthographic_size:v.orthographic_size/ratio;
 return Math.abs(dot(v.basis[0]))<=height*ratio/2+2&&Math.abs(dot(v.basis[1]))<=height/2+2;
}
function chooseClip(a,previous,clips,dt){
 // Exact current native presentation clip telemetry preferred. Existing R180
 // public packet lacks it: movement/cargo/known own mode are *derived visual
 // hints only*. Never infer hidden enemy modes, attack or gather target.
 const actual=a.visual?.clip;if(actual&&clips.has(actual))return {name:actual,phase:a.visual.phase??null,exact:true};
 const worker=a.kind==="worker",moving=previous&&Math.hypot(...a.world.map((v,i)=>v-previous[i]))>1e-4;
 let name;
 if(worker){
  if(a.mode==="build"||a.mode==="repair")name=a.mode;
  else if(moving)name=a.has_cargo?"carry_walk":"Walk";
  else name="Idle";
 }else name=moving?"walk":"idle";
 return {name:clips.has(name)?name:null,phase:null,exact:false};
}
// Original woven textile art, shared only by the four pinned role templates.
let factionTextile=null;
function wovenFactionTexture(){
 if(factionTextile)return factionTextile;
 const w=64,h=128,data=new Uint8Array(w*h*4);
 for(let y=0;y<h;y++)for(let x=0;x<w;x++){
  // Scale-readable dyed wool with double gold-tinted woven banding.
  // Fine warp/weft remains low contrast to avoid moire in the RTS camera.
  const u=(x+.5)/w,v=(y+.5)/h;
  const stripe=(v>.10&&v<.155)||(v>.845&&v<.90);
  const piping=(v>.070&&v<.087)||(v>.913&&v<.930);
  const diamond=Math.abs((u*4)%1-.5)*2+Math.abs(((v-.10)*16)%1-.5)*2<.84;
  const grain=((x*43+y*71+x*y*17)%13)-6;
  const fold=12*Math.sin(x*.42+y*.08)+6*Math.sin(y*.31-x*.09);
  const lum=Math.max(154,Math.min(255,228+fold+grain+((x+y)%2?3:-3)));
  let r=lum,g=lum,b=lum;
  if(stripe){r=diamond?255:198;g=diamond?240:184;b=diamond?193:145;}
  else if(piping){r=255;g=237;b=189;}
  const i=4*(y*w+x);data[i]=r;data[i+1]=g;data[i+2]=b;data[i+3]=255;
 }
 const t=new T.DataTexture(data,w,h,T.RGBAFormat,T.UnsignedByteType);
 t.colorSpace=T.SRGBColorSpace;t.generateMipmaps=true;t.minFilter=T.LinearMipmapLinearFilter;t.magFilter=T.LinearFilter;
 t.wrapS=T.ClampToEdgeWrapping;t.wrapT=T.ClampToEdgeWrapping;t.anisotropy=4;t.needsUpdate=true;
 factionTextile=t;return t;
}
function paintPinnedFactionTextile(model,role){
 if(!/^actor:(spear|bow):[01]$/.test(role))return {panels:0,vertices:0,added_draws:0};
 let panels=0,vertices=0;
 model.traverse(n=>{
  if(!n.isSkinnedMesh||Array.isArray(n.material)||n.material?.name!=="team_blue")return;
  const geo=n.geometry,p=geo.getAttribute("position"),uv=geo.getAttribute("uv");
  const expected=role.startsWith("actor:spear:")?192:96;
  // Actual assembled source pins supply these distinct four faction surfaces;
  // all UVs originally sample a single atlas point. No cloth is invented.
  if(!p||!uv||p.count!==expected||uv.count!==expected||!geo.getAttribute("skinIndex")||!geo.getAttribute("skinWeight"))return;
  for(let i=0;i<expected;i++)if(Math.abs(uv.getX(i)-.125)>1e-5||Math.abs(uv.getY(i)-.125)>1e-5)return;
  // Use bind-pose projection instead of collapsed atlas UV. Geometry clone
  // changes ONLY UV, retaining position, normals, skin weights and topology.
  const copy=geo.clone(),tex=new Float32Array(p.count*2);
  let lo=Infinity,hi=-Infinity;for(let i=0;i<p.count;i++){lo=Math.min(lo,p.getY(i));hi=Math.max(hi,p.getY(i));}
  if(!(hi-lo>.1))return;
  for(let i=0;i<p.count;i++){
   const x=p.getX(i),y=p.getY(i),z=p.getZ(i);
   tex[i*2]=Math.min(.98,Math.max(.02,.5+(x+z*.28)*1.8));
   tex[i*2+1]=.02+.96*(y-lo)/(hi-lo);
  }
  copy.setAttribute("uv",new T.BufferAttribute(tex,2));n.geometry=copy;
  const m=n.material.clone();
  // Saturated cloth keeps exact source faction hue, gains readability from
  // raised relative lightness rather than a neon outline or floating marker.
  m.color.multiplyScalar(1.65);m.map=wovenFactionTexture();m.metalness=0;m.roughness=.86;
  n.material=m;panels++;vertices+=p.count;
 });
 return {panels,vertices,original_faction_hue:true,texture:panels?"64x128 procedural wool, woven bands":null,added_draws:0,positions_unchanged:true,skin_weights_unchanged:true};
}

// Original 256px enamel-painted oak, gilded sun and hammered metal relief.
// Shared per faction across exact spear templates, no new geometry or draw calls.
const heraldicShieldMaterials=new Map();
function detailedShieldMaps(team){
 if(heraldicShieldMaterials.has(team))return heraldicShieldMaterials.get(team);
 const n=256,rgba=new Uint8Array(n*n*4),normal=new Uint8Array(n*n*4),
       rm=new Uint8Array(n*n*4),height=new Float32Array(n*n);
 const clamp=(v,a=0,b=1)=>Math.max(a,Math.min(b,v)),smooth=(a,b,t)=>{t=clamp((t-a)/(b-a));return t*t*(3-2*t);};
 const hash=(x,y)=>{let q=((x+193)*374761393+(y+517)*668265263)>>>0;q=Math.imul(q^(q>>>13),1274126177);return ((q^(q>>>16))>>>0)/4294967295;};
 const mix=(a,b,t)=>a+(b-a)*t,palette=team===0?[45,103,130]:[162,60,40];
 const gold=[221,183,104],bright=[249,228,172],oak=[99,70,43],shadow=[36,35,30];
 for(let y=0;y<n;y++)for(let x=0;x<n;x++){
  const u=(x+.5)/n,v=(y+.5)/n,px=u-.5,py=v-.5,
        r=Math.hypot(px,py),a=Math.atan2(py,px),i=y*n+x,j=i*4;
  // Slightly irregular four-piece oak panel; enamel lies over the grain.
  const seamU=u+.0018*Math.sin(v*22),plank=seamU*5,
        edge=Math.min(plank%1,1-plank%1),
        seam=1-smooth(.008,.021,edge),
        grain=Math.sin((seamU*64+Math.sin(v*7+u*11)*.12)*Math.PI*2),
        grain2=Math.sin((seamU*118+Math.sin(v*15)*.23)*Math.PI*2),
        grainFine=hash(x,y)-.5,
        stain=.53*Math.sin(u*17+v*11)+.47*Math.sin(u*9-v*24),
        abrasion=smooth(.68,.97,hash(Math.floor(x/4),Math.floor(y/3)))*smooth(.3,.9,Math.abs(stain)),
        lip=Math.min(u,1-u,v,1-v),edgeWear=(1-smooth(.003,.032,lip))*.66;
  let color=palette.map((k,c)=>clamp(k*(1+stain*.15+grain*.075+grain2*.035+grainFine*.065)-seam*13,0,255));
  const scuff=clamp(abrasion*.47+edgeWear*.75);
  color=color.map((k,c)=>mix(k,oak[c],scuff));
  // Quartered field in deep dye and a broad painted ivory pale. The
  // source solar boss and ray crest are laid over this charge below.
  // Existing UVs/curvature, rim, mounting, wood grain, wear and normal
  // maps remain single owned textures. Wide fields survive small RTS scale.
  const quarter=smooth(-.015,.015,px)*smooth(-.015,.015,py)+(1-smooth(-.015,.015,px))*(1-smooth(-.015,.015,py));
  color=color.map(k=>mix(k,k*.70,quarter*.74));
  const pale=(1-smooth(.077,.096,Math.abs(px)))*smooth(.018,.053,lip);
  const linenCharge=[208,192,152],chargeWear=(.83+.17*grainFine+.08*stain)*(1-scuff*.34);
  color=color.map((k,c)=>mix(k,linenCharge[c]*chargeWear,pale*.91));
  let rough=.81+seam*.09,metal=0,h=.50+grain*.012+grain2*.009-seam*.055;
  // Raised medallion repeats the source heraldry's sun, not a different team icon.
  // Wide keyline and two fine brass fillets read well even on mobile at RTS zoom.
  const ringOuter=1-smooth(.002,.007,Math.abs(r-.335));
  const ringInner=1-smooth(.003,.007,Math.abs(r-.305));
  const spokePhase=((a+Math.PI*2)*12/(2*Math.PI))%1,
        spokeShape=1-smooth(.00,.25,Math.abs(spokePhase-.5)),
        rayLimit=.187+(.114*spokeShape);
  const rays=(1-smooth(rayLimit-.005,rayLimit+.003,r))*smooth(.157,.186,r);
  const sun=1-smooth(.152,.167,r),sigil=Math.max(sun,rays);
  // Subtle radial tooled copper concentric band, with balanced rivet circles.
  const band=smooth(.308,.313,r)*(1-smooth(.327,.333,r));
  const rivetSector=(Math.round(a*12/(2*Math.PI))*2*Math.PI/12),
        rx=.322*Math.cos(rivetSector),ry=.322*Math.sin(rivetSector),
        rivet=1-smooth(.005,.010,Math.hypot(px-rx,py-ry));
  const crest=Math.max(ringOuter*.90,ringInner*.80,band*.46,sigil*.92,rivet);
  const aged=clamp(.75+grainFine*.13+stain*.12+Math.sin(a*13+r*60)*.055);
  color=color.map((k,c)=>mix(k,mix(gold[c],bright[c],Math.max(rivet,sun*.34))*aged,crest));
  rough=mix(rough,.43,crest);metal=mix(metal,.57,crest);h+=crest*.059+rivet*.055;
  // Scored rim and short directional use scratches; no fake glowing outline.
  const leatherRim=smooth(.006,.017,lip)*(1-smooth(.044,.057,lip));
  const outerWire=smooth(.043,.048,lip)*(1-smooth(.052,.057,lip));
  color=color.map((k,c)=>mix(mix(k,shadow[c],leatherRim*.52),gold[c]*.69,outerWire*.76));
  rough=mix(rough,.49,outerWire);metal=mix(metal,.43,outerWire);h+=outerWire*.045;
  const scratchId=Math.floor((v+u*.37)*57),scratchPhase=(v+u*.37)*57-scratchId,
        scratch=(1-smooth(.012,.028,Math.abs(scratchPhase-.14)))*smooth(.65,.94,hash(scratchId,Math.floor(u*14)))*.55;
  color=color.map((k,c)=>mix(k,bright[c],scratch*.28));
  h-=scratch*.024;rough=clamp(rough+scratch*.10);
  for(let c=0;c<3;c++)rgba[j+c]=Math.round(clamp(color[c],0,255));
  rgba[j+3]=255;rm[j]=255;rm[j+1]=Math.round(rough*255);rm[j+2]=Math.round(metal*255);rm[j+3]=255;height[i]=h;
 }
 for(let y=0;y<n;y++)for(let x=0;x<n;x++){
  const i=(y*n+x)*4,at=(xx,yy)=>height[clamp(yy,0,n-1)*n+clamp(xx,0,n-1)];
  const dx=(at(x+1,y)-at(x-1,y))*1.65,dy=(at(x,y+1)-at(x,y-1))*1.65;
  const l=Math.hypot(dx,dy,1);normal[i]=Math.round((-dx/l*.5+.5)*255);normal[i+1]=Math.round((-dy/l*.5+.5)*255);normal[i+2]=Math.round((1/l*.5+.5)*255);normal[i+3]=255;
 }
 const make=(data,srgb)=>{const t=new T.DataTexture(data,n,n,T.RGBAFormat,T.UnsignedByteType);
  if(srgb)t.colorSpace=T.SRGBColorSpace;
  t.flipY=false;t.wrapS=t.wrapT=T.ClampToEdgeWrapping;t.generateMipmaps=true;
  t.minFilter=T.LinearMipmapLinearFilter;t.magFilter=T.LinearFilter;t.anisotropy=4;t.needsUpdate=true;return t;};
 const maps={color:make(rgba,true),normal:make(normal,false),packed:make(rm,false)};
 heraldicShieldMaterials.set(team,maps);return maps;
}
function applyActualShieldArt(model,role){
 if(!/^actor:spear:[01]$/.test(role))return null;
 const team=Number(role.at(-1)),faces=[],rims=[],backs=[];
 model.traverse(node=>{
  if(!node.isMesh||Array.isArray(node.material))return;
  const name=node.material?.name,geo=node.geometry,p=geo?.getAttribute("position"),uv=geo?.getAttribute("uv");
  if(name==="Shield_C"&&p?.count===552&&uv?.count===552&&node.material.map?.isTexture)faces.push(node);
  if(name==="Plate"&&p?.count===1408&&uv?.count===1408)rims.push(node);
  if(name==="Shield_Back"&&p?.count===1295&&uv?.count===1295)backs.push(node);
 });
 // Fails closed to the unchanged source look when source provenance varies.
 // The original pinned GLTF has one front, one rim and one rear for each team.
 if(faces.length!==1||rims.length!==1||backs.length!==1)
  return {status:"SOURCE_SHIELD_UNCHANGED",face:faces.length,rim:rims.length,back:backs.length};
 const maps=detailedShieldMaps(team),face=faces[0],m=face.material.clone();
 m.map=maps.color;m.normalMap=maps.normal;m.normalScale.set(.85,.85);
 m.roughnessMap=maps.packed;m.metalnessMap=maps.packed;m.roughness=1;m.metalness=1;
 m.color.setRGB(1,1,1);m.needsUpdate=true;face.material=m;
 const rim=rims[0],r=rim.material.clone();
 r.color.set(team===0?0x9b9a85:0xa29879);r.metalness=.70;r.roughness=.52;r.needsUpdate=true;rim.material=r;
 const back=backs[0],b=back.material.clone();b.roughness=.89;b.metalness=0;
 // Preserve the authored rear wood albedo/normal and original grip silhouette.
 b.color.multiplyScalar(.94);b.needsUpdate=true;back.material=b;
 return {status:"ACTUAL_AUTHORED_HERALDIC_SHIELD",team,
  source_face_vertices:552,source_rim_vertices:1408,source_back_vertices:1295,
  maps:"256x256 quartered faction enamel and broad ivory pale, solar crest, oak grain, hammered rivets, PBR normal and packed roughness/metalness",
  source_sun_emblem_preserved:true,actualR34QuarteredEnamelFieldIvoryPale:true,actualR16ShieldLargeCrest:true,source_geometry_unchanged:true,source_skinning_unchanged:true,added_draws:0};
}


// Original role silhouettes: linen working coif, archer's heavy wool mantle,
// overlapped spearman shoulder harness. Attach to one exact source rig bone;
// new costume geometry inherits the existing native animation, not a guessed
// simulation pose. All units continue through the existing current-fog gate.
const fieldAttireResources=new Set();
function fieldAttireMesh(role,team){
 const vertices=[],colors=[],indices=[];
 const palette=team===0?{wool:0x3c7378,deep:0x24444a,edge:0xc7a86b,linen:0xe0c09a}:
                        {wool:0x9c5546,deep:0x542e2b,edge:0xc7a86b,linen:0xcdb694};
 const steel=0x8c9896,steelEdge=0xc3c7b4,hide=0x504537;
 const color=(n,f=1)=>new T.Color(n).multiplyScalar(f);
 const v=(x,y,z,col,f=1)=>{let i=vertices.length/3;vertices.push(x,y,z);const c=color(col,f);colors.push(c.r,c.g,c.b);return i};
 const tri=(a,b,c)=>indices.push(a,b,c);
 const quad=(a,b,c,d)=>{tri(a,b,c);tri(a,c,d);};
 function join(a,b,wrap){
   for(let j=0;j<(wrap?a.length:a.length-1);j++){const k=(j+1)%a.length;quad(a[j],b[j],b[k],a[k])}
 }
 function ring(y,rx,rz,cz,col,n=28,phase=0){
   return Array.from({length:n},(_,i)=>{const a=2*Math.PI*i/n+phase;return v(Math.sin(a)*rx,y,cz+Math.cos(a)*rz,col,.94+.06*Math.cos(4*a+phase))});
 }
 function top(row,x,y,z,col){
   const p=v(x,y,z,col);for(let i=0;i<row.length;i++)tri(row[i],p,row[(i+1)%row.length]);
 }
 if(role==="worker"){
   // Head-local linen cap; crown sits outside original hair, brim stops above
   // the eyes. Narrow warm band and six low gores read against the dark woods.
   const rows=[
     ring(.104,.151,.134,.006,hide),ring(.125,.157,.140,.006,palette.edge),
     ring(.147,.147,.131,.006,palette.linen),ring(.224,.139,.123,.008,palette.linen),
     ring(.274,.104,.094,.008,palette.linen),ring(.294,.041,.039,.008,palette.linen)];
   for(let i=1;i<rows.length;i++)join(rows[i-1],rows[i],true);
   top(rows.at(-1),0,.300,.008,palette.linen);
 }else{
   // Spine-local cloak wraps the rear and outside shoulders but leaves the
   // face, weapon side and hands alone. Folds radiate from a real narrow
   // neckline; broad low-frequency wool color remains visible at RTS scale.
   const spear=role==="spear",N=18;
   function mantle(y,rx,rz,cz,col,fold=0){
     return Array.from({length:N+1},(_,i)=>{const a=(62+236*i/N)*Math.PI/180;
       const ripple=fold*Math.sin(a*7),x=Math.sin(a)*(rx+ripple),z=Math.cos(a)*(rz+ripple)+cz;
       const dy=(i===0||i===N)?.035:Math.cos(a*4)*.018;
       return v(x,y+dy,z,col,.88+.12*Math.cos(a*7));
     });
   }
   const rows=[
     mantle(.246,.132,.133,-.005,palette.edge),
     mantle(.207,.229,.179,-.025,palette.wool,.009),
     mantle(.140,.242,.197,-.035,palette.wool,.011),
     mantle(spear?-.064:-.235,spear?.185:.232,spear?.191:.247,-.043,palette.wool,.019),
     mantle(spear?-.090:-.268,spear?.180:.227,spear?.188:.246,-.044,palette.edge,.019),
     mantle(spear?-.108:-.282,spear?.175:.222,spear?.184:.242,-.045,palette.deep,.017)
   ];
   for(let i=1;i<rows.length;i++)join(rows[i-1],rows[i],false);
   if(spear){
     // Shoulder lamellae: curved overlapping steel petals taper back toward
     // existing harness. Not a box-shaped shoulder or a new source skeleton.
     for(const sign of [-1,1])for(let layer=0;layer<3;layer++){
       const a=[],b=[],x=sign*(.106+.042*layer),n=10;
       for(let i=0;i<=n;i++){const t=-Math.PI*.49+Math.PI*.98*i/n,arch=.074*Math.cos(t);
         const y=.190-.017*layer+arch,z=.145*Math.sin(t)-.002;
         a.push(v(x,y,z,steel,.82+.18*Math.cos(t)));
         b.push(v(x+sign*.064,y-.022,z*.97,steelEdge,.83+.17*Math.cos(t)));
       }
       for(let i=0;i<n;i++)quad(a[i],b[i],b[i+1],a[i+1]);
     }
   }
 }
 const geo=new T.BufferGeometry();geo.setAttribute("position",new T.Float32BufferAttribute(vertices,3));geo.setAttribute("color",new T.Float32BufferAttribute(colors,3));geo.setIndex(indices);
 geo.computeVertexNormals();geo.computeBoundingSphere();
 const mat=new T.MeshStandardMaterial({name:"VC_R4_ORIGINAL_FIELD_ATTIRE",vertexColors:true,side:T.DoubleSide,roughness:role==="spear"?.79:.94,metalness:role==="spear"?.09:0});
 const mesh=new T.Mesh(geo,mat);mesh.name="vc-r4-field-attire-"+role;mesh.castShadow=true;mesh.receiveShadow=true;
 fieldAttireResources.add(geo);fieldAttireResources.add(mat);
 return {mesh,triangles:indices.length/3,vertices:vertices.length/3};
}
function dressActualFieldRole(model,key,sha){
 const m=/^actor:(worker|spear|bow):([01])$/.exec(key);
 if(!m)return null;
 const role=m[1],team=Number(m[2]),expected=role==="worker"?[576,9240]:role==="spear"?[192,4102]:[96,6170];
 const skinCounts=[];model.traverse(n=>{if(n.isSkinnedMesh)skinCounts.push(n.geometry.getAttribute("position")?.count)});
 const identity=model.getObjectByName("ReusableRole_"+role+"_"+team),bone=model.getObjectByName(role==="worker"?"Head":"spine_03");
 if(!identity||!bone?.isBone||JSON.stringify(skinCounts.sort((a,b)=>a-b))!==JSON.stringify(expected))return {status:"HOLD_R4_SOURCE_RIG_IDENTITY",bone:bone?.name??null,source_counts:skinCounts,added_draws:0};
 const exactR9=r9AtelierPins[key]===sha;
 const dressed=exactR9?fieldAtelier(role,team):fieldAttireMesh(role,team);
 bone.add(dressed.mesh);
 let packRestyled=false;
 if(role==="worker"){
   const pack=model.getObjectByName("RoundedWovenWorkPack");
   if(pack?.isMesh&&pack.geometry.getAttribute("position")?.count===484&&pack.material?.isMeshStandardMaterial&&!Array.isArray(pack.material)){
     const p=pack.material.clone();p.color.set(team===0?0xd9c8a3:0xbfa388);p.roughness=.94;p.metalness=0;p.needsUpdate=true;pack.material=p;fieldAttireResources.add(p);packRestyled=true;
   }
 }
 return {status:"ACTUAL_R4_ORIGINAL_FIELD_ATTIRE",role,team,bone:bone.name,triangles:dressed.triangles,vertices:dressed.vertices,added_draws:1,
   attire:role==="worker"?"linen cap and preserved source woven work pack":role==="bow"?"layered faction wool shoulder cloak":"curved shoulder lamellae over faction wool mantle",
   r9_exact_source_atelier:exactR9?{status:"ACTUAL_R9_SOURCE_ATELIER",source_sha256:sha,extent:dressed.extent,pbr_atlas:[128,128],cloth_hide_metal_bands:true,r11_period_tailoring:dressed.r11Tailoring??null,actualR13RoleTailoring:dressed.r13Tailoring??null,actualR14RoleSilhouette:dressed.r14Silhouette??null,actualR22FieldSilhouette:dressed.r22Silhouette??null,actualR23FieldSilhouette:dressed.r23Silhouette??null,actualR25RoleReadability:dressed.r25Visual??null,actualR26WovenMantle:dressed.r26Tailor??null,actualR31MilitaryLivery:dressed.r31Livery??null,atelier:role==="worker"?"layered dyed working cap and natural linen undercap":role==="bow"?"long asymmetrical field wool mantle with broad faction hem":team===0?"short faction mantle and four cambered steel shoulder plates per side":"short faction mantle and four cambered hardened leather shoulder plates per side",same_draw_count_as_r8:true,source_animation_unchanged:true}:null,source_rig_unchanged:true,source_skin_unchanged:true,source_native_animation_unchanged:true,pack_restyle:packRestyled,simulation_mutated:false};
}

function unitSurfaceDetail(model,role,sha){
 const factionTextileDetail=paintPinnedFactionTextile(model,role);
 // Reuse existing source atlas/normal maps; preserve RGBA, team pigment, UVs,
 // alpha, geometry and topology. Texture anisotropy is capped by backend.
 const seen=new Set(),maps=new Set();let plates=0,shields=0;
 model.traverse(n=>{
  if(!n.isMesh)return;
  for(const m of Array.isArray(n.material)?n.material:[n.material]){
   if(!m||seen.has(m))continue;seen.add(m);
   for(const k of ["map","normalMap","roughnessMap","metalnessMap","aoMap"]){
    const t=m[k];if(!t?.isTexture||t===factionTextile||maps.has(t))continue;maps.add(t);
    t.anisotropy=Math.max(t.anisotropy??1,4);t.needsUpdate=true;
   }
   if(!m.isMeshStandardMaterial)continue;
   // Named exact-source plate and shield only; do not modify team colors,
   // weapon pigment, atlas factors, skin or unidentified material.
   if(role.startsWith("actor:spear:")&&m.name==="Plate"){m.metalness=.52;m.roughness=.53;plates++;}
   if(role.startsWith("actor:spear:")&&(m.name==="Shield_C"||m.name==="Shield_Back")){m.roughness=.78;shields++;}
  }
 });
 const heraldicShield=applyActualShieldArt(model,role);
 const fieldAttire=dressActualFieldRole(model,role,sha);
 const matureMaterials=matureRoleSurfaces(model,role,sha);
 const equipmentArt=actualEquipmentArt(model,role,sha);
 const r16ArcherCoif=dressArcherCoif(model,role,sha);
 const r17FieldGear=dressR17FieldGear(model,role,sha);
 const r18Helm=dressR18Helm(model,role,sha);
 const r19Quiver=dressR19Quiver(model,role,sha);
 const r20Workwear=dressR20NativeWorkwear(model,role,sha);
 const r21FieldKit=dressR21FieldKit(model,role,sha);
 const r22WorkerKit=dressR22WorkerKit(model,role,sha);
 const r24NativeWeapon=dressR24Weapon(model,role,sha);
 return {source_materials:seen.size,source_maps_anisotropy_4:maps.size,plate_surfaces:plates,shield_surfaces:shields,source_color_unchanged:factionTextileDetail.panels===0&&!heraldicShield?.status?.startsWith("ACTUAL_"),faction_textile:factionTextileDetail,heraldic_shield:heraldicShield,r4_field_attire:fieldAttire,r7_actual_mature_materials:matureMaterials,r8_actual_equipment_art:equipmentArt,actualR16ArcherCoif:r16ArcherCoif,actualR17FieldGear:r17FieldGear,actualR18InfantryHelm:r18Helm,actualR19ArcherQuiver:r19Quiver,actualR20Workwear:r20Workwear,actualR21FieldKit:r21FieldKit,actualR22WorkerKit:r22WorkerKit,actualR24NativeWeapon:r24NativeWeapon,added_draws:(fieldAttire?.added_draws??0)+(r16ArcherCoif?.added_draws??0)};
}
const nativeRoleClips={worker:new Set(["Idle","Run","Walk","build","carry_walk","gather_food","gather_wood","repair"]),spear:new Set(["idle","walk","attack","hit","death"]),bow:new Set(["idle","walk","attack","hit","death"])};
function exactNativeUnitSample(row,a,s){
 restoreNativePose(row);
 const v=a.visual,allowed=nativeRoleClips[a.kind],clip=row.clips.get(v?.clip);
 if(!allowed||!v||!allowed.has(v.clip)||!clip||!Number.isFinite(v.phase)||v.phase<0||v.phase>clip.duration+1e-5||!Number.isFinite(v.speed)||v.speed<=0||typeof v.playing!=="boolean")return null;
 // Existing loaded, hash-validated native animation source only. Apply one
 // sampled pose at native time using zero delta. No attack phase prediction,
 // extra entity, bone transform injection or hidden target access.
 const loop=!["attack","hit","death"].includes(v.clip);
 if(!row.nativeExactCurrentClip||row.playing!==v.clip){
  row.mixer.stopAllAction();
  const action=row.mixer.clipAction(clip).reset().setLoop(loop?T.LoopRepeat:T.LoopOnce,loop?Infinity:1);
  action.clampWhenFinished=!loop;action.play();row.playing=v.clip;
 }
 const action=row.mixer.clipAction(clip),phase=Math.min(v.phase,clip.duration);
 action.enabled=true;action.stopFading();action.stopWarping();action.setEffectiveWeight(1);action.setEffectiveTimeScale(v.speed);action.paused=true;action.time=phase;
 row.mixer.update(0);row.nativeExactCurrentClip=true;row.previous=a.world.slice();
 const motion=commitNativePose(row,a,s,phase,clip.duration,performance.now(),cameraVisible(s.view,a.world));
 return {name:v.clip,phase:v.phase,exact:true,actual_source_phase_applied:true,actual_effective_phase:action.time,actual_source_playing:v.playing,actual_source_speed:v.speed,actual_native_snapshot_sample:true,actual_renderer_time_advance:false,actual_full_native_blend_equivalence:false,actualR13NativeMotion:motion};
}
function gearMaterial(){
 const c=attribute("color","vec4"),p=positionLocal;
 const metal=step(float(.80),c.a),leather=step(float(.45),c.a).mul(float(1).sub(metal));
 const fd=fwidth(p),pixel=fd.x.max(fd.y.max(fd.z));
 const broad=sin(p.x.mul(17).add(p.y.mul(11)).add(p.z.mul(15))).mul(sin(p.y.mul(12).sub(p.z.mul(18))));
 const fine=float(1).sub(smoothstep(.009,.034,pixel));
 const linen=cos(p.x.mul(260).add(p.z.mul(190))).mul(cos(p.y.mul(270)));
 const brushed=sin(p.y.add(p.z.mul(.30)).mul(191));
 const patina=broad.mul(mix(.13,.075,metal)),weave=fine.mul(mix(linen.mul(.047),brushed.mul(.038),metal));
 const mat=new T.MeshStandardNodeMaterial({name:"VC_REUSABLE_ACTUAL_GEAR_FAMILY",side:T.DoubleSide,transparent:false,vertexColors:false});
 mat.colorNode=c.rgb.mul(float(1).add(patina).add(weave));mat.metalnessNode=metal.mul(.39);mat.roughnessNode=mix(mix(.95,.87,leather),.73,metal);mat.opacityNode=float(1);return mat;
}
function portRoleFamilies(model){
 const port=gearMaterial();let count=0;
 model.traverse(n=>{
  if(!n.isMesh)return;const ms=Array.isArray(n.material)?n.material:[n.material],next=ms.slice();
  for(let i=0;i<ms.length;i++)if(ms[i]?.name?.includes("VC_ACTUAL_GEAR_FAMILY_NORMALIZED")){
   if(n.geometry.getAttribute("color")?.itemSize!==4)throw Error("HOLD real role RGBA family attribute missing");
   next[i]=port;count++;
  }
  n.material=Array.isArray(n.material)?next:next[0];
 });
 if(!count){port.dispose();return null;}return {material:port,source_family_sha256:"2de8218694f55c225a4ad75d25edbabadda3b2cd19f0055833156b8dce2342b4",applied:count,full_shader_equivalence:false};
}

async function bitmapTexture(base,row){
 const b=await pinned(base,row),bitmap=await createImageBitmap(new Blob([b],{type:"image/png"}));const t=new T.Texture(bitmap);t.colorSpace=T.SRGBColorSpace;t.wrapS=t.wrapT=T.RepeatWrapping;t.needsUpdate=true;return t;
}
/** catalog.roles are individually actual native exported, validated GLTF with
 * complete skins/clips; statics require actual reusable local-origin model
 * audit and exact source/license. Raw unassembled substitutes forbidden.
 * catalog.textures source real licensed texture SHA. No absolute map assets.
 */
async function settledTextures(base,textures){
 return sequentialOwned([()=>bitmapTexture(base,textures.meadow),()=>bitmapTexture(base,textures.earth)],disposeBitmapTexture);
}
export async function createDynamicBattle({r58HDMode,diagnosticTrace=null,canvas,nativeCanvas,initialNativeSnapshot,sourceBudgetIndex,assertStartupCurrent,catalog,assetBase,onStartupStage=()=>{},progressivePaidAssets=false,pixelRatio=1,expectedBackend="webgpu",artProfile="baseline",tevyBase=null,decoderBase=null,terrainAssetBase=null,woodlandAssetBase=null,barracksBase=null,barracksManifestPin=null,barracksIndependentAudit=null,candidateNonwood=false,candidateIronstoneLedge=false,nonwoodAssetBase=null,candidatePaidMass=false,candidateKeepCourt=false,candidateFortifiedCourt=false,candidateArchitectureContact=false,candidateMatureFortress=false,candidateMainKeepDetail=false,candidateOriginalWardenHall=false,candidateMatureHouse=false,candidateTradeHall=false,candidateCoherentSettlementArt=false,candidateGarrisonPrecinct=false,candidateMatureGarrison=false,candidateNativeConstructionStage=false,candidateNativeConstructionSourceArt=false,candidateNativeConstructionProgressArt=false,candidateCompletedStorehouse=false,completedStorehouseBase=null,completedStorehouseManifestPin=null,nativeConstructionStageBase=null,nativeConstructionStageManifestPin=null,nativeConstructionStagePrototypePin=null,privateActualMountedSources=null,privateActualAshSource=null,privateActualOutpostStockSource=null,privateActualSmallMaskedGrove=false,privateActualLiveRidgeSource=null,privateActualMatureGroveSource=null,privateActualCurrentArmourSource=null,privateActualCurrentMountedPoseSource=false}){
 if(!["full-2k","mobile-balanced-2k-diffuse"].includes(r58HDMode)||expectedBackend!=="webgl2"||artProfile==="baseline"||!candidateOriginalWardenHall)throw Error("R58 explicit four HD mode/actual Warden/current terrain required");
 if(catalog.schema!=="vc-r181-live-assembled-catalog-v1"||catalog.public_admission!==false||!catalog.actual_role_export_audited||!catalog.no_world_geometry)throw Error("HOLD actual assembled reusable catalog missing");
 if(!Array.isArray(catalog.roles)||catalog.roles.length<6)throw Error("HOLD missing actual reusable current roles");
 const explicitCombinedWebGPU=artProfile==="tevy-current-woods-layered-keep-canopy-barracks-envelope-webgpu";
 const explicitCastleGL=artProfile==="tevy-current-woods-layered-keep-canopy-barracks-envelope-webgl2"&&expectedBackend==="webgl2"&&(isSpacingRendererHostAdmitted(window))&&candidateKeepCourt&&candidateFortifiedCourt&&candidateArchitectureContact&&candidateMatureFortress&&candidateMainKeepDetail&&candidateOriginalWardenHall&&candidatePaidMass&&candidateNonwood&&candidateIronstoneLedge&&candidateMatureHouse&&!candidateTradeHall&&candidateMatureGarrison&&candidateGarrisonPrecinct&&!candidateCoherentSettlementArt;
 if(!explicitCastleGL)throw Error("HOLD exact loopback WebGL2 castle scope");
 const canopy=explicitCombinedWebGPU||artProfile==="tevy-current-woods-layered-keep-canopy-barracks-envelope-webgl2"||artProfile==="tevy-current-woods-layered-keep-canopy-webgl2";
 const combinedBarracks=explicitCombinedWebGPU||["tevy-current-woods-layered-keep-barracks-webgl2","tevy-current-woods-layered-keep-barracks-envelope-webgl2","tevy-current-woods-layered-keep-canopy-barracks-envelope-webgl2"].includes(artProfile);
 const combined=canopy||artProfile==="tevy-current-woods-layered-keep-webgl2"||combinedBarracks;
 if(typeof candidateMatureFortress!=="boolean"||candidateMatureFortress&&(!candidateFortifiedCourt||!candidateArchitectureContact||!explicitCastleGL))throw Error("HOLD explicit mature fortress complete current WebGPU candidate");
 if(typeof candidateArchitectureContact!=="boolean"||candidateArchitectureContact&&(!candidateFortifiedCourt||!explicitCastleGL))throw Error("HOLD explicit current WebGPU architecture contact");
 if(typeof candidateFortifiedCourt!=="boolean"||candidateFortifiedCourt&&(!candidateKeepCourt||!explicitCastleGL))throw Error("HOLD explicit fortified court scope");
 if(typeof candidateNonwood!=="boolean"||typeof candidatePaidMass!=="boolean"||typeof candidateKeepCourt!=="boolean"||(candidateNonwood||candidatePaidMass||candidateKeepCourt)&&!explicitCastleGL||candidateNonwood&&!nonwoodAssetBase)throw Error("HOLD explicit private R218 actual WebGPU art profile");
 if(!["baseline","tevy-current","tevy-current-webgl2","tevy-current-woods","tevy-current-woods-webgl2","tevy-current-woods-layered-keep-webgl2","tevy-current-woods-layered-keep-barracks-webgl2","tevy-current-woods-layered-keep-barracks-envelope-webgl2","tevy-current-woods-layered-keep-canopy-webgl2","tevy-current-woods-layered-keep-canopy-barracks-envelope-webgl2","tevy-current-woods-layered-keep-canopy-barracks-envelope-webgpu"].includes(artProfile)||(explicitCombinedWebGPU||["tevy-current","tevy-current-woods"].includes(artProfile))&&expectedBackend!=="webgpu"||["tevy-current-webgl2","tevy-current-woods-webgl2","tevy-current-woods-layered-keep-webgl2","tevy-current-woods-layered-keep-barracks-webgl2","tevy-current-woods-layered-keep-barracks-envelope-webgl2","tevy-current-woods-layered-keep-canopy-webgl2","tevy-current-woods-layered-keep-canopy-barracks-envelope-webgl2"].includes(artProfile)&&expectedBackend!=="webgl2")throw Error("exact private art profile/backend pair required");
 if(!["webgpu","webgl2"].includes(expectedBackend))throw Error("Explicit backend arm required");
 const timed=async(stage,f)=>{startupCheck();const t=performance.now();onStartupStage({stage,phase:"started"});try{const result=await f();onStartupStage({stage,duration_ms:Math.round(performance.now()-t),ok:true});return result;}catch(e){onStartupStage({stage,duration_ms:Math.round(performance.now()-t),ok:false});throw e;}};
 // Each startup wave is bounded to two independent source factories.
 // No task changes native state or renders. Enqueue after both scope checks,
 // wait until both settle even if one fails; no unfinished background preload,
 // renderer/decoder use after fault, or incomplete artwork on first render.
 const r13Pair=async(stage,first,second)=>{
  const started=performance.now();
  const rows=await Promise.allSettled([Promise.resolve().then(first),Promise.resolve().then(second)]);
  const bad=rows.find(x=>x.status==="rejected");
  onStartupStage({stage,duration_ms:Math.round(performance.now()-started),parallel_width:2,source_factories_settled:true,ok:!bad});
  if(bad)throw bad.reason;
  return rows.map(x=>x.value);
 };
 if(canvas===nativeCanvas||!nativeCanvas||typeof assertStartupCurrent!=="function"||!currentScope(initialNativeSnapshot)||!assertStartupCurrent())throw Error("R93 exact current native source/canvas scope");
 function currentArtDemand(s){
  const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  const near=(p,margin)=>{const v=s.view,[,,w,h]=v.logical_rect,height=v.keep_aspect===1?v.orthographic_size:v.orthographic_size/(w/h),d=p.map((x,i)=>x-v.position[i]),dot=b=>b.reduce((n,x,i)=>n+x*d[i],0);return Math.abs(dot(v.basis[0]))<=height*w/h/2+margin&&Math.abs(dot(v.basis[1]))<=height/2+margin;};
  const full=cells=>Array.isArray(cells)&&cells.length>0&&new Set(cells.map(c=>c.join(","))).size===cells.length&&cells.every(c=>visible(s,c));
  const k=s.settlement_authority,keep=s.keeps.find(x=>x.id===0&&x.team===0&&x.alive),kr=k?.rows?.find(x=>x.key==="keep:0"&&x.kind==="town_center"&&x.id===0&&x.team===0&&x.complete);
  const keepAdmitted=k?.schema==="vc-r183-settlement-authority/1"&&k.eligible===true&&!!keep&&!!kr&&kr.cells?.length===81&&full(kr.cells)&&same(keep.cell,kr.cell)&&same(keep.world,kr.pose?.world)&&near(keep.world,5);
  const woods=s.stock_art_current,nonwood=s.nonwood_stock_art_current;
  const rows=(bucket,kinds,margin)=>Array.isArray(bucket?.rows)?bucket.rows.filter(r=>{const a=s.stocks.find(x=>x.id===r.id);return kinds.includes(r.kind)&&a&&a.kind===r.kind&&a.owner===r.owner&&a.left===r.left&&r.left>0&&same(a.cell,r.cell)&&same(a.world,r.world)&&full(r.cells)&&visible(s,r.cell)&&near(r.world,margin);}).map(r=>r.id):[];
  const groves=woods?.schema==="vc-r188-current-stock-art/1"?rows(woods,[1],5):[],resources=nonwood?.schema==="vc-r210-current-nonwood-stock-art/1"?rows(nonwood,[0,2],4):[];
  return {ready:keepAdmitted&&groves.length>0&&resources.length>0,keepAdmitted,actualCurrentNearGroves:groves,actualCurrentNearNonwood:resources};
 }
 const firstArtDemand=currentArtDemand(initialNativeSnapshot);
 onStartupStage({stage:"r94_current_visible_architecture_woodland_demand",...firstArtDemand});
 if(!firstArtDemand.ready)throw Error("R94 no current visible complete keep/woodland/resource demand; retain native without optional prewarm");
 const initialFlagFamily=actualFlagFamilyCatalog(catalog.statics);
 const makeCurrentRolePlan=snapshot=>currentRoleRows({snapshot,catalog,isCurrentVisible:visible,cameraNear:cameraVisible,currentFlagKey:a=>actualCurrentFlagPresentation(a,4,initialFlagFamily)?.key??null});
 const rolePlan=makeCurrentRolePlan(initialNativeSnapshot);
 const visiblePaidKinds=s=>[...new Set(s.sites.filter(a=>a.done&&["housing","market"].includes(a.kind)&&visible(s,a.cell)).map(a=>a.kind))].sort();
 const initialPaidKinds=visiblePaidKinds(initialNativeSnapshot);
 // Explicit full quality remains full; ceilings only decide whether to
 // keep native visible instead. Estimates are not measured device capacity.
 const caps={...PRIVATE_RESEARCH_CAPS,estimatedMipBytes:240*1024*1024,startupWallMs:45000};
 const sourcePlan=preflightOpening({index:sourceBudgetIndex,mode:r58HDMode,rolePlan,caps});
 onStartupStage({stage:"r93_current_visible_preflight",...sourcePlan,scope:"opening known audited sources; estimated, not actual resident bytes"});
 if(!sourcePlan.eligible)throw Error("R93 estimated optional resource admission HOLD "+JSON.stringify(sourcePlan.estimates));
 const startedAt=performance.now(),initialSession=initialNativeSnapshot.session,initialModel=initialNativeSnapshot.presentation_lease.offer.model_instance;
 const startupCheck=()=>{if(!assertStartupCurrent()||performance.now()-startedAt>caps.startupWallMs)throw Error("R93 current native startup source changed or bounded startup expired");};
 function demandCheck(s){if(!currentScope(s)||s.session!==initialSession||s.presentation_lease.offer.model_instance!==initialModel)throw Error("R93 current native model/session changed");const demand=currentArtDemand(s);if(!demand.ready)throw Error("R94 current visible art demand changed; retain native");const next=makeCurrentRolePlan(s);const unresolved=next.keys.filter(k=>!rolePlan.keys.includes(k));if(unresolved.length)throw Error("R93 newly visible source family requires native fallback "+JSON.stringify(unresolved));if(visiblePaidKinds(s).some(k=>!initialPaidKinds.includes(k)))throw Error("R93 newly current settlement source requires native fallback");return next;}
 const rollback=makeStartupRollback(value=>onStartupStage({stage:"r93_optional_startup_rollback",...value}));try{
 startupCheck();const renderer=new T.WebGPURenderer({canvas,forceWebGL:expectedBackend==="webgl2",antialias:true,powerPreference:"high-performance"});rollback.own("optional renderer and its context",()=>disposeOptionalContext(renderer,canvas,nativeCanvas));await timed("renderer_initialize",()=>renderer.init());startupCheck();
 const actualBackend=renderer.backend?.isWebGPUBackend===true?"webgpu":renderer.backend?.isWebGLBackend===true?"webgl2":"unknown";
 if(actualBackend!==expectedBackend)throw Error("HOLD requested "+expectedBackend+" but initialized "+actualBackend);
 const gl=renderer.backend.gl??renderer.backend.context;
 if(actualBackend==="webgl2"&&!(gl instanceof WebGL2RenderingContext))throw Error("HOLD WebGL2 context not actually initialized");
 const device=renderer.backend.device;let lost=null,uncaptured=[];
 if(actualBackend==="webgpu"){if(!device?.queue?.onSubmittedWorkDone)throw Error("HOLD actual WebGPU queue unavailable");device.lost.then(x=>{lost={reason:x.reason,message:x.message}});device.addEventListener("uncapturederror",x=>uncaptured.push(x.error.message));}
 const r28bQuality=softwareGraphicsProfile(gl,actualBackend,pixelRatio),r29Gate=createR29SoftwareFrameGate(gl,r28bQuality.software);renderer.setPixelRatio(r28bQuality.pixelRatio);renderer.shadowMap.enabled=!r28bQuality.software;const r32Raster=createMeasuredRasterBudget(r28bQuality,pixelRatio);renderer.shadowMap.type=T.PCFShadowMap;renderer.outputColorSpace=T.SRGBColorSpace;renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.03;
 rollback.own("actual GPU fence gate",()=>r29Gate.dispose());
 const scene=new T.Scene(),cam=new T.OrthographicCamera();cam.matrixAutoUpdate=false;scene.background=new T.Color(0x202621);
 const hemisphere=new T.HemisphereLight(0xc0d5ea,0x71654f,.84);scene.add(hemisphere);const sun=new T.DirectionalLight(0xffe4ba,2.5);scene.add(sun,sun.target);sun.castShadow=true;sun.shadow.mapSize.set(r28bQuality.shadowSize,r28bQuality.shadowSize);
 const actualFlagFamily=actualFlagFamilyCatalog(catalog.statics);
 if(privateActualAshSource&&(!explicitCombinedWebGPU||actualBackend!=='webgpu'||privateActualAshSource.actualPrivateLiveAshScope!==true||privateActualAshSource.sourceCatalogSha256!=='4e2e917dc4a26ea3270daa358e2e9e7488884922c49795c21eef8cc94ec00faa'||privateActualAshSource.actualDetachedProofSha256!=='de173be7b70c25fae5f7ea648ebc7bd9894de0b622702ef165752142632abd89'||privateActualAshSource.public!==false))throw Error('HOLD explicit exact live Ash qualified source');
 if(privateActualOutpostStockSource&&(!explicitCombinedWebGPU||actualBackend!=='webgpu'||privateActualOutpostStockSource.actualPrivateLiveOutpostScope!==true||privateActualOutpostStockSource.sourceCatalogSha256!=='3a1cbb77005b57ed2b8dafce230b1cb79d559eb23dd51d0ff9ddebe82bfe6da6'||privateActualOutpostStockSource.public!==false))throw Error('HOLD explicit exact native outpost source');
 const r23OriginalRoleOwnership=createR23OriginalRoleOwnership();rollback.own("original role resources",()=>r23OriginalRoleOwnership.release());
 const templates=new Map(),live=new Map(),terrainGroup=new T.Group(),entityGroup=new T.Group();scene.add(terrainGroup,entityGroup);
 if(privateActualCurrentArmourSource){if(!explicitCombinedWebGPU||actualBackend!=="webgpu")throw Error("HOLD current native armour WebGPU scope only");validateCurrentArmourScope(privateActualCurrentArmourSource);}
 const allRoleRows=[...catalog.roles,...catalog.statics,...(privateActualCurrentArmourSource?currentArmourRoleRows(privateActualCurrentArmourSource,catalog):[])];
 const roleRows=rolePlan.rows;
 const roleKeys=new Set();
 for(const r of allRoleRows){if(!r.actual_reusable_audit||!r.source_license_pins?.length||r.world_geometry)throw Error("HOLD source asset unqualified "+r.key);if(roleKeys.has(r.key))throw Error("HOLD duplicate asset "+r.key);roleKeys.add(r.key);}
 // Actual immutable role/static source pins: keep at most three outstanding
 // independent parser tasks, continuously replenish rather than wait for an
 // entire pair. Consume/adapt in original catalog order. On duplicate exact
 // flag pins only, reuse verified immutable binary bytes (NOT scene/model);
 // each source row still receives its own GLTF parse and adaptation.
 const initializeR16Templates=async()=>{
 const roleStart=performance.now(),roleParallelWidth=1;
 let roleDecodeWaitMs=0,roleAdaptMs=0,roleRawReuseCount=0,roleExactStaticDecodeReuses=0;
 const sourceKey=r=>JSON.stringify([new URL(r.file,assetBase).href,r.bytes,r.sha256]);
 const pinCounts=new Map(),pinRows=new Map();
 for(const r of roleRows){const k=sourceKey(r);pinCounts.set(k,(pinCounts.get(k)??0)+1);if(!pinRows.has(k))pinRows.set(k,[]);pinRows.get(k).push(r);}
 const sharedBytes=new Map(),sharedFlagParses=new Map(),r19Images=createR19RoleImageCache(image=>new T.Texture(image));
 const decodeRole=async(r)=>{
  const k=sourceKey(r),load=()=>{
   if(pinCounts.get(k)===1)return pinned(assetBase,r);
   if(sharedBytes.has(k)){roleRawReuseCount++;return sharedBytes.get(k);}
   const p=pinned(assetBase,r);sharedBytes.set(k,p);return p;
  };
  // Convert async rejection to a handled result immediately; no unhandled
  // promise if an earlier catalog row has to be held.
  const bytes=await load(),loader=new GLTFLoader(new T.LoadingManager());
   r19Images.install(loader,r);
   const parse=async()=>{const parsed=await loader.parseAsync(pinCounts.get(k)>1?bytes.slice(0):bytes,"./");r23OriginalRoleOwnership.register(parsed.scene);return parsed;};
   if(shareExactStaticFlag(pinRows.get(k))){
    if(sharedFlagParses.has(k)){
     const original=await sharedFlagParses.get(k),cloned=cloneExactStaticFlag(original);
     if(cloned){roleExactStaticDecodeReuses++;return cloned;}
    }else{
     const original=parse();sharedFlagParses.set(k,original);return await original;
    }
   }
   return await parse();
 };
 const adaptRole=(r,g)=>{
  const adaptStart=performance.now();
  if(r.category==="actor"&&(!g.animations.length||!g.scene.getObjectByProperty("isSkinnedMesh",true)))throw Error("HOLD real reusable skeleton/animation missing "+r.key);
  if(templates.has(r.key))throw Error("HOLD duplicate asset "+r.key);
  if(r.actual_current_armour_only){let tri=0,skin=0,joints=0;g.scene.traverse(n=>{if(n.isMesh)tri+=(n.geometry.index?.count??n.geometry.attributes.position.count)/3;if(n.isSkinnedMesh){skin++;joints+=n.skeleton.bones.length;}});if(tri!==6199||skin!==1||joints!==17||JSON.stringify(g.animations.map(c=>c.name).sort())!==JSON.stringify(["Attack","Idle","Run","Walk"])||g.animations.some(c=>c.tracks.length!==51))throw Error("HOLD exact licensed original current armour rig and clips");}
  const unitDetail=r.category==="actor"&&/^actor:(worker|spear|bow):[01]$/.test(r.key)?unitSurfaceDetail(g.scene,r.key,r.sha256):null;const family=r.category==="actor"?portRoleFamilies(g.scene):null;const value={row:r,scene:g.scene,animations:g.animations,family,unitDetail};
  roleAdaptMs+=performance.now()-adaptStart;return value;
 };
 let r19Queue;
 try{
  r19Queue=await runR19RoleQueue(roleRows,async r=>{startupCheck();return decodeRole(r);},adaptRole,()=>performance.now(),1);
  if(r19Queue.failed){for(const x of r19Queue.values)x?.family?.material?.dispose();r23OriginalRoleOwnership.release();throw r19Queue.failed.error;}
  for(let i=0;i<roleRows.length;i++)templates.set(roleRows[i].key,r19Queue.values[i]);
  rollback.own("adapted role materials",()=>{for(const t of templates.values())t.family?.material?.dispose();});startupCheck();
  roleDecodeWaitMs=r19Queue.receipt.actualRoleTaskTimings.reduce((n,x)=>n+x.decode_ms,0);
 }finally{sharedBytes.clear();sharedFlagParses.clear();r19Images.clear();}
 onStartupStage({stage:"pinned_role_static_templates",duration_ms:Math.round(performance.now()-roleStart),decode_wait_ms:Math.round(roleDecodeWaitMs),material_adaptation_ms:Math.round(roleAdaptMs),source_count:roleRows.length,parallel_width:roleParallelWidth,rolling_decode:true,verified_identical_byte_reuses:roleRawReuseCount,actualR18ExactStaticFlagDecodeReuses:roleExactStaticDecodeReuses,decode_wait_is_critical_path:false,decode_wait_is_sum_of_overlapping_role_tasks:true,...r19Queue.receipt,...r19Images.proof(),ok:true});
 };
 const r16RoleBaseStart=performance.now();
 await initializeR16Templates();startupCheck();
 const [meadow,earth]=await timed("pinned_ground_base_textures_serial",()=>settledTextures(assetBase,catalog.textures));
 const sharedCourtPool=createCurrentCourtTexturePool(T,{assetBase:terrainAssetBase,emit:v=>onStartupStage({stage:"r94_shared_court_textures",...v})});rollback.own("shared court source map owner",()=>sharedCourtPool.dispose());
 rollback.own("base texture bitmaps",()=>{disposeBitmapTexture(meadow);disposeBitmapTexture(earth);});startupCheck();
 onStartupStage({stage:"r93_roles_then_base_textures",duration_ms:Math.round(performance.now()-r16RoleBaseStart),source_factories_settled:true,parallel_width:1,ok:true});
 const ash=privateActualAshSource?await createActualLiveAshPilot({renderer,base:privateActualAshSource.base,camera:cam,shadowLights:[sun],entityGroup,enabled:true}):null;
 const outpost=privateActualOutpostStockSource?await createCurrentOutpostStockPilot({renderer,entityGroup,base:privateActualOutpostStockSource.base,enabled:true}):null;
 const currentMountedPoseProfile=privateActualCurrentMountedPoseSource===true?CURRENT_MOUNT_PROFILE:null;if(currentMountedPoseProfile&&!privateActualMountedSources)throw Error("HOLD exact native mounted source requires actual authorized mounted art");const mountedSources=privateActualMountedSources?await loadPublicSafeMountedSources({...privateActualMountedSources,currentNativeMountedPoseProfile:currentMountedPoseProfile}):null;
 const stableSource=privateActualMountedSources?await loadActualCurrentStable(privateActualMountedSources.stable):null;
 const r47StableEnabled=explicitCastleGL&&actualBackend==="webgl2"&&candidateNativeConstructionSourceArt&&candidateNativeConstructionProgressArt&&!privateActualMountedSources;
 const r47Stable=createR47StableLane({enabled:r47StableEnabled,readPinned:row=>pinned(assetBase,row),load:loadActualCurrentStable,mount:mountCurrentStable});rollback.own("paid stable lane",()=>r47Stable.dispose());
 if(privateActualMountedSources&&(!explicitCombinedWebGPU||actualBackend!=="webgpu"||privateActualMountedSources.actualPrivateLiveScope!==true))throw Error("HOLD explicit qualified private actual mounted live scope");

 // Real source photographs with authoritative layout data (never old full
 // world/road atlas). Logical ground is flat because actual where() maps y=0;
 // highland/water type authoritative, physical relief/road art HOLD pending
 // authorized height/court/road stream or deterministic art inputs.
 const mats=[
  new T.MeshStandardMaterial({map:meadow,roughness:.96,color:0xffffff}),
  createR12CurrentWaterMaterial(),
  new T.MeshStandardMaterial({map:earth,color:0x9e9480,roughness:1}),
  new T.MeshStandardMaterial({map:meadow,color:0x515850,roughness:1}),
  new T.MeshStandardMaterial({color:0x1c3034,roughness:1}),
  new T.MeshStandardMaterial({map:earth,color:0x4b4841,roughness:1})
 ];
 const initialMats=mats.slice();rollback.own("base ground materials",()=>{for(const m of initialMats)m.dispose();});
 const exploredMemoryScope=privateActualLiveRidgeSource?.actualPrivateExploredTerrainMemory===true;
 if(exploredMemoryScope){
  if(!explicitCombinedWebGPU||actualBackend!=="webgpu"||privateActualLiveRidgeSource.public!==false||catalog.textures.meadow.sha256!=="2b33eb01f400b4db7018ebcab0f3dd71e33e442d40dccf3f36479fe4d63a65a2"||catalog.textures.earth.sha256!=="25900218d94eaba1d7ab76b33ea9e342cebccf3c8a7d5f19c4737f7d2dc2eece")throw Error("HOLD exact private known explored source");
  const memory=createExploredTerrainMemoryMaterials({renderer,meadow,earth});
  for(let i=0;i<3;i++){mats[i+3].dispose();mats[i+3]=memory[i];}
 }
 const originalTerrainMaterial=mats[0];
 const pilotGroup=new T.Group();entityGroup.add(pilotGroup);
 if(privateActualLiveRidgeSource&&(!explicitCombinedWebGPU||actualBackend!=="webgpu"||privateActualLiveRidgeSource.actualPrivateCurrentRidgeScope!==true||privateActualLiveRidgeSource.public!==false))throw Error("HOLD explicit live current native ridge scope");
 const candidateRidgeToe=privateActualLiveRidgeSource?.actualPrivateRidgeToePastureBlend===true;
 let ridge=privateActualLiveRidgeSource&&!candidateRidgeToe?await createActualLiveNativeRidge({renderer,scene,mapCount:4,assetBase:privateActualLiveRidgeSource.base}):null;
 const woodsGroup=new T.Group();entityGroup.add(woodsGroup);
 if(typeof candidateIronstoneLedge!=="boolean"||candidateIronstoneLedge&&(!candidateNonwood||!explicitCastleGL||expectedBackend!=="webgl2"))throw Error("HOLD explicit private current natural ironstone source");
 const nonwoodGroup=new T.Group();if(candidateNonwood)entityGroup.add(nonwoodGroup);
 const woodsRequested=combined||["tevy-current-woods","tevy-current-woods-webgl2"].includes(artProfile);
 if(privateActualMatureGroveSource&&(!combined||actualBackend!=="webgpu"||!privateActualLiveRidgeSource||privateActualMatureGroveSource.privateScope!==true||privateActualMatureGroveSource.public!==false))throw Error("HOLD explicit current mature grove private scope");

 if(typeof candidateOriginalWardenHall!=="boolean"||candidateOriginalWardenHall&&!candidateMainKeepDetail)throw Error("HOLD explicit original Warden art scope");
 if(typeof candidateMainKeepDetail!=="boolean"||candidateMainKeepDetail&&!candidateMatureFortress)throw Error("HOLD explicit mature main keep detail scope");
 if(typeof candidateMatureHouse!=="boolean"||candidateMatureHouse&&(!candidatePaidMass||!explicitCastleGL))throw Error("HOLD explicit original mature paid house WebGPU candidate");
 if(typeof candidateTradeHall!=="boolean"||candidateTradeHall&&(!candidateMatureHouse||!candidatePaidMass||!explicitCombinedWebGPU||expectedBackend!=="webgpu"))throw Error("HOLD explicit current Warden completed market WebGPU candidate");
 if(typeof candidateCoherentSettlementArt!=="boolean"||candidateCoherentSettlementArt&&(!candidateOriginalWardenHall||!candidateMatureHouse||!candidateTradeHall||!privateActualMatureGroveSource||!explicitCombinedWebGPU||expectedBackend!=="webgpu"))throw Error("HOLD exact private coherent Warden settlement art scope");
 const candidateNaturalCurrentMeadow=explicitCastleGL===true&&actualBackend==="webgl2"&&combined===true;
 if(!candidateNaturalCurrentMeadow||privateActualLiveRidgeSource!==null)throw Error("HOLD exact isolated WebGL2 meadow scope");
 const r18Wave=await runR18SourcePipeline([
  ["settlement",()=>artProfile!=="baseline"?timed("settlement_pilot",()=>createTevySettlementPilot({renderer,sharedCourtPool,r93VisiblePaidKinds:initialPaidKinds,r58HDMode,hdAssetBase:assetBase,assetBase:tevyBase,decoderBase,entityGroup:pilotGroup,lod:1,candidateKeepScale:combined,candidatePaidMass,barracksBase,candidateKeepCourt,terrainAssetBase,candidateFortifiedCourt,candidateMatureFortress,candidateMainKeepDetail,candidateOriginalWardenHall,candidateMatureHouse,candidateTradeHall,candidateCoherentSettlementArt})):null],
  ["nonwood",()=>candidateNonwood?timed("nonwood_stock_pilot",()=>createCurrentNonwoodStockPilot({renderer,entityGroup:nonwoodGroup,templates,assetBase:nonwoodAssetBase,decoderBase,mapCount:4,expectedBackend,candidateIronstoneLedge})):null],
  ["woodland",()=>woodsRequested?timed("woodland_pilot",()=>createCurrentWoodsPilot({renderer,assetBase:woodlandAssetBase,decoderBase,entityGroup:woodsGroup,composition:canopy?"five-canopy":"three-tree",smallMaskedGrove:privateActualSmallMaskedGrove,matureGrove:!!privateActualMatureGroveSource||explicitCastleGL})):null],
  ["terrain",()=>artProfile!=="baseline"?timed("native_terrain_pbr_pilot",()=>(combined?createR193Terrain:createCurrentTerrainPbr)({renderer,sharedCourtPool,r58HDMode,hdAssetBase:assetBase,assetBase:terrainAssetBase,candidateArchitectureContact,candidateNaturalCurrentMeadow,privateActualWoodlandFloorSource:{base:new URL("../assets/forest-floor/",import.meta.url),explicitPrivateWebGL2:true}})):null]
 ],{width:1,clock:()=>performance.now()});
 onStartupStage(r18Wave.receipt);
 if(r18Wave.failure){
  // Successful siblings are now fully settled; there is no pending preload.
  // Their objects won't leak if any independent source factory fails.
  for(const value of r18Wave.values){try{value?.dispose?.();}catch{}}
  throw r18Wave.failure.reason;
 }
 const [pilot,nonwood,woods,newTerrain]=r18Wave.values;for(const [i,v] of r18Wave.values.entries())if(v)rollback.own("returned art factory "+i,()=>v.dispose());startupCheck();
 const r37WoodViewCull=createR37WoodlandViewCull(T,woodsGroup.children,r28bQuality.software===true&&actualBackend==="webgl2",renderer.shadowMap);
 if(typeof candidateMatureGarrison!=="boolean"||candidateMatureGarrison&&(!candidateMatureHouse||!candidatePaidMass||!combinedBarracks||!explicitCastleGL))throw Error("HOLD explicit original complete current garrison WebGPU candidate");
 if(typeof candidateNativeConstructionStage!=="boolean"||candidateNativeConstructionStage&&(!candidateMatureGarrison||!nativeConstructionStageBase||!nativeConstructionStageManifestPin||expectedBackend!=="webgpu"))throw Error("HOLD explicit actual native construction stage WebGPU profile");
 if(typeof candidateGarrisonPrecinct!=="boolean"||candidateGarrisonPrecinct&&(!candidateMatureGarrison||!candidateArchitectureContact||!combinedBarracks||!explicitCastleGL))throw Error("HOLD exact private coherent garrison precinct scope");
 const loadBarracks=()=>combinedBarracks?timed("barracks_pilot",()=>createCurrentBarracksPilot({renderer,entityGroup:pilotGroup,base:barracksBase,manifestPin:barracksManifestPin,independentAudit:barracksIndependentAudit,enabled:true,candidateEnvelopeScale:explicitCombinedWebGPU||artProfile==="tevy-current-woods-layered-keep-barracks-envelope-webgl2"||artProfile==="tevy-current-woods-layered-keep-canopy-barracks-envelope-webgl2"?1.15:1,candidatePaidMass,candidateMatureGarrison,candidateGarrisonPrecinct,matureHouseMaterialContext:candidateMatureGarrison?pilot.actualMatureHouseMaterialContext():null})):null;
 let barracksPilot=progressivePaidAssets?null:await loadBarracks();
 const stageArt=candidateNativeConstructionStage?await createNativeConstructionStageArt({renderer,base:nativeConstructionStageBase,manifestPin:nativeConstructionStageManifestPin}):null;
 if(typeof candidateNativeConstructionSourceArt!=="boolean"||candidateNativeConstructionSourceArt&&(candidateNativeConstructionStage||!candidateMatureGarrison||!nativeConstructionStageBase||!nativeConstructionStageManifestPin||!nativeConstructionStagePrototypePin||!explicitCastleGL||expectedBackend!=="webgl2"))throw Error("HOLD explicit private native construction source art v2 profile");
 if(typeof candidateNativeConstructionProgressArt!=="boolean"||candidateNativeConstructionProgressArt&&!candidateNativeConstructionSourceArt)throw Error("HOLD explicit private native work progression scope");
 if(typeof candidateCompletedStorehouse!=="boolean"||candidateCompletedStorehouse&&(!candidateNativeConstructionProgressArt||!completedStorehouseBase||!completedStorehouseManifestPin||!explicitCastleGL||expectedBackend!=="webgl2"))throw Error("HOLD explicit actual current complete storehouse source profile");
 const loadConstruction=()=>candidateNativeConstructionSourceArt?timed("construction_stage_pilot",()=>createNativeConstructionSourceArt({renderer,base:nativeConstructionStageBase,manifestPin:nativeConstructionStageManifestPin,prototypePin:nativeConstructionStagePrototypePin,progressArt:candidateNativeConstructionProgressArt})):null;
 const loadStorehouse=async()=>{if(!candidateCompletedStorehouse)return {source:null,failure:null};try{return {source:await timed("completed_storehouse_pilot",()=>loadCurrentCompletedStorehouse({renderer,base:completedStorehouseBase,manifestPin:completedStorehouseManifestPin})),failure:null};}catch(e){return {source:null,failure:String(e)};}};
 const [initialStage,initialStorehouse]=progressivePaidAssets?[null,{source:null,failure:null}]:await r13Pair("construction_and_storage_source_pair",loadConstruction,loadStorehouse);
 let stageArtV2=initialStage,storehouseSource=initialStorehouse.source,storehouseSourceFailure=initialStorehouse.failure;
 // Opt-in only, preserve current-source authorization and all existing art gates.
 // Native renders and receives input whenever a newly current paid source is still pending.
 if(progressivePaidAssets&&(!explicitCastleGL||expectedBackend!=="webgl2"||!combinedBarracks||!candidateNativeConstructionSourceArt||!candidateCompletedStorehouse||privateActualAshSource||privateActualMountedSources))throw Error("HOLD unsupported progressive paid scope");
 let progressiveDisposed=false,sceneDisposed=false;
 const paidLanes={
  barracks:{state:progressivePaidAssets?"deferred":"ready",factory:loadBarracks,accept:v=>{barracksPilot=v;}},
  construction:{state:progressivePaidAssets?"deferred":"ready",factory:loadConstruction,accept:v=>{stageArtV2=v;}},
  storehouse:{state:progressivePaidAssets?"deferred":"ready",factory:loadStorehouse,accept:v=>{storehouseSourceFailure=v.failure;if(v.failure||!v.source)throw Error(v.failure||"missing completed storehouse source");storehouseSource=v.source;}}
 };
 function paidReceipt(){return Object.fromEntries(Object.entries(paidLanes).map(([id,x])=>[id,{state:x.state,error:x.error??null}]));}
 function requiredPaidLanes(s){
  const names=new Set();
  // Same visible cell predicate as the authoritative entity loop: no hidden or guessed sites.
  for(const a of s.sites){if(!visible(s,a.cell))continue;
   if(a.done&&a.kind==="barracks")names.add("barracks");
   if(!a.done&&(["housing","barracks"].includes(a.kind)||r47StableEnabled&&a.kind==="stable")&&a.construction_art_pose?.construction_progress)names.add("construction");
   if(a.done&&a.kind==="storehouse")names.add("storehouse");
  }
  return [...names];
 }
 function currentPaidAssetsReady(s){
  if(!progressivePaidAssets)return {ready:true,required:[],lanes:paidReceipt(),readOnly:true};
  if(progressiveDisposed||!currentScope(s))throw Error("HOLD progressive current paid source scope");
  const required=requiredPaidLanes(s);
  return {ready:required.every(id=>paidLanes[id].state==="ready"),required,lanes:paidReceipt(),readOnly:true};
 }
 function prepareCurrentPaidAssets(s){
  if(!progressivePaidAssets)return {ready:true,required:[],lanes:paidReceipt()};
  if(progressiveDisposed||!currentScope(s))throw Error("HOLD progressive source native scope");
  const required=requiredPaidLanes(s);
  demandCheck(s);
  // Original known opening audit excludes newly paid resource allocations.
  // Fail closed before any new factory instead of decoding during lease.
  if(required.some(id=>paidLanes[id].state!=="ready"))throw Error("R93 newly current paid asset requires native route "+JSON.stringify(required));
  for(const id of required){const lane=paidLanes[id];
   if(lane.state==="failed")throw Error("HOLD required paid source "+id+": "+lane.error);
   if(lane.state!=="deferred")continue;
   lane.state="pending";const started=performance.now();
   onStartupStage({stage:"lazy_paid_"+id,phase:"started",actualNativeTick:s.tick,actualNativeSequence:s.sequence});
   lane.promise=Promise.resolve().then(lane.factory).then(v=>{lane.accept(v);lane.state="ready";},e=>{throw e;}).catch(e=>{lane.error=String(e);lane.state="failed";}).then(()=>onStartupStage({stage:"lazy_paid_"+id,phase:"settled",ok:lane.state==="ready",duration_ms:Math.round(performance.now()-started),error:lane.error??null}));
  }
  return {ready:required.every(id=>paidLanes[id].state==="ready"),required,lanes:paidReceipt()};
 }
 onStartupStage({stage:"paid_sources_initial_gate",phase:"settled",ok:true,progressivePaidAssets,lanes:paidReceipt()});


 if(candidateRidgeToe){if(actualBackend!=="webgpu"||!combined||!newTerrain?.actualRidgeToePastureSource||privateActualLiveRidgeSource.public!==false)throw Error("HOLD exact current terrain ridge toe source");ridge=await createActualLiveNativeRidge({renderer,scene,mapCount:4,assetBase:privateActualLiveRidgeSource.base,terrainPastureSource:newTerrain.actualRidgeToePastureSource});}
 if(newTerrain)mats[0]=newTerrain.material;
 const veil=combined?createCurrentFogVeil({renderer,scene}):null;const r36BeforeTufts=new Set(scene.children),tufts=combined?createCurrentTufts({renderer,scene,software:r28bQuality.software===true}):null;
 if(veil)rollback.own("fog veil",()=>veil.dispose());if(tufts)rollback.own("current tufts",()=>tufts.dispose());
 const r36Foliage=createR36CurrentVegetationCull(T,scene.children.filter(o=>!r36BeforeTufts.has(o)),r28bQuality.software===true);
 const director=artProfile!=="baseline"?createLiveDirectedDaylight({renderer,scene,sun,hemisphere,quality:canopy?"tevy-current-canopy":"tevy-current",shadowMapSize:r28bQuality.shadowSize,softwareNoShadow:r28bQuality.software}):null;
 const terrain=new T.Mesh(new T.BufferGeometry(),mats);terrain.receiveShadow=true;terrainGroup.add(terrain);rollback.own("initial terrain geometry",()=>terrain.geometry.dispose());
 const r38GroundView=createR38GroundViewSubset(T,terrain);
 let lastFog=null,lastViewport=null,lastSession=null,lastSequence=0,lastTime=0,lastFrameTime=0,lastEvidence=null,activeScope=false;
 const r20Ground=createR20GroundCache(T),r21Shore=createR21ShoreUpdater(T),r47ShoreEvidence=createR47WaterEvidence();
 const r22StaticBounds=createR22StaticBounds(T,visible),r22ActorRetirement=createR22ActorRetirement();
 function rebuildTerrain(s){
  r38GroundView.beforeNativeRebuild();
  const {geometry,groupCells,...proof}=r20Ground.rebuild(s);
  const shore=r21Shore.apply(geometry,s);
  // The exact current Timber plain map has no water. Do not even create
  // the new water graph on dry openings, or touch the existing bank/road
  // shader. If a qualified native water group is exposed, borrow the
  // already-decoded exact PBR source once; terrain owner keeps disposal.
  if(hasR47NativeCurrentWater(s,shore)&&mats[1].userData.actualR47WaterSource?.schema!==R47_WATER_SCHEMA){
   const source=newTerrain?.actualR47ShoreSedimentSource;
   if(validR47SedimentSource(source)){const water=createR47CurrentWaterMaterial(source);mats[1].dispose();mats[1]=water;}
  }
  if(terrain.geometry!==geometry){terrain.geometry.dispose();terrain.geometry=geometry;}
  return {...proof,actualR16NativeGroundBuffers:{squareTypedExact:!s.terrain.hex,twoPass:true,oldAxialFallback:false,actualR20TypedAxialSourceOnly:true,sourceAuthorityAndGroupsUnchanged:true},actualR12CurrentShoreline:shore,...(exploredMemoryScope?{actualExploredTerrainMemory:{schema:"vc-native-known-explored-terrain-memory/1",actualExploredOnlyCellCountsByKnownTerrain:[groupCells[3],groupCells[4],groupCells[5]],actualCurrentCellCountsByKnownTerrain:[groupCells[0],groupCells[1],groupCells[2]],actualExistingGeometryUnchanged:true,actualCurrentPbrUnchangedByExploredMemory:true,actualConcurrentNaturalCurrentMeadow:privateActualLiveRidgeSource?.actualPrivateNaturalCurrentMeadow===true,actualUnknownVeilUnchanged:true,actualRememberedRoadsOrResourceArt:false,actualRememberedObjects:false,actualRememberedRidgeGeometry:false,actualSourceMeadowSHA:catalog.textures.meadow.sha256,actualSourceEarthSHA:catalog.textures.earth.sha256,public:false}}:{})};
 }
 let terrainInfo=null,firstSyncMeasured=false;
 // Lightweight cumulative telemetry, one clock sample per major stage.
 // Counts actual accepted snapshots/renderer submissions only (not FPS
 // estimates or inferred native speed). Session reset never changes game.
 let r11Perf=null;
 function r11Record(s,t0,tArt,tEntities,tFinish,tRender){
  if(!r11Perf||r11Perf.session!==s.session)r11Perf={session:s.session,firstWall:t0,firstTick:s.tick,firstSequence:s.sequence,syncs:0,frames:0,cpuArt:0,cpuEntities:0,cpuTail:0,renderWall:0,frameWall:0};
  const p=r11Perf;p.syncs++;p.cpuArt+=tArt-t0;p.cpuEntities+=tEntities-tArt;p.cpuTail+=tFinish-tEntities;p.renderWall+=tRender-tFinish;
  const elapsed=tRender-p.firstWall,avg=x=>Math.round(x/p.syncs*100)/100;
  return {actualAcceptedNativeSnapshots:p.syncs,actualAdditionalRenderFrames:p.frames,actualFirstNativeTick:p.firstTick,actualLastNativeTick:s.tick,actualFirstNativeSequence:p.firstSequence,actualLastNativeSequence:s.sequence,
   actualElapsedWallMs:Math.round(elapsed),actualTickDelta:s.tick-p.firstTick,actualNativeTicksPerWallSecond:elapsed>0?Math.round((s.tick-p.firstTick)*100000/elapsed)/100:0,
   actualMeanSyncPrepareArtMs:avg(p.cpuArt),actualMeanSyncEntitiesMs:avg(p.cpuEntities),actualMeanSyncTailMs:avg(p.cpuTail),actualMeanSyncRenderCallMs:avg(p.renderWall),actualMeanAdditionalFrameMs:p.frames?Math.round(p.frameWall/p.frames*100)/100:0};
 }
 function instantiate(key,id,a){
  const t=templates.get(key);if(!t)return null;
  const node=t.row.category==="actor"?cloneSkeleton(t.scene):t.scene.clone(true);node.name="live:"+id;entityGroup.add(node);
  node.traverse(n=>{if(n.isMesh){n.castShadow=true;n.receiveShadow=true;}});
  const r23Wardrobe=applyR23CivilianWardrobe(node,t.row.key,t.row.sha256,a?.id);
  if(r23Wardrobe)node.userData.actualR23Wardrobe=r23Wardrobe;
  const r26Wardrobe=applyR26NaturalWardrobe(node,t.row.key,t.row.sha256,a?.id);if(r26Wardrobe)node.userData.actualR26Wardrobe=r26Wardrobe;
  const r35Body=t.row.category==="actor"&&t.unitDetail?prepareR35Body(node,t.row.key,t.row.sha256):null;
  const clips=new Map(t.animations.map(c=>[c.name,c])),mixer=clips.size?new T.AnimationMixer(node):null;
  const row={node,key,mixer,clips,playing:null,previous:null,template:t.row,unitDetail:t.unitDetail,nativeExactCurrentClip:false,nativeFallbackPaused:false,r35Body,r22ImmutableStatic:t.row.category==="static"&&!mixer};if(t.row.category==="actor")r22ActorRetirement.register(node,t.scene);live.set(id,row);return row;
 }
 const r35CargoSupport=createR35CargoSupport();rollback.own("cargo support",()=>r35CargoSupport.dispose());
 function discard(id){const g=live.get(id);if(!g)return;if(!r22ActorRetirement.retire(g))g.mixer?.stopAllAction();g.mounted?.dispose();g.constructionStage?.dispose();g.node.removeFromParent();live.delete(id);}
 const r15Selection=createActualSelectionBatches(entityGroup),r25ActorContact=createR25ActorContact(entityGroup,r28bQuality.software);rollback.own("actor selection/contact",()=>{r15Selection.dispose();r25ActorContact.dispose();});
 function selection(id,a){r15Selection.add(a);}
 function update(row,a,dt,s){
  resetR35Body(row,false);r35CargoSupport.clear(row);
  row.node.position.fromArray(a.world);if(typeof a.yaw==="number")row.node.rotation.y=a.yaw;
  if(row.template.actual_current_armour_only){row.nativeExactCurrentClip=true;const {visual:v,native}=authorizeCurrentArmour(s,a,privateActualCurrentArmourSource);const clip=row.clips.get(v.clip);if(!clip||Math.abs(clip.duration-native.duration)>1e-5||v.phase>clip.duration+1e-5)throw Error("HOLD exact current native role duration");if(row.playing!==v.clip){row.mixer.stopAllAction();row.mixer.clipAction(clip).reset().setLoop(T.LoopRepeat,Infinity).play();row.playing=v.clip;}const action=row.mixer.clipAction(clip);action.stopFading();action.setEffectiveWeight(1);action.setEffectiveTimeScale(v.speed);action.paused=!v.playing||s.paused;action.time=v.phase;row.mixer.update(0);if(Math.abs(action.time-v.phase)>1e-6||Math.abs(action.getEffectiveWeight()-1)>1e-6)throw Error("HOLD actual current native phase/weight");row.previous=a.world.slice();return {name:v.clip,phase:v.phase,exact:true,actual_source_phase_applied:true,actual_effective_weight:action.getEffectiveWeight(),actual_effective_phase:action.time,actual_source_playing:v.playing,actual_source_speed:v.speed,actual_paused:action.paused,actual_full_native_blend_equivalence:false};}
  if(currentMountedPoseProfile&&["spear","bow"].includes(a.kind)){row.nativeExactCurrentClip=true;const v=a.visual;if(!row.mixer||!v||!["idle","walk","attack"].includes(v.clip)||!Number.isFinite(v.phase)||v.phase<0||!Number.isFinite(v.speed)||v.speed<=0||typeof v.playing!=="boolean")throw Error("HOLD exact current infantry native clip; no invented attack or idle");const clip=row.clips.get(v.clip);if(!clip||v.phase>clip.duration+1e-5)throw Error("HOLD current infantry exact source phase range");if(row.playing!==v.clip){row.mixer.stopAllAction();const x=row.mixer.clipAction(clip).reset().setLoop(v.clip==="attack"?T.LoopOnce:T.LoopRepeat,v.clip==="attack"?1:Infinity);x.clampWhenFinished=v.clip==="attack";x.play();row.playing=v.clip;}const action=row.mixer.clipAction(clip);action.enabled=true;action.stopFading();action.setEffectiveWeight(1);action.setEffectiveTimeScale(v.speed);action.paused=!v.playing||s.paused;action.time=v.phase;row.mixer.update(0);if(Math.abs(action.time-v.phase)>1e-5||Math.abs(action.getEffectiveWeight()-1)>1e-6)throw Error("HOLD exact current infantry source phase/weight");row.previous=a.world.slice();return {name:v.clip,phase:v.phase,exact:true,actual_source_phase_applied:true,actual_effective_phase:action.time,actual_effective_weight:action.getEffectiveWeight(),actual_source_playing:v.playing,actual_source_speed:v.speed,actual_attack_once:v.clip==="attack",actual_full_native_blend_equivalence:false};}
  if(!row.mixer)return {clip:null,exact:false};
  if(nativeRoleClips[a.kind]&&row.unitDetail){
   const pose=exactNativeUnitSample(row,a,s);
   if(pose){
    const inView=cameraVisible(s.view,a.world);
    const actualR35BodyMotion=observeR35Body(row,a,s,performance.now(),inView,pose.exact);
    const actualR35NativeCargo=r35CargoSupport.sync(row,a,s,inView,pose.exact);
    return {...pose,unit_surface_detail:row.unitDetail,actualR35BodyMotion,actualR35NativeCargo};
   }
   // Missing or out-of-range pose telemetry retains existing current-position
   // fallback; never extrapolate a stale exact attack/gather clip or present a
   // fabricated exact receipt.
   resetNativePose(row);resetR35Body(row);
   if(row.nativeExactCurrentClip){row.mixer.stopAllAction();row.playing=null;row.nativeExactCurrentClip=false;}
   row.nativeFallbackPaused=!!s.paused;
  }
  const choice=chooseClip(a,row.previous,row.clips,dt);
  if(row.unitDetail&&choice.exact){ // malformed/mismatched native telemetry
   const fallback=chooseClip({...a,visual:undefined},row.previous,row.clips,dt);
   Object.assign(choice,fallback,{exact:false});
  }
  if(choice.name&&row.playing!==choice.name){if(row.playing)row.mixer.clipAction(row.clips.get(row.playing)).fadeOut(.1);row.mixer.clipAction(row.clips.get(choice.name)).reset().fadeIn(.1).play();row.playing=choice.name;}
  if(choice.exact&&Number.isFinite(choice.phase)&&row.playing)row.mixer.clipAction(row.clips.get(row.playing)).time=choice.phase;
  row.previous=a.world.slice();
  return row.unitDetail?{...choice,unit_surface_detail:row.unitDetail,actual_native_snapshot_sample:false}:choice;
 }
 startupCheck();rollback.commit();
 return {backend:actualBackend,prepareCurrentPaidAssets,currentPaidAssetsReady,probeDirectIron:(s,at)=>activeScope&&lastEvidence?raycastCurrentIron(T,nonwoodGroup,cam,s,lastEvidence,at):null,gpuFrameState:()=>r29Gate.state(),gpuFrameCompletion:()=>r29Gate.completion(),gpuFrameDiagnostics:()=>r29Gate.receipt(),async leaseFrameProof(s,before,deadline,onDiagnostic){if(!activeScope||lastSession!==s.session||lastSequence!==s.sequence||lastEvidence?.sequence!==s.sequence)throw Error('R86 exact actual last scene source mismatch');return attestActualLeaseFrame({renderer,gl,frame:s,evidence:lastEvidence,gate:r29Gate,health:()=>({lost,uncaptured}),before,deadline,onDiagnostic});},async hiddenWarmupFence(s,before,deadline,onDiagnostic){if(!activeScope||lastSession!==s.session||lastSequence!==s.sequence||lastEvidence?.sequence!==s.sequence||s.startup_transition?.state!=='native'||s.presentation_lease?.state!=='native'||!s.input_allowed)throw Error('R86 hidden warmup must be actual live unleased frame');return attestActualLeaseFrame({renderer,gl,frame:s,evidence:lastEvidence,gate:r29Gate,health:()=>({lost,uncaptured}),before,deadline,hiddenWarmup:true,onDiagnostic});},deviceHealth:()=>({lost:lost?{...lost}:null,uncaptured:uncaptured.slice()}),actualCurrentRidgeEvidence:()=>ridge?.evidence()??null,async firstFrameEvidence(){if(actualBackend==="webgpu")await device.queue.onSubmittedWorkDone();else gl.finish();return {actual_backend:actualBackend,actual_gpu_queue_completed:actualBackend==="webgpu",webgl2_context_confirmed:actualBackend==="webgl2",timestamps_requested:false,device_lost:lost,uncaptured_errors:uncaptured.slice()};},sync(s,now=performance.now(),r30HeldFrame=null){
  demandCheck(s);
  if(progressivePaidAssets&&currentScope(s)&&!prepareCurrentPaidAssets(s).ready)throw Error("HOLD current paid source not yet ready; use real native canvas");
  if(!currentScope(s)){r38GroundView.beforeNativeRebuild();r20Ground.clear();r15Selection.clear();r25ActorContact.clear();ridge?.hide();ash?.reset();outpost?.reset();veil?.hide();tufts?.hide();r36Foliage.clear();pilot?.sync(s);barracksPilot?.sync(s);r37WoodViewCull.beforeUpdate();woods?.sync(s);r37WoodViewCull.clear();nonwood?.sync(s);nonwoodGroup.visible=false;pilotGroup.visible=false;woodsGroup.visible=false;for(const id of [...live.keys()])discard(id);terrainGroup.visible=false;activeScope=false;return {status:"HOLD",reason:"only actual 4P Timber current scope",rendered:false};}
  if(lastSession===s.session&&s.sequence<=lastSequence)return {status:"IGNORED_STALE_SNAPSHOT",rendered:false};
  if(lastSession!==s.session){ash?.reset();outpost?.reset();for(const id of [...live.keys()])discard(id);lastFog=null;lastSession=s.session;lastTime=now;}
  const r11Start=performance.now(),firstSyncStart=firstSyncMeasured?null:r11Start;
  const mountedFrame=validateMountedPoseRows(s,currentMountedPoseProfile);lastSequence=s.sequence;terrainGroup.visible=true;activeScope=true;const dt=Math.max(0,Math.min(.1,(now-lastTime)/1000));lastTime=now;
  const fog=[s.terrain.current_b64,s.terrain.explored_b64,s.terrain.known_terrain_b64];if(!lastFog||fog.some((v,i)=>v!==lastFog[i])){terrainInfo=rebuildTerrain(s);lastFog=fog;}
  const [x,y,w,h]=s.view.logical_rect;if(!lastViewport||lastViewport[0]!==w||lastViewport[1]!==h){renderer.setSize(w,h,false);lastViewport=[w,h];}
  camera(cam,s.view);sun.target.position.fromArray(s.view.focus);sun.position.copy(sun.target.position).add(new T.Vector3(-28,45,19));sun.shadow.camera.left=-26;sun.shadow.camera.right=26;sun.shadow.camera.top=26;sun.shadow.camera.bottom=-26;
  const ashArt=ash?.sync(s)??null;
  const outpostArt=outpost?.sync(s)??null;
  r37WoodViewCull.beforeUpdate();const art=pilot?.sync(s)??null,terrainArt=newTerrain?.update(s)??null,woodsArt=woods?.sync(s)??null,nonwoodArt=nonwood?.sync(s)??null;const actualR37WoodlandViewCull=r37WoodViewCull.afterUpdate(cam,woodsArt);nonwoodGroup.visible=!!nonwood;pilotGroup.visible=true;woodsGroup.visible=!!woods;
  if(s.sites.some(a=>a.kind==="stable"&&visible(s,a.cell)&&cameraVisible(s.view,a.world)))throw Error("R93 current stable source requires native fallback");
  const barracksArt=barracksPilot?.sync(s)??null,barracksIds=new Set(barracksArt?.rendered?.map(x=>x.id)??[]);
  const r11ArtDone=performance.now();
  const replaced=new Set([...(art?.rendered?.map(x=>x.id)??[]),...barracksIds]);
  // Only accepted actual current timber IDs. Old food/iron and all missing/held/out-of-view wood remain original.
  const woodsReplaced=new Set(woodsArt?.rendered?.map(x=>x.id)??[]),nonwoodReplaced=new Set(nonwoodArt?.rendered?.map(x=>x.id)??[]);
  const current=new Set(),missing=[...(ashArt?.missing??[]),...(outpostArt?.missing??[])],actors=[],staticRows=[],withheldNonwood=[],ashRouting=[];r15Selection.begin(s,cameraVisible);
  for(const a of s.actors){if(!visible(s,a.cell))continue;const id="a:"+a.id,key="actor:"+a.kind+":"+a.team;if(!cameraVisible(s.view,a.world)){discard(id);continue;}if(privateActualCurrentArmourSource&&a.kind==="armour"){try{authorizeCurrentArmour(s,a,privateActualCurrentArmourSource);}catch(e){discard(id);if(cameraVisible(s.view,a.world))missing.push({id,kind:key,reason:String(e)});continue;}}if(a.actual_armour_source&&a.kind!=="armour")throw Error("HOLD current role identity attached to wrong native actor");let row=live.get(id);if(row&&row.key!==key){discard(id);row=null;}if(mountedSources&&a.kind==='horse'){
   if(!currentMountedPoseProfile&&!['idle','move'].includes(a.mode)){discard(id);if(cameraVisible(s.view,a.world))missing.push({id,kind:key,reason:'actual mounted presentation mode not qualified; no substitute'});continue;}
   if(!row){const mounted=createPublicSafeMountedActor(mountedSources,{snapshot:s,actor:a,enable:true,sourceFrame:mountedFrame});const node=mounted.root;node.name='live:'+id;entityGroup.add(node);node.traverse(n=>{if(n.isMesh){n.castShadow=true;n.receiveShadow=true;}});row={node,key,mounted};live.set(id,row);}
   row.snapshot=s;row.actor=a;row.mountedFrame=mountedFrame;const pose=row.mounted.update(s,a,dt,mountedFrame);current.add(id);selection(id,a);actors.push({id:a.id,kind:a.kind,team:a.team,position:a.world,yaw:a.yaw,pose});continue;
  }row??=instantiate(key,id,a);if(!row){if(cameraVisible(s.view,a.world))missing.push({id,kind:key});continue;}current.add(id);const pose=update(row,a,dt,s);selection(id,a);let actualExtendedRole=null;if(row.template.actual_current_armour_only){const {native,asset}=authorizeCurrentArmour(s,a,privateActualCurrentArmourSource);let triangles=0,skins=0,joints=0;row.node.updateMatrixWorld(true);row.node.traverse(n=>{if(n.isMesh)triangles+=(n.geometry.index?.count??n.geometry.attributes.position.count)/3;if(n.isSkinnedMesh){skins++;joints+=n.skeleton.bones.length;n.skeleton.update();}});if(triangles!==6199||skins!==1||joints!==17||row.template.sha256!==asset.sha256||!pose.actual_source_phase_applied)throw Error("HOLD exact current authored rig pose");const bb=new T.Box3().setFromObject(row.node,true);actualExtendedRole={actual_source_sha256:row.template.source_sha256,actual_asset_sha256:row.template.sha256,actual_native_source_identity:native,actual_native_source_receipt_sha256:row.template.actual_current_native_source_receipt_sha256,actual_triangles:triangles,actual_skins:skins,actual_joints:joints,actual_pose_world_bounds:[bb.min.toArray(),bb.max.toArray()],actual_extra_entities:0,actual_current_only:true};}actors.push({id:a.id,kind:a.kind,team:a.team,position:a.world,yaw:a.yaw,pose,...(row.node.userData.actualR23Wardrobe?{actualR23Wardrobe:row.node.userData.actualR23Wardrobe}:{}),...(row.node.userData.actualR26Wardrobe?{actualR26Wardrobe:row.node.userData.actualR26Wardrobe}:{}),...(actualExtendedRole?{actualExtendedRole}:{})});}
  const r15Selected=r15Selection.flush(),r25Contact=r25ActorContact.update(s,actors,cameraVisible);
  for(const [kind,list] of [["keep",s.keeps],["site",s.sites],["stock",s.stocks],["flag",s.flags]])for(const a of list){
   if(!visible(s,a.cell)||kind==="keep"&&!a.alive||kind==="stock"&&a.left<=0)continue;
   const id=kind+":"+a.id;
   if(outpost&&kind==='stock'){const d=outpost.classify(a);if(d?.handled){discard(id);if(d.rendered)staticRows.push({...d.rendered,kind:'actual-current-outpost-source'});if(d.missing&&!missing.some(x=>x.id===id))missing.push(d.missing);continue;}}
   if(ash&&a.team===1&&(kind==='keep'||kind==='site')){
    const d=ash.classify(s,kind,a,{actualNativeStage:!!stageArtV2,actualStableComplete:!!stableSource,actualWarehouseComplete:!!storehouseSource});
    if(d){ashRouting.push({id,handled:d.handled,delegate:d.delegate??null,reason:d.reason??null,actualMissing:d.missing??null});if(d.handled){discard(id);if(d.rendered)staticRows.push({...d.rendered,kind:'actual-current-ash-completed-source'});if(d.missing&&!missing.some(x=>x.id===d.missing.id))missing.push(d.missing);continue;}}
    if(!d||d.handled!==false||!(['actual-native-construction-v2','actual-stable-completed-source'].includes(d.delegate)||d.delegate==='actual-warehouse-completed-source'&&!!storehouseSource)){discard(id);missing.push({id,kind:'actual-ash-source-route-held',reason:'no explicit verified Ash source delegate'});continue;}
   }
   if(stageArtV2&&kind==='site'&&!a.done&&(['housing','barracks'].includes(a.kind)||r47StableEnabled&&a.kind==='stable')&&a.construction_art_pose?.construction_progress){
    const near=cameraVisible(s.view,a.world)||a.footprint?.some(c=>[0,2].some(h=>cameraVisible(s.view,[c[0]*s.terrain.cell_m,h,c[1]*s.terrain.cell_m])));
    let row=live.get(id);
    try{
     if(row&&(row.key!=='actual-native-construction-source-art-v2'||!row.constructionStage||!stageArtV2.canReuse(s,a,row.constructionStage))){discard(id);row=null;}
     if(!row){const sourceArt=stageArtV2.create(s,a);entityGroup.add(sourceArt.node);row={node:sourceArt.node,key:'actual-native-construction-source-art-v2',constructionStage:sourceArt};live.set(id,row);}
     current.add(id);staticRows.push({id,kind:row.key,...row.constructionStage.evidence});
    }catch(e){discard(id);if(near)missing.push({id,kind:'actual-native-construction-source-art-v2',reason:String(e)});}continue;
   }
   if(storehouseSource&&kind==='site'&&a.kind==='storehouse'&&a.done){
    const near=cameraVisible(s.view,a.world)||a.footprint?.some(c=>[0,2].some(y=>cameraVisible(s.view,[c[0]*s.terrain.cell_m,y,c[1]*s.terrain.cell_m])));
    let r=live.get(id);
    try{
     if(r&&(r.key!=='actual-native-current-completed-storehouse'||!r.storehouseSource||!storehouseSource.canReuse(s,a,r.storehouseSource))){discard(id);r=null;}
     if(!r){const source=storehouseSource.mount(s,a);entityGroup.add(source.node);r={node:source.node,key:'actual-native-current-completed-storehouse',storehouseSource:source};live.set(id,r);}
     current.add(id);staticRows.push({id,kind:r.key,...r.storehouseSource.evidence});
    }catch(e){discard(id);if(near)missing.push({id,kind:'actual-native-current-completed-storehouse',reason:String(e)});}continue;
   }
   if(r47StableEnabled&&kind==='site'&&a.kind==='stable'&&a.done){
    const near=cameraVisible(s.view,a.world)||a.footprint?.some(c=>[0,3].some(y=>cameraVisible(s.view,[c[0]*s.terrain.cell_m,y,c[1]*s.terrain.cell_m])));
    const decision=r47Stable.classify(s,a);
    if(decision.status!=='ready'){
      discard(id);if(near)missing.push({id,kind:'actual-r47-complete-stable-held',reason:decision.status});continue;
    }
    let r=live.get(id);const sig=decision.scope.key;
    if(r&&(r.key!=='actual-r47-paid-licensed-stable'||r.fitSig!==sig)){discard(id);r=null;}
    if(!r){try{const q=r47Stable.create(s,a);entityGroup.add(q.node);r={node:q.node,key:'actual-r47-paid-licensed-stable',fitSig:sig,stable47Marker:q.marker};live.set(id,r);}
      catch(e){discard(id);if(near)missing.push({id,kind:'actual-r47-complete-stable-fit-held',reason:String(e)});continue;}}
    current.add(id);staticRows.push({id,kind:r.key,yaw:a.yaw,actual_source_sha256:r.stable47Marker.actualTeamSourceSha,actual_full_paid_site_triangle_support:true,actualR47LicensedStable:r.stable47Marker});continue;
   }
   if(stableSource&&kind==='site'&&a.kind==='stable'){
    const near=cameraVisible(s.view,a.world)||a.footprint?.some(c=>[0,12].some(h=>cameraVisible(s.view,[c[0]*s.terrain.cell_m,h,c[1]*s.terrain.cell_m])));
    if(!a.done||![0,1].includes(a.team)){discard(id);if(near)missing.push({id,kind:'actual-stable-source-held',reason:'actual construction source pending GPU qualification or unknown team'});continue;}
    if(!a.footprint?.every(c=>visible(s,c))){discard(id);if(near)missing.push({id,kind:'actual-stable-current-footprint-held'});continue;}
    let r=live.get(id);const sig=JSON.stringify([a.world,a.yaw,a.footprint]);if(r&&(!r.stableSource||r.fitSig!==sig)){discard(id);r=null;}if(!r){try{const q=mountCurrentStable(stableSource,s,a);entityGroup.add(q.node);r={node:q.node,key:'site:stable:'+a.team+':complete',stableSource:true,fitSig:sig};live.set(id,r);}catch(e){if(near)missing.push({id,kind:'actual-stable-physical-fit-held',reason:String(e)});continue;}}
    current.add(id);staticRows.push({id,kind:'actual-paid-stable-source',yaw:a.yaw,actual_source_sha256:a.team===0?stableSource.sha:stableSource.ashActualSourceSha,actual_semantic_dedup_from_qualified_warden_geometry:true,actual_full_paid_site_triangle_support:true});continue;
   }if(kind==="stock"&&[0,2].includes(a.kind)&&nonwoodReplaced.has(id)){discard(id);staticRows.push({id,kind:"actual-r210-current-nonwood"});continue;}if(candidateNonwood&&kind==="stock"&&[0,2].includes(a.kind)){discard(id);const sourceRow=s.nonwood_stock_art_current?.rows?.find(r=>r.id===a.id),near=cameraVisible(s.view,a.world);const reason=sourceRow?(near?"actual_current_nonwood_asset_held":"off_camera_culled"):"native_full_mask_not_current";withheldNonwood.push({id,kind:a.kind,reason,near_camera:near});if(sourceRow&&near)missing.push({id,kind:"current-nonwood",reason:"HOLD exact current stock art failed without legacy fallback"});continue;}if(kind==="stock"&&a.kind===1&&woodsReplaced.has(id)){discard(id);staticRows.push({id,kind:"actual-tevy-current-woods"});continue;}if(combined&&kind==="stock"&&a.kind===1){discard(id);if(cameraVisible(s.view,a.world))missing.push({id,kind:"current-woodland",reason:"HOLD no exact currently rooted mature-wood asset; no old wood fallback"});continue;}if((candidateTradeHall||explicitCastleGL)&&kind==='site'&&a.kind==='market'&&a.team===0&&a.done===true){discard(id);const decision=classifyCurrentWardenMarket(s,a),rendered=art?.rendered?.find(x=>x.id===id&&x.kind==='market');
     if(decision.state==='admit'&&rendered?.actual_full_triangle_sat===true&&((candidateCoherentSettlementArt||explicitCastleGL)?((explicitCastleGL?(rendered.triangles===8072&&rendered.actual_paid_market_hall?.actualR22GuildSigns?.actualAddedTriangles===360&&rendered.actual_paid_market_hall?.actualR22GuildSigns?.actualRaisedGuildSigns===2&&rendered.actual_paid_market_hall?.actualR21MerchantLantern?.actualMerchantLanternBelfry===1&&rendered.actual_paid_market_hall?.actualR21MerchantLantern?.actualAddedTriangles===662&&rendered.actual_paid_market_hall?.actualR17CoveredMarketAisles?.actualAddedTriangles===840):rendered.triangles===6210)&&rendered.actual_current_occupied_cells===21&&rendered.actual_paid_market_hall?.schema==='vc-r285-original-mature-current-market-source/1'&&rendered.actual_paid_market_hall.actualMarketClerestory?.actualRoofPlanes===4&&rendered.actual_paid_market_hall.actualMarketClerestory.actualClerestorySideOpenings===4&&rendered.actual_paid_market_hall.actualMarketClerestory.actualRoofPhysicalTilePieces===144&&rendered.actual_paid_market_hall.actual_retained_rendered_source_triangles===1680&&rendered.actual_paid_market_hall.actual_original_stall_sha256==='3356ec1b33c2b2dc45aef050040de2610f4db5628009b7d46175a7ff324eeb82'&&rendered.actual_paid_market_hall.actual_original_source_pbr_uv_color_reuse===true&&rendered.actual_paid_market_hall.actual_original_pbr_materials_unchanged===true&&rendered.actual_paid_market_hall.actual_distinct_draw_materials===7&&rendered.actual_paid_market_hall.actual_no_gameplay_capacity_added===true):(rendered.triangles===5002&&rendered.actual_paid_market_hall?.schema==='vc-r285-original-mature-current-market-source/1'))){staticRows.push({id,kind:'actual-current-warden-trade-market',actual_full_paid_current_triangle_support:true});}
     else if(decision.state!=='withheld')missing.push({id,kind:'actual-current-warden-trade-market',reason:'HOLD full current complete native market or qualified source absent; no fallback'});
     continue;}if(candidateGarrisonPrecinct&&kind==="site"&&a.kind==="barracks"&&a.team===0&&a.done&&!barracksIds.has(id)){
     discard(id);
     const fullyCurrent=Array.isArray(a.footprint)&&a.footprint.length===21&&a.footprint.every(c=>visible(s,c));
     if(fullyCurrent&&(cameraVisible(s.view,a.world)||a.footprint.some(c=>cameraVisible(s.view,[c[0]*s.terrain.cell_m,0,c[1]*s.terrain.cell_m]))))missing.push({id,kind:"actual-current-warden-precinct",reason:"HOLD qualified complete paid source absent; no generic fallback"});
     continue;
   }if(replaced.has(id)){discard(id);staticRows.push({id,kind:barracksIds.has(id)?"actual-r196:barracks":"actual-tevy:"+kind});continue;}if(stageArt&&kind==='site'&&a.kind==='barracks'&&!a.done&&a.owner===s.seat){
    let row=live.get(id);
    try{
     if(row&&(!row.constructionStage||!stageArt.canReuse(s,a,row.constructionStage))){discard(id);row=null;}
     if(!row){const stage=stageArt.create(s,a);entityGroup.add(stage.node);row={node:stage.node,key:'actual-native-construction-stage',constructionStage:stage};live.set(id,row);}
     current.add(id);staticRows.push({id,kind:'actual-native-current-barracks-stage',...row.constructionStage.evidence});
    }catch(e){discard(id);if(cameraVisible(s.view,a.world))missing.push({id,kind:'actual-native-current-barracks-stage',reason:String(e)});}
    continue;
   }
   const actualFlag=kind==="flag"?actualCurrentFlagPresentation(a,4,actualFlagFamily):null;
   if(kind==="flag"&&!actualFlag){discard(id);if(cameraVisible(s.view,a.world))missing.push({id,kind:"flag",reason:"actual source shape/team/owner or audited factory prototype unavailable",actualOwner:a.owner,actualOwnerTeam:a.owner_team});continue;}
   const key=kind==="keep"?"keep:"+a.team:kind==="site"?"site:"+a.kind+":"+a.team+":"+(a.done?"complete":"construction"):kind==="stock"?"stock:"+a.kind:actualFlag.key;
   if(!cameraVisible(s.view,a.world)&&!a.footprint?.some(c=>visible(s,c)&&cameraVisible(s.view,[c[0]*s.terrain.cell_m,0,c[1]*s.terrain.cell_m]))){discard(id);continue;}
   let row=live.get(id);if(row&&row.key!==key){discard(id);row=null;}row??=instantiate(key,id,a);if(!row){if(cameraVisible(s.view,a.world))missing.push({id,kind:key});continue;}if((kind==="keep"||kind==="site"||kind==="flag")&&typeof a.yaw!=="number"){if(cameraVisible(s.view,a.world))missing.push({id,kind:key,reason:"actual static root yaw telemetry missing"});discard(id);continue;}
   update(row,a,dt);
   if(!r22StaticBounds.check(s,a,row)){if(cameraVisible(s.view,a.world))missing.push({id,kind:key,reason:"actual full geometry footprint not currently visible"});discard(id);continue;}
   current.add(id);staticRows.push({id,kind:key,yaw:a.yaw??null,...(actualFlag??{})});
  }
  for(const id of [...live.keys()])if(!current.has(id))discard(id);
  const r11EntitiesDone=performance.now();
  const contact=candidateArchitectureContact?newTerrain.updateArchitectureContact(s,pilotGroup,[...(art?.rendered??[]),...(barracksArt?.rendered??[])]):null;
  const lighting=director?.update(cam,s)??null;
  const currentFogVeil=veil?.update(s,cam)??null;r36Foliage.beforeUpdate();const currentTufts=tufts?.update(s,terrainArt)??null;const actualR36FoliageViewCull=r36Foliage.afterUpdate(cam,currentTufts);
  const woodlandFloor=candidateNaturalCurrentMeadow?newTerrain.updateWoodlandFloor(s,woodsArt):null;
  const exactMountedCloseCoverage=privateActualLiveRidgeSource||privateActualMountedSources&&s.view.orthographic_size===12?exactCurrentWoodlandProjection(s,woodsArt,privateActualSmallMaskedGrove):null;
  const combinedReady=!combined||currentFogVeil?.status==="PRIVATE_ACTUAL_NEUTRAL_FOG"&&currentTufts?.status==="PRIVATE_ACTUAL_CURRENT_TUFTS"&&woodsArt?.status==="PRIVATE_CURRENT_WOODS"&&woodsArt.held.length===0&&(!canopy||(exactMountedCloseCoverage?exactMountedCloseCoverage.valid:woodsArt.canopyBudgetFallback.length===0&&woodsArt.rendered.length>0&&woodsArt.rendered.every(x=>x.trees.length===5||privateActualSmallMaskedGrove&&x.cells===9&&x.trees.length===3&&x.actualSmallCurrentGrove===true)));
  const nativeRidgeArt=ridge?.sync(s)??null;
  const actualR38GroundViewSubset=r38GroundView.afterUpdate(cam,terrainInfo?.nativeMapGeometry?.actualRendererQualified===true&&newTerrain?.material===mats[0]&&terrainArt?.status==="PRIVATE_LIVE_CURRENT_PBR_TERRAIN"&&currentFogVeil?.status==="PRIVATE_ACTUAL_NEUTRAL_FOG",terrainInfo);
  const actualR47WaterSurface=r47ShoreEvidence.read(s,terrain.geometry,terrainInfo?.actualR12CurrentShoreline,mats[1],actualR38GroundViewSubset);
  const r11Submit=performance.now(),firstSubmitStart=firstSyncStart===null?null:r11Submit;
  r32Raster.beforeDraw(renderer,r29Gate.receipt(),performance.now(),r30HeldFrame!==null);renderer.info.reset();diagnosticTrace?.mark("render-call-enter",s);renderer.render(scene,cam);diagnosticTrace?.mark("render-call-return",s);r29Gate.submittedFrame(r30HeldFrame);diagnosticTrace?.mark("fence-submit-return",s,null,r29Gate.receipt().actualGpuSubmissions);
  const r11Throughput=r11Record(s,r11Start,r11ArtDone,r11EntitiesDone,r11Submit,performance.now());
  if(!firstSyncMeasured){firstSyncMeasured=true;onStartupStage({stage:"first_sync_cpu_and_submit",duration_ms:Math.round(performance.now()-firstSyncStart),cpu_prepare_ms:Math.round(firstSubmitStart-firstSyncStart),render_call_ms:Math.round(performance.now()-firstSubmitStart),native_sequence:s.sequence,ok:true});}
  lastEvidence={actualProgressivePaidSources:{enabled:progressivePaidAssets,lanes:paidReceipt(),required:progressivePaidAssets?requiredPaidLanes(s):[]},actualR47StableSource:r47Stable.read(),actualR36FoliageViewCull,actualR37WoodlandViewCull,actualR38GroundViewSubset,actualR29SoftwareGpuQueue:r29Gate.receipt(),actualR29SoftwareShadowPass:{enabled:renderer.shadowMap.enabled,softwareOnly:r28bQuality.software,actualSunCastsShadow:sun.castShadow},actualR32RasterBudget:r32Raster.receipt(gl),actualR28bGraphicsQuality:actualGraphicsReceipt({...r28bQuality,pixelRatio:r32Raster.effectiveRatio()},gl,sun,s.view.logical_rect),actualR23OriginalRoleResources:r23OriginalRoleOwnership.evidence(),actualR22PinnedAssetCache:r22PinnedAssetReader.evidence(),actualR22StaticBounds:r22StaticBounds.evidence(),actualR22ActorRetirement:r22ActorRetirement.evidence(),actualR15Selection:r15Selected,actualR25GroundContact:r25Contact,actualR11Throughput:{...r11Throughput,actualStaticWoodsCache:woodsArt?.actualR11StaticWoodsCache??null,actualStaticFloorCache:woodlandFloor?.actualR11StaticWoodlandFloorCache??null},actualR3StorehouseSource:{loaded:!!storehouseSource,error:storehouseSourceFailure,scope:'4P Timber complete/current only',fallback:storehouseSourceFailure?'existing unmodified baseline path only':null},status:woodlandFloor&&woodlandFloor.status!=="PRIVATE_CURRENT_WOODLAND_FLOOR"?"HOLD_CURRENT_WOODLAND_FLOOR":ridge&&(!s.native_ridge_art_current?.eligible||nativeRidgeArt?.status==='HOLD_CURRENT_LIVE_RIDGE')?'HOLD_CURRENT_LIVE_RIDGE':outpost&&outpostArt?.status!=='PRIVATE_ACTUAL_CURRENT_OUTPOST_SOURCE'?'HOLD_ACTUAL_OUTPOST_SOURCE':ash&&ashArt?.status!=='PRIVATE_ACTUAL_LIVE_ASH_CURRENT_SOURCE'?'HOLD_ACTUAL_CURRENT_ASH_SOURCE':candidateArchitectureContact&&contact?.status!=="PRIVATE_ACTUAL_ARCHITECTURE_CONTACT"?"HOLD_R224_CURRENT_ARCHITECTURE_CONTACT":candidateNonwood&&nonwoodArt?.status!=="PRIVATE_CURRENT_NONWOOD_ART"?"HOLD_R218_WEBGPU_NONWOOD_CURRENT_ART":missing.length?"HOLD_UNSUPPORTED_VISIBLE_ASSETS":barracksPilot&&barracksArt.status!=="PRIVATE_R196_CURRENT_BARRACKS_PRESENTED"?"HOLD_R196_BARRACKS":pilot&&(art.status!=="PRIVATE_TEVY_PREFABS_PRESENTED"||terrainArt.status!=="PRIVATE_LIVE_CURRENT_PBR_TERRAIN"||!art.rendered.length)?"HOLD_R186_CURRENT_ART":!combinedReady?"HOLD_R196_COMBINED_CURRENT_ART":"PRIVATE_PLAYABLE_RENDERER_RESEARCH",artProfile,tevy:art,...(outpost?{actualCurrentOutpostSource:outpostArt,actualOutpostGenericFallbackIds:[]}:{}),...(ash?{actualCurrentAshSource:ashArt,actualAshSourceRoutes:ashRouting,actualAshGenericFallbackIds:[]}:{}),...(combinedBarracks?{actualCurrentBarracks:barracksArt}:{}),currentWoodsArt:woodsArt,...(woodlandFloor?{actualCurrentWoodlandFloor:woodlandFloor}:{}),...(ridge?{actualCurrentNativeRidge:nativeRidgeArt}:{}),...(exactMountedCloseCoverage?{actualCurrentWoodlandProjectionCoverage:exactMountedCloseCoverage}:{}),...(mountedSources?{actualPublicSafeMountedSourceOptIn:true}:{}),currentTerrainArt:terrainArt,actualR47WaterSurface,actualR37ConfiguredRiverMaterial:mats[1].userData.actualR37RiverSurface??null,...(candidateNonwood?{currentNonwoodArt:nonwoodArt,actualNonwoodBaselineFallbackIds:[],actualNonwoodWithheld:withheldNonwood}:{}),...(candidatePaidMass?{actualExplicitWebGL2PaidHouseMassCandidate:true}:{}),...(candidateMatureHouse?{actualExplicitMaturePaidHouseCandidate:true}:{}),...(candidateTradeHall?{actualExplicitOriginalTradeHallCandidate:true,actualMarketGenericFallbackIds:[]}:{}),...(candidateMatureGarrison?{actualExplicitMatureGarrisonCandidate:true}:{}),...(candidateKeepCourt?{actualExplicitWebGL2KeepCourtCandidate:true}:{}),...(candidateFortifiedCourt?{actualExplicitWebGL2FortifiedCourtCandidate:true}:{}),...(candidateMatureFortress?{actualExplicitWebGL2MatureFortressCandidate:true}:{}),...(candidateMainKeepDetail?{actualExplicitMainKeepDetailCandidate:true}:{}),...(candidateArchitectureContact?{currentArchitectureContact:contact}:{}),...(combined?{currentFogVeil,currentTufts,combinedCurrentArt:true,oldWoodFallback:false}:{}),lighting,actual_backend:actualBackend,tick:s.tick,session:s.session,sequence:s.sequence,terrain:terrainInfo,actors,staticRows,missing,actual_source_roles_only:true,actual_world_geometry_loaded:false,full_terrain_art_equivalence:false,exact_animation_telemetry:actors.every(a=>a.pose.exact),visual_admission:false,public:false,draws:renderer.info.render.drawCalls??renderer.info.render.calls??null};return lastEvidence;
 },frame(now=performance.now()){if(!activeScope||!lastEvidence)return null;const r11FrameStart=performance.now();const dt=lastFrameTime?Math.max(0,Math.min(.05,(now-lastFrameTime)/1000)):0;lastFrameTime=now;for(const row of live.values()){if(row.nativeExactCurrentClip)advanceNativePose(row,performance.now());else if(!row.nativeFallbackPaused)row.mixer?.update(dt);advanceR35Body(row,now);if(row.mounted)row.mounted.update(row.snapshot,row.actor,dt,row.mountedFrame);}r32Raster.beforeDraw(renderer,r29Gate.receipt(),performance.now(),false);renderer.info.reset();diagnosticTrace?.mark("render-call-enter",lastEvidence);renderer.render(scene,cam);diagnosticTrace?.mark("render-call-return",lastEvidence);lastEvidence.actualR32RasterBudget=r32Raster.receipt(gl);lastEvidence.actualR28bGraphicsQuality.effectivePixelRatio=r32Raster.effectiveRatio();lastEvidence.actualR28bGraphicsQuality.actualFramebuffer=lastEvidence.actualR32RasterBudget.actualFramebuffer.slice();r29Gate.submittedFrame();diagnosticTrace?.mark("fence-submit-return",lastEvidence,null,r29Gate.receipt().actualGpuSubmissions);for(const row of live.values()){confirmNativePoseFrame(row);confirmR35Body(row);}if(r11Perf){r11Perf.frames++;r11Perf.frameWall+=performance.now()-r11FrameStart;}const nativeRidgeArt=ridge?.evidence()??null;if(nativeRidgeArt&&nativeRidgeArt.sourceSequence===lastEvidence.sequence){lastEvidence.actualCurrentNativeRidge=nativeRidgeArt;if(nativeRidgeArt.status==="HOLD_CURRENT_LIVE_RIDGE")lastEvidence.status="HOLD_CURRENT_LIVE_RIDGE";}return {source_sequence:lastEvidence.sequence,...(ridge?{actualCurrentNativeRidge:nativeRidgeArt}:{}),draws:renderer.info.render.drawCalls??renderer.info.render.calls??null,actual_render_frame:true,simulation_advanced_by_renderer:false};},dispose(){progressiveDisposed=true;const pending=Object.values(paidLanes).filter(x=>x.state==="pending").map(x=>x.promise);if(pending.length){Promise.allSettled(pending).then(disposeScene);return;}disposeScene();}};
 function disposeScene(){
  if(sceneDisposed)return;sceneDisposed=true;const errors=[];
  const task=(label,f)=>{try{f()}catch(e){errors.push({label,reason:String(e)})}};
  // Detach actual clones first. Failures do not skip later owner release.
  for(const id of [...live.keys()])task("actor/static clone "+id,()=>discard(id));
  for(const [label,o] of [["ridge",ridge],["ash",ash],["outpost",outpost],["veil",veil],["tufts",tufts],["woods",woods],["nonwood",nonwood],["barracks",barracksPilot],["settlement",pilot],["terrain source",newTerrain]])if(o)task(label,()=>o.dispose());
  task("terrain geometry",()=>terrain.geometry.dispose());for(const m of mats)if(m!==newTerrain?.material)task("ground material",()=>m.dispose());if(newTerrain)task("original ground material",()=>originalTerrainMaterial.dispose());
  task("meadow bitmap",()=>disposeBitmapTexture(meadow));task("earth bitmap",()=>disposeBitmapTexture(earth));task("selection",()=>r15Selection.dispose());task("contact",()=>r25ActorContact.dispose());
  for(const t of templates.values())task("role material",()=>t.family?.material.dispose());for(const o of [stableSource,r47Stable,stageArt,stageArtV2,storehouseSource])if(o)task("paid source",()=>o.dispose());
  for(const m of heraldicShieldMaterials.values())for(const t of [m.color,m.normal,m.packed])task("shield resource",()=>t.dispose());heraldicShieldMaterials.clear();
  for(const resource of fieldAttireResources)task("field attire",()=>resource.dispose());fieldAttireResources.clear();
  for(const f of [disposeMatureRoleSurfaces,disposeActualEquipmentArt,disposeFieldAtelier,disposeArcherCoif,disposeR17FieldGear,disposeR18Helm,disposeR19Quiver,disposeR26NaturalWardrobe,disposeR20NativeWorkwear,disposeR21FieldKit,disposeR22WorkerKit,disposeR24Weapon])task("scene art cache",f);
  task("shared court source map owner",()=>sharedCourtPool.dispose());task("cargo support",()=>r35CargoSupport.dispose());task("original role resources",()=>r23OriginalRoleOwnership.release());task("actual GPU fence",()=>r29Gate.dispose());task("optional context",()=>disposeOptionalContext(renderer,canvas,nativeCanvas));
  onStartupStage({stage:"r93_optional_disposed",errors,actualGpuFreedUnmeasured:true});
 }
 }catch(e){rollback.rollback(e);throw e;}
}
