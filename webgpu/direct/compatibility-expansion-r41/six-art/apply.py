#!/usr/bin/env python3
"""R41 six art integration transform. Apply before stock/interaction transforms.
The exact R40 scene is the input; accept safe R41 filename renaming only."""
from pathlib import Path
import argparse, hashlib, json
here=Path(__file__).resolve().parent
def replace_once(s,a,b):
 if s.count(a)!=1: raise ValueError('six art anchor count '+str(s.count(a))+' '+a[:100])
 return s.replace(a,b,1)
def transform_scene(s):
 def r(a,b):
  nonlocal s
  s=replace_once(s,a,b)
 r("import {createTevyCatalog} from './tevy-catalog-loader.mjs';","import {createTevyCatalog} from './tevy-catalog-loader.mjs';\nimport {SIX_ART_PROFILE,SIX_NORMAL_PINS,SIX_LIGHT,sixGroundPigments,sixGroundMaterials,gradeSixSource} from './compatibility-six-art-r41.mjs';")
 r("const t=new T.Texture(bitmap);t.colorSpace=T.SRGBColorSpace;t.wrapS=t.wrapT=T.RepeatWrapping;t.needsUpdate=true;return t;",
   "const t=new T.Texture(bitmap);t.colorSpace=row.color===false?T.NoColorSpace:T.SRGBColorSpace;t.wrapS=t.wrapT=T.RepeatWrapping;t.anisotropy=2;t.generateMipmaps=true;t.minFilter=T.LinearMipmapLinearFilter;t.magFilter=T.LinearFilter;t.needsUpdate=true;return t;")
 r("z.setIndex(new T.BufferAttribute(g.index,1));for(const r of g.groups)z.addGroup(r.start,r.count,r.materialIndex);\n return {geometry:z,triangles:g.triangles,groups:g.groups};",
   "const art=sixGroundPigments(a,g);z.setAttribute('color',new T.BufferAttribute(art.colors,3));\n z.setIndex(new T.BufferAttribute(g.index,1));for(const r of g.groups)z.addGroup(r.start,r.count,r.materialIndex);\n return {geometry:z,triangles:g.triangles,groups:g.groups,art:art.receipt};")
 r("renderer.toneMappingExposure=1.05;", "renderer.toneMappingExposure=SIX_LIGHT.exposure;")
 r("new T.DirectionalLight(0xffebcc,2.05),sky=new T.HemisphereLight(0xcddde5,0x74624d,1.05)",
   "new T.DirectionalLight(SIX_LIGHT.sunColor,SIX_LIGHT.sunEnergy),sky=new T.HemisphereLight(SIX_LIGHT.skyColor,SIX_LIGHT.groundColor,SIX_LIGHT.skyEnergy)")
 begin=s.index(" phase('terrain-texture-fetch-decode');")
 end=s.index(" const ground=new T.Mesh(new T.BufferGeometry(),materials);",begin)
 s=s[:begin]+""" phase('terrain-texture-fetch-decode');const tex=await Promise.allSettled([texture(assetBase,catalog.textures.meadow),texture(assetBase,catalog.textures.earth),...SIX_NORMAL_PINS.map(row=>texture(assetBase,row))]);
 initTextures=tex.filter(x=>x.status==='fulfilled').map(x=>x.value);
 if(tex.slice(0,2).some(x=>x.status==='rejected'))throw tex.slice(0,2).find(x=>x.status==='rejected').reason;
 const meadow=tex[0].value,earth=tex[1].value,grassNormal=tex[2].value??null,earthNormal=tex[3].value??null;
 const normalArt=SIX_NORMAL_PINS.map((p,i)=>({file:p.file,sha256:p.sha256,bytes:p.bytes,actualDecoded:tex[i+2].status==='fulfilled',failure:tex[i+2].status==='rejected'?String(tex[i+2].reason):null}));
 const materials=sixGroundMaterials(T,meadow,earth,grassNormal,earthNormal),artByKey=new Map();let groundArt=null;
"""+s[end:]
 r("return {source:g.scene,animations:g.animations,row:r,triangles};",
   "artByKey.set(key,gradeSixSource(g.scene,key));return {source:g.scene,animations:g.animations,row:r,triangles};")
 r("const t=await tevyPromise;return await t.get(slug,1);",
   "const t=await tevyPromise,result=await t.get(slug,1),key='settlement:'+k;if(!artByKey.has(key))artByKey.set(key,gradeSixSource(result.wrapper,key));return result;")
 r("const g=geo(a);ground.geometry.dispose();ground.geometry=g.geometry;lastGround=fog;",
   "const g=geo(a);ground.geometry.dispose();ground.geometry=g.geometry;groundArt=g.art;lastGround=fog;")
 r("actualNoRoadCourtFabrication:true,nativeMutation:false,public:false",
   "actualNoRoadCourtFabrication:true,nativeMutation:false,public:false,actualR41SixArt:{profile:SIX_ART_PROFILE,ground:groundArt,actualNormalMaps:normalArt,actualColorSource:[catalog.textures.meadow.sha256,catalog.textures.earth.sha256],actualLighting:{sun:sun.intensity,sunColor:sun.color.toArray(),sky:sky.intensity,skyColor:sky.color.toArray(),groundColor:sky.groundColor.toArray(),exposure:renderer.toneMappingExposure,shadowMap:renderer.shadowMap.enabled},admittedMaterialGrades:[...new Set(rend.map(row=>row.key))].map(key=>artByKey.get(key)).filter(row=>row?.gradedMaterialCount>0),addedTriangles:0,addedDrawCalls:0}")
 return s

def overlay(src:Path):
 """src is detached staged runtime directory. Write only new module and target R41 scene."""
 scene=src/'compatibility-six-scene-r41.mjs'
 if not scene.exists(): raise ValueError('stage R41 scene first')
 before=scene.read_text(); after=transform_scene(before);scene.write_text(after)
 out=src/'compatibility-six-art-r41.mjs';out.write_bytes((here/out.name).read_bytes())
 return {out.name:hashlib.sha256(out.read_bytes()).hexdigest(),scene.name:hashlib.sha256(scene.read_bytes()).hexdigest()}

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('runtime',type=Path);a=p.parse_args();print(json.dumps(overlay(a.runtime),indent=2))
