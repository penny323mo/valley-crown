"""R28b narrower read-only match/health observations, no simulation or lease calls."""
def once(s,a,b):
 if s.count(a)!=1:raise ValueError("R28b status anchor: "+str(s.count(a)))
 return s.replace(a,b,1)
def transform_launch(s):
 a='Object.defineProperty(window,"ValleyCrownRenderStatus",{value:Object.freeze({read:()=>structuredClone({'
 b='''// Exact read-only narrow views avoid cloning historical full-render evidence
// during current match polling. No native control or render lease mutation.
const r28ReadNativeHealth=n=>n&&({tick:n.tick,sequence:n.sequence,session:n.session,paused:n.paused,active:n.active,input_allowed:n.input_allowed,hud:{lifecycle_state:n.hud?.lifecycle_state},native_viewport_recovery:n.native_viewport_recovery,native_draw_budget:n.native_draw_budget});
const r28ReadHealth=()=>structuredClone({started,loading,fatal,message,errors,actualNativeFallback:game?.nativeFallback??false,safeRecoveryEvidence:game?.safeRecoveryEvidence??null,actualR28RenderDiagnostics:game?.renderDiagnostics??null,ownedPause,native:r28ReadNativeHealth(client.snapshot),displayed:r28ReadNativeHealth(game?.displayedSnapshot),events:events.filter(e=>/fault|recovery|fallback|hold|lease|error|diagnostic/i.test(e.kind)).slice(-24).map(e=>e.kind==="scene-snapshot"?{kind:e.kind,ms:e.ms}:e)});
const r28ReadMatch=()=>{const e=game?.evidence;return structuredClone({started,loading,fatal,message,errors,actualNativeFallback:game?.nativeFallback??false,safeRecoveryEvidence:game?.safeRecoveryEvidence??null,native:client.snapshot,displayed:game?.displayedSnapshot,evidence:e&&{status:e.status,actual_backend:e.actual_backend,missing:e.missing,sequence:e.sequence,session:e.session,draws:e.draws,actors:e.actors},requests,replies,passive:passive.slice(-2),latestRequest});};
Object.defineProperty(window,"ValleyCrownRenderStatus",{value:Object.freeze({readRuntime:r28ReadHealth,readMatch:r28ReadMatch,read:()=>structuredClone({'''
 return once(s,a,b)
