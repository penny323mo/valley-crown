/** Source-only exact current native civic ridge visual port. Original native source geometry and Rico Cilliers/Poly Haven CC0 Boulder01 textures; same native terrain authority. */
import * as T from 'three/webgpu';
import {positionLocal,attribute,vec2,vec3,float,texture,mix,smoothstep,sin,dot,clamp,normalMap,step,fract,floor,pow} from 'three/tsl';
import {actualTerrain,cellIndex,physicalCenter,cellPolygon} from './actual-topology.mjs';
import {splitCurrentRidgeForPhysicalFog,configureRidgePhysicalEdgeMaterial} from './current-native-ridge-physical-fog-edge.mjs';
const check=(x,m)=>{if(!x)throw Error('HOLD actual current native ridge '+m);};
const pins={rock:{name:'photo-ore-cluster_boulder_01_diff_1k.jpg',bytes:57554,sha:'46fe73926a2cdd7f386e142c40cea3e7a6a064dccc53d4018e9b1cc238378cb4',color:true},normal:{name:'photo-ore-cluster_boulder_01_nor_gl_1k.jpg',bytes:65066,sha:'ffca4388e2fa119f68ab54016132ddc123bd72847f9075eb3d0a91245572c539',color:false},arm:{name:'photo-ore-cluster_boulder_01_arm_1k.jpg',bytes:33394,sha:'145704e511e01c93c8762dd0291f4c6e553afa42ed21cc5b2f3e6274cf8b72fc',color:false},soil:{name:'meadow_photo.jpg',bytes:176486,sha:'2b33eb01f400b4db7018ebcab0f3dd71e33e442d40dccf3f36479fe4d63a65a2',color:true}};
const hash=async b=>[...new Uint8Array(await crypto.subtle.digest('SHA-256',b))].map(v=>v.toString(16).padStart(2,'0')).join('');
async function tex(base,p){const u=new URL(p.name,base);check(u.origin===location.origin,'same origin');const r=await fetch(u,{cache:'no-store'});check(r.ok,'actual licensed source');const b=await r.arrayBuffer();check(b.byteLength===p.bytes&&await hash(b)===p.sha,'original exact source texture');const o=URL.createObjectURL(new Blob([b]));let t;try{t=await new T.TextureLoader().loadAsync(o);}finally{URL.revokeObjectURL(o)}t.colorSpace=p.color?T.SRGBColorSpace:T.NoColorSpace;t.wrapS=t.wrapT=T.RepeatWrapping;t.anisotropy=4;t.generateMipmaps=true;t.minFilter=T.LinearMipmapLinearFilter;t.magFilter=T.LinearFilter;t.needsUpdate=true;return t;}
export async function actualNativeRidgeGeometry(s,count){
 const t=actualTerrain(s,count),r=s.native_ridge_art_current,a=s.terrain_art_current,corners=t.hex?6:4;
 check(r?.schema==='vc-current-native-civic-ridge/1'&&r.eligible&&r.source_current_only&&r.native_cast_shadow===false&&r.map_count===count&&r.native_hex===t.hex&&r.current_cells>=0&&r.current_cells<=768&&r.stride===4+(corners+1)*32,'private exact native wire');
 check(JSON.stringify(r.origin)===JSON.stringify(a.origin)&&JSON.stringify(r.size)===JSON.stringify(a.size),'exact current native camera crop');
 const bytes=Uint8Array.from(atob(r.data_b64),x=>x.charCodeAt(0));check(bytes.length===r.current_cells*r.stride&&await hash(bytes)===r.row_sha256,'actual current row bytes');const d=new DataView(bytes.buffer),pos=[],norm=[],uv=[],color=[],indices=[],seen=new Set(),cells=[],[ox,oz]=r.origin,[w,h]=r.size;let peak=0,min=99;
 const offsets=t.hex?[[0,-2],[1,-1],[1,1],[0,2],[-1,1],[-1,-1]]:[[-1,-1],[1,-1],[1,1],[-1,1]];
 for(let i=0;i<bytes.length;i+=r.stride){
  const ix=d.getUint32(i,true),q=ix%t.width-t.radius,z=Math.floor(ix/t.width)-t.radius;check(cellIndex(t,q,z)===ix&&!seen.has(ix)&&t.current[ix]&&t.explored[ix]&&[1,3].includes(t.known[ix])&&q>=ox&&q<ox+w&&z>=oz&&z<oz+h,'strict actual current ridge cell');seen.add(ix);cells.push([q,z]);
  const center=t.hex?[2*q+z,3*z]:[2*q,2*z],keys=[center,...offsets.map(([x,z])=>[center[0]+x,center[1]+z])],start=pos.length/3;
  for(let j=0;j<keys.length;j++){const o=i+4+j*32,v=Array.from({length:8},(_,k)=>d.getFloat32(o+k*4,true));const [x,y,z,nx,ny,nz,c0,c1]=v,k=keys[j],ex=k[0]*t.cell_m*.5,ez=k[1]*t.cell_m*(t.hex?.5/Math.sqrt(3):.5);check(v.every(Number.isFinite)&&Math.abs(x-ex)<.00005&&Math.abs(z-ez)<.00005&&y>=.017&&y<=4.1&&ny>0&&Math.abs(Math.hypot(nx,ny,nz)-1)<.02&&c0>=0&&c0<=1&&c1>=0&&c1<=1,'exact mounted physical source vertex and normal');pos.push(x,y,z);norm.push(nx,ny,nz);uv.push(x,z);color.push(c0,c1,0);peak=Math.max(peak,y);min=Math.min(min,y);}
  // Native Godot clockwise surface, Three counterclockwise for +Y.
  for(let j=0;j<corners;j++)indices.push(start,start+1+(j+1)%corners,start+1+j);
 }
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(pos,3));g.setAttribute('normal',new T.Float32BufferAttribute(norm,3));g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));g.setAttribute('color',new T.Float32BufferAttribute(color,3));g.setIndex(indices);if(pos.length)g.computeBoundingSphere();
 return {geometry:g,proof:{currentCells:cells,sourceRowSHA:r.row_sha256,triangles:indices.length/3,vertices:pos.length/3,actualPeak:peak,minActual:pos.length?min:null,allGeometryWithinOwnCurrentPhysicalNativeCell:true,castShadow:false,sourceNoGeometryOrCollisionChanges:true}};
}
function authoredMaterial(rock,normal,arm,soil,terrainPastureSource=null){
 // Explicit source sRGB encode/decode matching native authored_srgb/source_srgb.
 const toLinear=c=>mix(c.div(12.92),pow(c.add(.055).div(1.055),vec3(2.4)),step(vec3(.04045),c));
 const toSRGB=c=>mix(c.mul(12.92),pow(c.max(0),vec3(1/2.4)).mul(1.055).sub(.055),step(vec3(.0031308),c));
 const lum=c=>dot(c,vec3(.22,.70,.08));
 const hashStone=p=>{const q=fract(vec3(p.x,p.y,p.x).mul(.1031)),qq=q.add(dot(q,vec3(q.y,q.z,q.x).add(33.33)));return fract(qq.x.add(qq.y).mul(qq.z));};
 const patch=p=>{const b=floor(p),f=fract(p),k=f.mul(f).mul(vec2(3).sub(f.mul(2)));return mix(mix(hashStone(b),hashStone(b.add(vec2(1,0))),k.x),mix(hashStone(b.add(vec2(0,1))),hashStone(b.add(vec2(1,1))),k.x),k.y);};
 const p=positionLocal.xz,h=positionLocal.y.sub(.018).max(0),n=attribute('normal','vec3').normalize(),slope=clamp(n.xz.length(),0,1);
 const photo=toSRGB(texture(soil,p.mul(.32)).rgb),rp=vec2(p.x.mul(.9063).sub(p.y.mul(.4226)),p.x.mul(.4226).add(p.y.mul(.9063))),broadPhoto=toSRGB(texture(soil,rp.mul(.123).add(vec2(.37,.64))).rgb);
 const detail=clamp(lum(photo).sub(.519).mul(2.4),-.16,.16),broad=clamp(lum(broadPhoto).sub(.519).mul(3.1),-.20,.20),damp=sin(p.x.mul(.22).add(p.y.mul(.31)).add(sin(p.y.mul(.12)).mul(.85))).mul(.5).add(.5);
 let pasture=mix(vec3(.290,.366,.195),vec3(.205,.326,.167),damp).mul(float(1).add(detail.mul(.70)).add(broad.mul(.78))).add(vec3(-.011,.010,-.007).mul(clamp(photo.g.sub(photo.r).mul(7),-1,1)));
 const face=vec2(p.x.mul(.79).sub(p.y.mul(.61)),h.mul(1.18).add(p.x.mul(.18)).add(p.y.mul(.12))),blocks=patch(face.mul(.72).add(vec2(2.8,9.2))),broken=patch(vec2(p.x.mul(.52).add(p.y.mul(.31)),h.mul(.79).sub(p.y.mul(.17))).mul(.91).add(vec2(7.1,2.7))),mineral=patch(face.mul(.27).add(vec2(13,4.6))),warp=blocks.sub(.5).mul(4.6).add(broken.sub(.5).mul(2.5)),band=sin(h.add(p.x.mul(.13)).sub(p.y.mul(.077)).mul(5.15).add(warp)),ledgeMask=smoothstep(.40,.72,broken).mul(smoothstep(.20,.59,slope)),ledge=smoothstep(-.18,.72,band).mul(ledgeMask),fissure=smoothstep(.42,.91,band.negate()).mul(ledgeMask);
 const c0=float(1).sub(smoothstep(.075,.26,sin(face.x.mul(2.25).add(face.y.mul(1.67)).add(warp.mul(.67))).abs())),c1=float(1).sub(smoothstep(.065,.24,sin(face.x.mul(.93).sub(face.y.mul(2.05)).add(warp.mul(.55))).abs())),crack=c0.mul(smoothstep(.48,.77,blocks)).max(c1.mul(smoothstep(.57,.81,broken)));
 const ruv=p.mul(.62),rockPhoto=toSRGB(texture(rock,ruv).rgb),stoneDetail=clamp(lum(rockPhoto).sub(.38).mul(.93),-.20,.22),tone=clamp(float(.25).add(blocks.mul(.38)).add(broken.mul(.15)).add(ledge.mul(.13)).sub(fissure.mul(.15)).sub(crack.mul(.25)).add(stoneDetail),0,1);
 let slate=mix(vec3(.145,.176,.177),vec3(.465,.456,.409),tone);slate=mix(slate,vec3(.32,.317,.265),mineral.mul(.10));
 const toe=float(1).sub(smoothstep(.06,.73,h)),moss=smoothstep(.48,.86,damp.add(mineral.mul(.15))).mul(smoothstep(.31,.82,h)).mul(float(1).sub(smoothstep(.36,.68,slope))).mul(float(1).sub(smoothstep(1.65,3.15,h))),expose=clamp(smoothstep(.25,1.72,h).mul(.94).max(smoothstep(.17,.56,slope).mul(.86)).mul(float(1).sub(toe.mul(.93))).mul(float(1).sub(moss.mul(.36))),0,1),talus=smoothstep(.08,.42,h).mul(float(1).sub(smoothstep(.68,1.28,h))),humus=mix(vec3(.225,.280,.176),vec3(.32,.315,.224),mineral);
 let cover=mix(pasture,humus,talus.mul(.60));cover=mix(cover,pasture.mul(.79),moss.mul(.33));const armData=texture(arm,ruv).rgb;
 const mat=new T.MeshStandardNodeMaterial({name:'VC_RIDGE_EXACT_NATIVE_SOURCE_MATERIAL',side:T.FrontSide});const exactNativeColor=toLinear(mix(cover,slate,expose));
 if(terrainPastureSource){check(terrainPastureSource.schema==="vc-current-r193-native-pasture-toe/1"&&terrainPastureSource.actualExactCurrentPbrField===true&&terrainPastureSource.actualSameNativeCropAuth===true,"exact current PBR pasture source");const trueLowToe=float(1).sub(smoothstep(.055,.79,h)).mul(float(1).sub(smoothstep(.13,.52,slope))).mul(terrainPastureSource.valid);mat.colorNode=mix(exactNativeColor,terrainPastureSource.field,trueLowToe);}else mat.colorNode=exactNativeColor;mat.normalNode=normalMap(mix(vec3(.5,.5,1),texture(normal,ruv).rgb,expose.mul(.87)),vec2(.82));mat.roughnessNode=mix(float(.98),clamp(armData.g,.72,1),expose);mat.aoNode=mix(float(1),clamp(armData.r,.45,1),expose.mul(.66));mat.metalnessNode=float(0);return mat;
}
export async function createActualLiveNativeRidge({renderer,scene,mapCount,assetBase,terrainPastureSource=null}){
 check(renderer.backend?.isWebGPUBackend===true,'actual private WebGPU');const maps=await Promise.all(Object.values(pins).map(p=>tex(assetBase,p))),material=authoredMaterial(...maps,terrainPastureSource),edgeMaterial=configureRidgePhysicalEdgeMaterial(authoredMaterial(...maps,terrainPastureSource));let meshes=[],generation=0,key=null,latest=null,closed=false,pending=null,seenSession=null,seenSequence=-1,retiredSessions=new Set(),last={status:'PRIVATE_CURRENT_RIDGE_HIDDEN',sourceSequence:null,renderedTriangles:0};
 function hide(){for(const mesh of meshes){scene.remove(mesh);mesh.geometry.dispose();}meshes=[];}
 function add(g,m,order){if(g.index.count){const mesh=new T.Mesh(g,m);mesh.castShadow=false;mesh.receiveShadow=true;mesh.raycast=()=>{};mesh.renderOrder=order;scene.add(mesh);meshes.push(mesh);}else g.dispose();}
 function same(a,b){return !!a&&!!b&&a.length===b.length&&a.every((v,i)=>v===b[i]);}
 function retire(){generation++;hide();key=null;latest=null;pending=null;last={status:'PRIVATE_CURRENT_RIDGE_HIDDEN',sourceSequence:null,renderedTriangles:0};}
 function capture(s){
  const r=s?.native_ridge_art_current,t=s?.terrain,a=s?.terrain_art_current;
  check(s?.active&&r?.eligible&&r.schema==='vc-current-native-civic-ridge/1'&&r.map_count===mapCount&&r.source_current_only&&r.native_cast_shadow===false&&Number.isSafeInteger(s.session)&&Number.isSafeInteger(s.sequence)&&Number.isSafeInteger(s.tick)&&Number.isSafeInteger(r.current_cells)&&r.current_cells>=0&&r.current_cells<=768&&r.stride===4+(t.hex?7:5)*32&&typeof r.data_b64==='string'&&typeof r.row_sha256==='string','actual live wire');
  check(typeof t.current_b64==='string'&&typeof t.explored_b64==='string'&&typeof t.known_terrain_b64==='string'&&Array.isArray(r.origin)&&Array.isArray(r.size)&&Array.isArray(a.origin)&&Array.isArray(a.size),'exact native fog/crop source');
  // Key retains *actual* row payload, all current/explored/known bytes and crop;
  // no hash collision or stale raw authority can preserve previously shown rows.
  return [s.session,mapCount,r.row_sha256,r.data_b64,r.current_cells,r.stride,r.native_hex,...r.origin,...r.size,...a.origin,...a.size,t.current_b64,t.explored_b64,t.known_terrain_b64];
 }
 function copy(s){const t=s.terrain,a=s.terrain_art_current,r=s.native_ridge_art_current;return {...s,terrain:{...t,current:Uint8Array.from(atob(t.current_b64),x=>x.charCodeAt(0)),explored:Uint8Array.from(atob(t.explored_b64),x=>x.charCodeAt(0)),known:Uint8Array.from(atob(t.known_terrain_b64),x=>x.charCodeAt(0))},terrain_art_current:{...a,origin:a.origin.slice(),size:a.size.slice()},native_ridge_art_current:{...r,origin:r.origin.slice(),size:r.size.slice()}};}
 return {sync(s){
   if(closed)throw Error('ridge disposed');
   if(!Number.isSafeInteger(s?.session)||!Number.isSafeInteger(s?.sequence)){retire();return {...last,actualInactiveOrUnbound:true};}
   if(s.session===seenSession&&s.sequence<=seenSequence||retiredSessions.has(s.session))return {...last,ignoredStaleSequence:true};
   if(s.session!==seenSession){if(seenSession!==null)retiredSessions.add(seenSession);if(retiredSessions.size>256){retire();last={status:'HOLD_CURRENT_LIVE_RIDGE',error:'bounded session history',renderedTriangles:0};return last;}seenSession=s.session;seenSequence=-1;retire();}
   seenSequence=s.sequence;
   if(!s.active||!s.native_ridge_art_current?.eligible){retire();return last;}
   let next;try{next=capture(s);}catch(e){retire();last={status:'HOLD_CURRENT_LIVE_RIDGE',error:String(e),sourceSequence:s?.sequence??null,renderedTriangles:0};return last;}
   latest={session:s.session,sequence:s.sequence,tick:s.tick};
   if(same(key,next)){last={...last,sourceSequence:s.sequence,sourceTick:s.tick};return last;}
   // Critical visibility rule: revoke all old geometry synchronously before
   // launching any async source hashing. Missing/retreated rows stay hidden.
   const g=++generation;hide();key=next;const captured=copy(s);
   last={status:'PENDING_CURRENT_LIVE_RIDGE',sourceSequence:s.sequence,sourceTick:s.tick,renderedTriangles:0,oldGeometrySynchronouslyRevoked:true};
   pending=(async()=>{let a=null,z=null;try{
     a=await actualNativeRidgeGeometry(captured,mapCount);
     if(closed||g!==generation||!same(key,next)){a.geometry.dispose();return;}
     const proof=a.proof;z=splitCurrentRidgeForPhysicalFog(captured,mapCount,a);a.geometry.dispose();a=null;
     if(closed||g!==generation||!same(key,next)){z.solidGeometry.dispose();z.edgeGeometry.dispose();return;}
     add(z.solidGeometry,material,0);add(z.edgeGeometry,edgeMaterial,101);
     last={status:'PRIVATE_CURRENT_LIVE_RIDGE',...proof,physicalFogEdge:z.proof,sourceSequence:latest.sequence,sourceTick:latest.tick,renderedTriangles:z.proof.exactNativeTriangles,actualMatchingCurrentGeneration:g,oldGeometrySynchronouslyRevoked:true,...(terrainPastureSource?{actualCurrentNativeRidgeToePastureBlend:{actualExactCurrentPbrField:true,actualOnlyInNativeCurrentRidgeSource:true,actualIndependentRidgeHeightAndSlope:true,actualNativeRockNormalAndShadowUnchanged:true,actualNoGeometryOrCollisionChange:true}}:{})};
   }catch(e){a?.geometry.dispose();if(closed||g!==generation)return;hide();last={status:'HOLD_CURRENT_LIVE_RIDGE',error:String(e),sourceSequence:latest?.sequence??null,renderedTriangles:0};}})();
   return last;
  },evidence(){return {...last};},async settled(){await pending;return {...last};},hide:retire,dispose(){if(closed)return;closed=true;retire();material.dispose();edgeMaterial.dispose();maps.forEach(t=>t.dispose());}};
}
