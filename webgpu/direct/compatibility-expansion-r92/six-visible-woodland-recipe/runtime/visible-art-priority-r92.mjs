/** R70 exact actual current visible optional priority. One scene-owned
 * existing pool, no added download or texture ownership. Intent candidates
 * are frame-local; only actual synchronous presented rows may start one
 * new optional request after complete current baseline admission. */
export const PROFILE='vc-r92-exact-visible-recipe-priority/1';
const ranks=Object.freeze({
 'stock:woodland-hq-r55:pine-led':0,'stock:woodland-hq-r55:spruce-led':0,'stock:woodland-hq-r55:pine-led-low':0,'stock:woodland-hq-r55:spruce-led-low':0,'settlement:warden-hall-r53':1,'settlement:keep-court-r48':5,
 'art:warden-r66:timber':10,'art:warden-r66:roof':11,'art:warden-r66:daub':12,
 'settlement:mature-dormer-house-r55':20,
 'stock:ore-outcrop-r46':30,'actor:stone-helm-r47':40
});
export function createVisibleArtPriority(pool,progressive){
 let candidates=[],last=null,starts=0;
 function begin(){candidates=[];}
 function reset(){begin();last=null;}
 function consider(id,key,load){
  // Reuse the exact ready/pending/terminal existing source even outside the
  // center of viewport. Never start unseen/offscreen asset work.
  if(pool.read().rows.some(x=>x.key===key))return progressive.optional(key,load);
  if(!(key in ranks)||typeof id!=='string')throw Error('R70 unknown optional source');
  candidates.push({id,key,load,rank:ranks[key]});return {state:'deferred-exact-visible-priority'};
 }
 function commit(scope,q){
  const stamp={session:q.session,sequence:q.sequence,tick:q.tick};
  const current=new Set((scope.input??[]).map(r=>r.id));
  const visible=new Map((q.rendered??[]).filter(r=>r.centerOnScreen===true&&current.has(r.id)&&Array.isArray(r.actualViewportCenter)&&r.actualViewportCenter.every(Number.isFinite)).map(r=>[r.id,r]));
  const eligible=candidates.filter(x=>visible.has(x.id)).map(x=>({...x,screenDistance:Math.hypot(...visible.get(x.id).actualViewportCenter.slice(0,2))})).sort((a,b)=>a.rank-b.rank||a.screenDistance-b.screenDistance||a.key.localeCompare(b.key)||a.id.localeCompare(b.id));
  // Candidate lists do not persist across the next submitted packet. No load
  // from an incomplete frame or while baseline/optional pool work is pending.
  candidates=[];
  last={...stamp,eligible:eligible.map(({id,key,rank})=>({id,key,rank})),actualCompleteCurrentFrame:scope.complete===true,selected:null,reason:null};
  if(!scope.complete){last.reason='incomplete-current-baseline';return;}
  const state=pool.read();if(state.active||state.queued){last.reason='existing-baseline-or-optional-work';return;}
  const next=eligible.find(x=>!state.rows.some(r=>r.key===x.key));
  if(!next){last.reason='no-new-exact-current-visible-candidate';return;}
  const result=progressive.optional(next.key,next.load);
  last.selected={id:next.id,key:next.key,rank:next.rank,state:result.state};
  if(result.state==='queued'||result.state==='loading')starts++;
 }
 function read(){return {profile:PROFILE,newCurrentVisibleStarts:starts,last,oneNewOptionalPerCompletePresentedFrame:true,offscreenNewDownloads:false,nativeMutation:false};}
 return {begin,reset,consider,commit,read};
}
