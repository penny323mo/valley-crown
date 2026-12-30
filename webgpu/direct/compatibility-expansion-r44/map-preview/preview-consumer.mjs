// Future host adapter (not wired into old native PCK/route).
// No polling, retries, input or simulation mutation. A geometric mark is
// painted only when the newest pointer candidate and actual rendered native
// sample still match a fresh exact typed preview response.
export const GROUND_PREVIEW_PROFILE = "r44-current-ground-preview-v1";
const SCHEMA = "vc-current-ground-preview/1";
const words = {
  clear_current_sample: "可嘗試建造｜尚未付款",
  worker_busy: "村民正建造其他工程",
  worker_delivery: "村民需先交付貨物",
  resources: "資源不足",
  housing_cap: "住屋已達上限",
  public_route: "保留主要道路，請選其他空地",
  occupied: "地形或單位佔用地基",
  placement_restricted: "此位置暫不符合建造條件",
  reserved_pad_route: "建議地基｜點按由原生規則確認",
  not_current: "視野未足，未能確認",
  stale_sample: "視野已更新，未能確認",
  rate_limited: "等待下一次選址",
};
const neutral = (reason="unconfirmed")=>({state:"neutral",tone:"neutral",reason,label:words[reason]??"點按由原生規則確認",footprint:[]});
const cell = x=>Array.isArray(x)&&x.length===2&&x.every(Number.isSafeInteger);
const equalCell=(a,b)=>cell(a)&&cell(b)&&a[0]===b[0]&&a[1]===b[1];
const allowedReasons=new Set(["clear_current_sample"]);
const blockedReasons=new Set(["worker_busy","worker_delivery","resources","housing_cap","public_route","occupied","placement_restricted"]);

/**
 * request is the latest explicitly submitted candidate (not a generated
 * order): {session, request_id, view_sequence, kind, worker, expectedCell, key}.
 * frame is the renderer's actual current committed sample, not a cached
 * diagnostic: {snapshot, mapCount, nativeHex, now(cell), latestKey}.
 * Caller invalidates the preview whenever the pointer/selection/session/
 * camera/terrain/current sample changes. Requests are made only on stable
 * distinct user pointer candidates (stop >250ms, one outstanding, cooldown
 * >=1250ms after prior completion). No query when hidden/unqualified.
 */
export function decodeGroundPreview(reply, request, frame){
  try {
    const row=reply?.placement_preview_current_v1,s=reply?.snapshot,f=frame?.snapshot;
    if(!row||!request||!f||frame.latestKey!==request.key||typeof frame.now!=="function")return neutral();
    if(reply.accepted!==true||reply.reason!=="read_only_current_ground_preview"||reply.request_id!==request.request_id||reply.session!==request.session)return neutral();
    if(row.schema!==SCHEMA||row.session!==request.session||row.kind!==request.kind||row.sample_sequence!==request.view_sequence||row.advisory!==true||row.payment!==false||row.model_mutated!==false)return neutral();
    if(!s?.active||!s.input_allowed||s.session!==row.session||s.sequence!==row.sample_sequence+1||s.tick!==row.tick||f.session!==s.session||f.sequence!==s.sequence||f.tick!==s.tick)return neutral();
    if(s.hud?.pending!==row.kind||f.hud?.pending!==row.kind||s.hud?.rally!==false||f.hud?.rally!==false)return neutral();
    if(row.state==="unsupported"||row.state==="unknown"){
      if("footprint" in row||"worker" in row||"cell" in row)return neutral();
      return neutral(row.reason);
    }
    if(row.state!=="allowed"&&row.state!=="blocked")return neutral();
    if(!(row.state==="allowed"?allowedReasons:blockedReasons).has(row.reason))return neutral();
    const count=frame.mapCount,hex=frame.nativeHex===true;
    if((count!==2&&count!==4&&count!==6)||hex!==(count===6)||!["housing","barracks"].includes(row.kind))return neutral();
    const expected=hex?(row.kind==="housing"?13:19):(row.kind==="housing"?9:21);
    if(!Number.isSafeInteger(row.worker)||row.worker!==request.worker||!equalCell(row.cell,request.expectedCell)||!frame.now(row.cell))return neutral();
    if(!Array.isArray(row.footprint)||row.footprint.length!==expected||!row.footprint.every(c=>cell(c)&&frame.now(c))||new Set(row.footprint.map(c=>c.join(","))).size!==expected||!row.footprint.some(c=>equalCell(c,row.cell)))return neutral();
    for(const sample of [s,f]){
      if(sample.hud.selected?.length!==1||sample.hud.selected[0]!==row.worker||!sample.actors?.some(a=>a.id===row.worker&&a.kind==="worker"&&a.seat===sample.seat&&frame.now(a.cell)))return neutral();
    }
    return {state:row.state,tone:row.state==="allowed"?"green":"red",reason:row.reason,label:words[row.reason],footprint:row.footprint.map(c=>[...c]),advisory:true};
  }catch{return neutral();}
}
