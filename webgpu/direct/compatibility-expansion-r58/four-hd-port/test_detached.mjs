import assert from 'node:assert/strict';
import fs from 'node:fs/promises';
import path from 'node:path';
import {webcrypto,createHash} from 'node:crypto';
import {loadFourGround,loadFourWall,presetForMode,disposeHDTextures} from './runtime/r58-four-hd-loader.mjs';
const base='/tmp/vc-r54-prep/hd-assets';
const src=JSON.parse(await fs.readFile(base+'/hd-source-manifest-r54.json','utf8'));
const rows=new Map(Object.values(src.profiles).flatMap(p=>p.pins).map(r=>[r.file,r]));
const bySha=new Map([...rows.values()].map(r=>[r.sha256,r]));
globalThis.location={origin:'https://local.invalid'};if(!globalThis.crypto)Object.defineProperty(globalThis,'crypto',{value:webcrypto});
const images=[],textures=[];let tamper='',wrongSize='',requests=[];
class Texture{constructor(image){this.image=image;this.disposed=0;textures.push(this)}dispose(){this.disposed++}}
const T={Texture,SRGBColorSpace:'sRGB',NoColorSpace:'linear',RepeatWrapping:'repeat',LinearFilter:'linear',LinearMipmapLinearFilter:'trilinear'};
globalThis.fetch=async(u,opts)=>{assert.equal(opts.cache,'no-store');assert.equal(opts.redirect,'error');const key=u.pathname.replace(/^\/assets\//,'');const r=rows.get(key);assert.ok(r);requests.push(key);const b=Buffer.from(await fs.readFile(base+'/'+r.local_file));if(r.role===tamper)b[0]^=1;return {ok:true,url:u.href,arrayBuffer:async()=>b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength)}};
globalThis.createImageBitmap=async blob=>{const b=Buffer.from(await blob.arrayBuffer()),r=bySha.get(createHash('sha256').update(b).digest('hex'));assert.ok(r);const image={width:r.role===wrongSize?16:r.width,height:r.height,closed:0,close(){this.closed++}};images.push(image);return image;};
const A='https://local.invalid/assets/';
const checks=[];
for(const mode of ['full-2k','mobile-balanced-2k-diffuse']){
 const p=presetForMode(mode);requests=[];
 const g=await loadFourGround(T,A,mode),w=await loadFourWall(T,A,mode);
 assert.equal(requests.length,7);
 assert.equal(g.proof.sourceTransferBytes+w.proof.sourceTransferBytes,src.profiles['ground:'+p].bytes+src.profiles['wall:'+p].bytes);
 assert.ok([...g.pins,...w.pins].every(r=>r.width===(r.role.endsWith('_diff')||p==='full'?2048:1024)));
 assert.ok([...g.textures,...w.textures].every(t=>t.anisotropy===4&&t.minFilter==='trilinear'));
 disposeHDTextures([...g.textures,...w.textures]);
 assert.ok([...g.textures,...w.textures].every(t=>t.disposed===1&&t.image.closed===1));
 checks.push(mode+' exact seven real files, byte totals, mocked dimensions/sampling/disposal');
}
const b=await Promise.all([loadFourGround(T,A,'mobile-balanced-2k-diffuse'),loadFourWall(T,A,'mobile-balanced-2k-diffuse')]);const f=await Promise.all([loadFourGround(T,A,'full-2k'),loadFourWall(T,A,'full-2k')]);
assert.deepEqual(b.flatMap(x=>x.pins.filter(r=>r.role.endsWith('_diff')).map(r=>r.sha256)),f.flatMap(x=>x.pins.filter(r=>r.role.endsWith('_diff')).map(r=>r.sha256)));checks.push('diffuse exact same bytes in both modes');disposeHDTextures([...b,...f].flatMap(x=>x.textures));
await assert.rejects(()=>loadFourGround(T,A,undefined));await assert.rejects(()=>loadFourWall(T,A,'balanced'));await assert.rejects(()=>loadFourWall(T,'https://external.invalid/','full-2k'));checks.push('unknown, implicit and external source modes reject');
tamper='fort_wall_arm';let n=textures.length;await assert.rejects(()=>loadFourWall(T,A,'full-2k'));assert.ok(textures.slice(n).every(t=>t.disposed===1&&t.image.closed===1));tamper='';checks.push('tainted actual bytes hold, no fallback, partial disposal');
wrongSize='meadow_normal';n=images.length;await assert.rejects(()=>loadFourGround(T,A,'mobile-balanced-2k-diffuse'));assert.ok(images.slice(n).every(i=>i.closed===1));checks.push('wrong mocked decoded size holds; no fallback');
await fs.writeFile(new URL('./detached-result.json',import.meta.url),JSON.stringify({pass:true,checks,scope:'Actual files SHA verified; fake browser decode/Texture only. No rendering, capture, export, deployment or phone claim.'},null,2)+'\n');console.log(checks)
