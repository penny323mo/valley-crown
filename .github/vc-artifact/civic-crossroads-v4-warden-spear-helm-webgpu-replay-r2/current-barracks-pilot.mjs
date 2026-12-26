import {realRiverwoodCurrent} from "./riverwood-authority.mjs";
/** Distinct private candidate live replacement only for actual current
 * completed Warden barracks. Never hide an unsupported building, never
 * load world snapshots, never modify original model or input. */
import {loadCompleteBarracks} from "./complete-barracks-loader.mjs";
import {createMatureGarrison} from "./mature-garrison-frontage.mjs";
export async function createCurrentBarracksPilot({renderer,entityGroup,base,manifestPin,independentAudit,enabled=false,candidateEnvelopeScale=1,candidatePaidMass=false,candidateMatureGarrison=false,matureHouseMaterialContext=null}){
 if(enabled!==true)throw Error("R196 explicit private current barracks profile required");
 if(typeof candidateMatureGarrison!=="boolean"||candidateMatureGarrison&&(!candidatePaidMass||!matureHouseMaterialContext||renderer.backend?.isWebGPUBackend!==true))throw Error("HOLD explicit current mature garrison shared material owner");
 const source=candidateMatureGarrison?createMatureGarrison({renderer,materialContext:matureHouseMaterialContext}):await loadCompleteBarracks({base,manifestPin,independentAudit,renderer,candidateEnvelopeScale,candidatePaidMass}),live=new Map();let session=null,lastSequence=0;
 const clear=id=>{const x=live.get(id);if(x){x.node.removeFromParent();live.delete(id);}};
 const reset=()=>{for(const id of [...live.keys()])clear(id);};
 function sync(s){
  const a=s?.settlement_authority;
  if(!s?.active||(s.lineage!==3&&!realRiverwoodCurrent(s))||s.seat!==0||s.terrain.hex||s.terrain.radius!==128||s.terrain.width!==257||a?.schema!=="vc-r183-settlement-authority/1"||!a.eligible){reset();return {status:"HOLD_R196_ACTUAL_SCOPE",rendered:[],held:[]};}
  if(s.session!==session){reset();session=s.session;lastSequence=0;}
  if(s.sequence<=lastSequence)return {status:"HOLD_R196_STALE",rendered:[],held:[]};
  lastSequence=s.sequence;
  const expected=s.sites.filter(q=>q.kind==="barracks"&&q.team===0&&q.done),kept=new Set(),rendered=[],held=[];
  for(const row of a.rows.filter(q=>q.kind==="barracks"&&q.team===0&&q.complete)){
   const id="site:"+row.id;
   try{
    if(row.key!==id||!expected.some(q=>q.id===row.id)||kept.has(id))throw Error("actual expected paid complete row mismatch");
    // Exact visibility and physical footprint can change each fresh snapshot.
    // Re-run current authority and all triangle SAT on new row/pose; existing
    // unchanged row is safe only while every cell remains current each tick.
    const fp=JSON.stringify([row.pose,row.cells]);
    let x=live.get(id);
    const t=s.terrain,cm=t.cell_m;
    const current=c=>{const [cx,cz]=c,r=t.radius;if(Math.max(Math.abs(cx),Math.abs(cz))>=r)return false;const i=(cz+r)*t.width+cx+r;return t.current[i]>0&&t.explored[i]>0&&[1,2,3].includes(t.known[i]);};
    if(!row.cells?.length||!row.cells.every(current))throw Error("actual complete site no longer wholly current");
    const p=expected.find(q=>q.id===row.id);if(p.footprint?.length!==row.cells.length||!p.world?.every((v,i)=>Math.abs(v-row.pose.world[i])<1e-5)||new Set(row.cells.map(c=>c.join(","))).size!==row.cells.length||p.footprint.some(c=>!row.cells.some(q=>q[0]===c[0]&&q[1]===c[1])))throw Error("native paid site current mask/pose drift");
    if(candidateMatureGarrison&&row.cells.length!==21)throw Error("HOLD exact complete current mature garrison twenty-one native cells");
    if(!x||x.fingerprint!==fp){clear(id);const o=source.instantiate(s,row);o.node.userData.actualArchitectureContactKey=id;entityGroup.add(o.node);x={...o,fingerprint:fp};live.set(id,x);}
    kept.add(id);rendered.push({id,kind:"barracks",triangles:x.triangles,actual_source_sha:x.actual_source_sha,actual_full_triangle_sat:x.actual_full_triangle_sat,actual_current_occupied_cells:row.cells.length,world:row.pose.world,yaw:row.pose.yaw,actual_materials:x.actual_materials,actual_unique_textures:x.actual_unique_textures,...(candidatePaidMass?{actual_paid_barracks_mass:x.actual_paid_barracks_mass}:{}),...(candidateEnvelopeScale!==1?{actual_candidate_uniform_scale:x.actual_candidate_uniform_scale,actual_candidate_full_current_triangle_sat:x.actual_candidate_full_current_triangle_sat}:{}),model_mutation:false,public:false});
   }catch(e){clear(id);held.push({key:id,error:String(e)});}
  }
  for(const id of [...live.keys()])if(!kept.has(id))clear(id);
  // Missing authority row for a completed structure is not substituted by
  // an unapproved model. Existing renderer's strict actual-static coverage
  // must still handle expected visible site not in rendered; no global hide.
  return {status:held.length?"HOLD_R196_CURRENT_BARRACKS":"PRIVATE_R196_CURRENT_BARRACKS_PRESENTED",rendered,held,expected_native_complete_ids:expected.map(q=>q.id),model_mutation:false,public:false,visual_admission:false};
 }
 return {sync,dispose(){reset();source.dispose();}};
}
