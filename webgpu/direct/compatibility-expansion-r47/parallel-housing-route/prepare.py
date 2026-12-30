#!/usr/bin/env python3
"""Exact copy/adapt of qualified R46 route; additive R47 bridge subclass of R21.
Never modify existing R46 source/pack/controller/model/save or publish.
"""
import argparse,hashlib,json,re
from pathlib import Path
HERE=Path(__file__).resolve().parent
R46_EXPORT='58793548fb4569f61f2cf41948a10a93186a16c3a80148f057a53b3232fd1f59'
R46_TARGET='c34df2b4d426beef6891296dcde611f25e5336ab09fefd0768b8d29797328f5a'
R46_PACKED='1f1ea0aece2d0766b180bbce0c0aa8a7ccf2ca863ea5f331af09e952a91cba7e'
OLD_PCK='76e859804318be7ca2d238333530ef6ed36901759fd87147e75d6c2ac5bbc35b'
OLD_PROFILE='vc-r46-parallel-fronts-six/1';NEW_PROFILE='vc-r47-parallel-housing-six/1'
MAP='v45_civic_parallel_fronts_6p_native_geometry_candidate_v1';MODEL='v45_civic_parallel_fronts_6p_native_model_candidate_v1'
PREVIEW_PIN='a418079d74abb8dbe0641557a8cfabec809bd536da37ba0083de3044c4b3db1d'
CONSUMER_PIN='4402990cd041135afefdf62d2f2ce77c8d4623a1b436b0b7b4bd03311631bced'
BASE_BRIDGE_PIN='6a681ab5b95933798e414f7fc2e0cc111c83b106a14832aac9f203948c42065b'
FILES={
 'frontier_r46_parallel_fronts_scope.gd':'059df562465bda0eb664e5c8244c18c8eccc4f0b569eec52c62ca87874504709',
 'frontier_r46_parallel_fronts_view.gd':'454573c1fbed1d1eba1640ca97fc716541c8e74e01cccc1ee5a5266ce7c20a07',
 'frontier_r46_parallel_fronts_view.tscn':'dbc038f15beeac5cf139c8894a5035f877b14f55206778bf9c3688bc570f0a98',
 'frontier_r46_parallel_render_bridge.gd':'bf949724fc90a54c31ee1338eb683cc4ca77c9f46c87d4087a28efa41da6f0c2',
 'frontier_r46_parallel_settlement_authority.gd':'b4a1e2e9bae0f6df0c41c4eb4612f2d488bd88cd294b625e78cda38b6811017a',
 'frontier_r46_parallel_stock_authority.gd':'1f31fc981aedf10083bc1610de5b70f8849219a9a0cae74b561577fc7a720b94',
}
OUTPUT_NAMES={
 'frontier_r46_parallel_fronts_scope.gd':'frontier_r47_parallel_housing_scope.gd',
 'frontier_r46_parallel_fronts_view.gd':'frontier_r47_parallel_housing_view.gd',
 'frontier_r46_parallel_fronts_view.tscn':'frontier_r47_parallel_housing_view.tscn',
 'frontier_r46_parallel_render_bridge.gd':'frontier_r47_parallel_housing_bridge.gd',
 'frontier_r46_parallel_settlement_authority.gd':'frontier_r47_parallel_housing_settlement_authority.gd',
 'frontier_r46_parallel_stock_authority.gd':'frontier_r47_parallel_housing_stock_authority.gd',
}
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def claim(p,d):
 if sha(p)!=d:raise ValueError('exact hash mismatch '+str(p))
def once(s,a,b):
 if s.count(a)!=1:raise ValueError('anchor '+a[:120])
 return s.replace(a,b,1)
def prepare(route,export,base,preview,consumer,out):
 if out.exists():raise ValueError('fresh candidate output required')
 claim(export/'export-receipt.json',R46_EXPORT);claim(export/'target-native-qualification.json',R46_TARGET);claim(export/'packed-resource-proof.json',R46_PACKED)
 e=json.loads((export/'export-receipt.json').read_text());target=json.loads((export/'target-native-qualification.json').read_text());packed=json.loads((export/'packed-resource-proof.json').read_text())
 if e.get('schema')!='vc-r46-private-parallel-native-export/1' or e.get('actual_export') is not True or e.get('no_housing_override') is not True or e.get('private') is not True or e.get('public') is not False or e.get('profile')!=OLD_PROFILE or e.get('geometry')!=MAP or e.get('model')!=MODEL or e.get('save_mode')!='fresh_only_codec_unqualified' or e['outputs']['frontier-parallel-r46.pck']['sha256']!=OLD_PCK or target.get('checks')!=20 or target.get('pass') is not True or packed.get('main_scene')!='res://frontier_r46_parallel_fronts_view.tscn' or packed.get('no_housing_override_or_proof_script') is not True:raise ValueError('prior actual R46 export scope')
 if any(e['source_pins'].get(n)!=d for n,d in FILES.items()) or e['inherited_source_pins'].get('frontier_v21_crossroads_webgpu_bridge.gd')!=BASE_BRIDGE_PIN:raise ValueError('prior source pins')
 claim(base/'frontier_v21_crossroads_webgpu_bridge.gd',BASE_BRIDGE_PIN);claim(preview,PREVIEW_PIN);claim(consumer,CONSUMER_PIN)
 outputs={}
 for name,pin in FILES.items():
  p=route/name;claim(p,pin);s=p.read_text()
  for old,new in OUTPUT_NAMES.items():
   if old in s:s=once(s,old,new)
  if name=='frontier_r46_parallel_fronts_scope.gd':s=once(s,OLD_PROFILE,NEW_PROFILE)
  if name=='frontier_r46_parallel_fronts_view.gd':
   s=once(s,'vc-r46-parallel-fronts-six-readback/1','vc-r47-parallel-housing-six-readback/1')
   s=once(s,'ValleyCrownParallelFrontsReadback','ValleyCrownParallelHousingReadback')
   s=once(s,'NewParallelFrontsSix','NewParallelHousingSix')
   s=once(s,'ParallelFrontsPrivateTitle','ParallelHousingPrivateTitle')
  if name=='frontier_r46_parallel_fronts_view.tscn':s=once(s,'SixPlayerParallelFronts','SixPlayerParallelHousing')
  if name=='frontier_r46_parallel_render_bridge.gd':
   # Source inherits the same original R21 exact base as R46; the concrete
   # additive subclass retains every old parent command and model authority.
   s=once(s,'const SixProfile="'+OLD_PROFILE+'"','const SixProfile="'+NEW_PROFILE+'"')
   s=once(s,"h.six_authority_profile==='"+OLD_PROFILE+"'", "h.six_authority_profile==='"+NEW_PROFILE+"'&&h.six_authority_model==='"+MODEL+"'&&h.ground_preview_profile==='r46-parallel-ground-preview-v1'")
   s=once(s,'packet["lineage"]=46','packet["lineage"]=47')
   s=once(s,' packet["settlement_authority"]=SixSettlement.capture(g,6)',' if housing_enabled():packet.six_authority["housing_preview_profile"]=HousingPreview.PROFILE\n packet["settlement_authority"]=SixSettlement.capture(g,6)')
   s+=(HERE/'housing_bridge_append.gd.inc').read_text()
  outputs[OUTPUT_NAMES[name]]=s
 outputs[preview.name]=preview.read_text()
 # Detached exact R47 decoder guard on new lineage/profile and active
 # housing marker, separate from previous R46 native art/route consumer.
 js=consumer.read_text();js=once(js,"export const BRIDGE='"+OLD_PROFILE+"';","export const BRIDGE='"+NEW_PROFILE+"';")
 js=once(js,'s?.active===true&&s.seat===0&&p?.profile===BRIDGE','s?.active===true&&s.lineage===47&&s.seat===0&&p?.profile===BRIDGE&&p.housing_preview_profile===PROFILE&&p.save_mode===\'fresh_only_codec_unqualified\'')
 outputs['parallel-housing-consumer-r47.mjs']=js
 out.mkdir(parents=True)
 for n,s in outputs.items():(out/n).write_text(s)
 receipt={'schema':'r47-parallel-housing-route-source/1','prior_actual_r46_export_sha256':R46_EXPORT,'prior_actual_r46_target_native_sha256':R46_TARGET,'prior_actual_r46_packed_resource_sha256':R46_PACKED,'prior_actual_r46_pck_sha256':OLD_PCK,'prior_r46_source_pins':FILES,'base_bridge_pin':BASE_BRIDGE_PIN,'source_preview_pin':PREVIEW_PIN,'prior_consumer_pin':CONSUMER_PIN,'outputs':{n:sha(out/n) for n in outputs},'profile':NEW_PROFILE,'housing_profile':'r46-parallel-ground-preview-v1','model':MODEL,'geometry':MAP,'fresh_only':True,'native_pack_pin':None,'compiled':False,'native_run':False,'exported':False,'browser':False,'old_route_unchanged':True}
 (out/'source-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');return receipt
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 for n in ('route','export','base','preview','consumer','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();print(json.dumps(prepare(a.route,a.export,a.base,a.preview,a.consumer,a.out),indent=2))
