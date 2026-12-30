// Detached unit fixture: actual local bytes SHA-checked, image decoding mocked.
// Not evidence of browser decoding or final runtime texture/visual admission.
import assert from 'node:assert/strict';import fs from 'node:fs/promises';import path from 'node:path';import {fileURLToPath} from 'node:url';import {webcrypto,createHash} from 'node:crypto';
import {hdPins,loadHDWallSet,loadHDGroundSet,disposeHDTextures,verifiedHDTexture} from './hd-material-sources-r54.mjs';
const root=path.dirname(fileURLToPath(import.meta.url));const m=JSON.parse(await fs.readFile(path.join(root,'hd-source-manifest-r54.json'),'utf8'));if(!globalThis.crypto)Object.defineProperty(globalThis,"crypto",{value:webcrypto});globalThis.location={origin:'https://local.invalid'};
const all=new Map(Object.values(m.profiles).flatMap(p=>p.pins).map(p=>[p.sha256,p]));
const seen=[];const images=[];let badDecode=null;let badBytes=null;
class Texture {constructor(image){this.image=image;this.disposed=0;seen.push(this);}dispose(){this.disposed++;}}
const T={Texture,SRGBColorSpace:'srgb',NoColorSpace:'linear',RepeatWrapping:'repeat',LinearFilter:'linear',LinearMipmapLinearFilter:'trilinear'};
globalThis.createImageBitmap=async blob=>{const b=Buffer.from(await blob.arrayBuffer()),sha=createHash('sha256').update(b).digest('hex'),r=all.get(sha);assert.ok(r);const image={width:r.role===badDecode?512:r.width,height:r.height,closed:0,close(){this.closed++;}};images.push(image);return image;};
const pinned=async (assetBase,row)=>{const p=all.get(row.sha256);assert.ok(p);let b=await fs.readFile(path.join(root,p.local_file));if(row.role===badBytes){b=Buffer.from(b);b[50]^=1;}return b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength);};
const args={T,assetBase:new URL('https://local.invalid/assets/'),pinned};let checks=[];const check=(name,f)=>{f();checks.push(name)};
for(const preset of ['balanced','full'])for(const [k,f,n] of [['wall',loadHDWallSet,3],['ground',loadHDGroundSet,4]]){
 const r=await f({...args,preset});check(k+':'+preset+': exact actual-file SHA + synthetic sizes',()=>{assert.equal(r.textures.length,n);assert.ok(r.pins.every((p,i)=>p.width===r.textures[i].image.width&&p.height===r.textures[i].image.height));});
 check(k+':'+preset+': sampler and color contract',()=>{assert.ok(r.textures.every((t,i)=>t.flipY===(k==='ground')&&t.colorSpace===(r.pins[i].color?'srgb':'linear')&&t.anisotropy===4&&t.minFilter==='trilinear'&&t.wrapS==='repeat'&&t.wrapT==='repeat'))});
 check(k+':'+preset+': exact byte total',()=>assert.equal(r.proof.sourceTransferBytes,m.profiles[k+':'+preset].bytes));disposeHDTextures(r.textures);
 check(k+':'+preset+': once disposal',()=>assert.ok(r.textures.every(t=>t.disposed===1&&t.image.closed===1)));
}
await assert.rejects(()=>loadHDWallSet({...args,preset:'not-known'}));checks.push('unsupported preset held');
await assert.rejects(()=>loadHDGroundSet({...args,assetBase:new URL('https://other.invalid/')}));checks.push('nonlocal origin rejected');
badBytes='fort_wall_arm';let n=seen.length;await assert.rejects(()=>loadHDWallSet({...args,preset:'balanced'}));check('tampered actual bytes: all successfully allocated maps disposed',()=>assert.ok(seen.slice(n).length===2&&seen.slice(n).every(t=>t.disposed===1&&t.image.closed===1)));badBytes=null;
badDecode='meadow_normal';n=seen.length;let g=images.length;await assert.rejects(()=>loadHDGroundSet({...args,preset:'balanced'}));check('wrong decoded size: all partial maps and bitmaps disposed',()=>assert.ok(seen.slice(n).length===3&&seen.slice(n).every(t=>t.disposed===1)&&images.slice(g).length===4&&images.slice(g).every(i=>i.closed===1)));
const result={pass:true,checks:checks.length,names:checks,scope:'actual source bytes read/SHA checked; mock ImageBitmap and THREE.Texture only. No browser decode, renderer capture, GPU or actual scene proof.'};await fs.writeFile(path.join(root,'detached-result.json'),JSON.stringify(result,null,2)+'\n');console.log(JSON.stringify(result));
