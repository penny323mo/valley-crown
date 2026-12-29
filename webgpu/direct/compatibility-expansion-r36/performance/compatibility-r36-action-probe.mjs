/** Narrow immutable action observation, avoiding repeated copies of full native
 * terrain/fog/art/skeleton snapshots while polling one real acknowledged touch.
 * Requests/replies are the exact existing bounded readMatch transcript rows.
 * This helper never dispatches input, reads hidden data, or changes a lease.
 */
export function readR36ActionProbe({started,loading,fatal,message,actualNativeFallback,native,displayed,evidence,requests,replies},afterRequestId=-1){
 if(!Number.isSafeInteger(afterRequestId)||afterRequestId<-1)throw new TypeError('invalid action probe request floor');
 const narrow=x=>x&&({session:x.session,tick:x.tick,sequence:x.sequence,active:x.active,input_allowed:x.input_allowed,paused:x.paused,view:{focus:x.view?.focus},hud:{selected:x.hud?.selected,facility:x.hud?.facility,lifecycle_state:x.hud?.lifecycle_state,pending:x.hud?.pending},native_viewport_recovery:x.native_viewport_recovery,native_draw_budget:x.native_draw_budget});
 const after=row=>Number.isSafeInteger(row.request_id)&&row.request_id>afterRequestId;
 return structuredClone({schema:'vc-r36-readonly-action-probe/1',started,loading,fatal,message,actualNativeFallback,native:narrow(native),displayed:narrow(displayed),evidence:evidence&&{status:evidence.status,session:evidence.session,sequence:evidence.sequence,actual_backend:evidence.actual_backend,draws:evidence.draws,missingCount:evidence.missing?.length??null},requests:requests.filter(after),replies:replies.filter(after)});
}
