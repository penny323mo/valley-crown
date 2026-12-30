import fs from 'node:fs/promises';
import {createHash,webcrypto} from 'node:crypto';
import assert from 'node:assert/strict';
import {createOnDemandOriginalReader} from './r90-shared-original-range.mjs';
const dir='/workspace/scratch/539b1a9434de/vc-r87-four-combined-product-export/output/';
const name=dir+'frontier-r86-native-combined-product.pck';
const index=JSON.parse(await fs.readFile(new URL('./r87-on-demand-original-pck-index.json',import.meta.url)));
const f=await fs.open(name,'r'),h=createHash('sha256');for await(const chunk of f.createReadStream({autoClose:false}))h.update(chunk);
assert.equal(h.digest('hex'),index.pack_sha256);
const provider={verifiedOriginalPackSHA256:index.pack_sha256,byteLength:(await f.stat()).size,localAlreadyVerified:true,async readRange(offset,n){const a=new Uint8Array(n);const r=await f.read(a,0,n,offset);assert.equal(r.bytesRead,n);return a.buffer;}};
const root='https://invalid.example/assets/';
const reader=createOnDemandOriginalReader({index,provider,assetRoot:root,subtle:webcrypto.subtle});
for(const r of index.rows){
 const b=await reader.read(root,{file:r.asset_path,sha256:r.sha256,bytes:r.bytes});
 const p='/workspace/scratch/539b1a9434de/vc-r87-four-combined-product-private-stage/assets/'+r.asset_path;
 assert.equal(Buffer.compare(Buffer.from(b),await fs.readFile(p)),0);
}
console.log(JSON.stringify({actualOriginalPack:index.pack_sha256,actualSourceRows:index.rows.length,...reader.diagnostics(),scope:'actual offline Node file range equality only; no browser provider, GPU or network savings verified'}));reader.dispose();await f.close();
