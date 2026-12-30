#!/usr/bin/env python3
"""Compose a source-only private profiling overlay from exact R45 inputs.

No writes to base; fails on any nonexact source or ambiguous anchor.
Intended for new staging directory holding copies/hardlinks of the existing
R45 candidate. This script writes only new filenames, never replaces them.
Not run against any game package yet.
"""
import argparse, hashlib, json
from pathlib import Path
pins={
 'frontier-six-r45.html':'0c5a5b2e400902de8856bbaf833b179195622543729d2ff764d2a76eef6fcca0',
 'frontier-six-r39.js':'e3f56ee40e6f84371053db06692cfac15e2c8659547b11c6b2dfa1996dabd981',
 'runtime/compatibility-six-host-r45.mjs':'0d0de00200c72b98ffaaa1926dd8bac4b93a856094f1054e8f85ea4b9e46edc5',
 'runtime/compatibility-six-scene-r45.mjs':'734d39912d8bcd710e85584f862cf9e91742116e6666ba5184a6d561ff6ce0d1',
 'runtime/compatibility-six-work-pump-r40.mjs':'06fdd6ff46dde854021fa54aae2359827c87546d4a0634a31de3d55e5f340a79',
}
def sha(b):return hashlib.sha256(b).hexdigest()
def edit(s,old,new):
 if s.count(old)!=1:raise ValueError('nonunique anchor: '+old[:140])
 return s.replace(old,new,1)
def compose(base,out):
 source={}
 for p,want in pins.items():
  b=(base/p).read_bytes()
  if sha(b)!=want:raise ValueError('source sha mismatch: '+p)
  source[p]=b.decode('utf-8')
 result={}
 s=source['frontier-six-r45.html']
 s=edit(s,"<script type=\"module\">import {installSixHost} from './runtime/compatibility-six-host-r45.mjs';installSixHost();</script>", "<script type=\"module\">import {installTimingProfile} from './runtime/compatibility-six-timing-profile-r46.mjs';import {installSixHost} from './runtime/compatibility-six-host-r46-profile.mjs';installTimingProfile();installSixHost();</script>")
 s=edit(s,'<script src="frontier-six-r39.js"></script>','<script src="frontier-six-r46-profile-engine.js"></script>')
 result['frontier-six-r46-profile.html']=s
 s=source['frontier-six-r39.js']
 # Exact Emscripten callback boundary; preserve ABORT, early return, exceptions,
 # scheduler and post callbacks. 'wasm' includes synchronous inherited host calls.
 s=edit(s,'runIter(func){if(ABORT)return;for(var pre of MainLoop.preMainLoop){if(pre()===false){return}}callUserCallback(func);for(var post of MainLoop.postMainLoop){post()}checkStackCookie()}',
  'runIter(func){if(ABORT)return;const p=globalThis.__vcR46TimingProfile,q=p?.begin("native.iter");try{for(var pre of MainLoop.preMainLoop){if(pre()===false){return}}const w=p?.begin("native.wasm-callback");try{callUserCallback(func)}finally{p?.end(w)}for(var post of MainLoop.postMainLoop){post()}checkStackCookie()}finally{p?.end(q)}}')
 result['frontier-six-r46-profile-engine.js']=s
 s=source['runtime/compatibility-six-host-r45.mjs']
 s=edit(s,'./compatibility-six-scene-r45.mjs','./compatibility-six-scene-r46-profile.mjs')
 s=edit(s,' const doc=target.document,raf=',' const profile=target.__vcR46TimingProfile;\n const doc=target.document,raf=')
 s=edit(s,' function refresh(a){\n  a.frame=null;',' function refresh(a){\n  const profileRow=profile?.begin("host.raf-refresh",a.latestNative);try{\n  a.frame=null;')
 s=edit(s,'  if(owned(a)&&a.shown)a.frame=raf(()=>refresh(a));\n }','  if(owned(a)&&a.shown)a.frame=raf(()=>refresh(a));\n  }finally{profile?.end(profileRow)}\n }')
 s=edit(s,'  receive(encoded){\n   let s,p;','  receive(encoded){\n   const profileRx=profile?.begin("host.receive");try{\n   let s,p;')
 s=edit(s,"    p=JSON.parse(encoded);if(p?.schema!==PROTOCOL)throw Error('wrong native packet schema');const raw=p.snapshot;",
  """    const profileParse=profile?.begin("host.parse");try{p=JSON.parse(encoded)}finally{profile?.end(profileParse)}if(p?.schema!==PROTOCOL)throw Error('wrong native packet schema');const raw=p.snapshot;""")
 s=edit(s,'    s=authority.validate(raw);seen++;packetFault=null;lastPacketAt=now();',
  '    const profileValidate=profile?.begin("host.validate");try{s=authority.validate(raw);profile?.tag(profileValidate,s)}finally{profile?.end(profileValidate)}profile?.tag(profileRx,s);seen++;packetFault=null;lastPacketAt=now();')
 s=edit(s,'   setActive(s);\n  }\n };','   const profileActive=profile?.begin("host.set-active",s);try{setActive(s)}finally{profile?.end(profileActive)}\n   }finally{profile?.end(profileRx)}\n  }\n };')
 result['runtime/compatibility-six-host-r46-profile.mjs']=s
 s=source['runtime/compatibility-six-work-pump-r40.mjs']
 s=edit(s,'enqueue=queueMicrotask,now=clock','enqueue=queueMicrotask,now=clock,profile=null')
 s=edit(s,' function run(){\n  scheduled=false;if(!latest||disposed||failed)return;',
  ' function run(queuedProfile){\n  profile?.end(queuedProfile,latest);scheduled=false;const profileRun=profile?.begin("pump.run",latest);try{if(!latest||disposed||failed)return;')
 s=edit(s,"const a=latest;attempted=a;counts.drawStarted++;phase('draw');const at=now();",
  """const a=latest;attempted=a;counts.drawStarted++;const profilePhase=profile?.begin("pump.phase-draw",a);try{phase('draw')}finally{profile?.end(profilePhase)}const at=now();""")
 s=edit(s,'const value=draw(a);','let value;const profileDraw=profile?.begin("pump.draw",a);try{value=draw(a)}finally{profile?.end(profileDraw)}')
 s=edit(s,"rendered=a;revision++;counts.drawCompleted++;phase('presented');",
  """rendered=a;revision++;counts.drawCompleted++;const profilePresented=profile?.begin("pump.phase-presented",a);try{phase('presented')}finally{profile?.end(profilePresented)}""")
 s=edit(s,"   invalidateFrame('draw-fault');phase('draw-fault');hook(onFault,fault);return null;\n  }\n }",
  "   invalidateFrame('draw-fault');phase('draw-fault');hook(onFault,fault);return null;\n  }\n  }finally{profile?.end(profileRun)}\n }")
 s=edit(s,'scheduled=true;enqueue(run);','scheduled=true;const queuedProfile=profile?.begin("pump.queued",latest);enqueue(()=>run(queuedProfile));')
 result['runtime/compatibility-six-work-pump-r46-profile.mjs']=s
 s=source['runtime/compatibility-six-scene-r45.mjs']
 s=edit(s,'./compatibility-six-work-pump-r40.mjs','./compatibility-six-work-pump-r46-profile.mjs')
 s=edit(s,' const started=performance.now(),phase=',' const profile=globalThis.__vcR46TimingProfile;\n const started=performance.now(),phase=')
 s=edit(s,'  if(lastSession!==a.session){resetWorld();lastSession=a.session;}','  const profileGeo=profile?.begin("scene.geometry",a);try{\n  if(lastSession!==a.session){resetWorld();lastSession=a.session;}')
 s=edit(s,'  let wanted=new Set(),rend=[],missing=[];','  }finally{profile?.end(profileGeo)}\n  let wanted=new Set(),rend=[],missing=[];const profileActors=profile?.begin("scene.actors-and-fit",a);try{')
 s=edit(s,'  const contact=contactGrade.apply(a,ground.geometry,rend,live);\n  renderer.info.reset();renderer.render(scene,cam);','  }finally{profile?.end(profileActors)}\n  let contact;const profileContact=profile?.begin("scene.contact",a);try{contact=contactGrade.apply(a,ground.geometry,rend,live)}finally{profile?.end(profileContact)}\n  const profileRender=profile?.begin("scene.render-submit",a);try{renderer.info.reset();renderer.render(scene,cam)}finally{profile?.end(profileRender)}')
 s=edit(s,"  canvas.style.visibility='visible';\n  receipt={status:'R40_ACTUAL_SIX_READ_ONLY_PROJECTION'","  canvas.style.visibility='visible';\n  const profileReceipt=profile?.begin(\"scene.receipt\",a);try{receipt={status:'R40_ACTUAL_SIX_READ_ONLY_PROJECTION'")
 s=edit(s,'addedTriangles:0,addedDrawCalls:0}};\n }\n pump=createSixWorkPump({draw,invalidate,onPhase(state){','addedTriangles:0,addedDrawCalls:0}};\n  }finally{profile?.end(profileReceipt)}\n }\n pump=createSixWorkPump({profile,draw,invalidate,onPhase(state){')
 result['runtime/compatibility-six-scene-r46-profile.mjs']=s
 result['runtime/compatibility-six-timing-profile-r46.mjs']=(Path(__file__).parent/'compatibility-six-timing-profile-r46.mjs').read_text()
 if base.resolve()==out.resolve() or base.resolve() in out.resolve().parents:raise ValueError('refusing writes inside exact source')
 if out.exists() and any((out/p).exists() for p in result):raise ValueError('refusing overwrite of overlay route/files')
 out.mkdir(parents=True,exist_ok=True)
 for p,s in result.items():
  q=out/p;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(s.encode('utf-8'))
 print(json.dumps({'scope':'source-only timing profile alternate route; no native pck/wasm changes; not tested','input_pins':pins,'output_pins':{p:sha(s.encode('utf-8')) for p,s in result.items()}},indent=2))
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('base',type=Path);ap.add_argument('out',type=Path);a=ap.parse_args();compose(a.base,a.out)
