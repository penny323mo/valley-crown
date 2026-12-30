#!/usr/bin/env python3
from pathlib import Path
import argparse,hashlib,json,re
D=Path(__file__).resolve().parent;W=D.parent
p=argparse.ArgumentParser();p.add_argument('--stage',required=True,type=Path);p.add_argument('--stage-sha',required=True);p.add_argument('--export',required=True,type=Path);p.add_argument('--export-sha',required=True);a=p.parse_args()
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
get=lambda p:json.loads(p.read_text());src=W/'vc-r284-integrated-private-source';S='03a8b96d5ce776b0b7e0b9a277825f3e4d98f9b7b7d21f60ecff38d8f0884ef3';I='cb2953d6898bc795345234fade44e390999319f7be6b00de986743de52a07099';R='ba17b6dae273c372b43fe655e0e8d971e2f8df224e8c7a0e44cabc1089d5ed15'
sp=src/'source-receipt.json';ip=src/'actual-import-receipt.json';s=get(sp);i=get(ip);rp=a.stage/'stage-receipt.json';mp=a.stage/'native-only-manifest.json';ep=a.export/'export-receipt.json';r=get(rp);m=get(mp);e=get(ep)
assert sha(W/'vc-r284-integrated-private-six-web-prep/source-receipt.json')==R and sha(sp)==S and sha(ip)==I and s['actual_materialization'] and s['candidate_overlay_receipt_sha256']==R and i['candidate_overlay_receipt_sha256']==R and i['source_receipt_sha256']==S and i['actual_import_exit']==0 and not i['changed_imports'] and not i['new_source_sidecars']
assert sha(rp)==a.stage_sha and sha(ep)==a.export_sha==r['actual_export_sha256'] and sha(mp)==r['manifest_sha256'] and r['actual_current_source_receipt_sha256']==S and r['actual_current_import_receipt_sha256']==I and e['source_receipt_sha256']==S and e['actual_import_receipt_sha256']==I and e['actual_export'] and e['pack_sha256']==r['pack_sha256']==m['pack']['sha256'] and e['actual_corrected_source_recipe_sha256']==R
assert r['private'] and not r['public'] and r['native_only_private'] and r['transport_variant']=='r179-exclusive-verified-mainpack-adoption' and not r['actual_pack_adoption_runtime_proven'] and not r['actual_memory_rss_proven']
flags=m['private_user_args'];expected=['--r126-native-quality-private','--r130-armored-spear-pilot','--r133-armored-leather-pilot','--r140-armored-chainmail-pilot','--r145-armored-woven-pilot','--r148-native-continue-private','--r159-archer-wool-private','--r161-native-clarity-private','--r170-armored-helmet-pilot','--r193-worker-wool-pilot','--r199-armored-stitched-garment-pilot','--r219-native-authored-horse-pilot','--r224-worker-leather-2k-pilot','--r235-private-paid-horse-observer','--r263-original-fort-masonry-private','--r272-private-six-balanced-web'];assert flags==expected
version=re.fullmatch(r'vc-(r\d+)-native-only-stage-receipt/1',r['schema']).group(1);assert m['schema']==f'vc-{version}-private-native-only-stage/1'
assert m['engine_glue']['sha256']==r['actual_private_engine_glue_sha256']
boot=re.sub(r'\s+','',(a.stage/'runtime/native-only-boot.mjs').read_text()).replace('"',"'");guard='JSON.stringify(m.private_user_args)===JSON.stringify(['+','.join("'"+x+"'" for x in flags)+'])';assert guard in boot and boot.index(guard)<boot.index("args:['--main-pack',p.path,'--',...m.private_user_args]")
o={'schema':'vc-r284-six-web-physical-witness-pins/1','source_sha256':S,'import_sha256':I,'export_sha256':a.export_sha,'stage_sha256':a.stage_sha,'manifest_sha256':sha(mp),'pack_sha256':r['pack_sha256'],'readback_version':version.upper(),'flags':flags}
f=D/'frozen-pins.json';assert not f.exists();f.write_text(json.dumps(o,sort_keys=True,indent=2)+'\n');print(sha(f))
