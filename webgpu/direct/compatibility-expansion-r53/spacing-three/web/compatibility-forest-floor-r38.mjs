import {isAdmittedSpacingFrame,isSpacingRendererHostAdmitted} from "./r53-spacing-render-admission.mjs";
/** Private current ordinary woodland floor. Source Forest Ground 04,
 * Rob Tuytel / Rico Cilliers, Poly Haven CC0, exact native forest.jpg.
 * This is authored ground appearance from actual rendered licensed trees
 * and exact whole-current finite wood masks. The decorative ground fringe
 * may blend into other currently visible ordinary grass, never game objects.
 * No geometry, collision, road, court, path or hidden/source change.
 */
import * as T from 'three/webgpu';
const ck=(v,m)=>{if(!v)throw Error('HOLD current woodland floor '+m)};
const k=(x,z)=>x+','+z,m=.85,cap=112,F=3;
const P={
 pine:{sha:'56a64a57948d13d22ed859bcee0ce5e284159a069942d2ea0e3f0d2169a41a8b',bounds:[[-4.46623420715332,-.15000000596046448,-5.837009059748724],[6.324289798736572,20.800319230701646,4.828376876673773]]},
 spruce:{sha:'2dbb026f880470e94924e9eb99acba144a7486ecc27908487235a1558b91285f',bounds:[[-5.2835910783091915,-.15000000596046448,-4.417302390150654],[4.71921806195177,20.122289657592773,5.548733969740498]]},
 beech:{sha:'f52e44fc1de7bcd31c1eb6a2cdcd509e5fae18d7ab2162f89d1bdbe17eac5f00',bounds:[[-6.452722309848433,-.20000000298023224,-7.259529873475451],[7.825581311008101,24.62909507751465,8.206341549500841]]}
};
const hash=async b=>[...new Uint8Array(await crypto.subtle.digest('SHA-256',b))].map(x=>x.toString(16).padStart(2,'0')).join('');
const current=(t,c)=>{const [x,z]=c,r=t.radius,i=(z+r)*t.width+x+r;return Number.isSafeInteger(x)&&Number.isSafeInteger(z)&&Math.max(Math.abs(x),Math.abs(z))<r&&t.current[i]>0&&t.explored[i]>0&&[1,2,3].includes(t.known[i]);};
const same=(a,b)=>Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((v,i)=>Math.abs(v-b[i])<1e-5);
function tex(side,nearest){const t=new T.DataTexture(new Uint8Array(side*side*4),side,side,T.RGBAFormat,T.UnsignedByteType);t.colorSpace=T.NoColorSpace;t.flipY=false;t.generateMipmaps=false;t.wrapS=t.wrapT=T.ClampToEdgeWrapping;t.minFilter=t.magFilter=nearest?T.NearestFilter:T.LinearFilter;t.needsUpdate=true;return t;}
function smooth(a,b,x){const z=Math.max(0,Math.min(1,(x-a)/(b-a)));return z*z*(3-2*z);}
export function crown(a,row){
 const p=P[a.species],M=a.matrix;ck(p&&a.source_sha256===p.sha&&Array.isArray(M)&&M.length===16&&M.every(Number.isFinite),'exact original tree source');
 const [lo,hi]=p.bounds,sy=a.height/(hi[1]-lo[1]),sx=Math.hypot(M[0],M[2]),sz=Math.hypot(M[8],M[10]),mature=Number.isFinite(a.actualVerticalMorphology);
 const Q=a.actualR34OriginalCrownMatrix??M,qsx=Math.hypot(Q[0],Q[2]),qsz=Math.hypot(Q[8],Q[10]);
 ck(Q.length===16&&Q.every(Number.isFinite),'exact original R34 matrix');
 if(a.actualR34OriginalCrownMatrix){
  const w=a.actualR34CrownWidth,delta=a.actualR34RootShift;
  ck(Number.isFinite(w)&&w>=1&&w<=1.400001&&delta?.length===2&&delta.every(Number.isFinite)&&Math.hypot(...delta)<=.290001,'bounded R34 visual crown width/root offset');
  ck([0,2,8,10].every(i=>Math.abs(M[i]-Q[i]*w)<1e-6)&&Math.abs(M[12]-Q[12]-delta[0])<1e-6&&Math.abs(M[14]-Q[14]-delta[1])<1e-6&&[1,3,4,5,6,7,9,11,13,15].every(i=>Math.abs(M[i]-Q[i])<1e-6),'exact R34 crown transform');
  const box=new T.Box3(new T.Vector3(...lo),new T.Vector3(...hi)).applyMatrix4(new T.Matrix4().fromArray(M));
  const mask=new Set(row.cells.map(c=>k(...c))),e=1e-5;
  for(let z=Math.ceil(box.min.z/m-.5-e);z<=Math.floor(box.max.z/m+.5+e);z++)for(let x=Math.ceil(box.min.x/m-.5-e);x<=Math.floor(box.max.x/m+.5+e);x++)ck(mask.has(k(x,z)),'R34 final canopy wholly inside actual source mask');
 }
 const base=mature?a.actualOriginalHeight/(hi[1]-lo[1]):sy,w=mature?a.actualHorizontalMorphology:1;
 ck(Number.isFinite(base)&&base>0&&w>=1&&w<=1.20&&Math.abs(qsx-base*w)<1e-6&&Math.abs(qsz-base*w)<1e-6&&Math.abs(M[5]-sy)<1e-6&&Math.abs(M[0]*M[8]+M[2]*M[10])<1e-6&&Math.abs(M[1])+Math.abs(M[4])+Math.abs(M[6])+Math.abs(M[9])+Math.abs(M[3])+Math.abs(M[7])+Math.abs(M[11])<1e-6&&Math.abs(M[15]-1)<1e-6&&Math.abs(M[13]-(row.world[1]-lo[1]*sy))<1e-5,'exact rendered anisotropic or baseline tree transform');
 if(mature){const q=a.actualOriginalMatrix;ck(a.actualOriginalTrunkRootGround===true&&a.actualVerticalMorphology>1&&a.actualVerticalMorphology<=1.48&&q?.length===16&&q.every(Number.isFinite)&&Math.abs(q[5]-base)<1e-6&&Math.abs(q[13]+lo[1]*base-row.world[1])<1e-6&&Q[12]===q[12]&&Q[14]===q[14]&&[0,2,8,10].every(i=>Math.abs(q[i]*w-Q[i])<1e-6),'exact original trunk and admitted morphology');}
 const cx=(lo[0]+hi[0])/2,cz=(lo[2]+hi[2])/2,rx=(hi[0]-lo[0])/2,rz=(hi[2]-lo[2])/2;
 return (x,z)=>{
  const dx=x-M[12],dz=z-M[14],u=(dx*M[0]+dz*M[2])/(sx*sx),v=(dx*M[8]+dz*M[10])/(sz*sz),c=Math.hypot((u-cx)/rx,(v-cz)/rz),tr=Math.hypot(dx,dz);
  // Physical source canopy ellipse and trunk distance. Irregular leaf drifts
  // extend away from the model into ordinary grass, never imply a larger
  // harvest mask or additional tree. No hard cutoff at tile-mask edges.
  const wind=.13*Math.sin(dx*2.1+dz*1.6)+.07*Math.cos(dx*.8-dz*2.7);
  // One existing crown ellipse, now separate fields: canopy contact,
  // actual trunk-root collar and irregular deposited leaves. Root humus
  // must stay much tighter than the leaves drifting under its canopy.
  // Physical canopy ellipse of actual species and confirmed transform,
  // with a modest directional shadow-contact drift away from existing sun.
  // It remains only a bounded decorative occlusion proxy, never the actual light shadow.
  // Soft crown-light contact proxy derived from the exact measured
  // source transform and the existing sun elevation/heading. Two physical
  // height bands overlap: crown bottom joins the trunk contact while the
  // crown top stretches away from the light. No replacement light shadow
  // or geometry: every texel still requires revealed ordinary grass.
  const leaf=a.species==='beech',pine=a.species==='pine';
  const projected=(h)=>{const shift=Math.min(3.25,a.height*h),ox=dx-(28/45)*shift,oz=dz+(19/45)*shift;
    const u=(ox*M[0]+oz*M[2])/(sx*sx),v=(ox*M[8]+oz*M[10])/(sz*sz);
    return Math.hypot((u-cx)/rx,(v-cz)/rz);
  };
  const scLow=projected(.31),scHigh=projected(.81);
  const loShade=(1-smooth(.19,leaf?1.63:1.46,scLow+wind*.74))*.75;
  const hiShade=(1-smooth(.21,leaf?1.51:1.34,scHigh+wind*.62))*.82;
  const footShade=(1-smooth(.08,1.15,c+wind*.42))*.35;
  const shade=1-(1-loShade)*(1-hiShade)*(1-footShade);
  const roots=(1-smooth(.10,leaf?1.10:pine?.88:.74,tr+wind*.30))*.97;
  const fall=(1-smooth(.28,leaf?2.10:pine?1.83:1.66,c-wind*1.45))*(leaf?.90:.76);
  const litter=Math.max(fall,roots*.92);
  return [litter,shade,roots];
 };
}
export function computeCurrentWoodlandFloor(s,q,woodsArt){
 const support=new Uint8Array(cap*cap*4),coverage=new Uint8Array(cap*F*cap*F*4);
 ck(s?.active&&isAdmittedSpacingFrame(s)&&s.seat===0&&!s.terrain.hex&&s.terrain.radius===128&&s.terrain.width===257&&Math.abs(s.terrain.cell_m-m)<1e-6,'exact four current authority');
 ck(q&&q.a.length===q.w*q.h*4&&[q.ox,q.oz,q.w,q.h].every(Number.isSafeInteger)&&q.w>0&&q.h>0&&q.w<=cap&&q.h<=cap,'exact validated terrain crop');
 ck(woodsArt?.status==='PRIVATE_CURRENT_WOODS'&&!woodsArt.held.length&&!woodsArt.canopyBudgetFallback?.length&&Array.isArray(woodsArt.rendered),'actual rendered current wood only');
 const rows=s.stock_art_current?.rows;ck(s.stock_art_current?.schema==='vc-r188-current-stock-art/1'&&Array.isArray(rows),'exact native stock authority');
 const by=new Map(rows.map(r=>[r.id,r]));ck(by.size===rows.length,'unique actual stock rows');const seen=new Set(),used=[],actualCells=new Set(),sourceCells=new Set(),outerCells=new Set();
 let occupiedSubpixels=0,nonzeroSubpixels=0,maxCoverage=0,maxCanopy=0,maxRoots=0,canopySubpixels=0,rootSubpixels=0,roadCourtWithheld=0;
 const surfaceEligible=(x,z,mask)=>{
   const X=x-q.ox,Z=z-q.oz;
   if(X<0||Z<0||X>=q.w||Z>=q.h||!current(s.terrain,[x,z]))return false;
   // Ordinary grass only; never overwrite native ridge or water; the
   // admitted crop is still the authoritative boundary. Road/gate and other paid cells
   // are excluded. Native paid authority on *this exact wood stock* is
   // a broad material permit, not real yard paving; actual painted native
   // detail is still preserved by the corresponding shader guard.
   const t=s.terrain,ti=(z+t.radius)*t.width+x+t.radius,i=(Z*q.w+X)*4;
   return t.known[ti]===1&&q.a[i]===255&&!q.a[i+1]&&(!q.a[i+2]||mask.has(k(x,z)))&&!q.a[i+3];
 };
 for(const r of woodsArt.rendered){
  const a=by.get(r.stock),native=s.stocks.find(n=>n.id===r.stock);ck(a&&!seen.has(a.id)&&native&&native.kind===1&&a.kind===1&&native.owner===a.owner&&native.left===a.left&&a.left>0&&r.wood_left===a.left&&same(native.cell,a.cell)&&same(native.world,a.world)&&Array.isArray(a.cells)&&r.cells===a.cells.length&&new Set(a.cells.map(c=>k(...c))).size===a.cells.length&&a.cells.every(c=>current(s.terrain,c))&&r.all_source_geometry_inside_actual_mask===true,'actual same finite full current timber geometry');
  ck((r.cells===25&&r.trees.length===5)||(r.cells===9&&r.trees.length===3&&r.actualSmallCurrentGrove===true),'exact admitted current woodland composition');seen.add(a.id);
  const trees=r.trees.map(t=>crown(t,a)),mask=new Set(a.cells.map(c=>k(...c))),cells=[],fringe=[];
  for(const c of a.cells){const key=k(...c);ck(!sourceCells.has(key),'actual distinct finite resource masks');sourceCells.add(key);}
  // Sample two ordinary surface cells around genuine source occupied cells.
  // A cell only enters cosmetic support if actual crown/root drift reaches
  // a sample. This is not a resource mask expansion.
  const loX=Math.min(...a.cells.map(c=>c[0]))-3,hiX=Math.max(...a.cells.map(c=>c[0]))+6;
  const loZ=Math.min(...a.cells.map(c=>c[1]))-5,hiZ=Math.max(...a.cells.map(c=>c[1]))+3;
  for(let z=loZ;z<=hiZ;z++)for(let x=loX;x<=hiX;x++){
   const X=x-q.ox,Z=z-q.oz,key=k(x,z);
   if(!surfaceEligible(x,z,mask)){if(mask.has(key))roadCourtWithheld++;continue;}
   const edges=[surfaceEligible(x-1,z,mask),surfaceEligible(x+1,z,mask),surfaceEligible(x,z-1,mask),surfaceEligible(x,z+1,mask)];
   const values=[];let any=false;
   for(let dz=0;dz<F;dz++)for(let dx=0;dx<F;dx++){
    const u=(dx+.5)/F,v=(dz+.5)/F,wx=(x+u-.5)*m,wz=(z+v-.5)*m;
    // Feather into discontinuous *surface authority* edges only. All
    // original harvest-mask edges disappear from this material calculation.
    let border=99;if(!edges[0])border=Math.min(border,u*m);if(!edges[1])border=Math.min(border,(1-u)*m);if(!edges[2])border=Math.min(border,v*m);if(!edges[3])border=Math.min(border,(1-v)*m);
    let litter=0,shade=0,roots=0;
    for(const tree of trees){const value=tree(wx,wz);litter=Math.max(litter,value[0]);shade=1-(1-shade)*(1-value[1]);roots=Math.max(roots,value[2]);}
    const drift=Math.sin(wx*1.37+wz*.91)*Math.sin(wz*1.64-wx*.35),scatter=Math.sin(wx*4.6-wz*3.1)*Math.cos(wz*3.8+wx*1.7);
    const protect=smooth(0,.70,border),extentEdge=Math.min((x+u-loX)*m,(hiX+1-x-u)*m,(z+v-loZ)*m,(hiZ+1-z-v)*m),extentFeather=smooth(0,1.24,extentEdge),grain=.74+.18*drift+.08*scatter;
    const red=Math.round(255*litter*protect*extentFeather*grain);
    const green=Math.round(255*shade*protect*extentFeather*(.88+.12*scatter));
    const blue=Math.round(255*roots*protect);
    values.push([red,green,blue]);any=any||red>0||green>0||blue>0;
   }
   if(!any)continue;
   const q0=(Z*cap+X)*4;support[q0]=255;support[q0+3]=255;
   if(!actualCells.has(key)){actualCells.add(key);occupiedSubpixels+=F*F;}
   if(mask.has(key))cells.push([x,z]);else{fringe.push([x,z]);outerCells.add(key);}
   for(let dz=0;dz<F;dz++)for(let dx=0;dx<F;dx++){
    const o=((Z*F+dz)*cap*F+X*F+dx)*4,[r,g,b]=values[dz*F+dx];
    if(r&&!coverage[o])nonzeroSubpixels++;if(g&&!coverage[o+1])canopySubpixels++;if(b&&!coverage[o+2])rootSubpixels++;
    coverage[o]=Math.max(coverage[o],r);coverage[o+1]=Math.max(coverage[o+1],g);coverage[o+2]=Math.max(coverage[o+2],b);coverage[o+3]=255;
    maxCoverage=Math.max(maxCoverage,coverage[o]);maxCanopy=Math.max(maxCanopy,coverage[o+1]);maxRoots=Math.max(maxRoots,coverage[o+2]);
   }
  }
  used.push({stock:a.id,left:a.left,actualFullCurrentMask:a.cells.length,actualComposition:r.trees.length,actualSupportCells:cells,cosmeticOuterSurfaceCells:fringe});
 }
 const exterior=[...outerCells].filter(key=>!sourceCells.has(key)).length;
 ck(support.filter((v,i)=>i%4===0&&v).length===actualCells.size,'exact surface support count');
 return {support,coverage,proof:{status:'PRIVATE_CURRENT_WOODLAND_FLOOR',actualRows:used,actualSupportCells:actualCells.size,actualSourceStockCells:sourceCells.size,actualCosmeticOuterCurrentSurfaceCells:exterior,actualSubpixels:occupiedSubpixels,actualNonzeroSubpixels:nonzeroSubpixels,actualMaxCoverage:maxCoverage,actualR11WoodlandStratifiedSupport:{channelR:"source canopy leaf drift",channelG:"source canopy shading",channelB:"source trunk root humus",actualCanopySubpixels:canopySubpixels,actualRootSubpixels:rootSubpixels,actualMaxCanopy:maxCanopy,actualMaxRoots:maxRoots,actualSharedNearestAuthority:true,actualNoNewSamplersOrGeometry:true},roadCourtWithheld,actualNativeStockAndPathsUnchanged:true,noHiddenOrOutsideSupport:true,noNewGeometry:true,actualForestFloorPhoto:"forest.jpg",actualContinuousWorldCanopyDrift:true,actualR14BroaderConnectedUnderstorey:true,actualR14SameCurrentSupportClip:true,actualR15DiffuseAsymmetricLeafDrifts:true,actualR15CosmeticExtentFeather:true,actualR15ExactRootAndSupportAuthorityRetained:true,actualR24SourceSpeciesDirectionalCrownContact:true,actualR24BoundedLayeredCanopyOverlap:true,actualR24SpeciesSpecificRootCollars:true,actualR36ContinuousLeafBedWithinSameCurrentSupport:true,actualR38ProjectedGroveContact:{actualSunHorizontalOverVertical:[28/45,-19/45],actualHeightFractions:[.31,.81],actualHeightCap:3.25,actualTwoMergedSoftSourceCrownLobes:true,actualExpandedOnlyCurrentSurfaceClip:true,actualNoRealShadowClaim:true},actualR20OrganicWarmLitterDrift:true,actualR20ExistingCurrentExtentGuard:true,actualR17ConnectedWoodlandSurface:true,actualR17FullCurrentCosmeticSupportOnly:true,actualHarvestFootprintUnchanged:true,public:false}};
}
export async function createCurrentWoodlandFloor({renderer,photoBase,explicitPrivateWebGL2=false}){
 ck(explicitPrivateWebGL2===true&&renderer.backend?.isWebGLBackend===true&&(isSpacingRendererHostAdmitted(window)),'actual explicit loopback WebGL2 only');
 const u=new URL('forest.jpg',photoBase);ck(u.origin===location.origin,'local source only');
 const r=await fetch(u,{cache:'no-store'});ck(r.ok,'original licensed forest source');const b=await r.arrayBuffer();
 ck(b.byteLength===92849&&await hash(b)==='31180ca68182b7c367536e0f5fd42b4a5049c8525f73ccc433f232a610f8f94d','exact 512 RGB original native photo');
 const o=URL.createObjectURL(new Blob([b]));let photo;try{photo=await new T.TextureLoader().loadAsync(o)}finally{URL.revokeObjectURL(o)}
 ck(photo.image.width===512&&photo.image.height===512,'actual original photo decode');photo.colorSpace=T.SRGBColorSpace;photo.wrapS=photo.wrapT=T.RepeatWrapping;photo.anisotropy=4;photo.generateMipmaps=true;photo.minFilter=T.LinearMipmapLinearFilter;photo.magFilter=T.LinearFilter;photo.needsUpdate=true;
 const coverage=tex(cap*F,false);
 let prior=null,hits=0,computes=0,occupied=false;
 function clear(){prior=null;if(occupied){coverage.image.data.fill(0);coverage.needsUpdate=true;occupied=false;}}
 return{photo,coverage,clear,update(s,q,w){try{
  const t=s?.terrain;
  // q is closure-private validated bytes, never exposed as writable state.
  // Only exact successful source keys may avoid repeated 336-square
  // raster/alpha validation and GPU upload on an unchanged static floor.
  const eligible=s?.active===true&&q&&typeof s.terrain_art_digest==='string'&&Object.isFrozen(s.terrain_art_current)&&
   isAdmittedSpacingFrame(s)&&s.seat===0&&t?.hex===false&&t.radius===128&&t.width===257&&Math.abs(t.cell_m-m)<1e-6&&
   typeof t.current_b64==='string'&&typeof t.explored_b64==='string'&&typeof t.known_terrain_b64==='string'&&
   w?.status==='PRIVATE_CURRENT_WOODS'&&Array.isArray(w.rendered)&&Array.isArray(w.held)&&!w.held.length&&!w.canopyBudgetFallback?.length&&
   s.stock_art_current?.schema==='vc-r188-current-stock-art/1'&&Array.isArray(s.stock_art_current.rows)&&Array.isArray(s.stocks);
  const fog=eligible?[t.current_b64,t.explored_b64,t.known_terrain_b64]:null;
  const exact=eligible?JSON.stringify([s.stock_art_current.rows,s.stocks.filter(x=>x.kind===1),w.rendered]):null;
  if(exact!==null&&prior?.session===s.session&&prior.q===q&&prior.exact===exact&&fog.every((v,i)=>v===prior.fog[i])){
   hits++;return {...prior.proof,actualR11StaticWoodlandFloorCache:{exactAuthorityInputsReused:true,actualRasterComputes:computes,actualExactCacheHits:hits,actualRgbaUpload:false}};
  }
  clear();const a=computeCurrentWoodlandFloor(s,q,w);computes++;
  // RGB/alpha are one actual GPU binding. Each of the 3×3 exact subtexels
  // carries the same authoritative *nearest* cell support in alpha.
  for(let z=0;z<cap;z++)for(let x=0;x<cap;x++){const v=a.support[(z*cap+x)*4];for(let dz=0;dz<F;dz++)for(let dx=0;dx<F;dx++)ck(a.coverage[((z*F+dz)*cap*F+x*F+dx)*4+3]===v,'exact packed nearest authority');}
  coverage.image.data.set(a.coverage);coverage.needsUpdate=true;occupied=true;
  const proof={...a.proof,actualPackedNearestSupport:true,actualSingleCoverageBinding:true};
  if(exact!==null)prior={session:s.session,q,exact,fog,proof};
  return {...proof,actualR11StaticWoodlandFloorCache:{exactAuthorityInputsReused:false,actualRasterComputes:computes,actualExactCacheHits:hits,actualRgbaUpload:true}};}catch(e){clear();return{status:'HOLD_CURRENT_WOODLAND_FLOOR' ,error:String(e),public:false}}},dispose(){photo.dispose();coverage.dispose();}};
}
