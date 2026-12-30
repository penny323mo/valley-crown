import fs from 'node:fs';
import path from 'node:path';
import {createHash} from 'node:crypto';
import {fileURLToPath} from 'node:url';
export const DIR=path.dirname(fileURLToPath(import.meta.url));
const BASE=path.resolve(DIR,'../vc-r329-release-chunk-prep');
export const sha=b=>createHash('sha256').update(b).digest('hex');
const readPinned=(file,expected)=>{const b=fs.readFileSync(path.join(BASE,file));if(sha(b)!==expected)throw Error('exact R329 source held: '+file);return b;};
export const pins=Object.freeze({
 selector:'6bb65ece4f40d9d9291401fbe43b73edf70c3c3c09a86621718d31b3147a7e36',
 assembly:'cee23f3008285d9a5906ee7b78f2a18abebc58c3361dd9503e4c613132f7cdfb',
 boot:'305ba2a726040661390177ab624338598794415d3a17e78ffd775712b1e02bf7',
 adoption:'d1707910f0d41f047e601f5d935d992d2d304ae020be54e875e4c70f5f51b988'
});
export const selector=readPinned('latest-selector.source.mjs',pins.selector);
export const assembly=readPinned('chunk-assembly.source.mjs',pins.assembly);
export const nativeBoot=readPinned('candidate/runtime/native-only-boot.mjs',pins.boot);
export const adoption=JSON.parse(readPinned('optional-engine-adoption-patch.json',pins.adoption));
export const originalEngine=readPinned('candidate/frontier-r329-native-playable-private.js',adoption.exact_prior_engine_sha256);
export const optionalEngine=readPinned('candidate/optional-adoption-engine.js',adoption.candidate_engine_sha256);
const enc=x=>Buffer.from(JSON.stringify(x,null,2)+'\n','utf8');
export function makeFixture(){
 // Original deliberately tiny synthetic bytes; never Godot PCK assets.
 const A=Buffer.from('VC SYNTHETIC A: ordinary cache fixture only.','utf8');
 const B=Buffer.from('VC SYNTHETIC B: replacement payload; not an RTS game.','utf8');
 const fixture={};
 for(const [id,bytes] of Object.entries({A,B})){
  const version='SYNTHETIC '+id,releaseNumber=id==='A'?900001:900002,packSha=sha(bytes);
  const chunkPath='packs/sha256/'+packSha+'.bin';
  const manifest={schema:'vc-synthetic-cache-witness/1',private:true,public:false,version,pack:{sha256:packSha,bytes:bytes.length},pack_chunks:{schema:'vc-native-pck-chunks/1',chunk_bytes:64*1024*1024,whole_sha256:packSha,whole_bytes:bytes.length,chunk_path_prefix:'packs/sha256/',chunks:[{index:0,offset:0,bytes:bytes.length,sha256:packSha,path:chunkPath}]}};
  const raw=enc(manifest),manifestSha=sha(raw),releasePath='releases/'+manifestSha+'/',entry='frontier-four-r'+releaseNumber+'-native-playable-private.html';
  const pointer={schema:'vc-private-native-latest/1',private:true,public:false,version,manifest_sha256:manifestSha,manifest_bytes:raw.length,pack_sha256:packSha,release_path:releasePath,entry};
  fixture[id]={id,bytes,manifest,manifestRaw:raw,pointer,pointerRaw:enc(pointer),chunkPath,releasePath,entry};
 }
 return fixture;
}
export const fixture=makeFixture();
function put(base,rel,bytes){const loc=path.join(base,rel);if(!loc.startsWith(base+path.sep))throw Error('path held');fs.mkdirSync(path.dirname(loc),{recursive:true});fs.writeFileSync(loc,bytes,{flag:'wx'});}
export function materialize(base){
 base=path.resolve(base);
 if(fs.existsSync(base))throw Error('fixture path exists; use fresh scratch directory');
 fs.mkdirSync(base,{recursive:true});fs.mkdirSync(path.join(base,'control'));fs.mkdirSync(path.join(base,'site'));
 const site=path.join(base,'site');
 const sri=b=>'sha256-'+createHash('sha256').update(b).digest('base64');
 put(site,'latest.mjs',selector);
 put(site,'index.html',Buffer.from('<!doctype html><meta charset="utf-8"><title>VC SYNTHETIC — NOT GAMEPLAY</title><p id="latest-status">Synthetic pointer verification (not gameplay)</p><script type="module" src="latest.mjs" integrity="'+sri(selector)+'" crossorigin="anonymous"></script>'));
 for(const f of Object.values(fixture)){
  put(site,f.chunkPath,f.bytes);
  put(site,f.releasePath+'native-only-manifest.json',f.manifestRaw);
  // Deliberate synthetic entry: exact real chunk assembly functions are embedded
  // verbatim; there is NO Godot, no engine preload, no real game screenshot.
  const boot=`const root=new URL('../',import.meta.url);
const sha=async b=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),v=>v.toString(16).padStart(2,'0')).join('');
const ck=(ok,m)=>{if(!ok)throw Error('SYNTHETIC HOLD: '+m);};
`+assembly.toString('utf8')+`
const MANIFEST_SHA=${JSON.stringify(f.pointer.manifest_sha256)},MANIFEST_BYTES=${f.pointer.manifest_bytes};
const node=document.getElementById('synthetic-status');
try{
 ck(globalThis.isSecureContext&&crypto?.subtle&&!navigator.serviceWorker?.controller,'secure/non-SW');
 const u=new URL('native-only-manifest.json',root);
 const r=await fetch(u,{cache:'no-store',credentials:'same-origin',redirect:'error'});
 ck(r.status===200&&r.url===u.href,'HTTP manifest');
 const raw=await r.arrayBuffer();
 ck(raw.byteLength===MANIFEST_BYTES&&await sha(raw)===MANIFEST_SHA,'manifest hash');
 const m=JSON.parse(new TextDecoder().decode(raw));
 ck(m.schema==='vc-synthetic-cache-witness/1'&&m.private===true&&m.public===false,'synthetic policy');
 const pack=await assembleChunkedPack(m.pack_chunks,m.pack);
 const actualSha=await sha(pack);
 ck(pack instanceof ArrayBuffer&&pack.byteLength===m.pack.bytes&&actualSha===m.pack.sha256,'handoff exact bytes');
 // Display the immutable manifest version, not mutable pointer's cosmetic label.
 node.textContent='SYNTHETIC VERIFIED (NOT GAMEPLAY) · '+m.version+' · SHA-256 '+actualSha;
 node.dataset.verified='true';node.dataset.version=m.version;node.dataset.packSha=actualSha;node.dataset.manifestSha=MANIFEST_SHA;
 const transfers=performance.getEntriesByType('resource').filter(e=>new URL(e.name).pathname.includes('/packs/sha256/')).map(e=>({name:e.name,transferSize:e.transferSize,encodedBodySize:e.encodedBodySize,decodedBodySize:e.decodedBodySize}));
 globalThis.VCSyntheticReleaseWitness=Object.freeze({version:m.version,manifestSha:MANIFEST_SHA,packSha:actualSha,packBytes:pack.byteLength,transfers});
}catch(e){node.textContent=String(e);node.dataset.verified='false';console.error(e);}
`;
  const bootBytes=Buffer.from(boot);
  put(site,f.releasePath+'runtime/synthetic-boot.mjs',bootBytes);
  put(site,f.releasePath+f.entry,Buffer.from('<!doctype html><meta charset="utf-8"><title>VC SYNTHETIC — NOT GAMEPLAY</title><h1>ORIGINAL TINY SYNTHETIC FIXTURE</h1><p id="synthetic-status">Verifying fixture bytes only…</p><script type="module" src="runtime/synthetic-boot.mjs" integrity="'+sri(bootBytes)+'" crossorigin="anonymous"></script>'));
  put(base,'control/pointer-'+f.id+'.json',f.pointerRaw);
 }
 put(base,'control/current.json',fixture.A.pointerRaw); // future switch is local atomic rename
 put(base,'control/expected.json',enc(Object.fromEntries(Object.entries(fixture).map(([k,f])=>[k,{version:f.manifest.version,packSha:f.manifest.pack.sha256,packBytes:f.bytes.length,manifestSha:f.pointer.manifest_sha256,releasePath:f.releasePath,entry:f.entry,chunkPath:f.chunkPath}]))));
}
if(process.argv[1]&&path.resolve(process.argv[1])===fileURLToPath(import.meta.url)){
 if(process.argv.length!==3)throw Error('usage: node fixture.mjs FRESH_SCRATCH_DIR');
 materialize(process.argv[2]);
 console.log('tiny fixture materialized; no server/browser/game started');
}
