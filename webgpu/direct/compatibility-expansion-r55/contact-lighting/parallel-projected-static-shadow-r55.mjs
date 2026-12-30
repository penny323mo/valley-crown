/** Bounded CPU projected silhouette for a confirmed software-rendered six-player
 * ground only. Raster actual admitted static mesh triangles along the SAME
 * existing directional light (-30,+44,+22) to y=0. This is approximate ground
 * pigment (soft and alpha-averaged), not GPU shadows, self-shadow or texture
 * alpha sampling. Nothing is inserted in the scene or sent to native. */
export const R55_CAST_PROFILE='r55-software-static-projected-triangle-ground-pigment/1';
const SUN=Object.freeze([-30,44,22]), STEP=.22, PAD=4, MAX_SIDE=96, MAX_TRI=12000, MAX_VERT=36000, MAX_TESTS=170000;
const clamp=(v,a=0,b=1)=>Math.max(a,Math.min(b,v)),finite=Number.isFinite;
const edge=(ax,az,bx,bz,x,z)=>(bx-ax)*(z-az)-(bz-az)*(x-ax);
const valid=(x,z)=>finite(x)&&finite(z);
function matOpacity(m){
 if(!m||m.visible===false||m.opacity===0||m.depthWrite===false&&m.transparent)return 0;
 const op=finite(m.opacity)?clamp(m.opacity):1;
 // The alpha texture is not sampled in this CPU lane: a cutout canopy
 // contributes a lighter translucent silhouette than an opaque masonry mesh.
 const cutout=(m.alphaTest??0)>0||m.transparent===true||!!m.alphaMap;
 return op*(cutout?.46:1);
}
function blurPair(src,w,h){const temp=new Float32Array(src.length),dst=new Float32Array(src.length);for(let j=0;j<h;j++)for(let i=0;i<w;i++){const k=j*w+i;temp[k]=(.5*src[k])+.25*((i>0?src[k-1]:0)+(i+1<w?src[k+1]:0));}
 for(let j=0;j<h;j++)for(let i=0;i<w;i++){const k=j*w+i;dst[k]=(.5*temp[k])+.25*((j>0?temp[k-w]:0)+(j+1<h?temp[k+w]:0));}return dst;
}
const reject=(reason,detail={})=>({ok:false,reason,...detail});
function localDrawRanges(mesh){
 const g=mesh.geometry,p=g?.getAttribute?.('position'),n=g?.index?.count??p?.count;
 if(!p||!Number.isSafeInteger(n)||n<3||p.itemSize<3||!Number.isSafeInteger(p.count))return null;
 if(mesh.isSkinnedMesh||mesh.isInstancedMesh||mesh.morphTargetInfluences?.some(x=>x!==0))return null;
 const lo=Math.max(0,g.drawRange.start),end=Math.min(n,lo+g.drawRange.count),ranges=[];
 if(!Number.isSafeInteger(lo)||!Number.isSafeInteger(end)||end<lo||lo%3!==0||end%3!==0)return null;
 const groups=Array.isArray(mesh.material)?g.groups:[{start:0,count:n,materialIndex:0}],materials=Array.isArray(mesh.material)?mesh.material:[mesh.material];
 for(const q of groups){const s=Math.max(lo,q.start),e=Math.min(end,q.start+q.count);if(e<=s)continue;if(!Number.isSafeInteger(s)||!Number.isSafeInteger(e)||s%3!==0||e%3!==0)return null;const op=matOpacity(materials[q.materialIndex]);if(op>0)ranges.push({start:s,end:e,op});}
 return {mesh,g,p,ranges,triangles:ranges.reduce((v,x)=>v+(x.end-x.start)/3,0)};
}
function collect(node){
 const arr=[];let invalid=false;
 function visit(n){if(n.visible===false)return;if(n.isMesh){const x=localDrawRanges(n);if(x===null){invalid=true;return;}if(x.triangles)arr.push(x);}for(const c of n.children??[])visit(c);}
 visit(node);return invalid?null:arr;
}
export function staticCastStrength(key){return key.startsWith('settlement:')?.64:key==='stock:1'?.61:key.startsWith('stock:')?.50:0;}
/** Cacheable pure projection from visible actual rigid mesh geometry, no
 * assumptions about stock cell size or asset model silhouette. */
export function projectStaticCast(node,row){
 if(!node||!row||!staticCastStrength(row.key))return reject('not qualifying static');
 // Source count is an independent render receipt. Refuse oversized candidates
 // before touching buffers; actual decoded geometry is checked again below.
 if(!Number.isSafeInteger(row.triangles)||row.triangles<=0||row.triangles>MAX_TRI)return reject('source triangle cap');
 node.updateWorldMatrix(true,true);
 const meshes=collect(node);
 if(!meshes?.length)return reject('unsupported static topology');
 let triangles=0,verts=0;
 for(const m of meshes){triangles+=m.triangles;verts+=m.p.count;}
 if(triangles<=0||triangles>MAX_TRI||verts>MAX_VERT||triangles!==row.triangles)return reject('actual scene/source triangle closure or cap',{sourceTriangles:row.triangles,triangles,verts});
 let mnX=Infinity,mnZ=Infinity,mxX=-Infinity,mxZ=-Infinity,maxHeight=0,cutoutTriangles=0;
 for(const m of meshes){const {p,mesh}=m,mat=mesh.matrixWorld.elements; if(!mat.every(finite))return reject('nonfinite matrix');
  const pp=new Float64Array(p.count*2);
  for(let i=0;i<p.count;i++){let x=p.getX(i),y=p.getY(i),z=p.getZ(i);
   // Physical world matrices are the exact ones applied to actual scene.
   const X=mat[0]*x+mat[4]*y+mat[8]*z+mat[12],Y=mat[1]*x+mat[5]*y+mat[9]*z+mat[13],Z=mat[2]*x+mat[6]*y+mat[10]*z+mat[14];
   if(!finite(Y)||!valid(X,Z)||Y>12||Y<-2)return reject('out of bounded ground-reference height');
   const h=Math.max(0,Y),a=X-SUN[0]*h/SUN[1],b=Z-SUN[2]*h/SUN[1];pp[i*2]=a;pp[i*2+1]=b;mnX=Math.min(mnX,a);mnZ=Math.min(mnZ,b);mxX=Math.max(mxX,a);mxZ=Math.max(mxZ,b);maxHeight=Math.max(maxHeight,h);
  }
  m.pp=pp;
 }
 const x0=(Math.floor(mnX/STEP)-PAD)*STEP,z0=(Math.floor(mnZ/STEP)-PAD)*STEP;
 const w=Math.ceil((mxX-x0)/STEP)+PAD,h=Math.ceil((mxZ-z0)/STEP)+PAD;
 if(!Number.isSafeInteger(w)||!Number.isSafeInteger(h)||w<=0||h<=0||w>MAX_SIDE||h>MAX_SIDE)return reject('local raster bounds cap',{w,h});
 const raw=new Float32Array(w*h);let tests=0,projected=0;
 for(const m of meshes){const {g,p,pp,ranges}=m,index=g.index;
  for(const {start,end,op} of ranges){if(op<.99)cutoutTriangles+=(end-start)/3;
   for(let i=start;i<end;i+=3){
    const a=index?index.getX(i):i,b=index?index.getX(i+1):i+1,c=index?index.getX(i+2):i+2;
    if(![a,b,c].every(v=>Number.isSafeInteger(v)&&v>=0&&v<p.count))return reject('source index bounds');
    const ax=pp[a*2],az=pp[a*2+1],bx=pp[b*2],bz=pp[b*2+1],cx=pp[c*2],cz=pp[c*2+1],area=edge(ax,az,bx,bz,cx,cz);
    if(Math.abs(area)<1e-10)continue;projected++;
    const minX=Math.max(0,Math.ceil((Math.min(ax,bx,cx)-x0)/STEP-.5)),maxX=Math.min(w-1,Math.floor((Math.max(ax,bx,cx)-x0)/STEP-.5));
    const minZ=Math.max(0,Math.ceil((Math.min(az,bz,cz)-z0)/STEP-.5)),maxZ=Math.min(h-1,Math.floor((Math.max(az,bz,cz)-z0)/STEP-.5));
    const work=Math.max(0,maxX-minX+1)*Math.max(0,maxZ-minZ+1);if(tests+work>MAX_TESTS)return reject('local raster pixel-test cap',{triangles,tests});tests+=work;
    const side=area<0?-1:1;
    for(let j=minZ;j<=maxZ;j++){const z=z0+(j+.5)*STEP;for(let k=minX;k<=maxX;k++){const x=x0+(k+.5)*STEP;
     if(side*edge(ax,az,bx,bz,x,z)>=-1e-8&&side*edge(bx,bz,cx,cz,x,z)>=-1e-8&&side*edge(cx,cz,ax,az,x,z)>=-1e-8){const q=j*w+k;if(raw[q]<op)raw[q]=op;}
    }}
   }
  }
 }
 let filled=0;for(const v of raw)if(v>0)filled++;if(!filled)return reject('no physical projected samples');
 // Two symmetric inexpensive 3-tap blurs give a local ~.44m penumbra.
 const blurred=blurPair(blurPair(raw,w,h),w,h);
 return {ok:true,id:row.id,sourceSha:row.assetSha,triangles,actualSourceVertices:verts,actualProjectedNondegenerateTriangles:projected,actualCutoutOrTranslucentTriangles:cutoutTriangles,actualRasterPixelTests:tests,actualRasterCoverageSamples:filled,actualMeshCount:meshes.length,actualRasterBytes:blurred.byteLength,step:STEP,x0,z0,w,h,bounds:[x0,z0,x0+w*STEP,z0+h*STEP],actualMaxCasterHeight:maxHeight,actualSunOffset:SUN.slice(),strength:staticCastStrength(row.key),samples:blurred};
}
export function sampleStaticCast(x,z,p){
 if(!p?.ok||!valid(x,z))return 0;
 const u=(x-p.x0)/p.step-.5,v=(z-p.z0)/p.step-.5,i=Math.floor(u),j=Math.floor(v),du=u-i,dv=v-j;
 const get=(a,b)=>a>=0&&a<p.w&&b>=0&&b<p.h?p.samples[b*p.w+a]:0;
 return p.strength*((1-dv)*((1-du)*get(i,j)+du*get(i+1,j))+dv*((1-du)*get(i,j+1)+du*get(i+1,j+1)));
}
export const r55CastLimits=Object.freeze({maxTriangles:MAX_TRI,maxVertices:MAX_VERT,maxSide:MAX_SIDE,maxPixelTests:MAX_TESTS,step:STEP,penumbraBlurPasses:2});
