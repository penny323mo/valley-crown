/** R35 original physical finishes for native-authorized civic architecture.
 * Large roof surfaces are given authored mineral/slate and clay albedo,
 * tangent relief and roughness, rather than recoloring old brown shingles.
 * Source meshes, UVs, shadows, collision footprint and draw count remain
 * untouched; stone and oak still use the prior admitted licensed maps. */
import * as T from 'three/webgpu';
const ck=(v,m)=>{if(!v)throw Error('R35 civic finishes: '+m)};
const N=256,TAU=Math.PI*2,clamp=(v,a=0,b=1)=>Math.max(a,Math.min(b,v));
const smooth=(x,a,b)=>{const t=clamp((x-a)/(b-a));return t*t*(3-2*t)};
const lerp=(a,b,t)=>a+(b-a)*t;
function hash(i,j){let x=(Math.imul(i+1013,374761393)+Math.imul(j+1019,668265263))|0;x=Math.imul(x^(x>>>13),1274126177);return ((x^(x>>>16))>>>0)/4294967295;}
function periodicNoise(u,v,n){
 const x=u*n,y=v*n,ix=Math.floor(x),iy=Math.floor(y),f=x-ix,g=y-iy,t=f*f*(3-2*f),s=g*g*(3-2*g),h=(i,j)=>hash(((i%n)+n)%n,((j%n)+n)%n);
 return lerp(lerp(h(ix,iy),h(ix+1,iy),t),lerp(h(ix,iy+1),h(ix+1,iy+1),t),s);
}
const byte=x=>Math.round(clamp(x,0,255));
/** Coherent periodic mineral grains, fine laminated strata, subtle cracks
 * and sediment. Roof meshes already have real overlapping slate courses:
 * a second baked grid is deliberately absent to avoid double tile lines. */
export function authoredRoofMaps(){
 const slate=new Uint8Array(N*N*4),clay=new Uint8Array(N*N*4),normal=new Uint8Array(N*N*4),rough=new Uint8Array(N*N*4),height=new Float32Array(N*N);
 for(let y=0;y<N;y++)for(let x=0;x<N;x++){
  const u=x/N,v=y/N,i=y*N+x,j=i*4;
  const broad=periodicNoise(u,v,4)-.5,vein=periodicNoise(u,v,12)-.5,micro=periodicNoise(u,v,64)-.5;
  const stratum=Math.sin(TAU*(v*17+u*3+.115*Math.sin(TAU*u*3)+vein*.9));
  const fineGrain=hash(x,y)-.5,rift=Math.max(0,Math.abs(stratum)-.89)*8;
  const mineral=broad*23+vein*16+micro*10+fineGrain*8+stratum*4-rift*6;
  // Mottled iron oxidation and quartz in the blue-grey slate; no
  // emissive, electric faction tint or glossy plastic highlights.
  const oxide=smooth(periodicNoise(u,v,6),.65,.9);
  const chalk=smooth(periodicNoise(u,v,16),.77,.92);
  const slateRGB=[87+mineral+oxide*12+chalk*16,119+mineral+oxide*1+chalk*14,144+mineral-oxide*15+chalk*10];
  const clayRGB=[155+mineral+oxide*16+chalk*12,88+mineral+oxide*8+chalk*8,53+mineral+chalk*11];
  slate.set([...slateRGB.map(byte),255],j);clay.set([...clayRGB.map(byte),255],j);
  height[i]=broad*.15+vein*.21+micro*.09+fineGrain*.012+stratum*.028-rift*.025;
  const r=byte(207+vein*22+broad*12+micro*9);rough.set([r,r,r,255],j);
 }
 const at=(x,y)=>height[((y+N)%N)*N+(x+N)%N];
 for(let y=0;y<N;y++)for(let x=0;x<N;x++){
  const dx=(at(x+1,y)-at(x-1,y))*4.1,dy=(at(x,y+1)-at(x,y-1))*4.1,l=Math.hypot(dx,dy,1);
  normal.set([byte((-dx/l*.5+.5)*255),byte((-dy/l*.5+.5)*255),byte((1/l*.5+.5)*255),255],(y*N+x)*4);
 }
 return {slate,clay,normal,rough,dimension:N};
}
function texture(data,name,srgb){
 const t=new T.DataTexture(data,N,N,T.RGBAFormat,T.UnsignedByteType);
 t.name='R35 original roof '+name;t.colorSpace=srgb?T.SRGBColorSpace:T.NoColorSpace;
 t.wrapS=t.wrapT=T.RepeatWrapping;t.generateMipmaps=true;t.minFilter=T.LinearMipmapLinearFilter;t.magFilter=T.LinearFilter;t.anisotropy=4;t.needsUpdate=true;return t;
}
// Old vertex variation represents relief/AO: keep contrast rather than
// repainting flat colors. Broad grounded dark belt gives the masonry weight,
// with a mineral upper body, lighter cut stones and black-brown oak framing.
export function surfaceGrade(c,p,n,k){
 const [x,y,z]=p,ny=n[1],v=clamp(c.reduce((s,q)=>s+q,0)/3),wear=.94+.055*Math.sin(x*2.1+z*3.7)+.035*Math.cos(z*2.2-y*3.1);
 const damp=(1-smooth(y,.15,1.08))*(.73+.27*Math.sin(x*1.26+z*1.2+1)**2),level=clamp(v,0,1);let out;
 if(k==='slate'||k==='clay'){
   const l=clamp(.25+.94*v,.30,1)*wear*(ny<-.1?.72:ny<.1?.88:1);
   out=[l,l,l];
 }else if(k==='lead'){
   const l=clamp(v*.94+.08,.19,.99)*wear;
   out=[l*.83,l*.98,l*1.02];
 }else if(k==='stone'||k==='curtain'||k==='dressed'){
   const old=k==='curtain'?.95:v,l=clamp(old*(k==='dressed'?1.20:1.13)+.04,.13,1)*wear;
   const pat=k==='dressed'?damp*.56:damp;
   out=[l*(1-.28*pat),l*(.98-.19*pat),l*(.90-.20*pat)];
 }else if(k==='oak'){
   const l=clamp(.09+.69*level,.11,.79)*wear;out=[l*.95,l*.72,l*.56];
 }else if(k==='daub'){
   const l=clamp(.32+.83*level,.27,.99)*wear;out=[l,l*.96,l*.88];
 }else out=c;
 return out.map(x=>clamp(x,.02,1));
}
const prof={
 'actual-original-warden-roof':'slate','r4-warden-slate':'slate','r9-warden-gateway-slate':'slate','r10-armoury-slate':'clay',
 'actual-original-warden-lead':'lead','r7-warden-lead':'lead','r9-warden-gateway-lead':'lead','r10-armoury-lead':'lead',
 'actual-original-warden-stone':'stone','actual-original-warden-dressed':'dressed','actual-original-warden-timber':'oak','actual-original-warden-daub':'daub',
 'r4-warden-stone':'dressed','r4-warden-wood':'oak','r9-warden-gateway-stone':'stone','r9-warden-gateway-dressed':'dressed','r9-warden-gateway-oak':'oak','r9-warden-gateway-daub':'daub',
 'r10-armoury-stone':'stone','r10-armoury-trim':'dressed','r10-armoury-oak':'oak','r10-armoury-daub':'daub',
 'actual-r270-connected-crenellated-curtain-and-arched-gatehouse':'curtain'
};
const required=['actual-original-warden-roof','r4-warden-slate','r9-warden-gateway-slate','r10-armoury-slate','actual-original-warden-lead','actual-original-warden-stone','actual-original-warden-dressed','actual-original-warden-timber','actual-original-warden-daub','actual-r270-connected-crenellated-curtain-and-arched-gatehouse'];
function recolor(g,k){
 const p=g.getAttribute('position'),n=g.getAttribute('normal'),a=g.getAttribute('color');
 ck(p?.isBufferAttribute&&n?.isBufferAttribute&&p.count===n.count&&(!a?k==='curtain':a.itemSize===3&&a.count===p.count),'physical geometry attributes '+k);
 const color=new Float32Array(p.count*3);let before=[0,0,0],after=[0,0,0];
 for(let i=0;i<p.count;i++){
  const c=a?[a.getX(i),a.getY(i),a.getZ(i)]:[1,1,1],v=surfaceGrade(c,[p.getX(i),p.getY(i),p.getZ(i)],[n.getX(i),n.getY(i),n.getZ(i)],k);
  ck(v.every(Number.isFinite),'finite pigment '+k);color.set(v,i*3);
  for(let j=0;j<3;j++){before[j]+=c[j]/p.count;after[j]+=v[j]/p.count;}
 }
 const next=g.clone();next.setAttribute('color',new T.Float32BufferAttribute(color,3));return {next,before,after};
}
export function createR35ArchitectureFinishes(){
 let cache=null;
 return {augment(root,e){
  ck(e?.actualR34QualifiedTotalTriangles===36413&&e?.actualR34RoofLantern?.actualAddedTriangles===882,'exact R34 native current Warden compound');
  if(!cache){
   const raw=authoredRoofMaps(),maps={slate:texture(raw.slate,'slate albedo',true),clay:texture(raw.clay,'clay albedo',true),normal:texture(raw.normal,'tangent relief',false),rough:texture(raw.rough,'roughness',false)},entries=new Map(),mats=new Map();
   const stats={actualAuthoredProceduralRoofTextureMaps:4,actualRoofTextureDimension:[N,N],actualNewRawTextureBytes:4*N*N*4,actualNoTextureFetch:true,actualRoofProfiles:[],actualRoofBatches:0,actualAdmittedMineralAndOakBatches:0,actualGradedVertices:0,actualAddedTriangles:0,actualAddedDraws:0,actualGeometryPositionNormalUvIndexByteExact:true,actualNativeFootprintAndEconomyUnchanged:true,actualLicensedNonRoofMapsRetained:true,actualFinishes:[]};
   for(const name of required)ck(root.getObjectByName(name)?.isMesh,'required physical batch '+name);
   try{
    for(const [name,k]of Object.entries(prof)){
     const m=root.getObjectByName(name);if(!m)continue;
     const source=m.material,g=m.geometry;
     ck(m.isMesh&&source?.isMeshStandardMaterial&&!source.transparent&&source.emissive.getHex()===0&&source.map&&source.normalMap&&source.roughnessMap&&g.getAttribute('uv'),'admitted opaque mapped material '+name);
     const r=recolor(g,k);let material=source;
     if(k==='slate'||k==='clay'||k==='curtain'){
      const slot=source.uuid+':'+k;material=mats.get(slot);
      if(!material){
       material=source.clone();material.name='R35 '+k+' '+source.name;material.vertexColors=true;
       if(k!=='curtain'){
        material.map=maps[k];material.normalMap=maps.normal;material.normalMapType=T.TangentSpaceNormalMap;material.normalScale.set(.66,.66);material.roughnessMap=maps.rough;material.roughness=1;material.metalness=0;material.metalnessMap=null;material.color.setHex(0xffffff);
       }
       mats.set(slot,material);
      }
     }
     if(k==='slate'||k==='clay'){stats.actualRoofBatches++;if(!stats.actualRoofProfiles.includes(k))stats.actualRoofProfiles.push(k)}
     else stats.actualAdmittedMineralAndOakBatches++;
     stats.actualGradedVertices+=r.next.getAttribute('position').count;
     stats.actualFinishes.push({name,profile:k,vertices:r.next.getAttribute('position').count,priorMeanVertexRGB:r.before,finishedMeanVertexRGB:r.after,newMaterial:material!==source,newRoofPbr:k==='slate'||k==='clay'});
     entries.set(name,{old:g,source,next:r.next,material});
    }
    ck(stats.actualRoofBatches===4&&stats.actualRoofProfiles.length===2&&stats.actualAdmittedMineralAndOakBatches>=6,'broad actual roof/wall surface closure');
    cache={entries,maps,mats,report:stats};
   }catch(err){for(const x of entries.values())x.next.dispose();for(const t of Object.values(maps))t.dispose();for(const m of mats.values())m.dispose();throw err;}
  }
  for(const [name,r]of cache.entries){const m=root.getObjectByName(name);ck(m?.geometry===r.old&&m.material===r.source,'identical immutable real source '+name);m.geometry=r.next;m.material=r.material;}
  return cache.report;
 },dispose(){for(const r of cache?.entries.values()??[])r.next.dispose();for(const t of Object.values(cache?.maps??{}))t.dispose();for(const m of cache?.mats.values()??[])m.dispose();cache=null;}};
}
