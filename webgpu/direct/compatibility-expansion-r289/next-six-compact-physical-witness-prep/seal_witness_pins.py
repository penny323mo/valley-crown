#!/usr/bin/env python3
"""Explicit exact combined source pins deferred to root's next actual stage."""
from pathlib import Path
import argparse,hashlib,json,re
D=Path(__file__).resolve().parent;W=D.parent
p=argparse.ArgumentParser()
for name in ('stage','export','source','recipe'):p.add_argument('--'+name,required=True,type=Path);p.add_argument('--'+name+'-sha',required=True)
p.add_argument('--import-sha',required=True);a=p.parse_args()
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
get=lambda p:json.loads(p.read_text());sp=a.source/'source-receipt.json';ip=a.source/'actual-import-receipt.json';rp=a.stage/'stage-receipt.json';mp=a.stage/'native-only-manifest.json';ep=a.export/'export-receipt.json';s=get(sp);i=get(ip);r=get(rp);m=get(mp);e=get(ep)
assert sha(a.recipe)==a.recipe_sha and sha(sp)==a.source_sha and sha(ip)==a.import_sha and s['actual_materialization'] and s['candidate_overlay_receipt_sha256']==a.recipe_sha and i['candidate_overlay_receipt_sha256']==a.recipe_sha and i['source_receipt_sha256']==a.source_sha and i['actual_import_exit']==0 and not i['changed_imports'] and not i['new_source_sidecars']
assert sha(rp)==a.stage_sha and sha(ep)==a.export_sha==r['actual_export_sha256'] and sha(mp)==r['manifest_sha256'] and r['actual_current_source_receipt_sha256']==a.source_sha and r['actual_current_import_receipt_sha256']==a.import_sha and e['source_receipt_sha256']==a.source_sha and e['actual_import_receipt_sha256']==a.import_sha and e['actual_export'] and e['pack_sha256']==r['pack_sha256']==m['pack']['sha256'] and e['actual_corrected_source_recipe_sha256']==a.recipe_sha
assert r['private'] and not r['public'] and r['native_only_private'] and r['transport_variant']=='r179-exclusive-verified-mainpack-adoption' and not r['actual_pack_adoption_runtime_proven'] and not r['actual_memory_rss_proven']
aim=W/'vc-r289-six-current-touch-aim-prep';terrain=W/'vc-r289-six-terrain-parity-prep'
assert sha(aim/'receipt.json')=='249b829e8eebc695b9ae889b121d21bc23e6dafdf57f1369365d539f4dbdf915' and sha(aim/'WITNESS.md')=='5728a714addc3d69087b63e208e5ac847505d4df8a82866d4c0449c7caa05c79'
assert sha(terrain/'receipt.json')=='9d0bd3542d56dbc14bc6f3b3bb505a05a88f8b9da3b4c4d78a10cdab1fe341b1'
# Exact observer block preserved, allow additional reviewed integration elsewhere in same view.
a1=(aim/'frontier_r46_parallel_fronts_view.gd').read_text();a2=(a.source/'project/frontier_r46_parallel_fronts_view.gd').read_text()
block=a1[a1.index('# R289: compact observation'):a1.index('# Only explicit direct native scene test',a1.index('# R289: compact observation'))]
assert block in a2 and sha(aim/'frontier_r46_parallel_fronts_view.gd')==get(aim/'receipt.json')['candidate']
for name,v in get(terrain/'manifest.json').items():assert sha(a.source/'project'/name)==v['candidate_sha256']
for asset in get(terrain/'receipt.json')['actual_source_assets']:assert sha(a.source/'project'/asset['path'])==asset['sha256'] and asset['actual_decoded_size']==[2048,2048]
flags=m['private_user_args'];expected=['--r126-native-quality-private','--r130-armored-spear-pilot','--r133-armored-leather-pilot','--r140-armored-chainmail-pilot','--r145-armored-woven-pilot','--r148-native-continue-private','--r159-archer-wool-private','--r161-native-clarity-private','--r170-armored-helmet-pilot','--r193-worker-wool-pilot','--r199-armored-stitched-garment-pilot','--r219-native-authored-horse-pilot','--r224-worker-leather-2k-pilot','--r235-private-paid-horse-observer','--r263-original-fort-masonry-private','--r272-private-six-balanced-web'];assert flags==expected
version=re.fullmatch(r'vc-(r\d+)-native-only-stage-receipt/1',r['schema']).group(1);assert m['schema']==f'vc-{version}-private-native-only-stage/1' and m['engine_glue']['sha256']==r['actual_private_engine_glue_sha256']
boot=re.sub(r'\s+','',(a.stage/'runtime/native-only-boot.mjs').read_text()).replace('"',"'");guard='JSON.stringify(m.private_user_args)===JSON.stringify(['+','.join("'"+x+"'" for x in flags)+'])';assert guard in boot and boot.index(guard)<boot.index("args:['--main-pack',p.path,'--',...m.private_user_args]")
o={'schema':'vc-r289-six-compact-witness-pins/1','source_sha256':a.source_sha,'source_directory':str(a.source.resolve()),'recipe_sha256':a.recipe_sha,'import_sha256':a.import_sha,'export_sha256':a.export_sha,'stage_sha256':a.stage_sha,'manifest_sha256':sha(mp),'pack_sha256':r['pack_sha256'],'readback_version':version.upper(),'flags':flags,'actual_aim_source_sha256':sha(aim/'receipt.json'),'actual_terrain_source_sha256':sha(terrain/'receipt.json')}
f=D/'frozen-pins.json';assert not f.exists();f.write_text(json.dumps(o,sort_keys=True,indent=2)+'\n');print(sha(f))
