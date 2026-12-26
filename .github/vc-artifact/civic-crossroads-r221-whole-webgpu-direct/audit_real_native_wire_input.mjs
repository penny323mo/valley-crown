import fs from 'node:fs';import path from 'node:path';import crypto from 'node:crypto';import assert from 'node:assert/strict';import {validateSnapshot,installBridge} from './bridge-client.mjs';
const root=process.argv[2],out=process.argv[3],H=b=>crypto.createHash('sha256').update(b).digest('hex');assert(!fs.existsSync(out));
const proof={schema:'vc-r218c-current-wire-source-validator-audit-v1',scope:'independent Node validation of exact R216 genuine native source packets; not browser/runtime art/gameplay',rows:[],public:false};
for(const n of [2,4,6]){
 const b=fs.readFileSync(path.join(root,'candidate-'+n,'actual-nonwood-packet.json')),raw=JSON.parse(b),result=validateSnapshot(raw,{nonwoodArt:true}),w={},errs=[];
 const c=installBridge(w,{nonwoodArt:true,onError:e=>errs.push(e)});assert.equal(w.ValleyCrownRenderBridge.art_profile,'r190-current-map-art');assert.equal(w.ValleyCrownRenderBridge.nonwood_stock_art,'r211b-current-nonwood-v1');
 w.ValleyCrownRenderBridge.receive(JSON.stringify({schema:raw.schema,snapshot:raw}));await Promise.resolve();assert.equal(errs.length,0);assert.deepEqual(c.snapshot.nonwood_stock_art_current,raw.nonwood_stock_art_current);
 const stripped=structuredClone(raw);delete stripped.nonwood_stock_art_current;assert.doesNotThrow(()=>validateSnapshot(stripped));assert.throws(()=>validateSnapshot(stripped,{nonwoodArt:true}),/nonwood authority required/);
 proof.rows.push({count:n,actual_packet_sha256:H(b),actual_tick:raw.tick,actual_rows:result.nonwood_stock_art_current.rows.length,exact_actual_wire_survived_host:true,explicit_missing_field_negative_test_rejected:true,underlying_packet_unchanged:true});
}
const output=JSON.stringify(proof,null,2)+'\n';fs.writeFileSync(out,output,{flag:'wx'});console.log(H(output));
