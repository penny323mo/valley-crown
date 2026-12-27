#!/usr/bin/env python3
from pathlib import Path
import hashlib,json,sys,shutil
H=lambda b:hashlib.sha256(b).hexdigest()
BASE=Path("recovery-current-v281-829-LIVE-RIDGE-SOURCE/actual-829-private-candidate/package")
M="272635ee096afa03e600752035c30e3cfdb12191c75cfc43cb723c88e959427f"
P="391e98def1b00b24b50e896b5ded461d1e1a13d81460683f1869fe6739c2d4b0"
PRE={"vc-launch.js":"16d93cb22eb3e886c2c6de3bac74c3a34589e858c734883f531296550632946d","runtime/hosted-integrate.mjs":"56051a831495362a41f0024ae57d7696e30f6df0c53cd9f6832ac23a393131e7","runtime/dynamic-battle-scene.mjs":"ea6e80957fe9017ae0279559d5dc2e3486777a0dcf398b188eb43b276f5a47a4"}
def rep(s,a,b,count=1):
 assert s.count(a)==count,(a,s.count(a));return s.replace(a,b)
def transform(n,b):
 assert H(b)==PRE[n],n;s=b.decode("utf-8")
 if n=="vc-launch.js":
  logger="""// PRIVATE PROFILE-ONLY diagnostic. Bounded read-only timing of actual
// existing operations. No authority, visual quality, renderer options, or input changes.
const diagnosticProfile=(()=>{
 const rows=[],max=4096;let dropped=0,queueBusy=false,queueCounter=0;
 const context=s=>{if(!s?.active)return {session:s?.session??0,tick:s?.tick??null,sequence:s?.sequence??null,ownId:null,ownMode:null,ownCell:null};const id=s.hud?.selected?.length===1?s.hud.selected[0]:null,a=id===null?null:s.actors?.find(r=>r.id===id&&r.seat===s.seat);return {session:s.session,tick:s.tick,sequence:s.sequence,ownId:id,ownMode:a?.mode??null,ownCell:a?.cell?.slice()??null};};
 const record=(stage,start,ctx,extra=null)=>{const end=performance.now();if(rows.length===max){rows.shift();dropped++;}rows.push({stage,start,end,duration:end-start,context:ctx,extra});};
 const queue=(device,ctx,source)=>{if(!device?.queue?.onSubmittedWorkDone||++queueCounter%4!==0||queueBusy)return;queueBusy=true;const start=performance.now();device.queue.onSubmittedWorkDone().then(()=>{record("gpu.queue.checkpoint.wall",start,ctx,{source,actualAllPriorSubmittedWorkDone:true,notSingleFrameGpuTime:true});queueBusy=false;},e=>{record("gpu.queue.checkpoint.wall",start,ctx,{source,actualAllPriorSubmittedWorkDone:false,error:String(e),notSingleFrameGpuTime:true});queueBusy=false;});};
 Object.defineProperty(window,"ValleyCrownPrivateProfileStatus",{value:Object.freeze({read:()=>structuredClone({schema:"vc-private-source-stage-wall-clock-profile/1",rows,dropped,queueBusy,queueCounter,clock:"performance.now",actualNestedStageTimingsNotAdditive:true,actualQueueCheckpointsNeverAwaitedInRender:true,actualInstrumentationOverheadIncluded:true})}),writable:false,configurable:false});
 return Object.freeze({context,record,queue});
})();
"""
  assert s.startswith("(()=>{\n");s="(()=>{\n"+logger+s[len("(()=>{\n"):]
  s=rep(s,"    receive(encoded){\n      try{\n        const p=JSON.parse(encoded);","    receive(encoded){\n      const profileReceive=performance.now();let profileContext=diagnosticProfile.context(snapshot);\n      try{\n        const profileParse=performance.now();const p=JSON.parse(encoded);diagnosticProfile.record('bridge.json.parse',profileParse,diagnosticProfile.context(p.snapshot));")
  s=rep(s,"        const next=validateSnapshot(raw,{nonwoodArt,logisticsProbe,ashSettlementArt,outpostStockPresentation,nativeRidgeArt});","        const profileValidate=performance.now();const next=validateSnapshot(raw,{nonwoodArt,logisticsProbe,ashSettlementArt,outpostStockPresentation,nativeRidgeArt});profileContext=diagnosticProfile.context(next);diagnosticProfile.record('bridge.validate.current_wire',profileValidate,profileContext);")
  s=rep(s,"      }catch(e){clearArt();queueMicrotask(()=>onError(e));}\n    },","      }catch(e){clearArt();queueMicrotask(()=>onError(e));}finally{diagnosticProfile.record('bridge.receive.total',profileReceive,profileContext);}\n    },")
  s=rep(s,"game=await module.openActualHostedGame({client,","game=await module.openActualHostedGame({diagnosticProfile,client,")
 elif n.endswith("hosted-integrate.mjs"):
  s=rep(s,"export async function openActualHostedGame({client,","export async function openActualHostedGame({diagnosticProfile=null,client,")
  s=rep(s,"scene=await createDynamicBattle({canvas:view.canvas,","scene=await createDynamicBattle({diagnosticProfile,canvas:view.canvas,")
  s=rep(s," function render(now){\n  if(closed)return;"," function render(now){\n  if(closed)return;const profileOuter=performance.now(),profileContext=diagnosticProfile?.context(client.snapshot);")
  s=rep(s,"latest=scene.sync(s,now);displayedSnapshot=s;view.sync(s,latest);lastFrame=now;renewDraw(s);onEvidence({kind:\"scene-snapshot\",...latest});","const profileScene=performance.now();latest=scene.sync(s,now);diagnosticProfile?.record('hosted.scene.sync.outer',profileScene,profileContext);displayedSnapshot=s;const profileView=performance.now();view.sync(s,latest);diagnosticProfile?.record('hosted.console.sync',profileView,profileContext);lastFrame=now;const profileLease=performance.now();renewDraw(s);diagnosticProfile?.record('hosted.draw_lease.renew',profileLease,profileContext);const profileEvidence=performance.now();onEvidence({kind:\"scene-snapshot\",...latest});diagnosticProfile?.record('hosted.evidence.callback',profileEvidence,profileContext);")
  s=rep(s,"try{scene.frame?.(now);lastFrame=now;renewDraw(s);}","try{const profileFrame=performance.now();scene.frame?.(now);diagnosticProfile?.record('hosted.scene.frame.outer',profileFrame,profileContext);lastFrame=now;renewDraw(s);}")
  s=rep(s,"  }raf=requestAnimationFrame(render);\n }","  }raf=requestAnimationFrame(render);diagnosticProfile?.record('hosted.render_callback.total',profileOuter,profileContext);\n }")
 else:
  s=rep(s,"export async function createDynamicBattle({canvas,","export async function createDynamicBattle({diagnosticProfile=null,canvas,")
  s=rep(s,"let terrainInfo=null;","let terrainInfo=null,lastProfileContext=null;")
  s=rep(s,"async firstFrameEvidence(){if(actualBackend===\"webgpu\")await device.queue.onSubmittedWorkDone();else gl.finish();return","async firstFrameEvidence(){const p=performance.now();if(actualBackend===\"webgpu\")await device.queue.onSubmittedWorkDone();else gl.finish();diagnosticProfile?.record('gpu.first_frame.queue_wait.wall',p,lastProfileContext,{actualExistingStartupGate:true,notSingleFrameGpuTime:true});return")
  s=rep(s,"},sync(s,now=performance.now()){\n","},sync(s,now=performance.now()){\n  const pSync=performance.now(),pc=diagnosticProfile?.context(s);lastProfileContext=pc;\n")
  s=rep(s,"const fog=s.terrain.current_b64+\"|\"+s.terrain.explored_b64+\"|\"+s.terrain.known_terrain_b64;if(fog!==lastFog){terrainInfo=rebuildTerrain(s);lastFog=fog;}","const pTerrain=performance.now(),fog=s.terrain.current_b64+\"|\"+s.terrain.explored_b64+\"|\"+s.terrain.known_terrain_b64,terrainChanged=fog!==lastFog;if(terrainChanged){terrainInfo=rebuildTerrain(s);lastFog=fog;}diagnosticProfile?.record('terrain.logical_geometry',pTerrain,pc,{changed:terrainChanged});")
  s=rep(s,"  const ashArt=ash?.sync(s)??null;\n  const outpostArt=outpost?.sync(s)??null;\n  const art=pilot?.sync(s)??null,terrainArt=newTerrain?.update(s)??null,woodsArt=woods?.sync(s)??null,nonwoodArt=nonwood?.sync(s)??null;","  const pStaticArt=performance.now(),ashArt=ash?.sync(s)??null;\n  const outpostArt=outpost?.sync(s)??null;\n  const art=pilot?.sync(s)??null;diagnosticProfile?.record('static.source_architecture.sync',pStaticArt,pc);\n  const pPbr=performance.now(),terrainArt=newTerrain?.update(s)??null;diagnosticProfile?.record('terrain.pbr.update',pPbr,pc);\n  const pWoods=performance.now(),woodsArt=woods?.sync(s)??null;diagnosticProfile?.record('terrain.woodland.sync',pWoods,pc);\n  const pNonwood=performance.now(),nonwoodArt=nonwood?.sync(s)??null;diagnosticProfile?.record('terrain.nonwood.sync',pNonwood,pc);")
  s=rep(s,"  const barracksArt=barracksPilot?.sync(s)??null,barracksIds=new Set(barracksArt?.rendered?.map(x=>x.id)??[]);","  const pBarracks=performance.now(),barracksArt=barracksPilot?.sync(s)??null,barracksIds=new Set(barracksArt?.rendered?.map(x=>x.id)??[]);diagnosticProfile?.record('static.barracks.sync',pBarracks,pc);")
  s=rep(s,"  for(const a of s.actors){","  const pActors=performance.now();\n  for(const a of s.actors){")
  s=rep(s,"  for(const [kind,list] of [[\"keep\",s.keeps]","  diagnosticProfile?.record('actors.sync',pActors,pc,{actorRows:actors.length});const pStatics=performance.now();\n  for(const [kind,list] of [[\"keep\",s.keeps]")
  s=rep(s,"  const contact=candidateArchitectureContact?newTerrain.updateArchitectureContact(s,pilotGroup,[...(art?.rendered??[]),...(barracksArt?.rendered??[])]):null;\n  const lighting=director?.update(cam,s)??null;\n  const currentFogVeil=veil?.update(s,cam)??null,currentTufts=tufts?.update(s,terrainArt)??null;","  diagnosticProfile?.record('static.entities.sync',pStatics,pc,{staticRows:staticRows.length});const pContact=performance.now(),contact=candidateArchitectureContact?newTerrain.updateArchitectureContact(s,pilotGroup,[...(art?.rendered??[]),...(barracksArt?.rendered??[])]):null;diagnosticProfile?.record('terrain.architecture_contact',pContact,pc);\n  const pShadow=performance.now(),lighting=director?.update(cam,s)??null;diagnosticProfile?.record('lighting.shadow_fit.cpu',pShadow,pc,{casterMeshes:lighting?.actual_caster_meshes??null,casterTriangles:lighting?.actual_caster_triangles??null,notShadowGpuPassTime:true});\n  const pVeil=performance.now(),currentFogVeil=veil?.update(s,cam)??null,currentTufts=tufts?.update(s,terrainArt)??null;diagnosticProfile?.record('terrain.fog_veil_and_tufts',pVeil,pc);")
  s=rep(s,"  const nativeRidgeArt=ridge?.sync(s)??null;\n  renderer.info.reset();renderer.render(scene,cam);","  const pRidge=performance.now(),nativeRidgeArt=ridge?.sync(s)??null;diagnosticProfile?.record('terrain.ridge.sync.immediate',pRidge,pc,{actualAsyncWorkMayContinue:true});\n  const pRender=performance.now();renderer.info.reset();renderer.render(scene,cam);diagnosticProfile?.record('renderer.render.wall',pRender,pc,{source:'scene.sync',draws:renderer.info.render.drawCalls??renderer.info.render.calls??null,notGpuFrameTime:true});diagnosticProfile?.queue(device,pc,'scene.sync');")
  s=rep(s,"return lastEvidence;\n },frame(now=performance.now())","diagnosticProfile?.record('scene.sync.total',pSync,pc);return lastEvidence;\n },frame(now=performance.now())")
  s=rep(s,"if(!activeScope||!lastEvidence)return null;const dt=","if(!activeScope||!lastEvidence)return null;const pFrame=performance.now(),pc=lastProfileContext,pAnim=performance.now(),dt=")
  s=rep(s,"renderer.info.reset();renderer.render(scene,cam);const nativeRidgeArt=ridge?.evidence()??null;","diagnosticProfile?.record('actors.animation.frame',pAnim,pc);const pRender=performance.now();renderer.info.reset();renderer.render(scene,cam);diagnosticProfile?.record('renderer.render.wall',pRender,pc,{source:'scene.frame',draws:renderer.info.render.drawCalls??renderer.info.render.calls??null,notGpuFrameTime:true});diagnosticProfile?.queue(device,pc,'scene.frame');const nativeRidgeArt=ridge?.evidence()??null;")
  s=rep(s,"return {source_sequence:lastEvidence.sequence,...(ridge?","diagnosticProfile?.record('scene.frame.total',pFrame,pc);return {source_sequence:lastEvidence.sequence,...(ridge?")
 return s.encode("utf-8")
def closure(root,files):
 assert {p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()}==set(files)
 for n,r in files.items():
  b=(root/n).read_bytes();assert len(b)==r["bytes"] and H(b)==r["sha256"],n
def bins(root,local=False):
 out={}
 for n in PRE:
  b=(root/n).read_bytes()
  if local and n=="vc-launch.js":
   old=Path("recovery-current-829-ACTIVE-MASK-PERFORMANCE-SOURCE/bind-exact-active-mask-decoder.py").read_text()
   env={};exec(old[:old.index("if len(sys.argv)==1:")],env);b=env["transform"](n,b)
  out[n]=transform(n,b)
 return out
def pins(bs):return {n:{"preimage":PRE[n],"bytes":len(v),"sha256":H(v)} for n,v in bs.items()}
if len(sys.argv)==1:
 bs=bins(BASE,True);print(json.dumps(pins(bs),sort_keys=True));sys.exit(0)
root,mf,out=map(Path,sys.argv[1:]);raw=mf.read_bytes();assert H(raw)==M;m=json.loads(raw);assert m["file_count"]==829 and len(m["files"])==829 and m["files"]["index.pck"]["sha256"]==P and not m["public"] and not m["publish"]
closure(root,m["files"]);assert not out.exists();bs=bins(root);changes=pins(bs);shutil.copytree(root,out/"package")
files=dict(m["files"])
for n,b in bs.items():(out/"package"/n).write_bytes(b);files[n]={"bytes":len(b),"sha256":H(b)}
assert set(files)==set(m["files"]) and sum(files[k]!=m["files"][k] for k in files)==3
m.update(files=files,payload_bytes=sum(v["bytes"] for v in files.values()),schema="vc-private-829-optimized-profile-only-stage-observation/1",actual_prior_optimized_manifest_sha256=M,actual_profile_only_changed=changes,actual_no_product_visual_or_native_rules_change=True,actual_profile_only_pending=True,public=False,publish=False)
closure(out/"package",files);raw=(json.dumps(m,sort_keys=True,indent=2,ensure_ascii=False)+"\n").encode("utf-8");(out/"manifest.json").write_bytes(raw);print(json.dumps({"manifest_sha256":H(raw),"file_count":829,"payload_bytes":m["payload_bytes"],"changes":changes},sort_keys=True))
