import assert from 'node:assert/strict';
import fs from 'node:fs';
import crypto from 'node:crypto';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
import {sixResourcePigments,SIX_RESOURCE_GROUND_PROFILE} from './compatibility-six-resource-pigment-r44.mjs';
import {createSixContactGrade} from './compatibility-six-contact-r44.mjs';
const [base,packetFile,receiptFile]=process.argv.slice(2);assert(base&&packetFile&&receiptFile);
const imp=x=>import(pathToFileURL(path.join(base,'runtime',x)).href),{createSixAuthority,sixGroundBuffers}=await imp('compatibility-six-authority-r39.mjs'),{sixGroundPigments}=await imp('compatibility-six-art-r41.mjs');
const T=await import(pathToFileURL(path.join(base,'vendor/three/build/three.core.js')).href);
const packetBytes=fs.readFileSync(packetFile),receiptBytes=fs.readFileSync(receiptFile);
const a=createSixAuthority().validate(JSON.parse(packetBytes)),r=JSON.parse(receiptBytes).preview_after.presentation.renderer.rendered.filter(x=>x.key.startsWith('stock:'));
const {position,index,normal,uv,vcCell}=sixGroundBuffers(a),geo=new T.BufferGeometry();
for(const [k,arr,n] of [['position',position,3],['normal',normal,3],['uv',uv,2],['vcCell',vcCell,2]])geo.setAttribute(k,new T.BufferAttribute(arr,n));
geo.setIndex(new T.BufferAttribute(index,1));const basePigment=sixGroundPigments(a,{position,vcCell}).colors;geo.setAttribute('color',new T.BufferAttribute(basePigment.slice(),3));
const {radius:R,width:W,current,known,explored}=a.terrain,ci=(q,r)=>(r+R)*W+q+R,cellMap=new Map();
for(let v=0;v<vcCell.length/2;v+=7)cellMap.set(ci(vcCell[v*2],vcCell[v*2+1]),v);
const own=new Map();for(const [id,mask] of a.masks)for(const [q,r] of mask)own.set(ci(q,r),id);
const checks={},test=(k,f)=>{f();checks[k]=true},hash=b=>crypto.createHash('sha256').update(b).digest('hex'),arrHash=b=>hash(Buffer.from(b.buffer,b.byteOffset,b.byteLength));
const before=[position,index,normal,uv,vcCell].map(arrHash);
const detail=sixResourcePigments(a,geo,r,cellMap);
test('exact_previous_actual_admitted_stocks_and_current_native_masks',()=>{assert.equal(detail.receipt.actualAdmittedStockIds.length,10);assert(detail.receipt.actualDressedVertices>1000);assert(Object.values(detail.receipt.actualUniqueVerticesByStockType).every(n=>n>0));});
test('only_current_known_meadow_and_own_or_unoccupied_feather',()=>{for(const [v,x] of detail.grades){const k=ci(vcCell[v*2],vcCell[v*2+1]);assert(current[k]&&explored[k]&&known[k]===1);assert(!own.has(k)||own.get(k)===x.sourceId);assert(x.strength>=.025&&x.strength<=.91);}});
test('wrong_source_unadmitted_or_missing_native_masks_fail_closed',()=>{assert.equal(sixResourcePigments(a,geo,[],cellMap).grades.size,0);const first=r[0];for(const q of [{...first,assetSha:'0'.repeat(64)},{...first,stockFit:{ok:false}},{...first,actualWorld:[0,0,0]}])assert.equal(sixResourcePigments(a,geo,[q],cellMap).grades.size,0);const b={...a,masks:new Map(a.masks)};b.masks.delete(first.id);assert.equal(sixResourcePigments(b,geo,[first],cellMap).grades.size,0);});
test('noncurrent_mask_closes_stock_and_noncurrent_feather_never_dressed',()=>{const row=r.find(x=>x.key==='stock:1'),mask=a.masks.get(row.id),c=current.slice(),k=ci(...mask[0]);c[k]=0;const b={...a,terrain:{...a.terrain,current:c}};assert.equal(sixResourcePigments(b,geo,[row],cellMap).grades.size,0);const x=sixResourcePigments(b,geo,r,cellMap);assert(!x.receipt.actualAdmittedStockIds.includes(row.id));for(const v of x.grades.keys())assert(c[ci(vcCell[v*2],vcCell[v*2+1])]);});
test('resource_grade_deterministic_and_order_independent',()=>{const x=sixResourcePigments(a,geo,r.slice().reverse(),cellMap);assert.deepEqual([...x.grades],[...detail.grades]);});
let contact,initialColor,nodes=new Map();
// CPU-only proxy nodes for the existing contact API; no decoded GLB or
// renderer here. Exact resource source pins and prior render rows remain
// separately checked above. This exercises buffer composition/clear semantics.
for(const row of r){const node=new T.Mesh(new T.BoxGeometry(1,1,1));node.position.fromArray(row.actualWorld);nodes.set(row.id,{node});}
const grade=createSixContactGrade(T);
test('composed_contact_resource_buffer_restores_and_does_not_compound',()=>{contact=grade.apply(a,geo,r,nodes);initialColor=arrHash(geo.attributes.color.array);assert.equal(contact.actualResourceGround.actualDressedVertices,detail.grades.size);assert.notEqual(initialColor,arrHash(basePigment));assert(grade.apply(a,geo,r,nodes).cacheHit);assert.equal(arrHash(geo.attributes.color.array),initialColor);const clear=grade.apply(a,geo,[],new Map());assert.equal(clear.actualResourceGround.actualDressedVertices,0);assert.deepEqual(geo.attributes.color.array,basePigment);grade.apply(a,geo,r,nodes);assert.equal(arrHash(geo.attributes.color.array),initialColor);});
test('geometry_fog_and_draw_topology_unchanged',()=>{assert.deepEqual([position,index,normal,uv,vcCell].map(arrHash),before);assert.equal(detail.receipt.addedTriangles,0);assert.equal(detail.receipt.addedDrawCalls,0);assert.equal(detail.receipt.addedSamplers,0);assert(a.terrain.knownCells*7===geo.attributes.color.count);});
const out={schema:'vc-r44-six-resource-ground-detached/1',profile:SIX_RESOURCE_GROUND_PROFILE,scope:'actual historical R39 opening native packet + actual R42 after-frame admitted stock receipts; detached typed ground computation, CPU fixture proxy contact boxes only, no live R44 rendering or decoded stock GLB',checks,passes:Object.keys(checks).length,packetSHA:hash(packetBytes),actualR42ReceiptSHA:hash(receiptBytes),ground:detail.receipt,contactResource:contact.actualResourceGround,pass:true};
fs.writeFileSync(new URL('./fixture-result.json',import.meta.url),JSON.stringify(out,null,2)+'\n');console.log(JSON.stringify(out,null,2));
