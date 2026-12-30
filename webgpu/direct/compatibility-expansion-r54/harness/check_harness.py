"""Detached source contract tests; real previous receipt and stage rehash only.
Mutated frame fixtures synthetic, never claim browser evidence."""
import copy, json
from pathlib import Path
from scope_gate import *
from smoke_parallel_hq import main
web=Path('/tmp/vc-r54-parallel-private')
basepath=Path('/tmp/vc-r46-parallel-smoke/receipt.json')
base=baseline_load(basepath,BASELINE)
st=exact_stage(web,web/STAGE_RECEIPT,STAGE_SHA)
stage=json.loads((web/STAGE_RECEIPT).read_text())
def rows(pin):return [v for v in stage['hd_assets'] if v['role'] in pin]
def hp(pin):return dict(profile='vc-r54-real-cc0-photo-hd/1',actualRuntimeDecoded=True,actualExactByteIdentity=True,actualSourceDimensionsVerified=True,higherResolutionMapSourceNotUpscaled=True,preset='full',actualImageDimensions=[[2048,2048]]*len(pin),sourceRows=rows(pin))
def mk():
 d=copy.deepcopy(json.loads(basepath.read_text())['preview_before']);r=rr(d);native=d['presentation']['authority'];d['elements']['canvas']['rect']=[0,0,1168,540]
 r['actualR54HardwareLighting']=dict(profile='r54-hardware-static-shadow-and-anisotropic-sampling/1',actualLogicalViewport=[1168,540],framebuffer=[1168,540],nativeMutation=False,currentNativeScopeOnly=True,hardwarePerformanceUnverified=True,hardwareConfirmed=False,softwareConfirmed=True,shadowRequested=False)
 old=next(x for x in r['rendered'] if x['id']=='keep:0');old['assetSha']=HALL;old['triangles']=4158
 f=old.pop('actualR45SixKeepCourt')['fit'];f.update(sourceSha=HALL,uniformScale=.84)
 hd=dict(actualRuntimePinnedBytesAndDecode=True,notUpscaled=True,actualDecodedDimensions=[2048,2048],pins=rows(WALL),canonicalProof=hp(WALL))
 names=['stone','dressed','roof','wood','daub','shingle','dark']
 donor=[dict(band=k,originalTextureObjectIdentity=k not in ['stone','dressed'],sourcePbr=True,triangles=200,**({'actualVerifiedHd':hd} if k in ['stone','dressed'] else {})) for k in names]
 live=[dict(band=k,actualLiveNodeMaterialIdentity=True,triangles=200,actualMaps=[dict(sha256=WALL[v][0],height=2048,width=2048,textureBoundToLiveMaterial=True) for v in WALL]) for k in ['stone','dressed']]
 q=dict(profile=HALL_PROFILE,geometrySourceSHA=HALL,reusedExistingFourPlayerAuthoredGeometry=True,authoredSourceTriangles=4158,authoredSourceMaterialBatches=7,archedApertures=27,deepJambs=50,volumetricTimberBeams=40,attachedBartizans=2,merlons=18,uniformScale=.84,actualFitNotYetWitnessed=False,actualNativeProfile=PROFILE,actualNativeGeometry=GEOMETRY,actualNativeModel=MODEL,actualKeepId='keep:0',actualCurrentNativeFit=f,otherDonorBandsUnchanged=True,nativeMutation=False,actualHdStoneOverride=hd,exactDonorRows=donor,additionalTextureObjects=3,actualHDLiveMaterialBindings=live,actualHDLiveMaterialBindingsExact=True)
 old['actualR53ExistingWardenHall']=q
 r['actualR53ExistingWardenHall']={'actualAdmittedKeepIds':['keep:0'],'actualSourceRows':[dict(id='keep:0',**q)]}
 tab={'meadow_diff':[(0,'map'),(3,'map')],'earth_diff':[(2,'map'),(5,'map')],'meadow_normal':[(0,'normalMap')],'earth_normal':[(2,'normalMap')]}
 r['actualR54HdGround']={**hp(GROUND),'requestedPreset':'full','activePreset':'full','actualAllMaterialBindings':True,'nativeMutation':False,'roadUsesMeadowPigmentNotSeparatePhoto':True,'actualMaterialBindings':[dict(role=k,sha256=GROUND[k][0],width=2048,height=2048,consumers=[dict(materialIndex=m,property=prop,actualTextureObjectIdentity=True) for m,prop in tab[k]]) for k in tab]}
 r['actualR41SixArt']['ground']['actualR53ParallelGround']=dict(nativeProfile=PROFILE,nativeModel=MODEL,nativeGeometry=GEOMETRY,actualCurrentRoadCells=native['nativeCurrentRoadCells'],currentRoadVertices=native['nativeCurrentRoadCells']*7,actualFeatheredBoundaryVertices=100,photoUvWarpVertices=1000,exactNativeFanRetained=True,onlyCurrentReservedRoadPainted=True,nativeFogRetained=True,noNewRoadGeometry=True,existingPhotoAndNormalSamplerCountUnchanged=True,textureDomainChangedOnlyForKnownLand=True,addedTriangles=0,addedMaterialGroups=0,addedDrawCalls=0,addedSamplers=0)
 return d
checks={}
def ck(k,v):checks[k]=bool(v);assert v,k
ck('real stage rehash 19 additions / seven 2K originals',st['full_additions']==19 and st['exact_hd_originals']==7)
ck('real baseline exact rehash',base['raster']==[844,390] and 'keep:0' in base['keeps'])
d=mk();ck('synthetic qualified native frame and art',frame_gate(d,EXACT_PACK_SHA) and complete_scope(d))
p=bracket(d,copy.deepcopy(d),EXACT_PACK_SHA);ck('synthetic exact bracket',p['pass'])
comp=compare_baseline(base,d,d,p);ck('synthetic matched true camera/keep position/different raster',comp['eligible'] and comp['same_pixel_raster'] is False)
x=copy.deepcopy(d);rr(x)['actualR54HardwareLighting']['framebuffer']=[584,270];ck('reject downscaled actual render',not frame_gate(x,EXACT_PACK_SHA))
x=copy.deepcopy(d);rr(x)['actualR54HardwareLighting']['hardwareConfirmed']=True;ck('reject mislabelled hardware',not frame_gate(x,EXACT_PACK_SHA))
x=copy.deepcopy(d);rr(x)['actualR54HdGround']['sourceRows'][0]['width']=512;ck('reject downgraded decoded ground',not ground_scope(x))
x=copy.deepcopy(d);rr(x)['actualR54HdGround']['actualMaterialBindings'][0]['consumers'][0]['actualTextureObjectIdentity']=False;ck('reject unbound ground',not ground_scope(x))
x=copy.deepcopy(d);rr(x)['actualR54HdGround']['actualMaterialBindings'][0]['consumers'][1]['property']='normalMap';ck('reject mismatched ground consumer',not ground_scope(x))
x=copy.deepcopy(d);rr(x)['actualR53ExistingWardenHall']['actualSourceRows'][0]['actualHDLiveMaterialBindings'][0]['actualMaps'][0]['sha256']='0'*64;ck('reject material source mismatch',not hall_scope(x))
x=copy.deepcopy(d);rr(x)['actualR53ExistingWardenHall']['actualAdmittedKeepIds']=[];ck('reject fallback hall',not hall_scope(x))
x=copy.deepcopy(d);rr(x)['actualR41SixArt']['ground']['actualR53ParallelGround']['nativeFogRetained']=False;ck('reject fabricated fog/terrain',not terrain_scope(x))
x=copy.deepcopy(d);rr(x)['actualCamera']['focus'][0]+=1;ck('reject changed camera',not bracket(d,x,EXACT_PACK_SHA)['pass'])
x=copy.deepcopy(d);rr(x)['actualR54HdGround']['actualRuntimeDecoded']=False;ck('hall-only partial not full',bracket(x,x,EXACT_PACK_SHA)['partial'] and not bracket(x,x,EXACT_PACK_SHA)['pass'])
ck('one direct trusted title and one capture call in runner',Path('smoke_parallel_hq.py').read_text().count('page.touchscreen.tap(*b[\'point\'])')==1 and Path('smoke_parallel_hq.py').read_text().count('raw=photo(page)')==1)
print(json.dumps({'pass':all(checks.values()),'passed':sum(checks.values()),'total':len(checks),'scope':'read-only exact actual staged source and old genuine baseline rehash plus synthetic gate tests only; no actual new browser, rendered scene, image, or deployment','checks':checks},indent=2))
