from pathlib import Path
import hashlib,sys
P0,Q,O=map(Path,sys.argv[1:]);H=lambda b:hashlib.sha256(b).hexdigest()
def one(s,a,b):
 assert s.count(a)==1,(a,s.count(a));return s.replace(a,b,1)
l=(Q/'current-completed-storehouse.mjs').read_bytes();assert H(l)=='c3bff211d12c9a5f88a5c09598190409312ffa4dea062f09da24ca39763247cb'
dy=(P0/'runtime/dynamic-battle-scene.mjs').read_text();hh=(P0/'runtime/hosted-integrate.mjs').read_text();launch=(P0/'vc-launch.js').read_text();cfg=(P0/'vc-static-config.js').read_text()
assert H(dy.encode())=='4137170da84903584a6e3c7c0fc389f881f86488e98a210071af39fb22c0327b' and H(hh.encode())=='62aff6176f5fb6b9b4a82279fb1337607aa1fbb8d5ddd97d0248eee81206edbc' and H(launch.encode())=='e1ce9469b0f9606c8c9703a90e859295d005a73a180f49e022d7ba19cbc26ee0' and H(cfg.encode())=='8730712bda1f5410d87401f57a7514a369eba6682af25188856c0c853a594e80'
d=dy;d="import {loadCurrentCompletedStorehouse} from './current-completed-storehouse.mjs';\n"+d
d=one(d,'candidateNativeConstructionProgressArt=false,nativeConstructionStageBase=null','candidateNativeConstructionProgressArt=false,candidateCompletedStorehouse=false,completedStorehouseBase=null,completedStorehouseManifestPin=null,nativeConstructionStageBase=null')
x=' const stageArtV2=candidateNativeConstructionSourceArt?await createNativeConstructionSourceArt({renderer,base:nativeConstructionStageBase,manifestPin:nativeConstructionStageManifestPin,prototypePin:nativeConstructionStagePrototypePin,progressArt:candidateNativeConstructionProgressArt}):null;'
d=one(d,x,x+'''
 if(typeof candidateCompletedStorehouse!=="boolean"||candidateCompletedStorehouse&&(!candidateNativeConstructionProgressArt||!completedStorehouseBase||!completedStorehouseManifestPin||expectedBackend!=="webgpu"))throw Error("HOLD explicit actual current complete storehouse source profile");
 const storehouseSource=candidateCompletedStorehouse?await loadCurrentCompletedStorehouse({renderer,base:completedStorehouseBase,manifestPin:completedStorehouseManifestPin}):null;''')
d=one(d,'actualWarehouseComplete:false','actualWarehouseComplete:!!storehouseSource')
d=one(d,"['actual-native-construction-v2','actual-stable-completed-source'].includes(d.delegate)","(['actual-native-construction-v2','actual-stable-completed-source'].includes(d.delegate)||d.delegate==='actual-warehouse-completed-source'&&!!storehouseSource)")
d=one(d,"   if(stableSource&&kind==='site'&&a.kind==='stable'){",'''   if(storehouseSource&&kind==='site'&&a.kind==='storehouse'&&a.done){
    const near=cameraVisible(s.view,a.world)||a.footprint?.some(c=>[0,2].some(y=>cameraVisible(s.view,[c[0]*s.terrain.cell_m,y,c[1]*s.terrain.cell_m])));
    let r=live.get(id);
    try{
     if(r&&(r.key!=='actual-native-current-completed-storehouse'||!r.storehouseSource||!storehouseSource.canReuse(s,a,r.storehouseSource))){discard(id);r=null;}
     if(!r){const source=storehouseSource.mount(s,a);entityGroup.add(source.node);r={node:source.node,key:'actual-native-current-completed-storehouse',storehouseSource:source};live.set(id,r);}
     current.add(id);staticRows.push({id,kind:r.key,...r.storehouseSource.evidence});
    }catch(e){discard(id);if(near)missing.push({id,kind:'actual-native-current-completed-storehouse',reason:String(e)});}continue;
   }
   if(stableSource&&kind==='site'&&a.kind==='stable'){''')
d=one(d,'stageArtV2?.dispose();renderer.dispose();','stageArtV2?.dispose();storehouseSource?.dispose();renderer.dispose();')
h=one(hh,'candidateNativeConstructionProgressArt=false,nativeConstructionStageBase=null','candidateNativeConstructionProgressArt=false,candidateCompletedStorehouse=false,completedStorehouseBase=null,completedStorehouseManifestPin=null,nativeConstructionStageBase=null')
h=one(h,'candidateNativeConstructionProgressArt,nativeConstructionStageBase','candidateNativeConstructionProgressArt,candidateCompletedStorehouse,completedStorehouseBase,completedStorehouseManifestPin,nativeConstructionStageBase')
x='candidateNativeConstructionProgressArt:cfg.private_actual_native_construction_progress_art_opt_in===true,'
launch=one(launch,x,x+'candidateCompletedStorehouse:cfg.private_actual_completed_storehouse_opt_in===true,completedStorehouseBase:cfg.private_actual_completed_storehouse_opt_in===true?local("completed-storehouse/"):null,completedStorehouseManifestPin:cfg.private_actual_completed_storehouse_opt_in===true?{file:"storehouse-source-manifest.json",bytes:cfg.assets["completed-storehouse/storehouse-source-manifest.json"].bytes,sha256:cfg.assets["completed-storehouse/storehouse-source-manifest.json"].sha256}:null,')
files={'runtime/current-completed-storehouse.mjs':l,'runtime/dynamic-battle-scene.mjs':d.encode(),'runtime/hosted-integrate.mjs':h.encode(),'vc-launch.js':launch.encode()}
for n,b in files.items():
 print(n,len(b),H(b))
 if str(O)!='-':
  p=O/n;p.parent.mkdir(parents=True,exist_ok=True);assert not p.exists();p.write_bytes(b)
