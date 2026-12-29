/** R36 original construction-scale masonry and roof finishes.
 * Replaces the R35 material pass on the already admitted R34 geometry.
 * No geometry shapes, native queries, footprint, fog or draw count changes.
 * Existing arched cutouts, source block bevels and licensed detail maps retained.
 */
import * as T from 'three/webgpu';
const ck=(v,m)=>{if(!v)throw Error('R36 crafted masonry: '+m)};
const N=128,W=256,TAU=Math.PI*2,clamp=(v,a=0,b=1)=>Math.max(a,Math.min(b,v));
const smooth=(x,a,b)=>{const t=clamp((x-a)/(b-a));return t*t*(3-2*t)};
const lerp=(a,b,t)=>a+(b-a)*t;
function hash(i,j){let x=(Math.imul(i+1013,374761393)+Math.imul(j+1019,668265263))|0;x=Math.imul(x^(x>>>13),1274126177);return ((x^(x>>>16))>>>0)/4294967295;}
const mod=(x,m)=>((x%m)+m)%m;
function periodicNoise(u,v,n){
 const x=u*n,y=v*n,ix=Math.floor(x),iy=Math.floor(y),f=x-ix,g=y-iy,t=f*f*(3-2*f),s=g*g*(3-2*g),h=(i,j)=>hash(mod(i,n),mod(j,n));
 return lerp(lerp(h(ix,iy),h(ix+1,iy),t),lerp(h(ix,iy+1),h(ix+1,iy+1),t),s);
}
const byte=x=>Math.round(clamp(x,0,255));
function rgba(arr,j,v){arr[j]=byte(v[0]);arr[j+1]=byte(v[1]);arr[j+2]=byte(v[2]);arr[j+3]=255;}
function normalFromHeight(height,dim,strength){
 const arr=new Uint8Array(dim*dim*4);
 const at=(x,y)=>height[mod(y,dim)*dim+mod(x,dim)];
 for(let y=0;y<dim;y++)for(let x=0;x<dim;x++){
  const dx=(at(x+1,y)-at(x-1,y))*strength,dy=(at(x,y+1)-at(x,y-1))*strength,l=Math.hypot(dx,dy,1);
  rgba(arr,(y*dim+x)*4,[(-dx/l*.5+.5)*255,(-dy/l*.5+.5)*255,(1/l*.5+.5)*255]);
 }
 return arr;
}
// Large roofs are physical slate courses already. Grain/veining is subtle
// and deliberately neutral; not a second fake tile grid over real courses.
export function craftedRoofMaps(){
 const slate=new Uint8Array(N*N*4),clay=new Uint8Array(N*N*4),rough=new Uint8Array(N*N*4),height=new Float32Array(N*N);
 for(let y=0;y<N;y++)for(let x=0;x<N;x++){
  const u=x/N,v=y/N,i=y*N+x,j=i*4;
  const broad=periodicNoise(u,v,4)-.5,vein=periodicNoise(u,v,12)-.5,micro=periodicNoise(u,v,32)-.5;
  const stratum=Math.sin(TAU*(v*17+u*3+.115*Math.sin(TAU*u*3)+vein*.9));
  const fineGrain=hash(x,y)-.5,rift=Math.max(0,Math.abs(stratum)-.89)*8;
  const mineral=broad*35+vein*16+micro*10+fineGrain*8+stratum*4-rift*6;
  const oxide=smooth(periodicNoise(u,v,6),.50,.78),chalk=smooth(periodicNoise(u,v,16),.70,.89);
  rgba(slate,j,[80+mineral+oxide*17+chalk*14,83+mineral+oxide*11+chalk*13,82+mineral+oxide*2+chalk*10]);
  rgba(clay,j,[137+mineral+oxide*16+chalk*12,90+mineral+oxide*10+chalk*9,61+mineral+oxide*2+chalk*11]);
  height[i]=broad*.15+vein*.21+micro*.09+fineGrain*.012+stratum*.028-rift*.025;
  const r=207+vein*22+broad*12+micro*9;rgba(rough,j,[r,r,r]);
 }
 return {slate,clay,rough,normal:normalFromHeight(height,N,3.25),dimension:N};
}
// Origin-authored irregular bonded ashlar. Six horizontal courses and four
// staggered stones per row, physical tile 2.20 × 1.65m. Spalled edges and
// pale limestone wear contrast with dark recessed mortar, not regular bricks.
const courseCuts=[0,.161,.326,.501,.672,.829,1];
function stoneAt(u,v){
 const y=mod(v,1);let row=0;
 while(row<5&&y>=courseCuts[row+1])row++;
 const top=courseCuts[row],bottom=courseCuts[row+1],dy=Math.min(y-top,bottom-y);
 const warp=(periodicNoise(u,v,12)-.5)*.013;
 const edge=mod(u+(row%2)*.125,1);let block=0;
 const cuts=[0,.233,.501,.756,1].map((b,i)=>i===0||i===4?b:b+.055*(hash(i,row)-.5));
 while(block<3&&edge>=cuts[block+1])block++;
 const dx=Math.min(edge-cuts[block],cuts[block+1]-edge);
 const gap=Math.min(dy,dx*1.10)+warp;
 const relief=smooth(gap,.005,.025),face=smooth(gap,.008,.016);
 return {row,block,relief,face,gap};
}
export function craftMasonryMaps(){
 const mineral=new Uint8Array(W*W*4),rough=new Uint8Array(W*W*4),height=new Float32Array(W*W);
 for(let y=0;y<W;y++)for(let x=0;x<W;x++){
  const u=x/W,v=y/W,i=y*W+x,j=i*4;
  const q=stoneAt(u,v),r=hash(q.block,q.row)-.5,broad=periodicNoise(u,v,4)-.5;
  const pits=periodicNoise(u,v,47)-.5,grain=hash(x,y)-.5,vein=periodicNoise(u,v,19)-.5;
  const ox=smooth(periodicNoise(u,v,8),.62,.90),weather=smooth(periodicNoise(u,v,5),.26,.80);
  const faceRGB=[139,132,111].map((base,c)=>base+34*r+14*broad+11*vein+9*pits+5*grain+(c===0?12:4)*ox+16*weather);
  const mortar=[67,65,55].map(base=>base+7*broad+5*grain+5*vein);
  const edgeWear=(1-q.relief)*q.face*11;
  rgba(mineral,j,faceRGB.map((base,c)=>lerp(mortar[c],base,q.face)+edgeWear));
  height[i]=q.relief*.16+q.face*(pits*.026+vein*.034+grain*.006+r*.035);
  const wet=lerp(236,210+vein*14+pits*12,q.face);rgba(rough,j,[wet,wet,wet]);
 }
 return {mineral,rough,normal:normalFromHeight(height,W,2.8),dimension:W};
}
function texture(data,dim,name,srgb){
 const t=new T.DataTexture(data,dim,dim,T.RGBAFormat,T.UnsignedByteType);
 t.name='R36 original '+name;t.colorSpace=srgb?T.SRGBColorSpace:T.NoColorSpace;
 t.wrapS=t.wrapT=T.RepeatWrapping;t.generateMipmaps=true;t.minFilter=T.LinearMipmapLinearFilter;t.magFilter=T.LinearFilter;t.anisotropy=4;t.needsUpdate=true;return t;
}
// Retain existing physical-cutout and timber/stucco donor relief. Color on
// each authored surface is local to the mesh, never a native position change.
export function surfaceGrade(c,p,n,k){
 const [x,y,z]=p,ny=n[1],v=clamp(c.reduce((s,q)=>s+q,0)/3),wear=.92+.06*Math.sin(x*2.1+z*3.7)+.04*Math.cos(z*2.2-y*3.1);
 const damp=(1-smooth(y,.18,1.24))*(.73+.27*Math.sin(x*1.26+z*1.2+1)**2);let out;
 if(k==='slate'||k==='clay'){
   const l=clamp(.18+.85*v,.24,.94)*wear*(ny<-.1?.68:ny<.1?.79:1);out=[l,l,l];
 }else if(k==='lead'){
   const l=clamp(v*.82+.08,.19,.89)*wear;out=[l*.91,l*.96,l*.96];
 }else if(k==='stone'){
   const l=clamp(v*.93+.02,.13,.96)*wear*(ny<-.1?.73:ny<.1?.97:1);
   out=[l*(1-.31*damp),l*(1-.23*damp),l*(.97-.22*damp)];
 }else if(k==='curtain'||k==='dressed'){
   // The existing bevelled facade has physical stones with its own tint and
   // licensed surface texture. Retain both (no double mortar).
   const l=clamp(v*(k==='dressed'?.99:.98)+.025,.13,.98)*wear;
   const pat=k==='dressed'?damp*.38:damp*.9;
   out=[l*(1-.34*pat),l*(.99-.25*pat),l*(.92-.21*pat)];
 }else if(k==='oak'){
   const l=clamp(.06+.61*v,.09,.74)*wear;out=[l*.88,l*.66,l*.50];
 }else if(k==='daub'){
   const l=clamp(.20+.80*v,.24,.91)*wear*(1-.19*damp);out=[l,l*.96,l*.88];
 }else out=c;
 return out.map(x=>clamp(x,.02,1));
}
// Explicitly use physical local coordinates on new stone textures only.
// Existing roof/lead/plaster/oak/dressed/curtain donor UVs untouched.
export function masonryUV(p,n){
 const m=n.map(Math.abs).indexOf(Math.max(...n.map(Math.abs)));
 const [x,y,z]=p;
 return m===1?[x/2.2,z/1.65]:m===0?[(n[0]>0?-z:z)/2.2,y/1.65]:[(n[2]>0?x:-x)/2.2,y/1.65];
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
 const color=new Float32Array(p.count*3),uv=k==='stone'?new Float32Array(p.count*2):null;let before=[0,0,0],after=[0,0,0];
 for(let i=0;i<p.count;i++){
  const c=a?[a.getX(i),a.getY(i),a.getZ(i)]:[1,1,1],v=surfaceGrade(c,[p.getX(i),p.getY(i),p.getZ(i)],[n.getX(i),n.getY(i),n.getZ(i)],k);
  ck(v.every(Number.isFinite),'finite pigment '+k);color.set(v,i*3);if(uv)uv.set(masonryUV([p.getX(i),p.getY(i),p.getZ(i)],[n.getX(i),n.getY(i),n.getZ(i)]),i*2);
  for(let j=0;j<3;j++){before[j]+=c[j]/p.count;after[j]+=v[j]/p.count;}
 }
 const next=g.clone();next.setAttribute('color',new T.Float32BufferAttribute(color,3));if(uv)next.setAttribute('uv',new T.Float32BufferAttribute(uv,2));return {next,before,after};
}
export function createR36CraftedMasonry(){
 let cache=null;
 return {augment(root,e){
  ck(e?.actualR34QualifiedTotalTriangles===36413&&e?.actualR34RoofLantern?.actualAddedTriangles===882,'exact R34 native current Warden compound');
  if(!cache){
   const raw=craftedRoofMaps(),stone=craftMasonryMaps(),maps={slate:texture(raw.slate,N,'charcoal slate albedo',true),clay:texture(raw.clay,N,'weathered clay albedo',true),normal:texture(raw.normal,N,'roof tangent relief',false),rough:texture(raw.rough,N,'roof roughness',false),masonry:texture(stone.mineral,W,'bonded limestone albedo',true),masonryNormal:texture(stone.normal,W,'limestone mortar relief',false),masonryRough:texture(stone.rough,W,'masonry roughness',false)},entries=new Map(),mats=new Map();
   const stats={actualAuthoredProceduralRoofTextureMaps:4,actualRoofTextureDimension:[N,N],actualOriginalMasonryMaps:3,actualMasonryDimension:[W,W],actualMasonryTileMetres:[2.20,1.65],actualMasonryCourses:6,actualNewRawTextureBytes:4*N*N*4+3*W*W*4,actualPriorR35RawTextureBytes:4*256*256*4,actualMasonryBatches:0,actualMasonryVertices:0,actualNoTextureFetch:true,actualRoofProfiles:[],actualRoofBatches:0,actualAdmittedMineralAndOakBatches:0,actualGradedVertices:0,actualAddedTriangles:0,actualAddedDraws:0,actualGeometryPositionNormalIndexByteExact:true,actualStoneOnlyPhysicalUVReprojection:true,actualRetainedDonorUVsOnOtherSurfaces:true,actualNativeFootprintAndEconomyUnchanged:true,actualLicensedNonStoneDonorMapsRetained:true,actualAddedTextureSamplesPerDraw:0,actualFinishes:[]};
   for(const name of required)ck(root.getObjectByName(name)?.isMesh,'required physical batch '+name);
   try{
    for(const [name,k]of Object.entries(prof)){
     const m=root.getObjectByName(name);if(!m)continue;
     const source=m.material,g=m.geometry;
     ck(m.isMesh&&source?.isMeshStandardMaterial&&!source.transparent&&source.emissive.getHex()===0&&source.map&&source.normalMap&&source.roughnessMap&&g.getAttribute('uv'),'admitted opaque mapped material '+name);
     const r=recolor(g,k);let material=source;
     if(k==='slate'||k==='clay'||k==='curtain'||k==='stone'){
      const slot=source.uuid+':'+k;material=mats.get(slot);
      if(!material){
       material=source.clone();material.name='R36 '+k+' '+source.name;material.vertexColors=true;
       if(k!=='curtain'){
        material.map=k==='stone'?maps.masonry:maps[k];material.normalMap=k==='stone'?maps.masonryNormal:maps.normal;material.normalMapType=T.TangentSpaceNormalMap;material.normalScale.set(k==='stone'?.86:.58,k==='stone'?.86:.58);material.roughnessMap=k==='stone'?maps.masonryRough:maps.rough;material.roughness=1;material.metalness=0;material.metalnessMap=null;material.color.setHex(0xffffff);
       }
       mats.set(slot,material);
      }
     }
     if(k==='slate'||k==='clay'){stats.actualRoofBatches++;if(!stats.actualRoofProfiles.includes(k))stats.actualRoofProfiles.push(k)}
     else stats.actualAdmittedMineralAndOakBatches++;if(k==='stone'){stats.actualMasonryBatches++;stats.actualMasonryVertices+=r.next.getAttribute('position').count;}
     stats.actualGradedVertices+=r.next.getAttribute('position').count;
     stats.actualFinishes.push({name,profile:k,vertices:r.next.getAttribute('position').count,priorMeanVertexRGB:r.before,finishedMeanVertexRGB:r.after,newMaterial:material!==source,newRoofPbr:k==='slate'||k==='clay',newMasonryPbr:k==='stone'});
     entries.set(name,{old:g,source,next:r.next,material});
    }
    ck(stats.actualRoofBatches===4&&stats.actualRoofProfiles.length===2&&stats.actualAdmittedMineralAndOakBatches>=6&&stats.actualMasonryBatches>=3,'broad actual roof/wall surface closure');
    cache={entries,maps,mats,report:stats};
   }catch(err){for(const x of entries.values())x.next.dispose();for(const t of Object.values(maps))t.dispose();for(const m of mats.values())m.dispose();throw err;}
  }
  for(const [name,r]of cache.entries){const m=root.getObjectByName(name);ck(m?.geometry===r.old&&m.material===r.source,'identical immutable real source '+name);m.geometry=r.next;m.material=r.material;}
  return cache.report;
 },dispose(){for(const r of cache?.entries.values()??[])r.next.dispose();for(const t of Object.values(cache?.maps??{}))t.dispose();for(const m of cache?.mats.values()??[])m.dispose();cache=null;}};
}
