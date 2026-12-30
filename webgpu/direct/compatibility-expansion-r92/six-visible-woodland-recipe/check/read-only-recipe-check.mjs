/** Detached source selection and intentionally rejected mock asset transport.
 * NO native map packet, real GPU, decoder, fetch or scene geometry proof. */
import assert from 'node:assert/strict';
import {visibleWoodlandRecipe,createSixWoodlandRecipePool} from './compatibility-parallel-woodland-recipe-r92.mjs';
const a={view:{focus:[0,0,0],orthographic_size:19.5}};
assert.equal(visibleWoodlandRecipe(a,{id:1,world:[0,0,0]},{triangles:0,drawGroups:0}).name,'pine-led');
assert.equal(visibleWoodlandRecipe(a,{id:2,world:[0,0,0]},{triangles:0,drawGroups:0}).name,'spruce-led');
assert.equal(visibleWoodlandRecipe(a,{id:1,world:[0,0,0]},{triangles:115000,drawGroups:50}).name,null);
const requests=[];let decoders=0,disposed=0;
const pool=createSixWoodlandRecipePool({T:{},GLTFLoader:null,MeshoptDecoder:null,renderer:null,assetBase:'http://example.invalid/assets/',createVerifiedKTX2:async()=>{decoders++;return {setWorkerLimit(n){assert.equal(n,2);},dispose(){disposed++;}};},pinned:async(base,pin)=>{requests.push(pin.file);throw Error('deliberately rejected mock transport');}});
const p=pool.load('pine-led');assert.equal(pool.load('pine-led'),p);await Promise.allSettled([p]);
assert.deepEqual(pool.read().requestedSourceIds,['pine-mature','beech-secondary','spruce-secondary']);
assert.equal(pool.read().firstRecipeManifestBytes,2859948);assert.equal(pool.read().priorAllFiveManifestBytes,5015524);assert.equal(pool.read().initialManifestByteReduction,2155576);
await Promise.allSettled([pool.load('spruce-led')]);assert.equal(requests.length,5);assert.equal(new Set(requests).size,5);assert.equal(decoders,1);assert.equal(pool.read().verifiedSourceBytes,0);assert.equal(pool.read().preparedRecipeIds.length,0);
pool.dispose();await new Promise(resolve=>setImmediate(resolve));assert.equal(disposed,1);
console.log(JSON.stringify({scope:'mock intentionally rejected asset transport + pure source selection only; no real runtime decode, actual GPU, current native authority, or browser',first_pine_manifest_bytes:2859948,first_spruce_manifest_bytes:2663168,prior_all_five_manifest_bytes:5015524,first_requests:3,second_only_missing_requests:2,shared_decoder_created_once:true,dispose_once:true,verified_actual_source_bytes:0,prepared_actual_recipes:0,budget_rejected:true}));
