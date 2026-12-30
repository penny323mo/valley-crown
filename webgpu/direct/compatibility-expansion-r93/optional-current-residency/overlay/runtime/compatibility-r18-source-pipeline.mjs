/** Run independent source factories with a fixed concurrency ceiling.
 * No native state/display changes. Stable result ordering; after any error,
 * start no new factories and wait for every already-started factory to settle.
 * Clock is only real performance.now() measurements, never inferred savings.
 */
export async function runR18SourcePipeline(rows,{width=2,clock=()=>performance.now()}={}){
 if(!Array.isArray(rows)||rows.length<1||![1,2].includes(width)||rows.some(x=>!Array.isArray(x)||typeof x[0]!=='string'||typeof x[1]!=='function')||new Set(rows.map(x=>x[0])).size!==rows.length)throw Error("HOLD exact independent source pipeline");
 const values=new Array(rows.length),timings=new Array(rows.length),started=clock();
 let next=0,active=0,peak=0,failure=null;
 async function lane(){
  while(failure===null&&next<rows.length){
   const n=next++,[name,f]=rows[n],start=clock();active++;peak=Math.max(peak,active);
   try{values[n]=await f();timings[n]={name,start_ms:Math.round(start-started),duration_ms:Math.round(clock()-start),ok:true};}
   catch(error){if(failure===null)failure={reason:error};timings[n]={name,start_ms:Math.round(start-started),duration_ms:Math.round(clock()-start),ok:false};}
   finally{active--;}
  }
 }
 await Promise.all(Array.from({length:Math.min(width,rows.length)},()=>lane()));
 const receipt={stage:"r18_resource_settlement_pipeline",duration_ms:Math.round(clock()-started),parallel_width:width,actual_peak_parallel_factories:peak,source_factories_settled:true,actual_started_sources:next,source_lanes:timings.filter(Boolean),ok:failure===null};
 return {values,failure,receipt};
}
/** Exact duplicate static flags may share decoded immutable mesh resources.
 * Native actor rigs, any skinned or animated scene, and unrelated source roles
 * stay on the original independent parser path. New root/node tree per alias;
 * geometry/material resource sharing is the same as prior static instantiation.
 */
export function shareExactStaticFlag(rows){
 return rows.length>1&&rows.every(r=>r.category==="static"&&/^flag:(central|outer):(owner|team):/.test(r.key)&&Number.isSafeInteger(r.triangles)&&r.triangles===rows[0].triangles);
}
export function cloneExactStaticFlag(g){
 if(!g||!Array.isArray(g.animations)||g.animations.length||!g.scene?.clone||typeof g.scene.traverse!=="function")return null;
 let skin=false;g.scene.traverse(n=>{if(n.isSkinnedMesh)skin=true;});
 return skin?null:{...g,scene:g.scene.clone(true),animations:[]};
}
