#!/usr/bin/env python3
"""Pure exact additive R48 parallel art source adaptation, no stage/browser."""
from pathlib import Path
import argparse,hashlib,json,shutil
HERE=Path(__file__).resolve().parent
PIN={
'parallel-art-stage-receipt-r47.json':'511499e2ca2de2eb30d677e19ac1ab152e503f29b40c3e0b98572f9b929fe92f',
'parallel-pilot-manifest-r46.json':'2deb0e705d2fb0c1222621d683560e9f340ea63135234fbbd28b53bd3381f1a3',
'frontier-six-r47-parallel-art-pilot.html':'b6827af42ef511ae1d62c8a68124894a1dfa1f7b8be607ce070a32a3ae4758ea',
'runtime/compatibility-parallel-scene-r47-art.mjs':'d0a205331455e57598fc35f26a5878ac8598b62e6af8234f5a12ac135d6a242e',
'runtime/compatibility-six-keep-court-r45.mjs':'e77cca02723d9607a55417947c7326fc65e63c588b0a548422403455da61235a',
'runtime/compatibility-parallel-host-r47-art.mjs':'01c94773dcfb80691decf8f3ccf0d9f0cafe59f8c5e71a78b8cd30b17c65a271',
'runtime/boot_verified_parallel_r47_art.mjs':'9caf694a7726c6ed5d12a7908ae7a07dd47cedd78fecac0c0f84f3b0ab719118',
'assets/strongholds/stone-keep-compound.glb':'f46cb7d6c031e05d42c21087cd86b08345a9a088c0161275c3aeede2720b022c',
'assets/ash/notices/art__ASSET-CREDITS.md':'270242e07a57e983c1ad24ec01bd2589bf240b2b14811afd45de7285645e615e',
'assets/ash/notices/art__strongholds__stone-keep-ensemble-credits.txt':'328bf369c648afc3621a9994bc0117798e1f1cc89c027c6ab54508e77da31db4',
'assets/ash/notices/art__REALM-THIRD-PARTY-NOTICES.txt':'63e1c27889762f415442a128b06bf5a0796f76bddb159da2c944770b78e33751'}
ASSETS=[
('modular_fort_01_wall_diff_1k.jpg',89095,'1f23f1c2579db66f7ab6fe2761a386088d6d08a3be14658291c16bbd3e2674d1','b2ac7c2877b0b4595ad928dbf37a94babcf74f79'),
('modular_fort_01_wall_nor_gl_1k.jpg',97986,'116100efedc8f990668d3cfae1a333f1abe7ec6db320ffa9ac480572a03d156f','98acb6a1876629de4c0004414429027a463d144f'),
('modular_fort_01_wall_arm_1k.jpg',70614,'4cfe98a10168a9dc121314606226bc040fd6e2b307c28d0913f209fa62604a9d','9e650e79d1a6f186ba27f14ae6bb4597bf522b96')]
PROV='581dc2f9992b39ed8454c1ec5d3553372896651091043433b0532760bcb74911'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def once(s,a,b):
 if s.count(a)!=1:raise ValueError('R48 exact non-overlapping source anchor '+a[:140])
 return s.replace(a,b,1)
def transform_scene(s):
 s=once(s,"import {loadSixKeepCourt,disposeSixKeepCourt,createSixKeepCourtAdmission,TEVY_KEEP_SHA} from './compatibility-six-keep-court-r45.mjs';","import {disposeSixKeepCourt,createSixKeepCourtAdmission,TEVY_KEEP_SHA} from './compatibility-six-keep-court-r45.mjs';\nimport {loadSixKeepMasonry} from './compatibility-parallel-keep-masonry-r48.mjs';")
 s=once(s,"if(key==='settlement:keep-court-r45')","if(key==='settlement:keep-court-r48')")
 s=once(s,"courtCandidateStatus=null,oreProof=null","courtCandidateStatus=null,masonryProof=null,masonryCandidateStatus=null,oreProof=null")
 s=once(s,"const c=pool.request('settlement:keep-court-r45',()=>loadSixKeepCourt({T,GLTFLoader,assetBase,pinned}));","const c=pool.request('settlement:keep-court-r48',()=>loadSixKeepMasonry({T,GLTFLoader,assetBase,pinned}));\n      masonryCandidateStatus=c.state==='ready'?(c.value.masonryError??'R48_MATERIAL_TEMPLATE_READY'):c.state;")
 s=once(s,"if(f.ok){t=c.value;assetSha=t.actual_source_sha;triangles=t.actual_source_triangles;courtFit=f;courtProof=t.proof;}","if(f.ok){t=c.value;assetSha=t.actual_source_sha;triangles=t.actual_source_triangles;courtFit=f;courtProof=t.proof;\n         if(t.masonryProof?.applied===true&&t.masonryProof?.sameOriginVerifiedAtRuntime===true&&t.masonryProof?.actualRuntimeDecoded===true){masonryProof=t.masonryProof;masonryCandidateStatus='R48_EXACT_CURRENT_STONE_KEEP_MASONRY_ADMITTED';}\n        }")
 s=once(s,"...(courtCandidateStatus?{courtCandidateStatus}:{}),...(oreProof?","...(courtCandidateStatus?{courtCandidateStatus}:{}),...(masonryProof?{actualR48KeepMasonry:{...masonryProof,actualCurrentNativeFit:courtFit,actualNativeProfile:a.proof.profile,actualNativeGeometry:a.proof.geometry,actualNativeModel:a.proof.model,actualKeepId:id}}:{}),...(masonryCandidateStatus?{masonryCandidateStatus}:{}),...(oreProof?")
 s=once(s,"actualR46SixOreOutcrop:{actualAdmittedStockIds:rend.filter(row=>row.actualR46SixOreOutcrop)","actualR48ParallelKeepMasonry:{nativeProfile:a.proof.profile,nativeGeometry:a.proof.geometry,nativeModel:a.proof.model,actualAdmittedKeepIds:rend.filter(row=>row.actualR48KeepMasonry).map(row=>row.id),actualSourceRows:rend.filter(row=>row.actualR48KeepMasonry).map(row=>({id:row.id,...row.actualR48KeepMasonry})),fallbackKeepStatuses:rend.filter(row=>row.key==='settlement:town_center'&&!row.actualR48KeepMasonry).map(row=>({id:row.id,status:row.masonryCandidateStatus??'baseline'})),actualDrawCallsNotMeasured:true},actualR46SixOreOutcrop:{actualAdmittedStockIds:rend.filter(row=>row.actualR46SixOreOutcrop)")
 return s
def asset_contract(native):
 native=Path(native);p=native/'art/fort/FORT_CURTAIN_BASTION_PROVENANCE.json';assert sha(p)==PROV;prov=json.loads(p.read_text())
 assert prov['geometry_license']['author']=='Rico Cilliers' and prov['geometry_license']['license']=='CC0-1.0'
 rows=[]
 for n,size,d,blob in ASSETS:
  f=native/'art/fort/textures'/n;assert sha(f)==d and f.stat().st_size==size and prov['relative_dependencies']['textures/'+n]=={'bytes':size,'sha256':d}
  rows.append({'path':'assets/fort-masonry-r48/'+n,'sha256':d,'bytes':size,'source':'rebuild/art/fort/textures/'+n,'git_blob_sha1':blob})
 return rows
def stage_assets(base,dst,native):
 base,dst,native=map(Path,(base,dst,native))
 assert not dst.resolve().is_relative_to(base.resolve()) and sha(base/'assets/ash/notices/art__ASSET-CREDITS.md')==PIN['assets/ash/notices/art__ASSET-CREDITS.md']
 assert sha(base/'assets/ash/notices/art__REALM-THIRD-PARTY-NOTICES.txt')==PIN['assets/ash/notices/art__REALM-THIRD-PARTY-NOTICES.txt']
 for row in asset_contract(native):
  p=dst/row['path'];p.parent.mkdir(parents=True,exist_ok=True)
  if p.exists():raise ValueError('never overwrite inherited/shared path '+row['path'])
  shutil.copyfile(native/'art/fort/textures'/p.name,p);assert sha(p)==row['sha256']
def compose(base,out,native):
 base,out,native=map(Path,(base,out,native));assert not out.resolve().is_relative_to(base.resolve())
 for n,d in PIN.items():assert sha(base/n)==d,n
 m=json.loads((base/'parallel-pilot-manifest-r46.json').read_text());assert m['profile']=='vc-r46-parallel-fronts-six/1' and m['geometry']=='v45_civic_parallel_fronts_6p_native_geometry_candidate_v1' and m['model']=='v45_civic_parallel_fronts_6p_native_model_candidate_v1' and m['saveMode']=='fresh_only_codec_unqualified' and m['pack']['sha256']=='76e859804318be7ca2d238333530ef6ed36901759fd87147e75d6c2ac5bbc35b'
 r=base/'runtime'
 scene=transform_scene((r/'compatibility-parallel-scene-r47-art.mjs').read_text())
 host=once((r/'compatibility-parallel-host-r47-art.mjs').read_text(),"import('./compatibility-parallel-scene-r47-art.mjs')","import('./compatibility-parallel-scene-r48-masonry.mjs')")
 boot=once((r/'boot_verified_parallel_r47_art.mjs').read_text(),"from './compatibility-parallel-host-r47-art.mjs'","from './compatibility-parallel-host-r48-masonry.mjs'")
 html=once((base/'frontier-six-r47-parallel-art-pilot.html').read_text(),"import('./runtime/boot_verified_parallel_r47_art.mjs')","import('./runtime/boot_verified_parallel_r48_masonry.mjs')")
 html=once(html,'Parallel Fronts R47 Art Pilot','Parallel Fronts R48 Masonry Pilot')
 files={'runtime/compatibility-parallel-scene-r48-masonry.mjs':scene,'runtime/compatibility-parallel-host-r48-masonry.mjs':host,'runtime/boot_verified_parallel_r48_masonry.mjs':boot,'runtime/compatibility-parallel-keep-masonry-r48.mjs':(HERE/'compatibility-parallel-keep-masonry-r48.mjs').read_text(),'frontier-six-r48-parallel-masonry-pilot.html':html}
 out.mkdir(parents=True,exist_ok=False)
 for n,s in files.items():p=out/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s)
 return {'schema':'vc-r48-private-parallel-masonry-detached-compose/1','scope':'exact source-only R47 parallel copy; no runtime browser or deployment','prior_stage_sha256':PIN['parallel-art-stage-receipt-r47.json'],'native_pack_sha256':m['pack']['sha256'],'native_manifest_sha256':PIN['parallel-pilot-manifest-r46.json'],'route':'frontier-six-r48-parallel-masonry-pilot.html','new_files':{n:{'sha256':sha(out/n),'bytes':(out/n).stat().st_size} for n in files},'old_route_unchanged':all(sha(base/n)==d for n,d in PIN.items()),'required_new_assets':asset_contract(native),'source_provenance_sha256':PROV}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('base');p.add_argument('out');p.add_argument('native');a=p.parse_args();r=compose(a.base,a.out,a.native);Path(a.out,'compose-receipt.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
