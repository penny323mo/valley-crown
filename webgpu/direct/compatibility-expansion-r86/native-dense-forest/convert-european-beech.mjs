// Source asset rewrite only. No render, engine export, download or fake map.
// Standard glTF conversion of existing exact CC0 Tevy Meshopt/KTX2 asset.
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import zlib from 'node:zlib';
import assert from 'node:assert/strict';
import {createRequire} from 'node:module';
const require=createRequire(import.meta.url);
const source=process.argv[2]??'/workspace/scratch/539b1a9434de/vc-r74-four-native-product-private-stage/assets';
const dest=process.argv[3]??'art/native-r76-title';
fs.mkdirSync(dest,{recursive:true});
const sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const pins={
 'woodland/european-beech-lod2.glb':'f52e44fc1de7bcd31c1eb6a2cdcd509e5fae18d7ab2162f89d1bdbe17eac5f00',
 'woodland/european-beech.metadata.json':'169703434cb2784e44de5a85b1476db350e038ba29cb8346a97fb33d905a9227',
 'tevy-decoders/meshopt_decoder.module.js':'09052bd8176290a56cc8fadae456c8a42b62d4d686f3d470aa78b368cf986e47',
 'tevy-decoders/basis_transcoder.js':'8478b5b6d6b74e7d3082b89f6417321d8d1dc0307f2b30d4484bb11b441696a1',
 'tevy-decoders/basis_transcoder.wasm':'6cf17dc889352c42e9acf8897107978d127005fe3386c36a0e3845e27967630a',
 'tevy-decoders/LICENSE':'8b378ebe60e2fe500158cb0ac71cb5e8b7d92953c2abcc63a0eb90499653b5bc'
};
const inputs={};
for(const [f,h] of Object.entries(pins)){
 const bytes=fs.readFileSync(path.join(source,f));assert.equal(sha(bytes),h,f);inputs[f]={sha256:h,bytes:bytes.length};
}
const sourceBytes=fs.readFileSync(path.join(source,'woodland/european-beech-lod2.glb'));
assert.equal(sourceBytes.readUInt32LE(0),0x46546c67);assert.equal(sourceBytes.readUInt32LE(4),2);assert.equal(sourceBytes.readUInt32LE(8),sourceBytes.length);
const jsonSize=sourceBytes.readUInt32LE(12);assert.equal(sourceBytes.readUInt32LE(16),0x4e4f534a);
const g=JSON.parse(sourceBytes.subarray(20,20+jsonSize));const binStart=20+jsonSize;
assert.equal(sourceBytes.readUInt32LE(binStart+4),0x004e4942);
const sourceBin=sourceBytes.subarray(binStart+8,binStart+8+sourceBytes.readUInt32LE(binStart));
const inputNodes=structuredClone(g.nodes),inputMeshes=structuredClone(g.meshes),inputMaterials=structuredClone(g.materials),inputScenes=structuredClone(g.scenes);
const decoderSource=fs.readFileSync(path.join(source,'tevy-decoders/meshopt_decoder.module.js'));
const {MeshoptDecoder}=await import('data:text/javascript;base64,'+decoderSource.toString('base64'));
await MeshoptDecoder.ready;
const basisFactory=require(path.resolve(source,'tevy-decoders/basis_transcoder.js'));
const basis=await basisFactory({wasmBinary:fs.readFileSync(path.join(source,'tevy-decoders/basis_transcoder.wasm'))});
basis.initializeBasis();
const decoded=[];
let compressedViews=0;
for(const [i,v] of g.bufferViews.entries()){
 const ext=v.extensions?.EXT_meshopt_compression;
 if(ext){
  assert.equal(ext.buffer,0);
  const output=new Uint8Array(ext.count*ext.byteStride);
  MeshoptDecoder.decodeGltfBuffer(output,ext.count,ext.byteStride,sourceBin.subarray(ext.byteOffset??0,(ext.byteOffset??0)+ext.byteLength),ext.mode,ext.filter??'NONE');
  assert.equal(output.byteLength,v.byteLength,'decoded view '+i);
  decoded.push(Buffer.from(output));delete v.extensions.EXT_meshopt_compression;if(!Object.keys(v.extensions).length)delete v.extensions;
  compressedViews++;
 }else{
  assert.equal(v.buffer,0);const offset=v.byteOffset??0;assert(offset+v.byteLength<=sourceBin.length);
  decoded.push(Buffer.from(sourceBin.subarray(offset,offset+v.byteLength)));
 }
}
function crc32(b){let c=0xffffffff;for(const x of b){c^=x;for(let i=0;i<8;i++)c=(c>>>1)^((c&1)?0xedb88320:0);}return (c^0xffffffff)>>>0;}
function chunk(type,data){
 const t=Buffer.from(type);const n=Buffer.alloc(4);n.writeUInt32BE(data.length);
 const payload=Buffer.concat([t,data]);const crc=Buffer.alloc(4);crc.writeUInt32BE(crc32(payload));return Buffer.concat([n,payload,crc]);
}
function encodePNG(w,h,rgba){
 assert.equal(rgba.length,w*h*4);
 const hrd=Buffer.alloc(13);hrd.writeUInt32BE(w,0);hrd.writeUInt32BE(h,4);hrd[8]=8;hrd[9]=6;
 const stride=w*4+1,scan=Buffer.alloc(stride*h);for(let y=0;y<h;y++)Buffer.from(rgba.buffer,rgba.byteOffset+y*w*4,w*4).copy(scan,y*stride+1);
 return Buffer.concat([Buffer.from([137,80,78,71,13,10,26,10]),chunk('IHDR',hrd),chunk('IDAT',zlib.deflateSync(scan,{level:9})),chunk('IEND',Buffer.alloc(0))]);
}
const imageProof=[];
for(const img of g.images){
 assert.equal(img.mimeType,'image/ktx2');
 const k=new basis.KTX2File(new Uint8Array(decoded[img.bufferView]));
 assert(k.isValid());const w=k.getWidth(),h=k.getHeight();assert(w>0&&h>0&&w<=4096&&h<=4096);assert.equal(k.getFaces(),1);assert(k.getLayers()<=1);
 assert(k.startTranscoding());const size=k.getImageTranscodedSizeInBytes(0,0,0,13),rgba=new Uint8Array(size);
 assert.equal(size,w*h*4);assert(k.transcodeImage(rgba,0,0,0,13,0,-1,-1));
 k.close();k.delete();
 const png=encodePNG(w,h,rgba);decoded[img.bufferView]=png;img.mimeType='image/png';
 imageProof.push({name:img.name,width:w,height:h,decodedRgbaSha256:sha(rgba),pngSha256:sha(png),pngBytes:png.length});
}
for(const t of g.textures){
 assert(t.extensions?.KHR_texture_basisu);t.source=t.extensions.KHR_texture_basisu.source;delete t.extensions.KHR_texture_basisu;if(!Object.keys(t.extensions).length)delete t.extensions;
}
const quantized=[];
for(const [i,a] of g.accessors.entries()){
 const role=g.meshes.flatMap(x=>x.primitives).flatMap(x=>Object.entries(x.attributes)).find(x=>x[1]===i)?.[0];
 if(!['POSITION','NORMAL'].includes(role))continue;
 assert(a.normalized&&a.type==='VEC3'&&[5120,5122].includes(a.componentType));
 const oldview=g.bufferViews[a.bufferView],data=decoded[a.bufferView],bytes=a.componentType===5122?2:1,stride=oldview.byteStride??bytes*3;
 const output=Buffer.alloc(a.count*3*4);const min=[Infinity,Infinity,Infinity],max=[-Infinity,-Infinity,-Infinity];
 for(let j=0;j<a.count;j++)for(let k=0;k<3;k++){
  const at=(a.byteOffset??0)+j*stride+k*bytes;
  const raw=bytes===2?data.readInt16LE(at):data.readInt8(at),f=Math.max(-1,raw/(bytes===2?32767:127)),actual=Math.fround(f);
  output.writeFloatLE(actual,(j*3+k)*4);min[k]=Math.min(min[k],actual);max[k]=Math.max(max[k],actual);
 }
 quantized.push({accessor:i,role,count:a.count,sourceType:a.componentType,floatSha256:sha(output),min,max});
 a.bufferView=g.bufferViews.length;a.byteOffset=0;a.componentType=5126;delete a.normalized;
 if(a.min)a.min=min;if(a.max)a.max=max;
 g.bufferViews.push({buffer:0,byteLength:output.length,target:34962});decoded.push(output);
}
// Preserve authored topology, transform hierarchy, all original materials and
// roles, indices, color attributes and UVs. Only format representations changed.
assert.deepEqual(g.nodes,inputNodes);assert.deepEqual(g.meshes,inputMeshes);assert.deepEqual(g.materials,inputMaterials);assert.deepEqual(g.scenes,inputScenes);
const parts=[];let offset=0;
for(const [i,v] of g.bufferViews.entries()){
 const pad=(4-offset%4)%4;if(pad){parts.push(Buffer.alloc(pad));offset+=pad;}
 const bytes=decoded[i];v.buffer=0;v.byteOffset=offset;v.byteLength=bytes.length;parts.push(bytes);offset+=bytes.length;
}
const pad=(4-offset%4)%4;if(pad){parts.push(Buffer.alloc(pad));offset+=pad;}
const outputBin=Buffer.concat(parts);g.buffers=[{byteLength:outputBin.length}];
for(const name of ['extensionsUsed','extensionsRequired']){
 const remaining=(g[name]??[]).filter(x=>!['EXT_meshopt_compression','KHR_mesh_quantization','KHR_texture_basisu'].includes(x));
 if(name==="extensionsRequired") {assert.equal(remaining.length,0);delete g[name];} else {assert.deepEqual(remaining,["KHR_materials_specular"]);g[name]=remaining;}
}
const rawJson=Buffer.from(JSON.stringify(g));const jsonPad=(4-rawJson.length%4)%4,json=Buffer.concat([rawJson,Buffer.alloc(jsonPad,32)]);
const head=Buffer.alloc(20);head.writeUInt32LE(0x46546c67);head.writeUInt32LE(2,4);head.writeUInt32LE(20+json.length+8+outputBin.length,8);head.writeUInt32LE(json.length,12);head.writeUInt32LE(0x4e4f534a,16);
const binHead=Buffer.alloc(8);binHead.writeUInt32LE(outputBin.length);binHead.writeUInt32LE(0x004e4942,4);
const final=Buffer.concat([head,json,binHead,outputBin]);
const triangles=g.meshes.flatMap(x=>x.primitives).reduce((n,p)=>n+g.accessors[p.indices].count/3,0);
assert.equal(triangles,5708);assert.equal(g.meshes.length,3);
const output='tevy-european-beech-lod2-standard.glb';
fs.writeFileSync(path.join(dest,output),final);
fs.copyFileSync(path.join(source,'woodland/european-beech.metadata.json'),path.join(dest,'european-beech-CC0.json'));
const receipt={schema:'vc-r86-authentic-woodland-asset-conversion/1',inputs,sourceTriangles:triangles,sourceMeshCount:g.meshes.length,sourceNodeCount:g.nodes.length,compressedViewsDecoded:compressedViews,normalizedPositionNormalAccessorsConverted:quantized,textureTopMipDecode:imageProof,noGeometryOrTopologyGeneration:true,nodeMeshMaterialSceneArraysUnchanged:true,noUpscaling:true,standardGlbNoRequiredExtensions:true,output:{file:output,sha256:sha(final),bytes:final.length},browser:false,gameRuntime:false,gameExport:false};
fs.writeFileSync(path.join(dest,'european-beech-CONVERSION-RECEIPT.json'),JSON.stringify(receipt,null,2)+'\n');
console.log(JSON.stringify({triangles,meshes:g.meshes.length,images:imageProof.length,bytes:final.length,sha256:sha(final)}));
