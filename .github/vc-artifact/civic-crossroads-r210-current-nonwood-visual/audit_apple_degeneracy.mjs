/** Actual CPU meshopt and KTX2 decode from exact pinned r188 package, no engine or image render. */
import fs from 'node:fs';import path from 'node:path';import {createHash} from 'node:crypto';import {createRequire} from 'node:module';
import {MeshoptDecoder} from '../recovery-r184-tevy-cc0-actual-source/decoders/meshopt_decoder.module.js';
const base=path.resolve(path.dirname(new URL(import.meta.url).pathname),'../recovery-r188-tevy-current-stock-assets-source'),H=b=>createHash('sha256').update(b).digest('hex'),require=createRequire(import.meta.url);
const acq=JSON.parse(fs.readFileSync(path.join(base,'acquisition-receipt.json'))),dec=JSON.parse(fs.readFileSync(path.join(base,'decoder-receipt.json')));
function ck(x,msg){if(!x)throw Error(msg)}
ck(acq.total_actual_bytes<=3000000&&acq.license==='CC0-1.0','scope');
for(const v of dec.rows){const b=fs.readFileSync(path.join(base,'../recovery-r184-tevy-cc0-actual-source/decoders',v.file));ck(b.length===v.bytes&&H(b)===v.sha256,'decoder identity')}
await MeshoptDecoder.ready;
const B=await require('../recovery-r184-tevy-cc0-actual-source/decoders/basis_transcoder.js')({wasmBinary:fs.readFileSync(path.join(base,'../recovery-r184-tevy-cc0-actual-source/decoders/basis_transcoder.wasm'))});B.initializeBasis();
const I=()=>[1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1],mul=(a,b)=>Array.from({length:16},(_,j)=>{const c=Math.floor(j/4),r=j%4;return a[r]*b[c*4]+a[4+r]*b[c*4+1]+a[8+r]*b[c*4+2]+a[12+r]*b[c*4+3]});
function transform(n){if(n.matrix)return n.matrix;const [x,y,z,w]=n.rotation??[0,0,0,1],[sx,sy,sz]=n.scale??[1,1,1],[tx,ty,tz]=n.translation??[0,0,0];return [(1-2*(y*y+z*z))*sx,2*(x*y+z*w)*sx,2*(x*z-y*w)*sx,0,2*(x*y-z*w)*sy,(1-2*(x*x+z*z))*sy,2*(y*z+x*w)*sy,0,2*(x*z+y*w)*sz,2*(y*z-x*w)*sz,(1-2*(x*x+y*y))*sz,0,tx,ty,tz,1]}
const point=(m,x,y,z)=>[m[0]*x+m[4]*y+m[8]*z+m[12],m[1]*x+m[5]*y+m[9]*z+m[13],m[2]*x+m[6]*y+m[10]*z+m[14]];
const rows=[];
for(const row of acq.rows.filter(r=>r.file==='apple-tree-lod2.glb')){
 const raw=fs.readFileSync(path.join(base,'assets',row.file));ck(raw.length===row.bytes&&H(raw)===row.sha256,'actual model byte identity');
 ck(raw.toString('ascii',0,4)==='glTF'&&raw.readUInt32LE(4)===2&&raw.readUInt32LE(8)===raw.length,'GLB header');
 const n=raw.readUInt32LE(12);ck(raw.readUInt32LE(16)===0x4e4f534a,'JSON chunk');const g=JSON.parse(raw.subarray(20,20+n).toString());const o=20+n;ck(raw.readUInt32LE(o+4)===0x004e4942,'BIN');const bin=raw.subarray(o+8,o+8+raw.readUInt32LE(o));
 ck(g.asset.copyright==='CC0 1.0, https://tevy.dev'&&g.asset.generator==='tevy.dev','actual embedded license');ck(g.buffers.every(x=>!x.uri)&&g.images.every(x=>!x.uri),'external resources forbidden');
 ck(g.extensionsRequired.every(x=>['EXT_meshopt_compression','KHR_mesh_quantization','KHR_texture_basisu'].includes(x)),'unsupported required extension');
 const images=[];
 for(const im of g.images){
  ck(im.mimeType==='image/ktx2','KTX2 expected');const v=g.bufferViews[im.bufferView];ck(v.buffer===0,'embedded KTX2 buffer');const bytes=bin.subarray(v.byteOffset??0,(v.byteOffset??0)+v.byteLength);const k=new B.KTX2File(new Uint8Array(bytes));
  try{ck(k.isValid()&&k.getFaces()===1&&k.getLayers()<=1&&k.startTranscoding(),'valid KTX2 basis');const f=13,width=k.getWidth(),height=k.getHeight();ck(width>0&&height>0&&width<=2048&&height<=2048,'bounded decoded texture');
    const size=k.getImageTranscodedSizeInBytes(0,0,0,f);ck(size===width*height*4,'RGBA32 count');const pixels=new Uint8Array(size);ck(k.transcodeImage(pixels,0,0,0,f,0,-1,-1),'actual transcode success');
    let variance=false;for(let i=4;i<pixels.length;i+=4){if(pixels[i]!==pixels[0]||pixels[i+1]!==pixels[1]||pixels[i+2]!==pixels[2]){variance=true;break}}
    let alpha0=0,alphaOpaque=0,alphaThreshold=0;for(let i=3;i<pixels.length;i+=4){alpha0+=pixels[i]===0;alphaOpaque+=pixels[i]===255;alphaThreshold+=pixels[i]>=128;}images.push({alpha0,alphaOpaque,alphaThreshold,pixelCount:width*height,width,height,levels:k.getLevels(),transfer:k.getDFDTransferFunc(),actual_ktx2_sha:H(bytes),actual_decoded_rgba_sha:H(pixels),rgb_variation:variance});
  }finally{k.close();k.delete()}
 }
 const views=g.bufferViews.map((v,i)=>{const ext=v.extensions?.EXT_meshopt_compression;
  if(!ext){ck(v.buffer===0,'noncompressed missing buffer '+i);return bin.subarray(v.byteOffset??0,(v.byteOffset??0)+v.byteLength)}
  const src=bin.subarray(ext.byteOffset??0,(ext.byteOffset??0)+ext.byteLength);ck(ext.buffer===0&&src.length===ext.byteLength,'meshopt buffer');
  const dst=new Uint8Array(ext.count*ext.byteStride);MeshoptDecoder.decodeGltfBuffer(dst,ext.count,ext.byteStride,src,ext.mode,ext.filter??'NONE');return dst;
 });
 function aget(i){
  const a=g.accessors[i],v=g.bufferViews[a.bufferView],data=views[a.bufferView];ck(!a.sparse,'sparse');const n={SCALAR:1,VEC2:2,VEC3:3,VEC4:4}[a.type],size={5120:1,5121:1,5122:2,5123:2,5125:4,5126:4}[a.componentType],stride=v.byteStride??n*size;
  const D=new DataView(data.buffer,data.byteOffset,data.byteLength),offset=a.byteOffset??0,read=(p)=>{let z;switch(a.componentType){case 5120:z=D.getInt8(p);return a.normalized?Math.max(z/127,-1):z;case 5121:z=D.getUint8(p);return a.normalized?z/255:z;case 5122:z=D.getInt16(p,true);return a.normalized?Math.max(z/32767,-1):z;case 5123:z=D.getUint16(p,true);return a.normalized?z/65535:z;case 5125:return D.getUint32(p,true);case 5126:return D.getFloat32(p,true);default:throw Error('component')}};
  return {count:a.count,n,get(j,k=0){return read(offset+j*stride+k*size)}};
 }
 const integer=Number.isSafeInteger;
 const materialRows=g.materials.map((m,i)=>{const p=m.pbrMetallicRoughness??{},texs=[p.baseColorTexture,m.normalTexture,p.metallicRoughnessTexture,m.occlusionTexture].filter(Boolean);for(const t of texs){const src=g.textures[t.index].extensions?.KHR_texture_basisu?.source;ck(integer(src)&&src>=0&&src<images.length,'material texture source')}
  return {name:m.name,alphaMode:m.alphaMode??"OPAQUE",alphaCutoff:m.alphaCutoff??null,doubleSided:m.doubleSided??false,baseColorImage:p.baseColorTexture?g.textures[p.baseColorTexture.index].extensions?.KHR_texture_basisu?.source:null,basecolor:!!p.baseColorTexture,normal:!!m.normalTexture,metallicRoughness:!!p.metallicRoughnessTexture,occlusion:!!m.occlusionTexture};
 });
 let tris=0,verts=0,deg=0,exactZero=0,minNonzero=Infinity,parts=[],lo=[Infinity,Infinity,Infinity],hi=[-Infinity,-Infinity,-Infinity],nodes=0;
 const seen=new Set();
 function walk(i,M){ck(!seen.has(i),'node tree duplicate');seen.add(i);const n=g.nodes[i];M=mul(M,transform(n));
  if(n.mesh!==undefined){nodes++;for(const p of g.meshes[n.mesh].primitives){let localDeg=0,localZero=0,localMin=Infinity;ck(p.mode===4&&p.attributes.POSITION!==undefined&&p.attributes.NORMAL!==undefined,'tri mesh');const v=aget(p.attributes.POSITION),norm=aget(p.attributes.NORMAL),idx=p.indices===undefined?null:aget(p.indices);ck(v.count===norm.count,'normals');const N=idx?.count??v.count;ck(N%3===0,'indices');tris+=N/3;verts+=v.count;
   const world=[];for(let j=0;j<v.count;j++){const q=point(M,v.get(j,0),v.get(j,1),v.get(j,2));ck(q.every(Number.isFinite),'finite actual decoded position');world.push(q);for(let k=0;k<3;k++){lo[k]=Math.min(lo[k],q[k]);hi[k]=Math.max(hi[k],q[k])}}
   for(let j=0;j<N;j+=3){const ids=[0,1,2].map(k=>idx?idx.get(j+k):j+k);ck(ids.every(k=>integer(k)&&k>=0&&k<v.count),'actual decoded index bounds');const [a,b,c]=ids.map(k=>world[k]),u=b.map((x,k)=>x-a[k]),w=c.map((x,k)=>x-a[k]);const cross=[u[1]*w[2]-u[2]*w[1],u[2]*w[0]-u[0]*w[2],u[0]*w[1]-u[1]*w[0]];const magnitude=Math.hypot(...cross);if(magnitude<1e-10){deg++;localDeg++;}if(magnitude===0){exactZero++;localZero++;}else{minNonzero=Math.min(minNonzero,magnitude);localMin=Math.min(localMin,magnitude);}}parts.push({node_index:i,node_name:n.name??null,material:g.materials[p.material]?.name,triangles:N/3,degenerate:localDeg,exact_zero:localZero,min_nonzero_cross:localMin});{}
  }}
  for(const c of n.children??[])walk(c,M);
 }
 for(const n of g.scenes[g.scene??0].nodes)walk(n,I());
 ck(tris===row.triangles,'actual decoded triangle count '+row.file+' '+tris+' != '+row.triangles);
 rows.push({...row,actual_decoded_triangles:tris,actual_decoded_vertices:verts,mesh_nodes:nodes,actual_degenerate_triangles:deg,actual_exact_zero_triangles:exactZero,actual_min_nonzero_cross:minNonzero,actual_parts:parts,actual_decoded_world_bounds:[lo,hi],actual_texture_count:images.length,actual_texture_rows:images,actual_material_rows:materialRows,required_extensions:g.extensionsRequired,embedded_cc0_notice:g.asset.copyright});
}
console.log(JSON.stringify({scope:'actual exact GLBs decoded geometry and all top-level KTX2 images via official pinned Three r188 CPU decoders; no renderer/gameplay admission',decoder_receipt_sha:H(fs.readFileSync(path.join(base,'decoder-receipt.json'))),acquisition_receipt_sha:H(fs.readFileSync(path.join(base,'acquisition-receipt.json'))),actual_total_source_bytes:acq.total_actual_bytes,actual_rows:rows,webgpu_hardware_transcode_unverified:true,actual_visual_admission:false},null,2))
