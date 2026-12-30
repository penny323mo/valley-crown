/** One optional candidate at a time, after a complete exact baseline frame.
 * Existing pool retains original digest validation and disposal ownership.
 * Never starts optional work during initial baseline/native boot.
 */
export function createProgressiveAdmission(pool){
 let baselineCommitted=false;const optionalKeys=new Set();
 function baseline(k,load){return pool.request(k,load);}
 function optional(k,load){
  const rows=pool.read().rows,existing=rows.find(x=>x.key===k);
  if(existing)return pool.request(k,load);
  if(!baselineCommitted||rows.some(x=>x.state==='loading'||x.state==='queued'))return {state:'deferred-for-current-baseline'};
  optionalKeys.add(k);return pool.request(k,load);
 }
 function commit(scope){baselineCommitted=scope?.complete===true;}
 function reset(){baselineCommitted=false;}
 function read(){
  const p=pool.read(),pending=p.rows.filter(x=>optionalKeys.has(x.key)&&['queued','loading'].includes(x.state));
  return {profile:'vc-r63-progressive-native-first/1',baselineCommitted,optionalStarted:optionalKeys.size,optionalPending:pending.length,optionalRows:p.rows.filter(x=>optionalKeys.has(x.key)),allArtQualified:false,nativeMutation:false};
 }
 return {baseline,optional,commit,reset,read};
}
export function committedInputRows(rows){
 // A model's existence alone doesn't establish native pose or visible target.
 // Static fit and anchor visibility remain bound to the live source receipt.
 return rows.filter(q=>q.centerOnScreen===true&&typeof q.assetSha==='string'&&
 (q.id.startsWith('actor:')?q.actualNativePose===true:
 q.fullStaticBounds===true||q.fullPaddedTriangleSupport===true||q.fullRigidPieceBounds===true))
 .map(q=>Object.freeze({id:q.id}));
}
export function currentProgressiveScope(q){
 const rows=Array.isArray(q?.rendered)?q.rendered:[];
 const input=committedInputRows(rows);
 const complete=q?.actualFrame===true&&Array.isArray(q.missing)&&q.missing.length===0&&
  rows.some(x=>x.key==='actor:worker:0'&&input.some(y=>y.id===x.id))&&
  rows.filter(x=>x.centerOnScreen&&x.id.startsWith('actor:')).every(x=>input.some(y=>y.id===x.id));
 return {complete,input,missingCount:q?.missing?.length??null};
}
