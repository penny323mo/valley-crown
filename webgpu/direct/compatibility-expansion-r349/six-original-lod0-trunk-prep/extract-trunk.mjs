// Extract exact source authored LOD0 trunk only, no procedural geometry or
// textures. Existing verified original CC0 bark map objects are reused later.
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import assert from 'node:assert/strict';
import {fileURLToPath} from 'node:url';
const here=path.dirname(fileURLToPath(import.meta.url));
const home=path.dirname(here);
const input=path.join(home,'vc-r107-official-tree-sources','european-beech-v1-lod0.glb');
const decoderPath=path.join(home,'vc-r74-four-native-product-private-stage/assets/tevy-decoders/meshopt_decoder.module.js');
const sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const source=fs.readFileSync(input),decoderBytes=fs.readFileSync(decoderPath);
assert.equal(source.length,3477372);assert.equal(sha(source),'f0dc876f2eaebc9ee71777e3f459f9e0d4e5b70996e402db4b435d99d09fc526');
assert.equal(sha(decoderBytes),'09052bd8176290a56cc8fadae456c8a42b62d4d686f3d470aa78b368cf986e47');
assert.equal(source.readUInt32LE(0),0x46546c67);assert.equal(source.readUInt32LE(4),2);assert.equal(source.readUInt32LE(8),source.length);
const jsonLen=source.readUInt32LE(12);assert.equal(source.readUInt32LE(16),0x4e4f534a);
const g=JSON.parse(source.subarray(20,20+jsonLen));const binStart=20+jsonLen;
assert.equal(source.readUInt32LE(binStart+4),0x004e4942);
const bin=source.subarray(binStart+8,binStart+8+source.readUInt32LE(binStart));
const node=g.nodes.find(n=>n.name==='trunk');assert(node);
const mesh=g.meshes[node.mesh];assert.equal(mesh.primitives.length,1);
const prim=mesh.primitives[0];assert.equal(prim.mode,4);assert.equal(g.materials[prim.material].name,'beech_bark');
assert.equal(g.accessors[prim.indices].count,5988);assert.equal(g.accessors[prim.attributes.POSITION].count,1288);
const {MeshoptDecoder}=await import('data:text/javascript;base64,'+decoderBytes.toString('base64'));await MeshoptDecoder.ready;
const decoded=new Map();function view(i){
 if(decoded.has(i))return decoded.get(i);
 const v=g.bufferViews[i];const e=v.extensions?.EXT_meshopt_compression;let b;
 if(e){
  assert.equal(e.buffer,0);const dst=new Uint8Array(e.count*e.byteStride);
  MeshoptDecoder.decodeGltfBuffer(dst,e.count,e.byteStride,bin.subarray(e.byteOffset??0,(e.byteOffset??0)+e.byteLength),e.mode,e.filter??'NONE');
  assert.equal(dst.length,v.byteLength);b=Buffer.from(dst);
 } else {assert.equal(v.buffer,0);b=Buffer.from(bin.subarray(v.byteOffset??0,(v.byteOffset??0)+v.byteLength));}
 decoded.set(i,b);return b;
}
const outViews=[],outAccessors=[],parts=[],attributeProof=[];let size=0;
const dims={SCALAR:1,VEC2:2,VEC3:3,VEC4:4};
const bytes={5120:1,5121:1,5122:2,5123:2,5125:4,5126:4};
function align(){const n=(4-size%4)%4;if(n){parts.push(Buffer.alloc(n));size+=n;}}
function extract(role,index){
 const a=g.accessors[index],v=g.bufferViews[a.bufferView],data=view(a.bufferView);
 const width=dims[a.type],elem=bytes[a.componentType],stride=v.byteStride??width*elem,offset=a.byteOffset??0;
 assert(width&&elem&&offset+(a.count-1)*stride+width*elem<=data.length);
 // Exact accessor elements copied out of original interleaved view, preserving
 // indices, UV, COLOR and original custom WIND bytes (no new wind behavior).
 const raw=Buffer.alloc(a.count*width*elem);
 for(let q=0;q<a.count;q++)data.copy(raw,q*width*elem,offset+q*stride,offset+q*stride+width*elem);
 let copy=raw,type=a.componentType,norm=a.normalized??false,min,max;
 if(['POSITION','NORMAL'].includes(role)){
  assert(norm&&[5120,5122].includes(a.componentType));type=5126;norm=false;copy=Buffer.alloc(a.count*width*4);
  min=Array(width).fill(Infinity);max=Array(width).fill(-Infinity);
  for(let q=0;q<a.count;q++)for(let k=0;k<width;k++){
   const at=(q*width+k)*elem;const x=a.componentType===5122?raw.readInt16LE(at):raw.readInt8(at);
   const f=Math.fround(Math.max(-1,x/(a.componentType===5122?32767:127)));
   copy.writeFloatLE(f,(q*width+k)*4);min[k]=Math.min(min[k],f);max[k]=Math.max(max[k],f);
  }
 } else if(role==='INDICES') {
  assert.equal(a.componentType,5123);let largest=-1;let smallest=Infinity;
  for(let i=0;i<a.count;i++){const x=copy.readUInt16LE(i*2);largest=Math.max(largest,x);smallest=Math.min(smallest,x);}
  assert(largest<1288&&smallest>=0);
  min=[smallest];max=[largest];
 } else {assert(role==='COLOR_0'||role==='TEXCOORD_0'||role==='_WIND');}
 align();const outView={buffer:0,byteOffset:size,byteLength:copy.length,target:role==='INDICES'?34963:34962};
 // Vertex byte stride must be aligned to four bytes for core glTF.
 if(role==='COLOR_0'&&width*elem===3){
  const padded=Buffer.alloc(a.count*4);for(let i=0;i<a.count;i++)copy.copy(padded,i*4,i*3,i*3+3);
  copy=padded;outView.byteLength=copy.length;outView.byteStride=4;
 }
 const outAcc={bufferView:outViews.length,byteOffset:0,componentType:type,count:a.count,type:a.type};
 if(norm)outAcc.normalized=true;if(role==='POSITION'||role==='INDICES'){outAcc.min=min;outAcc.max=max;}
 outViews.push(outView);outAccessors.push(outAcc);parts.push(copy);size+=copy.length;
 attributeProof.push({role,source_accessor:index,count:a.count,source_component_type:a.componentType,source_normalized:a.normalized??false,source_element_sha256:sha(raw),output_view_sha256:sha(copy),output_component_type:type,output_normalized:norm,output_byte_stride:outView.byteStride??width*bytes[type],semantic_preservation:role==='POSITION'||role==='NORMAL'?'standard normalized signed decode to Float32':'exact source element bytes (COLOR padded for vertex stride only)',bounds:role==='POSITION'?[min,max]:null});
 return outAccessors.length-1;
}
const attrs={};for(const [role,i] of Object.entries(prim.attributes))attrs[role]=extract(role,i);
const indices=extract('INDICES',prim.indices);align();
const outBin=Buffer.concat(parts);
const result={
 asset:{version:'2.0',generator:'Exact CC0 Tevy European Beech v1 LOD0 authored trunk extraction, no generated geometry'},
 scene:0,scenes:[{nodes:[0]}],
 nodes:[{name:'R349AuthoredBeechTrunk',translation:node.translation,scale:node.scale,mesh:0}],
 meshes:[{name:'trunk_lod0_original',primitives:[{attributes:attrs,indices,mode:4,material:0}]}],
 // This explicit material has no duplicate baked texture or image.
 // Runtime binds the existing verified original LOD0 color/normal map pair.
 materials:[{name:'beech_bark',pbrMetallicRoughness:{baseColorFactor:[1,1,1,1],roughnessFactor:g.materials[prim.material].pbrMetallicRoughness.roughnessFactor,metallicFactor:0}}],
 accessors:outAccessors,bufferViews:outViews,buffers:[{byteLength:outBin.length}]
};
assert.equal(result.accessors[indices].count/3,1996);assert.equal(result.accessors[attrs.POSITION].count,1288);
const text=Buffer.from(JSON.stringify(result)),json=Buffer.concat([text,Buffer.alloc((4-text.length%4)%4,32)]);
const head=Buffer.alloc(20);head.writeUInt32LE(0x46546c67);head.writeUInt32LE(2,4);head.writeUInt32LE(20+json.length+8+outBin.length,8);head.writeUInt32LE(json.length,12);head.writeUInt32LE(0x4e4f534a,16);
const binHead=Buffer.alloc(8);binHead.writeUInt32LE(outBin.length);binHead.writeUInt32LE(0x004e4942,4);
const bytesOut=Buffer.concat([head,json,binHead,outBin]);assert(bytesOut.length<250000);
const output=path.join(here,'project/art/native-r96-forest/r349-authored-beech-lod0-trunk.glb');fs.writeFileSync(output,bytesOut);
const images={};for(const i of [0,1]){const im=g.images[g.textures[i].extensions.KHR_texture_basisu.source];images[im.name]={source_ktx2_sha256:sha(view(im.bufferView)),source_ktx2_bytes:view(im.bufferView).length};}
const receipt={schema:'vc-r349-exact-authored-beech-lod0-trunk-extraction/1',source:'Tevy European Beech v1 LOD0, CC0-1.0',source_page:'https://tevy.dev/models/european-beech/v1/lod0.glb',source_path:path.relative(home,input),original_source_sha256:sha(source),original_source_bytes:source.length,meshopt_decoder_sha256:sha(decoderBytes),source_node:node,source_material:g.materials[prim.material],source_images:images,output_node:result.nodes[0],source_and_output_vertices:1288,source_and_output_triangles:1996,source_and_output_indices:5988,attribute_proof:attributeProof,no_authored_geometry_generation:true,no_texture_bytes:true,retained_custom_wind_attribute_bytes_without_runtime_wind_claim:true,output_path:path.relative(here,output),output_sha256:sha(bytesOut),output_bytes:bytesOut.length,actual_game_import_runtime:false};
fs.writeFileSync(path.join(here,'extraction-receipt.json'),JSON.stringify(receipt,null,2)+'\n');
console.log(JSON.stringify({sha:sha(bytesOut),bytes:bytesOut.length,triangles:1996,source_sha:sha(source)}));
