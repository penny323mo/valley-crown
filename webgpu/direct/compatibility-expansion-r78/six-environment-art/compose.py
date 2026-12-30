#!/usr/bin/env python3
"""Add real bounded current-meadow instances to exact R75 R70 scene."""
from pathlib import Path
import hashlib,sys,shutil
src,out=map(Path,sys.argv[1:3]);raw=src.read_bytes()
assert hashlib.sha256(raw).hexdigest()=='5887c097cfdcdb3ac1c6c717a976ecb03ddc8c149c0ae0945bfeb545c26155ab'
s=raw.decode()
def one(a,b):
 global s
 assert s.count(a)==1,(a[:90],s.count(a));s=s.replace(a,b)
one("import {createVisibleArtPriority} from './visible-art-priority-r70.mjs';","import {createVisibleArtPriority} from './visible-art-priority-r70.mjs';\nimport {createSixEnvironmentTufts} from './parallel-current-meadow-tufts-r78.mjs';")
one("let initTextures=[];","let initTextures=[],environmentTufts=null;")
one("const ground=new T.Mesh(new T.BufferGeometry(),materials);scene.add(ground);","const ground=new T.Mesh(new T.BufferGeometry(),materials);scene.add(ground);\n try{environmentTufts=createSixEnvironmentTufts(T,{scene,hdGround});}catch(e){const reason=String(e);environmentTufts={update(){return {status:'held',reason,actualTufts:0,actualTriangles:0,drawBatches:0,nativeMutation:false};},clear(){},dispose(){}};}")
one("function resetWorld(){visibleArt.reset();","function resetWorld(){environmentTufts?.clear();visibleArt.reset();")
one("const contact=contactGrade.apply(a,ground.geometry,rend,live);","const environmentArt=environmentTufts.update(a,rend);\n  const contact=contactGrade.apply(a,ground.geometry,rend,live);")
one("receipt={actualR55WorkerLinen:r55WorkerLinen.read(),","receipt={actualR78Environment:environmentArt,actualR55WorkerLinen:r55WorkerLinen.read(),")
one("pool.dispose();ground.geometry.dispose();","pool.dispose();environmentTufts?.dispose();ground.geometry.dispose();")
one("}catch(e){for(const t of initTextures)","}catch(e){environmentTufts?.dispose();for(const t of initTextures)")
out.mkdir(parents=True,exist_ok=True);p=out/'compatibility-parallel-scene-r78-environment.mjs';p.write_text(s)
if out.resolve()!=Path(__file__).with_name('runtime').resolve():shutil.copy2(Path(__file__).with_name('runtime')/'parallel-current-meadow-tufts-r78.mjs',out/'parallel-current-meadow-tufts-r78.mjs')
print(hashlib.sha256(p.read_bytes()).hexdigest())
