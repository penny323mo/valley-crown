import json,hashlib,statistics,sys
from pathlib import Path
p=Path(sys.argv[1] if len(sys.argv)>1 else '/tmp/vc-r41-four-smoke/receipt.json');raw=p.read_bytes();v=json.loads(raw);a=v['frame_trace']['tail']
by={r[12]:r for r in a}
def summary(x):return {'samples':len(x),'min_ms':round(min(x),3),'median_ms':round(statistics.median(x),3),'max_ms':round(max(x),3),'total_ms':round(sum(x),3)}
def paired(first,last,by_frame=True):
 if by_frame:
  m={r[2]:r for r in a if r[1]==first};return [r[0]-m[r[2]][0] for r in a if r[1]==last and r[2] in m]
 return [by[r[12]+1][0]-r[0] for r in a if r[1]==first and by.get(r[12]+1,[None,None])[1]==last]
prepare=paired('scene-sync-enter','render-call-enter');render=paired('render-call-enter','render-call-return');validation=paired('native-json-parsed','native-snapshot-return',False);parse=paired('native-receive-enter','native-json-parsed',False)
q=v['resource_before']['state']['rasterBudget'];stop=v['runtime_stop']['actualRenderDiagnostics']['actualR29SoftwareGpuQueue']
print(json.dumps({'scope':'Retained actual R41 cloud SwiftShader trace; no new actual browser; no cause attribution to terrain cache','receipt_sha256':hashlib.sha256(raw).hexdigest(),'scene_cpu_prepare':summary(prepare),'render_call_cpu_wall':summary(render),'parse_packet':summary(parse),'validate_packet':summary(validation),'actual_4p_native_packet_length_range':[min(r[11] for r in a if r[1]=='native-receive-enter'),max(r[11] for r in a if r[1]=='native-receive-enter')],'actual_pending_polls':sum(r[1]=='gpu-poll-result' and r[10]=='pending' for r in a),'actual_ready_polls':sum(r[1]=='gpu-poll-result' and r[10]=='ready' for r in a),'actual_raster':{k:q[k] for k in ['pixelRatio','actualFramebuffer','lastObservedFenceLatencyMs','lastObservedDrawCadenceMs']},'actual_total_submissions_at_stop':stop['actualGpuSubmissions'],'actual_total_pending_deferrals_at_stop':stop['actualPendingDeferrals'],'actual_hold_count':v['frame_trace']['holdDumpCount'],'limitation':'Scene preparation is measured but individual terrain, actor, texture, and scene-art slots were not measured. New regroup optimization is source-derived and separately parity-tested, not proven cause of GPU wait or speed gain. Exact real stage per-pass counter is required in R42.'},indent=2))
