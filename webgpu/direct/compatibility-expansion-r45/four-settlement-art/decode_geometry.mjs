/** Detached actual geometry byte decode; strip image references for Node CPU only. */
import fs from 'node:fs';
import assert from 'node:assert/strict';
import crypto from 'node:crypto';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
export const KEEP_SHA='af65b1e616111561edc80ac7ec96bc38c48e0fddc0535020fef2692fca3d156d';
const SHA=b=>crypto.createHash('sha256').update(b).digest('hex');
export async function decode(base){
 const imp=x=>import(pathToFileURL(path.join(base,x)).href),T=await imp('vendor/three/build/three.module.js');
 const {GLTFLoader}=await imp('vendor/three/examples/jsm/loaders/GLTFLoader.js'),{MeshoptDecoder}=await imp('vendor/three/examples/jsm/libs/meshopt_decoder.module.js');
 const source=fs.readFileSync(path.join(base,'assets/tevy/timber-frame-house-lod1.glb'));assert.equal(SHA(source),KEEP_SHA);assert.equal(source.length,751972);
 assert.equal(source.readUInt32LE(0),0x46546c67);assert.equal(source.readUInt32LE(4),2);
 const n=source.readUInt32LE(12),at=20+n,x=JSON.parse(source.subarray(20,at));assert.equal(source.readUInt32LE(at+4),0x004e4942);
 // Retain byte-for-byte buffer and all accessor definitions, transforms,
 // quantization/compression. Images excluded only to permit detached Node
 // geometry decode; actual browser loader remains entirely unchanged.
 for(const m of x.materials){delete m.normalTexture;delete m.occlusionTexture;delete m.emissiveTexture;delete m.pbrMetallicRoughness.baseColorTexture;delete m.pbrMetallicRoughness.metallicRoughnessTexture;}
 delete x.images;delete x.textures;delete x.samplers;for(const k of ['extensionsUsed','extensionsRequired'])x[k]=x[k].filter(y=>y!=='KHR_texture_basisu');
 let js=Buffer.from(JSON.stringify(x));if(js.length%4)js=Buffer.concat([js,Buffer.alloc(4-js.length%4,0x20)]);
 const bin=source.subarray(at),head=Buffer.alloc(20);head.writeUInt32LE(0x46546c67);head.writeUInt32LE(2,4);head.writeUInt32LE(head.length+js.length+bin.length,8);head.writeUInt32LE(js.length,12);head.writeUInt32LE(0x4e4f534a,16);
 const glb=Buffer.concat([head,js,bin]);
 const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(glb.buffer.slice(glb.byteOffset,glb.byteOffset+glb.byteLength),'');
 const ref=[[-5.5,-.020293076873979743,-3.448720861413341],[7.596738338470459,10.419811248779297,4.1733434993754255]],scale=Math.min(2.2/(ref[1][0]-ref[0][0]),1.8/(ref[1][2]-ref[0][2]));
 const wrapper=new T.Group();wrapper.name='tevy:timber-frame-house:1';scene.scale.multiplyScalar(scale);scene.position.set(-scale*(ref[0][0]+ref[1][0])*.5,-scale*ref[0][1],-scale*(ref[0][2]+ref[1][2])*.5);wrapper.add(scene);wrapper.updateMatrixWorld(true);
 let triangles=0;wrapper.traverse(n=>{if(n.isMesh)triangles+=(n.geometry.index?.count??n.geometry.attributes.position.count)/3});assert.equal(triangles,10946);
 return {T,wrapper,triangles,sha:KEEP_SHA,sourceBytes:source.length,decodeScope:'exact pinned meshopt/quantized geometry buffer, image references stripped only for detached Node geometry decode'};
}
