"""Pure JS readiness predicate for read-only exact current/displayed aim.
Uses source actual visible draw lease/submission, not physical compositor completion.
"""
READY_FN="""(s,h,now)=>{
 const n=s?.native,d=s?.displayed,e=s?.evidence,g=h?.actualR28RenderDiagnostics;
 const l=g?.lastLease,v=g?.lastRender;
 if(!n?.active||!d?.active||n.paused||d.paused||!n.input_allowed||!d.input_allowed||n.native_viewport_recovery?.hold||d.native_viewport_recovery?.hold||s.fatal||s.actualNativeFallback||h?.fatal||h?.actualNativeFallback||n.session!==d.session||e?.session!==d.session||e?.sequence!==d.sequence||e?.tick!==d.tick||e?.actual_backend!=='webgl2'||e?.status!=='PRIVATE_PLAYABLE_RENDERER_RESEARCH'||!Array.isArray(e.missing)||e.missing.length)return null;
 if(![n.tick,d.tick,n.sequence,d.sequence].every(Number.isSafeInteger)||n.tick<d.tick||n.tick-d.tick>2||n.sequence<d.sequence)return null;
 if(!l?.presented||l.visible!==true||l.status!=='PRIVATE_PLAYABLE_RENDERER_RESEARCH'||!v||!['native','animation'].includes(v.kind)||v.status!=='PRIVATE_PLAYABLE_RENDERER_RESEARCH')return null;
 if(![l,v].every(q=>q.session===d.session&&q.sequence===d.sequence&&q.tick===d.tick)||!Number.isFinite(l.wall)||!Number.isFinite(v.wall)||!Number.isFinite(now)||l.wall<v.wall||now<l.wall||now-v.wall>250||now-l.wall>250)return null;
 if(h?.native?.session!==n.session||h?.native?.tick!==n.tick||h?.native?.sequence!==n.sequence||h?.displayed?.session!==d.session||h?.displayed?.tick!==d.tick||h?.displayed?.sequence!==d.sequence)return null;
 const completion=g?.actualR29SoftwareGpuQueue?.actualLastCompletedFrame??null;const exactGpuCompletion=completion?.actualGpuComplete===true&&completion.session===d.session&&completion.sequence===d.sequence&&completion.tick===d.tick;
 return {schema:'vc-r44-exact-visible-aim/1',exact_gpu_completion_observed:exactGpuCompletion,physical_presentation_latency_verified:false,session:n.session,native_sequence:n.sequence,native_tick:n.tick,displayed_sequence:d.sequence,displayed_tick:d.tick,tick_lag:n.tick-d.tick,sequence_lag:n.sequence-d.sequence,last_render_age_ms:now-v.wall,last_visible_lease_age_ms:now-l.wall,last_render:v,last_visible_lease:l};
}"""
