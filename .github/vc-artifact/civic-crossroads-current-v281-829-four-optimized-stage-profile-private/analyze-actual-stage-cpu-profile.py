#!/usr/bin/env python3
from pathlib import Path
from collections import defaultdict
import hashlib,json,sys,statistics,math
H=lambda b:hashlib.sha256(b).hexdigest()
root=Path(sys.argv[1]);receipt_raw=(root/"receipt.json").read_bytes();r=json.loads(receipt_raw);assert r["complete"] and not r["public"] and not r["errors"] and not r["actualUnexpectedSafeHoldMarkers"] and r["manifest_sha256"]=="a499b4d9635d024799834819f1bb96b9812bda3f2d3f0b0f2ef2b1341fc41347"
p=r["actualStageProfile"];assert p["complete"] and p["actualNoStorageMutation"] and p["actualNoPaidAction"]
def load(pin):
 raw=(root/pin["file"]).read_bytes();assert len(raw)==pin["bytes"] and H(raw)==pin["sha256"];return json.loads(raw)
def stats(v):
 v=sorted(v);assert v and all(n>=0 and math.isfinite(n) for n in v)
 return {"count":len(v),"totalWallMs":sum(v),"medianWallMs":statistics.median(v),"p95WallMs":v[math.ceil(len(v)*.95)-1],"maxWallMs":v[-1]}
def cpu(c):
 nodes={n["id"]:n for n in c["nodes"]};parent={}
 for n in c["nodes"]:
  for q in n.get("children",[]):assert q not in parent;parent[q]=n["id"]
 samples=c["samples"];delta=c["timeDeltas"];assert len(samples)==len(delta)>0 and all(n>=0 for n in delta)
 def key(i):
  f=nodes[i]["callFrame"];u=f.get("url","");u=u.split("/")[-1] if "/" in u else u
  return (u,f.get("functionName",""),f.get("lineNumber",-1),f.get("columnNumber",-1))
 selftime=defaultdict(float);inc=defaultdict(float);cat=defaultdict(float)
 def classify(k):
  u,name,*_=k
  if "wasm" in u.lower() or "wasm-function" in name:return "native_wasm"
  if u.startswith("three.") or "webgpu" in u.lower() and "three" in u.lower():return "three_vendor"
  if u=="vc-launch.js":return "native_bridge_host"
  if u=="dynamic-battle-scene.mjs":return "dynamic_scene"
  if u=="hosted-integrate.mjs":return "hosted_render_loop"
  if "daylight" in u:return "shadow_fit_source"
  if "terrain" in u or "ridge" in u or "wood" in u:return "terrain_source"
  if "battle-console" in u:return "console_source"
  if name in ("(idle)","(program)","(garbage collector)"):return name
  return "other"
 for leaf,dt in zip(samples,delta):
  assert leaf in nodes;weight=dt/1000;f=key(leaf);selftime[f]+=weight;cat[classify(f)]+=weight
  seen=set();i=leaf
  while i is not None:
   k=key(i)
   if k not in seen:inc[k]+=weight;seen.add(k)
   i=parent.get(i)
 def top(m):return [{"file":k[0],"function":k[1],"line":k[2],"column":k[3],"sampledMs":v} for k,v in sorted(m.items(),key=lambda x:-x[1])[:30]]
 return {"sampleCount":len(samples),"sampledDeltasMs":sum(delta)/1000,"profileWallSpanMs":(c["endTime"]-c["startTime"])/1000,"selfTop":top(selftime),"inclusiveTopNotAdditive":top(inc),"selfClassSampledMs":dict(sorted(cat.items(),key=lambda x:-x[1])),"notGPUTime":True}
def phase(name):
 y=p[name];z=load(y["stage"]["file"]);cs=load(y["cpu"]);assert z["phase"]==name and z["actualNestedNotAdditive"] and z["actualProfilerInstrumentationOverheadIncluded"] and z["before"]==y["before"] and z["after"]==y["after"]
 rows=z["rows"];mode="idle" if name=="stable" else "move";selected=[]
 for x in rows:
  assert x["context"]["session"]==y["before"]["session"] and x["start"]>=y["before"]["browserClock"] and x["end"]<=y["after"]["browserClock"] and abs(x["duration"]-(x["end"]-x["start"]))<1e-5
  if x["context"]["ownMode"]==mode:selected.append(x)
 assert selected
 by=defaultdict(list);allby=defaultdict(list);render_source=defaultdict(list)
 for x in rows:
  allby[x["stage"]].append(x["duration"])
 for x in selected:
  by[x["stage"]].append(x["duration"])
  if x["stage"]=="renderer.render.wall":render_source[x["extra"]["source"]].append(x["duration"])
 assert "renderer.render.wall" in by and "scene.sync.total" in by and "lighting.shadow_fit.cpu" in by
 details={k:stats(v) for k,v in by.items()};components=[k for k in details if k.startswith(("terrain.","static.","actors.","lighting.","renderer.render."))]
 ranking=sorted(({"stage":k,**details[k]} for k in components),key=lambda x:-x["medianWallMs"])
 caster=[x["extra"] for x in selected if x["stage"]=="lighting.shadow_fit.cpu" and x["extra"]]
 return {"actualSelectedMode":mode,"actualIntervalBrowserMs":y["after"]["browserClock"]-y["before"]["browserClock"],"actualNativeTickAdvance":y["after"]["tick"]-y["before"]["tick"],"actualAllRowCount":len(rows),"actualSelectedModeRowCount":len(selected),"stageRowsFile":y["stage"]["file"],"cpuProfileFile":y["cpu"],"selectedModeStageWall":details,"allIntervalStageWall":{k:stats(v) for k,v in allby.items()},"actualSceneComponentMedianRanking":ranking,"actualRendererSourceWall":{k:stats(v) for k,v in render_source.items()},"actualShadowCasterSamples":caster,"actualCpuProfile":cpu(cs),"actualNestedTimingsNotAdditive":True,"actualGPUQueueWallIncludesAllSubmittedWorkAndCallbackScheduling":True,"actualProfilerAndInstrumentationOverheadIncluded":True}
assert p["stable"]["actualSelectedOwnIdleOnly"] and p["stable"]["before"]["own"]["cell"]==p["stable"]["after"]["own"]["cell"]
move=p["moving"]["actualOneNativeMove"];assert move["actualTrustedNativeTapOnce"] and p["moving"]["actualArrival"]["cell"]==move["plan"]["cell"] and move["actual"]["current"]["status"]=="已落移動指令。"
result={"schema":"vc-current-actual-profile-stage-and-cdp-sampled-main-thread-analysis/1","actualReceiptSha256":H(receipt_raw),"actualStableSelectedActor":phase("stable"),"actualMovingSelectedActor":phase("moving"),"actualVerifiedOneContextMoveAndArrival":True,"actualPublic":False,"actualNoIPhoneOrGPUFrameTimeClaim":True,"actualCpuProfileSamplingMayAttributeNativeBlockingToCaller":True}
out=root/"actual-profile-stage-analysis.json";out.write_bytes((json.dumps(result,indent=2,sort_keys=True,ensure_ascii=False)+"\n").encode());print(json.dumps(result,ensure_ascii=False))
