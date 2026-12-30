import fs from 'node:fs/promises';
import {webcrypto,createHash} from 'node:crypto';
import assert from 'node:assert/strict';
import {createSharedPckReader} from './shared-pck-reader-r84.mjs';
const p='/workspace/scratch/539b1a9434de/vc-r83-four-watchdog-product-export/output/frontier-r83-native-pulse-product.pck';
const t='/workspace/scratch/539b1a9434de/vc-r83-four-watchdog-product-private-stage/assets/';
const b=await fs.readFile(p),m=JSON.parse(await fs.readFile(new URL('./shared-pck-image-index.json',import.meta.url),'utf8'));
const h=x=>createHash('sha256').update(x).digest('hex');
assert.equal(h(b),m.pack_sha256);
const buf=b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength),assetRoot='https://example.invalid/valley-crown/assets/';
for(const mode of ['full','balanced']){
 const r=createSharedPckReader({pack:buf,index:m,verifiedPackSha256:m.pack_sha256,assetRoot,retainModes:[mode],subtle:webcrypto.subtle});
 for(const row of m.rows){
  const v=await r.read(assetRoot,{file:row.asset_path,sha256:row.sha256,bytes:row.bytes});
  if(!row.modes.includes(mode)){assert.equal(v,null);continue}
  assert.equal(h(Buffer.from(v)),row.sha256);assert.deepEqual(Buffer.from(v),await fs.readFile(t+row.asset_path));
 }
 assert.equal(r.diagnostics().actualExactSharedBytesServed,m.mode_potential_avoided_http_bytes[mode]);
 const x=m.rows.find(q=>q.modes.includes(mode));await assert.rejects(()=>r.read(assetRoot,{file:x.asset_path,sha256:'0'.repeat(64),bytes:x.bytes}));
 await assert.rejects(()=>r.read('https://example.invalid/other/assets/',{file:x.asset_path,sha256:x.sha256,bytes:x.bytes}));
 await assert.rejects(()=>r.read(assetRoot,{file:'hd-material-r54/../x',sha256:x.sha256,bytes:x.bytes}));
 console.log(JSON.stringify({mode,...r.diagnostics(),exact_same_stage_bytes:true,actual_network:false,actual_game_runtime:false}));
 r.dispose();assert.equal(r.diagnostics().retainedBytes,0);assert.equal(await r.read(assetRoot,{file:x.asset_path,sha256:x.sha256,bytes:x.bytes}),null);
}
console.log('OFFLINE ACTUAL BYTE TEST PASS; no browser/runtime/HTTP/engine/GPU claim');
