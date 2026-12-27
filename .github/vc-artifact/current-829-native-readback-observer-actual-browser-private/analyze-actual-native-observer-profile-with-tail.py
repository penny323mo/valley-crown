#!/usr/bin/env python3
from pathlib import Path
from collections import defaultdict
import hashlib,json,sys,statistics,math
H=lambda b:hashlib.sha256(b).hexdigest()
root=Path(sys.argv[1]);receipt_raw=(root/"receipt.json").read_bytes();r=json.loads(receipt_raw);assert r["complete"] and not r["public"] and not r["errors"] and not r["actualUnexpectedSafeHoldMarkers"] and r["manifest_sha256"]==H(Path(sys.argv[2]).read_bytes()) and r["schema"]=="vc-current-exact-static-829-native-readback-source-and-shape-profile-actual/1"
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
def observed_window(name,y,z):
 w=z['actualNativeReadbackWindow'];assert w['phase']==name and w['actualSameNativeSession']==y['before']['session']==y['after']['session']
 marks=w['markers'];assert len(marks)>1 and marks[0]['tick']==y['before']['tick'] and marks[-1]['tick']==y['after']['tick'] and all(x['session']==w['actualSameNativeSession'] for x in marks)
 delta={}
 for n in ['texture','district','outpost','stage','ridge']:
  for x,y0 in zip(marks,marks[1:]):
   assert y0[n]['calls']>=x[n]['calls'] and y0[n]['usec']>=x[n]['usec']
  delta[n]={'calls':marks[-1][n]['calls']-marks[0][n]['calls'],'usec':marks[-1][n]['usec']-marks[0][n]['usec']}
 assert delta==w['nativeDelta'] and delta==y['stage']['actualNativeReadbackWindowSummary']['nativeDelta']
 a,b=y['before']['actualGLGetterObservation'],y['after']['actualGLGetterObservation'];assert a['schema']==b['schema']=='vc-actual-webgl-getter-shape-counts/1' and a['dropped']==b['dropped']==0 and b['at']>=a['at']
 key=lambda x:json.dumps([x['name'],x['identity'],x['argsShape']],sort_keys=True,separators=(',',':'))
 prior={key(x):x for x in a['rows']};rows=[]
 for x in b['rows']:
  p0=prior.get(key(x),{'calls':0,'wallMs':0,'throws':0})
  c=x['calls']-p0['calls'];t=x['wallMs']-p0['wallMs'];e=x['throws']-p0['throws'];assert c>=0 and t>=0 and e>=0
  if c:rows.append({'name':x['name'],'identity':x['identity'],'argsShape':x['argsShape'],'calls':c,'wallMs':t,'throws':e})
 assert rows==w['glDelta']['rows']==y['stage']['actualNativeReadbackWindowSummary']['glDelta']['rows']
 by={}
 for x in rows:
  k=x['name'];z0=by.setdefault(k,{'calls':0,'wallMs':0,'throws':0});z0['calls']+=x['calls'];z0['wallMs']+=x['wallMs'];z0['throws']+=x['throws']
 assert by.get('getBufferSubData',{}).get('calls',0)>0 or by.get('readPixels',{}).get('calls',0)>0
 fg=z['actualForegroundFrameGapWindow'];assert fg['schema']=='vc-actual-foreground-raf-wall-gaps/1' and fg['actualCallbackWallClock'] and fg['notCappedSimulationDelta'] and fg['notGPUFrameTime'] and fg['completeWindow'] and fg['windowStart']==y['before']['browserClock'] and fg['windowEnd']==y['after']['browserClock']
 gaps=[]
 for row in fg['rows']:
  assert row['visibility']=='visible' and row['start']>=fg['windowStart'] and row['end']<=fg['windowEnd'] and abs(row['gapMs']-(row['end']-row['start']))<1e-6
  gaps.append(row['gapMs'])
 gaps.sort();assert gaps and len(gaps)==y['stage']['actualForegroundFrameGapSummary']['sampleCount']
 frame={'actualSampleCount':len(gaps),'medianWallGapMs':statistics.median(gaps),'p99WallGapMs':gaps[math.ceil(len(gaps)*.99)-1],'worstWallGapMs':gaps[-1],'actualForegroundCallbackWallTime':True,'actualNotSimulationDelta':True,'actualNotGPUFrameTime':True,'actualInstrumentationOverheadIncluded':True}
 return {'actualForegroundFrameGaps':frame,'nativeSourceGetters':delta,'actualWebGLGetterShapes':rows,'actualWebGLMethods':by,'actualNativeMarkerCount':len(marks),'actualBoundaryWindowsAreObservedButNotExactSameCPUCallStack':True,'actualSourceCountersNestedInNativeWallNotAdditiveWithJSWall':True,'actualInstrumentationOverheadIncluded':True,'actualNoMobileGpuOrFPSClaim':True}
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
 return {"actualSelectedMode":mode,"actualIntervalBrowserMs":y["after"]["browserClock"]-y["before"]["browserClock"],"actualNativeTickAdvance":y["after"]["tick"]-y["before"]["tick"],"actualAllRowCount":len(rows),"actualSelectedModeRowCount":len(selected),"stageRowsFile":y["stage"]["file"],"cpuProfileFile":y["cpu"],"selectedModeStageWall":details,"allIntervalStageWall":{k:stats(v) for k,v in allby.items()},"actualSceneComponentMedianRanking":ranking,"actualRendererSourceWall":{k:stats(v) for k,v in render_source.items()},"actualShadowCasterSamples":caster,"actualCpuProfile":cpu(cs),"actualNativeReadbackWindow":observed_window(name,y,z),"actualNestedTimingsNotAdditive":True,"actualGPUQueueWallIncludesAllSubmittedWorkAndCallbackScheduling":True,"actualProfilerAndInstrumentationOverheadIncluded":True}
assert p["stable"]["actualSelectedOwnIdleOnly"] and p["stable"]["before"]["own"]["cell"]==p["stable"]["after"]["own"]["cell"]
move=p["moving"]["actualOneNativeMove"];assert move["actualTrustedNativeTapOnce"] and p["moving"]["actualArrival"]["cell"]==move["plan"]["cell"] and move["actual"]["current"]["status"]=="已落移動指令。"
result={"schema":"vc-current-actual-native-readback-source-and-shape-profile-analysis/1","actualReceiptSha256":H(receipt_raw),"actualStableSelectedActor":phase("stable"),"actualMovingSelectedActor":phase("moving"),"actualVerifiedOneContextMoveAndArrival":True,"actualPublic":False,"actualNoIPhoneOrGPUFrameTimeClaim":True,"actualCpuProfileSamplingMayAttributeNativeBlockingToCaller":True}
out=root/"actual-profile-stage-analysis.json";out.write_bytes((json.dumps(result,indent=2,sort_keys=True,ensure_ascii=False)+"\n").encode());print(json.dumps(result,ensure_ascii=False))
