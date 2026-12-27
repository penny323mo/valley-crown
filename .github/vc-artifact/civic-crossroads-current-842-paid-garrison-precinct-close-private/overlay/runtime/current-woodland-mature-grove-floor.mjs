/** Private current ordinary woodland floor. Source Forest Ground 04,
 * Rob Tuytel / Rico Cilliers, Poly Haven CC0, exact native forest.jpg.
 * This is authored ground appearance from actual rendered licensed trees
 * and exact whole-current finite wood masks; never additional game objects.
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
function crown(a,row){
 const p=P[a.species],M=a.matrix;ck(p&&a.source_sha256===p.sha&&Array.isArray(M)&&M.length===16&&M.every(Number.isFinite),'exact original tree source');
 const [lo,hi]=p.bounds,sy=a.height/(hi[1]-lo[1]),sx=Math.hypot(M[0],M[2]),sz=Math.hypot(M[8],M[10]),mature=Number.isFinite(a.actualVerticalMorphology);
 const base=mature?a.actualOriginalHeight/(hi[1]-lo[1]):sy,w=mature?a.actualHorizontalMorphology:1;
 ck(Number.isFinite(base)&&base>0&&w>=1&&w<=1.20&&Math.abs(sx-base*w)<1e-6&&Math.abs(sz-base*w)<1e-6&&Math.abs(M[5]-sy)<1e-6&&Math.abs(M[0]*M[8]+M[2]*M[10])<1e-6&&Math.abs(M[1])+Math.abs(M[4])+Math.abs(M[6])+Math.abs(M[9])+Math.abs(M[3])+Math.abs(M[7])+Math.abs(M[11])<1e-6&&Math.abs(M[15]-1)<1e-6&&Math.abs(M[13]-(row.world[1]-lo[1]*sy))<1e-5,'exact rendered anisotropic or baseline tree transform');
 if(mature){const q=a.actualOriginalMatrix;ck(a.actualOriginalTrunkRootGround===true&&a.actualVerticalMorphology>1&&a.actualVerticalMorphology<=1.48&&q?.length===16&&q.every(Number.isFinite)&&Math.abs(q[5]-base)<1e-6&&Math.abs(q[13]+lo[1]*base-row.world[1])<1e-6&&M[12]===q[12]&&M[14]===q[14]&&[0,2,8,10].every(i=>Math.abs(q[i]*w-M[i])<1e-6),'exact original trunk and admitted morphology');}
 const cx=(lo[0]+hi[0])/2,cz=(lo[2]+hi[2])/2,rx=(hi[0]-lo[0])/2,rz=(hi[2]-lo[2])/2;
 return (x,z)=>{
  const dx=x-M[12],dz=z-M[14],u=(dx*M[0]+dz*M[2])/(sx*sx),v=(dx*M[8]+dz*M[10])/(sz*sz),c=Math.hypot((u-cx)/rx,(v-cz)/rz),tr=Math.hypot(dx,dz);
  // Author material coverage by physical source crown envelope, not a claim of exact optics or collision.
  return Math.max((1-smooth(.45,1.15,c))*.91,(1-smooth(.18,.89,tr))*.98);
 };
}
export function computeCurrentWoodlandFloor(s,q,woodsArt){
 const support=new Uint8Array(cap*cap*4),coverage=new Uint8Array(cap*F*cap*F*4);
 ck(s?.active&&s.lineage===3&&s.seat===0&&!s.terrain.hex&&s.terrain.radius===128&&s.terrain.width===257&&Math.abs(s.terrain.cell_m-m)<1e-6,'exact four current authority');
 ck(q&&q.a.length===q.w*q.h*4&&[q.ox,q.oz,q.w,q.h].every(Number.isSafeInteger)&&q.w>0&&q.h>0&&q.w<=cap&&q.h<=cap,'exact validated terrain crop');
 ck(woodsArt?.status==='PRIVATE_CURRENT_WOODS'&&!woodsArt.held.length&&!woodsArt.canopyBudgetFallback?.length&&Array.isArray(woodsArt.rendered),'actual rendered current wood only');
 const rows=s.stock_art_current?.rows;ck(s.stock_art_current?.schema==='vc-r188-current-stock-art/1'&&Array.isArray(rows),'exact native stock authority');
 const by=new Map(rows.map(r=>[r.id,r]));ck(by.size===rows.length,'unique actual stock rows');const seen=new Set(),used=[],actualCells=new Set();
 let occupiedSubpixels=0,nonzeroSubpixels=0,maxCoverage=0,roadCourtWithheld=0;
 for(const r of woodsArt.rendered){
  const a=by.get(r.stock),native=s.stocks.find(n=>n.id===r.stock);ck(a&&!seen.has(a.id)&&native&&native.kind===1&&a.kind===1&&native.owner===a.owner&&native.left===a.left&&a.left>0&&r.wood_left===a.left&&same(native.cell,a.cell)&&same(native.world,a.world)&&Array.isArray(a.cells)&&r.cells===a.cells.length&&new Set(a.cells.map(c=>k(...c))).size===a.cells.length&&a.cells.every(c=>current(s.terrain,c))&&r.all_source_geometry_inside_actual_mask===true,'actual same finite full current timber geometry');
  ck((r.cells===25&&r.trees.length===5)||(r.cells===9&&r.trees.length===3&&r.actualSmallCurrentGrove===true),'exact admitted current woodland composition');seen.add(a.id);
  const trees=r.trees.map(t=>crown(t,a)),mask=new Set(a.cells.map(c=>k(...c))),cells=[];
  for(const cell of a.cells){const [x,z]=cell,X=x-q.ox,Z=z-q.oz;if(X<0||Z<0||X>=q.w||Z>=q.h)continue;const i=(Z*q.w+X)*4;
   // Exclude entire real reserved/paid/gate cell even where detailed coverage is zero.
   if(q.a[i]!==255||q.a[i+1]||q.a[i+2]||q.a[i+3]){roadCourtWithheld++;continue;}
   ck(!actualCells.has(k(x,z)),'no duplicate stock support');actualCells.add(k(x,z));const q0=(Z*cap+X)*4;support[q0]=255;support[q0+3]=255;cells.push(cell);
   for(let dz=0;dz<F;dz++)for(let dx=0;dx<F;dx++){
    const u=(dx+.5)/F,v=(dz+.5)/F,wx=(x+u-.5)*m,wz=(z+v-.5)*m;
    let border=99;if(!mask.has(k(x-1,z)))border=Math.min(border,u*m);if(!mask.has(k(x+1,z)))border=Math.min(border,(1-u)*m);if(!mask.has(k(x,z-1)))border=Math.min(border,v*m);if(!mask.has(k(x,z+1)))border=Math.min(border,(1-v)*m);
    // Wider inner root-litter coverage, smoothly inward at the actual stock mask edge.
    const shade=Math.max(...trees.map(t=>t(wx,wz))),w=Math.round(255*shade*smooth(0,.61,border)),o=((Z*F+dz)*cap*F+X*F+dx)*4;coverage[o]=w;coverage[o+3]=255;occupiedSubpixels++;if(w){nonzeroSubpixels++;maxCoverage=Math.max(maxCoverage,w);}
   }
  }
  used.push({stock:a.id,left:a.left,actualFullCurrentMask:a.cells.length,actualComposition:r.trees.length,actualSupportCells:cells});
 }
 ck(support.filter((v,i)=>i%4===0&&v).length===actualCells.size,'exact support count');
 return {support,coverage,proof:{status:'PRIVATE_CURRENT_WOODLAND_FLOOR',actualRows:used,actualSupportCells:actualCells.size,actualSubpixels:occupiedSubpixels,actualNonzeroSubpixels:nonzeroSubpixels,actualMaxCoverage:maxCoverage,roadCourtWithheld,actualNativeStockAndPathsUnchanged:true,noHiddenOrOutsideSupport:true,noNewGeometry:true,public:false}};
}
export async function createCurrentWoodlandFloor({renderer,photoBase}){
 ck(renderer.backend?.isWebGPUBackend===true,'actual private WebGPU only');
 const u=new URL('forest.jpg',photoBase);ck(u.origin===location.origin,'local source only');
 const r=await fetch(u,{cache:'no-store'});ck(r.ok,'original licensed forest source');const b=await r.arrayBuffer();
 ck(b.byteLength===92849&&await hash(b)==='31180ca68182b7c367536e0f5fd42b4a5049c8525f73ccc433f232a610f8f94d','exact 512 RGB original native photo');
 const o=URL.createObjectURL(new Blob([b]));let photo;try{photo=await new T.TextureLoader().loadAsync(o)}finally{URL.revokeObjectURL(o)}
 ck(photo.image.width===512&&photo.image.height===512,'actual original photo decode');photo.colorSpace=T.SRGBColorSpace;photo.wrapS=photo.wrapT=T.RepeatWrapping;photo.anisotropy=4;photo.generateMipmaps=true;photo.minFilter=T.LinearMipmapLinearFilter;photo.magFilter=T.LinearFilter;photo.needsUpdate=true;
 const coverage=tex(cap*F,false);
 function clear(){coverage.image.data.fill(0);coverage.needsUpdate=true;}
 return{photo,coverage,clear,update(s,q,w){clear();try{const a=computeCurrentWoodlandFloor(s,q,w);
  // RGB/alpha are one actual GPU binding. Each of the 3×3 exact subtexels
  // carries the same authoritative *nearest* cell support in alpha.
  for(let z=0;z<cap;z++)for(let x=0;x<cap;x++){const v=a.support[(z*cap+x)*4];for(let dz=0;dz<F;dz++)for(let dx=0;dx<F;dx++)ck(a.coverage[((z*F+dz)*cap*F+x*F+dx)*4+3]===v,'exact packed nearest authority');}
  coverage.image.data.set(a.coverage);coverage.needsUpdate=true;return {...a.proof,actualPackedNearestSupport:true,actualSingleCoverageBinding:true};}catch(e){return{status:'HOLD_CURRENT_WOODLAND_FLOOR',error:String(e),public:false}}},dispose(){photo.dispose();coverage.dispose();}};
}
