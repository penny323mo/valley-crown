import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import zlib from "node:zlib";
import assert from "node:assert/strict";
import {createRequire} from "node:module";
const require=createRequire(import.meta.url);
const root=path.dirname(new URL(import.meta.url).pathname);
const base='/workspace/scratch/539b1a9434de/vc-r74-four-native-product-private-stage/assets/tevy-decoders';
const sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const glb=fs.readFileSync(path.join(root,'tevy-castle-keep-v2-lod0.glb'));assert.equal(sha(glb),'e28e3d31fd547cafc484e453d384f30554d82c55bd98535308b4c844ac8411e0');
assert.equal(glb.readUInt32LE(0),0x46546c67);assert.equal(glb.readUInt32LE(4),2);assert.equal(glb.readUInt32LE(8),glb.length);
const n=glb.readUInt32LE(12),g=JSON.parse(glb.subarray(20,20+n)),b=glb.subarray(28+n);
const js=path.join(base,'basis_transcoder.js'),wasm=fs.readFileSync(path.join(base,'basis_transcoder.wasm'));
assert.equal(sha(fs.readFileSync(js)),'8478b5b6d6b74e7d3082b89f6417321d8d1dc0307f2b30d4484bb11b441696a1');
assert.equal(sha(wasm),'6cf17dc889352c42e9acf8897107978d127005fe3386c36a0e3845e27967630a');
const basis=await require(js)({wasmBinary:wasm});basis.initializeBasis();
function crc32(b){let c=0xffffffff;for(const x of b){c^=x;for(let i=0;i<8;i++)c=(c>>>1)^((c&1)?0xedb88320:0);}return (c^0xffffffff)>>>0;}
function chunk(type,data){const t=Buffer.from(type),n=Buffer.alloc(4);n.writeUInt32BE(data.length);const payload=Buffer.concat([t,data]),c=Buffer.alloc(4);c.writeUInt32BE(crc32(payload));return Buffer.concat([n,payload,c]);}
function png(w,h,rgba){const hrd=Buffer.alloc(13);hrd.writeUInt32BE(w,0);hrd.writeUInt32BE(h,4);hrd[8]=8;hrd[9]=6;const stride=w*4+1,scan=Buffer.alloc(stride*h);for(let y=0;y<h;y++)Buffer.from(rgba.buffer,rgba.byteOffset+y*w*4,w*4).copy(scan,y*stride+1);return Buffer.concat([Buffer.from([137,80,78,71,13,10,26,10]),chunk('IHDR',hrd),chunk('IDAT',zlib.deflateSync(scan,{level:9})),chunk('IEND',Buffer.alloc(0))]);}
const mat=g.materials.find(m=>m.name==='lead');assert(mat);
const roles={diff:mat.pbrMetallicRoughness.baseColorTexture,normal:mat.normalTexture,arm:mat.pbrMetallicRoughness.metallicRoughnessTexture};
const rows=[];
const dest=path.join(root,'art/native-r95-lead');fs.mkdirSync(dest,{recursive:true});
for(const [role,q] of Object.entries(roles)){
 const ti=g.textures[q.index];const im=g.images[ti.extensions.KHR_texture_basisu.source];assert.equal(im.mimeType,'image/ktx2');
 const v=g.bufferViews[im.bufferView];const ktx=b.subarray(v.byteOffset??0,(v.byteOffset??0)+v.byteLength);
 const k=new basis.KTX2File(new Uint8Array(ktx));assert(k.isValid());assert.equal(k.getWidth(),256);assert.equal(k.getHeight(),256);assert(k.startTranscoding());
 const size=k.getImageTranscodedSizeInBytes(0,0,0,13),rgba=new Uint8Array(size);assert.equal(size,256*256*4);assert(k.transcodeImage(rgba,0,0,0,13,0,-1,-1));k.close();k.delete();
 const out=png(256,256,rgba),file='tevy-castle-lead-lod0-'+role+'-256.png.bin';fs.writeFileSync(path.join(dest,file),out);
 rows.push({role,file,sourceImageName:im.name,originalKtx2Bytes:ktx.length,originalKtx2Sha256:sha(ktx),decodedRGBAsha256:sha(rgba),pngSha256:sha(out),bytes:out.length,width:256,height:256,decoderOnly:true,noUpscaling:true});
}
fs.writeFileSync(path.join(root,'lead-extraction-receipt.json'),JSON.stringify({sourceGLBsha256:sha(glb),originalSource:'https://tevy.dev/models/castle-keep/v2/lod0.glb',license:'CC0-1.0',sourcePage:'https://tevy.dev/models/castle-keep',materialName:mat.name,decoderLicense:'MIT',rows},null,2)+'\n');
