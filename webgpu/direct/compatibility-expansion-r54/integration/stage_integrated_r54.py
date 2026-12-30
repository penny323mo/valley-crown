#!/usr/bin/env python3
"""Additive private R54 source and 2K material scene. No browser, export or publishing."""
from pathlib import Path
import argparse, hashlib, json, os, importlib.util, subprocess, sys
HERE=Path(__file__).resolve().parent
BASE_MANIFEST=Path('/tmp/vc-r38-exact-stage/manifest.json')
BASE_MANIFEST_SHA='93bf3b58d5bb594ec6b3f5a7f44014028d86b7d586adcab6f93087154f24cb5e'
RECEIPTS={
 'r39-six-stage-vc-r39-six-preview.json':'0dc818d9b07c282091f5ed196835ec0be823cc55bbcb842fc3a15ece36018b90',
 'r40-six-stage-vc-r40-six-preview.json':'1156d5e83bfb3c04b22c7e3394844855e7a848c4ad2a1f5a1e17418ecec0d679',
 'r41-six-stage-vc-r41-six-preview.json':'d790865fbb542a6f5ef6f5f0b2ae74e008843d6fd3927f18891c40c104aba19a',
 'r42-six-stage-vc-r42-six-preview.json':'821d4ed9e7669712e878cdcaf66aa6cc9cb7770708e14df9b4679d47ca9fe06f',
 'r43-six-stage-vc-r43-six-preview.json':'33a17be73a4b3f3b2d4065d6d97fb7de2321b96d8db287d296d6172899e97986',
 'r44-six-stage-vc-r44-six-preview.json':'955d8dd3d0edd2f5b9fbff2bbf2c3b208cd6f1d74a6fd955381060c5d7813e09',
 'r45-six-stage-vc-r45-six-preview.json':'7ee66264fe19b25ea15a6810d97ea58d1d68dedfb1f68677e0a2d9f2a7a5c935',
 'parallel-pilot-stage-receipt.json':'5773bce59d712ebb1105cd4335f251a2f32f300c266d86ed90e9ed585256a30b',
 'parallel-art-stage-receipt-r47.json':'511499e2ca2de2eb30d677e19ac1ab152e503f29b40c3e0b98572f9b929fe92f',
 'parallel-full-stage-receipt-r48.json':'204d6ad73e9a72cb204a83bce880d1a76a9b44015c198a3de46d470579930de5',
}
NATIVE_MANIFEST='2deb0e705d2fb0c1222621d683560e9f340ea63135234fbbd28b53bd3381f1a3'
NATIVE_PACK={'bytes':58390640,'path':'frontier-six-r46-parallel-76e859804318be7ca2d238333530ef6ed36901759fd87147e75d6c2ac5bbc35b.pck','sha256':'76e859804318be7ca2d238333530ef6ed36901759fd87147e75d6c2ac5bbc35b'}
LANES={
 'keep':(Path('/tmp/vc-r53-prep/keep-ornament'),{'apply.py':'6ffc23b2981a8b7a699e0891c7b4f45257a60f58c37b69900f68dcc852dcb9ff','compatibility-parallel-warden-hall-r53.mjs':'c030648a6f3807f73478d06382cb074209736f43294a30b03ea19996ac224444'}),
 'terrain':(Path('/tmp/vc-r53-prep/parallel-terrain'),{'apply.py':'ca6628c5f589bedb668e8341baf53f4ce50a52ba8c4dee6c9f47a57f396d1113','parallel-ground-r53.mjs':'ac3d4ab1fd4045fa680bf8bdcc489b40324bc106cf7be877d6fadc2f88644533','compose-receipt.json':'59fdeba93dfe1f83810227763d7fe772e6501990e5b236c1b762a20345884de6'}),
 'lighting':(Path('/tmp/vc-r54-prep/quality-render'),{'apply.py':'921cc7bb1462432a0aaefca77285a728cbb233c4b547bc8f48f033eace665692','parallel-hardware-lighting-r54.mjs':'468e1bc62103329f5bc0639de07c3d8d8d7a57564a819520316e8f9b4e1699c8'}),
 'context':(Path('/tmp/vc-r53-prep/six-playable'),{'detached/compose-receipt.json':'da63629fb0464caa19f418b49b697de284f670b21c6d8a0cbb815e7dfdcc6ceb'}),
 'hd':(Path('/tmp/vc-r54-prep/hd-assets'),{'stage_assets.py':'bd5e2a4f16bcafc4751d97455d089f96074b1a01145e3f8c1b0eddbad0201855','hd-material-sources-r54.mjs':'1b3772ee8833f5132721dc46cede0bacfaec18f33929bdbe477b4dc29be21bed','hd-runtime-pins-r54.mjs':'2ee1ffd530c7517bed6371b976de736735335acd4077340d7bc61e8920de8910','hd-source-manifest-r54.json':'5316db5698127896b72240f0705269b80ef534e1e53d68b6c2a30c414a1d3261'}),
}
SCENE='runtime/compatibility-parallel-scene-r54-hq.mjs'
HOST='runtime/compatibility-parallel-host-r54-hq.mjs'
BOOT='runtime/boot_verified_parallel_r54_hq.mjs'
ROUTE='frontier-six-r54-parallel-hq-pilot.html'
RECEIPT='parallel-hq-stage-receipt-r54.json'
def rec(p):
 p=Path(p); h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return {'bytes':p.stat().st_size,'sha256':h.hexdigest()}
def br(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def claim(p,sha):
 if rec(p)['sha256']!=sha:raise ValueError('exact source pin mismatch '+str(p))
def once(s,a,b):
 if s.count(a)!=1:raise ValueError('R54 integrated exact single anchor '+a[:180])
 return s.replace(a,b,1)
def load_transform(name):
 p=LANES[name][0]/'apply.py';spec=importlib.util.spec_from_file_location('r54_'+name,p);mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod);return mod

def inherited(base,manifest=BASE_MANIFEST,receipt_dir=Path('/tmp')):
 claim(manifest,BASE_MANIFEST_SHA);pins=json.loads(manifest.read_text())['files']
 for i,(n,d) in enumerate(RECEIPTS.items()):
  p=(receipt_dir if i<7 else base)/n;claim(p,d);r=json.loads(p.read_text());adds=r['added'];assert not set(pins)&set(adds)
  pins.update(adds)
  if i>=7:pins[n]=rec(p)
 n=json.loads((base/'parallel-full-stage-receipt-r48.json').read_text());assert n['native_identity_unchanged'] and n['native_pack']==NATIVE_PACK and n['native_manifest_sha256']==NATIVE_MANIFEST
 claim(base/'parallel-pilot-manifest-r46.json',NATIVE_MANIFEST)
 assert set(pins)=={p.relative_to(base).as_posix() for p in base.rglob('*') if p.is_file()}
 for name,r in pins.items():
  if rec(base/name)!=r:raise ValueError('R48 exact inherited bytes '+name)
 return pins

def verify_lanes():
 src={}
 for lane,(d,rows) in LANES.items():
  src[lane]={}
  for n,h in rows.items():
   claim(d/n,h);src[lane][n]=rec(d/n)
 c=LANES['context'][0]/'detached';r=json.loads((c/'compose-receipt.json').read_text());assert r['prior_stage_sha256']==RECEIPTS['parallel-full-stage-receipt-r48.json'] and r['native_pack_unchanged']==NATIVE_PACK and r['native_manifest_sha256']==NATIVE_MANIFEST
 for n,row in r['new_files'].items():
  if rec(c/n)!=row:raise ValueError('exact context source mismatch '+n)
  src['context']['detached/'+n]=rec(c/n)
 return src

# Add real ground HD textures and proof of material identity, not a cosmetic label.
# All four maps are the official 2048 originals; old source set is exact fallback.
def transform_ground_hd(s):
 s=once(s,"import {loadHDWallSet,disposeHDTextures} from './hd-material-sources-r54.mjs';","import {loadHDWallSet,loadHDGroundSet,disposeHDTextures} from './hd-material-sources-r54.mjs';")
 a=""" phase('terrain-texture-fetch-decode');const tex=await Promise.allSettled([texture(assetBase,catalog.textures.meadow),texture(assetBase,catalog.textures.earth),...SIX_NORMAL_PINS.map(row=>texture(assetBase,row))]);
 initTextures=tex.filter(x=>x.status==='fulfilled').map(x=>x.value);
 if(tex.slice(0,2).some(x=>x.status==='rejected'))throw tex.slice(0,2).find(x=>x.status==='rejected').reason;
 const meadow=tex[0].value,earth=tex[1].value,grassNormal=tex[2].value??null,earthNormal=tex[3].value??null;
 const normalArt=SIX_NORMAL_PINS.map((p,i)=>({file:p.file,sha256:p.sha256,bytes:p.bytes,actualDecoded:tex[i+2].status==='fulfilled',failure:tex[i+2].status==='rejected'?String(tex[i+2].reason):null}));
 const materials=sixGroundMaterials(T,meadow,earth,grassNormal,earthNormal),artByKey=new Map();let groundArt=null;"""
 b=""" phase('terrain-texture-fetch-decode');let hdGround=null,hdGroundFault=null,tex=null,groundPins=null;
 try{hdGround=await loadHDGroundSet({T,assetBase,pinned,preset:'full'});initTextures=hdGround.textures;groundPins=hdGround.pins;}
 catch(e){hdGroundFault=String(e);phase('r54-ground-hd-source-held-fallback',{reason:hdGroundFault});tex=await Promise.allSettled([texture(assetBase,catalog.textures.meadow),texture(assetBase,catalog.textures.earth),...SIX_NORMAL_PINS.map(row=>texture(assetBase,row))]);initTextures=tex.filter(x=>x.status==='fulfilled').map(x=>x.value);if(tex.slice(0,2).some(x=>x.status==='rejected'))throw tex.slice(0,2).find(x=>x.status==='rejected').reason;groundPins=[catalog.textures.meadow,catalog.textures.earth,...SIX_NORMAL_PINS];}
 const meadow=hdGround?hdGround.textures[0]:tex[0].value,earth=hdGround?hdGround.textures[1]:tex[1].value,grassNormal=hdGround?hdGround.textures[2]:tex[2].value??null,earthNormal=hdGround?hdGround.textures[3]:tex[3].value??null;
 const normalArt=groundPins.slice(2).map((p,i)=>({file:p.file,sha256:p.sha256,bytes:p.bytes,actualDecoded:!!hdGround||tex[i+2].status==='fulfilled',failure:!hdGround&&tex[i+2].status==='rejected'?String(tex[i+2].reason):null}));
 const materials=sixGroundMaterials(T,meadow,earth,grassNormal,earthNormal),artByKey=new Map();let groundArt=null;"""
 s=once(s,a,b)
 a=" const ground=new T.Mesh(new T.BufferGeometry(),materials);scene.add(ground);"
 b=a+"""
 function readHDGround(){if(!hdGround)return {requestedPreset:'full',activePreset:'original-r48-exact-fallback',actualRuntimeDecoded:false,fallbackReason:hdGroundFault,actualMaterialBindings:[],nativeMutation:false};
  const consumers=[[[0,'map'],[3,'map']],[[2,'map'],[5,'map']],[[0,'normalMap']],[[2,'normalMap']]];
  const actualMaterialBindings=hdGround.pins.map((p,i)=>({role:p.role,sha256:p.sha256,width:hdGround.textures[i].image.width,height:hdGround.textures[i].image.height,consumers:consumers[i].filter(([m,k])=>ground.material?.[m]===materials[m]&&ground.material[m][k]===hdGround.textures[i]).map(([m,k])=>({materialIndex:m,property:k,actualTextureObjectIdentity:true}))}));
  const exact=actualMaterialBindings.every((r,i)=>r.consumers.length===consumers[i].length&&r.width===2048&&r.height===2048);
  return {...hdGround.proof,requestedPreset:'full',activePreset:exact?'full':'binding-unqualified',actualMaterialBindings,actualAllMaterialBindings:exact,nativeMutation:false,roadUsesMeadowPigmentNotSeparatePhoto:true};}
 function readHDHall(node,t,proof){if(!proof?.actualHdStoneOverride)return proof;
  const maps=t.ownedStoneOverride?.maps,rows=[];node.traverse(n=>{if(!n.isMesh)return;const band=n.name?.slice('r53:existing-warden-'.length);if(!['stone','dressed'].includes(band)||!n.name.startsWith('r53:existing-warden-'))return;
   rows.push({band,actualLiveNodeMaterialIdentity:!!maps&&n.material.map===maps[0]&&n.material.normalMap===maps[1]&&n.material.roughnessMap===maps[2]&&n.material.aoMap===maps[2],actualMaps:maps?.map((map,i)=>({sha256:proof.actualHdStoneOverride.pins[i].sha256,width:map.image.width,height:map.image.height,textureBoundToLiveMaterial:i===0?n.material.map===map:i===1?n.material.normalMap===map:n.material.roughnessMap===map&&n.material.aoMap===map})),triangles:n.geometry.index.count/3});});
  const exact=rows.length===2&&new Set(rows.map(r=>r.band)).size===2&&rows.every(r=>r.actualLiveNodeMaterialIdentity&&r.actualMaps?.length===3&&r.actualMaps.every(m=>m.width===2048&&m.height===2048&&m.textureBoundToLiveMaterial));
  return {...proof,actualHDLiveMaterialBindings:rows,actualHDLiveMaterialBindingsExact:exact};}
"""
 # Lighting transformation also anchors this exact line; compose it afterward.
 s=once(s,a,b)
 s=once(s,"    const vp=new T.Vector3().fromArray(r.world).project(cam);","    if(hallFit&&hallProof)hallProof=readHDHall(q.node,t,hallProof);\n    const vp=new T.Vector3().fromArray(r.world).project(cam);")
 s=once(s,"actualColorSource:[catalog.textures.meadow.sha256,catalog.textures.earth.sha256]","actualColorSource:groundPins.slice(0,2).map(p=>p.sha256)")
 s=once(s,"receipt={status:'R40_ACTUAL_SIX_READ_ONLY_PROJECTION',","receipt={status:'R40_ACTUAL_SIX_READ_ONLY_PROJECTION',actualR54HdGround:readHDGround(),")
 return s

def compose(base):
 keep,terr,light=(load_transform(n) for n in ('keep','terrain','lighting'))
 scene=keep.transform((base/'runtime/compatibility-parallel-scene-r48-masonry.mjs').read_text());scene=keep.transform_hd(scene);scene=terr.transform_scene(scene);scene=transform_ground_hd(scene);scene=light.transform_scene(scene)
 c=LANES['context'][0]/'detached'; h=once((c/'runtime/compatibility-parallel-host-r53-context.mjs').read_text(),"import('./compatibility-parallel-scene-r48-masonry.mjs')","import('./compatibility-parallel-scene-r54-hq.mjs')")
 b=once((c/'runtime/boot_verified_parallel_r53_context.mjs').read_text(),"from './compatibility-parallel-host-r53-context.mjs'","from './compatibility-parallel-host-r54-hq.mjs'")
 html=once((c/'frontier-six-r53-parallel-context-pilot.html').read_text(),"import('./runtime/boot_verified_parallel_r53_context.mjs')","import('./runtime/boot_verified_parallel_r54_hq.mjs')")
 html=once(html,'Parallel Fronts R53 Context Pilot','Parallel Fronts R54 High Fidelity Private Pilot')
 paths={SCENE:scene.encode(),HOST:h.encode(),BOOT:b.encode(),ROUTE:html.encode()}
 for n in ('compatibility-parallel-context-r53.mjs','compatibility-parallel-interaction-r53.mjs'):
  paths['runtime/'+n]=(c/'runtime'/n).read_bytes()
 for lane,n in [('keep','compatibility-parallel-warden-hall-r53.mjs'),('terrain','parallel-ground-r53.mjs'),('lighting','parallel-hardware-lighting-r54.mjs'),('hd','hd-material-sources-r54.mjs'),('hd','hd-runtime-pins-r54.mjs')]:
  paths['runtime/'+n]=(LANES[lane][0]/n).read_bytes()
 assert scene.count('actualR54HdGround:readHDGround()')==1 and scene.count('actualR54HardwareLighting:r54Quality.readAfterDraw()')==1 and scene.count('readHDHall(q.node,t,hallProof)')==1
 return paths

def stage(base,out,manifest=BASE_MANIFEST,receipt_dir=Path('/tmp')):
 base,out=Path(base),Path(out)
 if out.exists() or out.resolve().is_relative_to(base.resolve()):raise ValueError('independent new additive candidate only')
 src=verify_lanes();pins=inherited(base,manifest,receipt_dir);paths=compose(base);assert not set(pins)&set(paths)
 hdmanifest=LANES['hd'][0]/'hd-source-manifest-r54.json';h=json.loads(hdmanifest.read_text());selected=['wall:full','ground:full']; rows={r['file']:dict(r) for k in selected for r in h['profiles'][k]['pins']};assert len(rows)==7 and all(r['width']==r['height']==2048 and r['derived'] is False and r['sourceDimensions']==[2048,2048] and r['sha256']==r['officialSha256'] for r in rows.values())
 for p,r in rows.items():assert rec(LANES['hd'][0]/r['local_file'])=={'bytes':r['bytes'],'sha256':r['sha256']}
 out.mkdir(parents=True)
 for n in pins:
  dst=out/n;dst.parent.mkdir(parents=True,exist_ok=True);os.link(base/n,dst)
 for n,b in paths.items():
  dst=out/n;dst.parent.mkdir(parents=True,exist_ok=True)
  with dst.open('xb') as f:f.write(b)
  if n.endswith('.mjs'):subprocess.run(['node','--check',str(dst)],check=True)
 # Assets copied only into the new private candidate. Do not touch inherited links.
 result=subprocess.run([sys.executable,'-B',str(LANES['hd'][0]/'stage_assets.py'),str(out),'--wall','full','--ground','full'],check=True,capture_output=True,text=True);assetResult=json.loads(result.stdout)
 assert assetResult['new_assets']==7 and assetResult['profiles']==selected and assetResult['bytes']==sum(r['bytes'] for r in rows.values())
 creditpath='assets/hd-material-r54/SOURCE-CREDITS.json';assert rec(out/creditpath)['sha256']==assetResult['credits_sha256']
 adds={n:br(b) for n,b in paths.items()};adds[creditpath]=rec(out/creditpath)
 for n,r in rows.items():adds['assets/'+n]={'bytes':r['bytes'],'sha256':r['sha256']}
 allfiles={**pins,**adds};assert len(allfiles)==len(pins)+len(adds)
 for n,r in allfiles.items():
  if rec(out/n)!=r:raise ValueError('staged candidate exact bytes '+n)
  if n in pins and (out/n).stat().st_ino!=(base/n).stat().st_ino:raise ValueError('inherited not hardlinked '+n)
 if set(allfiles)!={p.relative_to(out).as_posix() for p in out.rglob('*') if p.is_file()}:raise ValueError('new candidate complete file closure mismatch')
 receipt={'schema':'vc-r54-private-parallel-integrated-hd-stage/1','private':True,'public':False,'browser':False,'new_native_export':False,'route':ROUTE,'native_pack':NATIVE_PACK,'native_manifest_sha256':NATIVE_MANIFEST,'native_identity_unchanged':True,'prior_stage_sha256':RECEIPTS['parallel-full-stage-receipt-r48.json'],'base_manifest_sha256':BASE_MANIFEST_SHA,'inherited_file_count':len(pins),'inherited_hardlink_verified':True,'added':adds,'source_ledger':src,'hd_source_manifest_sha256':rec(hdmanifest)['sha256'],'hd_assets':[{k:v for k,v in r.items() if k!='local_file'} for r in rows.values()],'hd_transfer_bytes':assetResult['bytes'],'premise':'Actual source-byte, dimension, authored geometry and native fit gates; no R54 browser/game/phone/performance qualification yet. Software path remains no physical shadow map. Detailed hall and HD set may retain explicit fallback if unadmitted. Native pack unchanged and authority owns all simulation.'}
 (out/RECEIPT).write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n');return receipt
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('base',type=Path);p.add_argument('out',type=Path);p.add_argument('--manifest',type=Path,default=BASE_MANIFEST);p.add_argument('--receipt-dir',type=Path,default=Path('/tmp'));a=p.parse_args();r=stage(**vars(a));print(json.dumps(r,indent=2))
