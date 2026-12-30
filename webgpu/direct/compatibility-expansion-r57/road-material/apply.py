from pathlib import Path
import hashlib
BASE=Path('/tmp/vc-r55-parallel-private/runtime')
GROUND_SHA='ac3d4ab1fd4045fa680bf8bdcc489b40324bc106cf7be877d6fadc2f88644533'
SCENE_SHA='a5615ec8f77f47b12b101acacc09b8f177c390318c346d41edaa23f3150586f6'
def rep(s,a,b):
 if s.count(a)!=1: raise ValueError('R57 unique source anchor missing: '+a[:100])
 return s.replace(a,b)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def transform_ground(s):
 s=rep(s,'function gradeParallelGroundR53(a,g,base,appearanceCache=null){','function gradeParallelGroundR53(a,g,base,appearanceCache=null,roadPhoto=false){')
 s=rep(s,'let ridgeVertices=0,currentRidgeVertices=0,roadVertices=0,roadInteriorVertices=0,roadShoulderVertices=0,','const roadPhotoWeights=roadPhoto?new Float32Array(n):null,target=roadPhoto?[.94,.93,.91]:[.79,.56,.39];\n let ridgeVertices=0,currentRidgeVertices=0,roadVertices=0,roadInteriorVertices=0,roadShoulderVertices=0,')
 s=rep(s,'const tone=roadTone(x,z);\n     base.colors[off]=mix(base.colors[off],.79*tone,w);base.colors[off+1]=mix(base.colors[off+1],.56*tone,w);base.colors[off+2]=mix(base.colors[off+2],.39*tone,w);','const tone=roadTone(x,z);\n     // HD path supplies its *own* earthy hues instead of orange-tinted meadow.\n     if(roadPhotoWeights)roadPhotoWeights[i]=w;\n     base.colors[off]=mix(base.colors[off],target[0]*tone,w);base.colors[off+1]=mix(base.colors[off+1],target[1]*tone,w);base.colors[off+2]=mix(base.colors[off+2],target[2]*tone,w);')
 s=rep(s,'return {colors:base.colors,receipt:{...base.receipt,','return {colors:base.colors,roadPhotoWeights,receipt:{...base.receipt,')
 return s
def transform_scene(s):
 s=rep(s,"import {gradeParallelGroundR53,createParallelGroundAppearanceCacheR53} from './parallel-ground-r53.mjs';","import {gradeParallelGroundR53,createParallelGroundAppearanceCacheR53} from './parallel-ground-r57-photo.mjs';\nimport {createRoadPhotoMaterialR57,regroupRoadPhotoR57} from './parallel-road-photo-r57.mjs';")
 s=rep(s,'function geo(a,worldAppearanceCache){','function geo(a,worldAppearanceCache,roadPhotoEnabled){')
 s=rep(s,"const art=gradeParallelGroundR53(a,g,sixGroundPigments(a,g),worldAppearanceCache);z.setAttribute('color',new T.BufferAttribute(art.colors,3));\n z.setIndex(new T.BufferAttribute(g.index,1));for(const r of g.groups)z.addGroup(r.start,r.count,r.materialIndex);\n return {geometry:z,triangles:g.triangles,groups:g.groups,art:art.receipt};","const art=gradeParallelGroundR53(a,g,sixGroundPigments(a,g),worldAppearanceCache,roadPhotoEnabled);z.setAttribute('color',new T.BufferAttribute(art.colors,3));\n const grouped=roadPhotoEnabled?regroupRoadPhotoR57(a,g,art.roadPhotoWeights):g;\n if(roadPhotoEnabled)z.setAttribute('vcRoadPhotoWeight',new T.BufferAttribute(art.roadPhotoWeights,1));\n z.setIndex(new T.BufferAttribute(grouped.index,1));for(const r of grouped.groups)z.addGroup(r.start,r.count,r.materialIndex);\n return {geometry:z,triangles:g.triangles,groups:grouped.groups,art:{...art.receipt,actualR57RoadFan:grouped.receipt??null}};")
 s=rep(s,"const materials=sixGroundMaterials(T,meadow,earth,grassNormal,earthNormal),artByKey=new Map();let groundArt=null;","const materials=sixGroundMaterials(T,meadow,earth,grassNormal,earthNormal),artByKey=new Map();let groundArt=null;\n const roadPhoto=createRoadPhotoMaterialR57(T,hdGround);if(roadPhoto.enabled)materials.push(roadPhoto.material);")
 s=rep(s,'roadUsesMeadowPigmentNotSeparatePhoto:true','roadUsesMeadowPigmentNotSeparatePhoto:!roadPhoto.enabled,actualR57RoadPhoto:roadPhoto.enabled?roadPhoto.read(ground,groundArt):{enabled:false,reason:roadPhoto.reason}')
 s=rep(s,'const g=geo(a,worldAppearanceCache);','const g=geo(a,worldAppearanceCache,roadPhoto.enabled);')
 return s
if __name__=='__main__':
 out=Path(__file__).parent
 gp=BASE/'parallel-ground-r53.mjs';sp=BASE/'compatibility-parallel-scene-r55-visual.mjs'
 assert sha(gp)==GROUND_SHA and sha(sp)==SCENE_SHA
 (out/'parallel-ground-r57-photo.mjs').write_text(transform_ground(gp.read_text()))
 (out/'detached-scene-r57-road.mjs').write_text(transform_scene(sp.read_text()))
 print('generated additive source only')
