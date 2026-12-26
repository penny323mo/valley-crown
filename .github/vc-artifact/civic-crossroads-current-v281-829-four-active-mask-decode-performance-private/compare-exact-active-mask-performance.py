#!/usr/bin/env python3
import json,hashlib,sys
from pathlib import Path
H=lambda b:hashlib.sha256(b).hexdigest()
p,q,out=map(Path,sys.argv[1:]);ba=p.read_bytes();bb=q.read_bytes();a=json.loads(ba);b=json.loads(bb)
for r,arm in [(a,"baseline"),(b,"candidate")]:
 assert r["complete"] and r["performanceArm"]==arm and not r["public"] and not r["errors"] and not r["actualUnexpectedSafeHoldMarkers"] and r["actual_practical_raw_selection"]
 x=r["actualPerformance"];assert x["complete"] and x["actualNoStorageMutation"] and x["actualOneNativeMove"]["actualTrustedNativeTapOnce"] and x["actualArrival"] and x["actualByteParity"]["allExact"] and len(x["actualByteParity"]["fields"])==8 and all(y["byteIdentical"] for y in x["actualByteParity"]["fields"]) and all(y["same"] for y in x["actualByteParity"]["outcomes"])
 assert x["actualMeasured"]["wallMs"]>=60000 and x["actualMeasured"]["nativeTicks"]>0 and x["actualMeasured"]["rafCallbackCount"]>1
assert a["manifest_sha256"]=="3b42c49e29dc7ec43f038dbbc5fa453d7b7c39233d80f3b314e7e5fb17f9bb25" and b["manifest_sha256"]=="272635ee096afa03e600752035c30e3cfdb12191c75cfc43cb723c88e959427f" and a["pck_sha256"]==b["pck_sha256"]=="391e98def1b00b24b50e896b5ded461d1e1a13d81460683f1869fe6739c2d4b0"
x=a["actualPerformance"];y=b["actualPerformance"]
def comparable(z):
 t=z["actualOneNativeMove"]["plan"];s=z["initialNative"];return {"selected":s["selected"],"actorCell":s["own"]["cell"],"actorKind":s["own"]["kind"],"targetCell":t["cell"],"view":s["view"],"initialDraws":s["draws"],"initialActors":s["actorCount"],"initialSites":s["siteCount"],"initialStocks":s["stockCount"]}
same_setup=comparable(x)==comparable(y);same_final_field_digests={r["name"]:r["sha256"] for r in x["actualByteParity"]["fields"]}=={r["name"]:r["sha256"] for r in y["actualByteParity"]["fields"]}
def measure(z):
 m=z["actualMeasured"];wall=m["wallMs"]/1000;d=m["cdpMetricDeltas"];return {"measured":m,"nativeTicksPerWallSecond":m["nativeTicks"]/wall,"longTaskMsPerWallSecond":m["longTaskTotalMs"]/wall,"taskCpuSecondsPerWallSecond":d["TaskDuration"]/wall if d["TaskDuration"] is not None else None,"scriptCpuSecondsPerWallSecond":d["ScriptDuration"]/wall if d["ScriptDuration"] is not None else None,"initialNative":{"tick":z["initialNative"]["tick"],"sequence":z["initialNative"]["sequence"],"draws":z["initialNative"]["draws"]},"finalNative":{"tick":z["finalNative"]["tick"],"sequence":z["finalNative"]["sequence"],"draws":z["finalNative"]["draws"]},"actualArrival":z["actualArrival"]}
result={"schema":"vc-signed-829-exact-mask-decode-paired-performance-observation/1","actual_same_host_sequential_signed_workflow":True,"actual_same_input_motion_setup":same_setup,"baseline_setup":comparable(x),"candidate_setup":comparable(y),"actual_final_wire_digests_same":same_final_field_digests,"baseline":{"receipt_sha256":H(ba),**measure(x)},"candidate":{"receipt_sha256":H(bb),**measure(y)},"actual_byte_parity_both_arms":True,"actual_raw_movement_and_arrival_both":True,"actual_event_loop_observation_only":True,"no_claim_renderer_gpu_frame_timing_or_iphone_fps":True,"no_controlled_equal_snapshot_speedup_claim":True,"public":False}
out.write_bytes((json.dumps(result,indent=2,sort_keys=True,ensure_ascii=False)+"\n").encode("utf-8"));print(json.dumps(result,ensure_ascii=False))
