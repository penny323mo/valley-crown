#!/usr/bin/env python3
"""R35: native-derived visual body settling and material-specific worker cargo.
Replay on exact R34 (or composited next scene). No direct file or release mutation.
"""
from pathlib import Path

def once(s,a,b):
    if s.count(a)!=1:
        raise ValueError(f"R35 unit anchor absent/ambiguous: {a[:120]}")
    return s.replace(a,b,1)

def transform_scene(s):
    s=once(s,'import {createActualSelectionBatches} from "./compatibility-actual-selection-r15.mjs";',
'''import {createActualSelectionBatches} from "./compatibility-actual-selection-r15.mjs";
import {prepareR35Body,resetR35Body,observeR35Body,advanceR35Body,confirmR35Body,createR35CargoSupport} from "./compatibility-native-worker-cargo-motion-r35.mjs";''')
    s=once(s,'  const clips=new Map(t.animations.map(c=>[c.name,c])),mixer=clips.size?new T.AnimationMixer(node):null;',
'''  const r35Body=t.row.category==="actor"&&t.unitDetail?prepareR35Body(node,t.row.key,t.row.sha256):null;
  const clips=new Map(t.animations.map(c=>[c.name,c])),mixer=clips.size?new T.AnimationMixer(node):null;''')
    s=once(s,'nativeExactCurrentClip:false,nativeFallbackPaused:false,r22ImmutableStatic:',
              'nativeExactCurrentClip:false,nativeFallbackPaused:false,r35Body,r22ImmutableStatic:')
    s=once(s,' function discard(id){const g=live.get(id);',
              ' const r35CargoSupport=createR35CargoSupport();\n function discard(id){const g=live.get(id);')
    s=once(s,'  row.node.position.fromArray(a.world);if(typeof a.yaw==="number")row.node.rotation.y=a.yaw;',
'''  resetR35Body(row,false);r35CargoSupport.clear(row);
  row.node.position.fromArray(a.world);if(typeof a.yaw==="number")row.node.rotation.y=a.yaw;''')
    s=once(s,'   if(pose)return {...pose,unit_surface_detail:row.unitDetail};',
'''   if(pose){
    const inView=cameraVisible(s.view,a.world);
    const actualR35BodyMotion=observeR35Body(row,a,s,performance.now(),inView,pose.exact);
    const actualR35NativeCargo=r35CargoSupport.sync(row,a,s,inView,pose.exact);
    return {...pose,unit_surface_detail:row.unitDetail,actualR35BodyMotion,actualR35NativeCargo};
   }''')
    s=once(s,'   resetNativePose(row);','   resetNativePose(row);resetR35Body(row);')
    s=once(s,'else if(!row.nativeFallbackPaused)row.mixer?.update(dt);if(row.mounted)',
              'else if(!row.nativeFallbackPaused)row.mixer?.update(dt);advanceR35Body(row,now);if(row.mounted)')
    s=once(s,'for(const row of live.values())confirmNativePoseFrame(row);',
              'for(const row of live.values()){confirmNativePoseFrame(row);confirmR35Body(row);}')
    s=once(s,'disposeR21FieldKit();disposeR22WorkerKit();disposeR24Weapon();',
              'disposeR21FieldKit();disposeR22WorkerKit();disposeR24Weapon();r35CargoSupport.dispose();')
    return s

def overlay(src):
    return {'runtime/compatibility-native-worker-cargo-motion-r35.mjs':(Path(__file__).parent/'compatibility-native-worker-cargo-motion-r35.mjs').read_bytes()}
