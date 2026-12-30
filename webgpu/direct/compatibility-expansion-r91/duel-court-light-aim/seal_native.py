from pathlib import Path
import hashlib,json
ROOT=Path('/workspace/scratch/539b1a9434de');SRC=ROOT/'vc-r91-duel-courtyard-light-aim-web-source'
P=ROOT/'vc-r91-duel-courtyard-native-proof'
REC=ROOT/(SRC.name+'-receipt.json')
def sha(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
r=json.loads(REC.read_text());assert sha(REC)=='69b6e429091ce34c92dbe9e4b0b08364a7e1cc4b44e855d43169f5c98de29674'
assert (P/'native.exit').read_text().strip()=='0'
assert all((P/(f+'.check.exit')).read_text().strip()=='0' for f in ['frontier_r62_duel_art_view.gd','proof_r89_courtyard.gd'])
line=[x.split(' ',1)[1] for x in (P/'native.log').read_text().splitlines() if x.startswith('R89_NATIVE_COURTYARD_PROOF ')]
assert len(line)==1
actual=json.loads(line[0]);assert actual['pass'] and actual['route']=='duel' and not actual['actual_raster'] and actual['actual_native_mask_cells']==81 and actual['actual_native_query']==0 and actual['actual_unchanged_old_mesh'] and actual['old_restored_on_explicit_scope_loss']
row=next(x for x in actual['actual']['actual_current_retired_paving'] if x['seat']==0)
assert row['actual_legacy_square_hidden'] and row['actual_original_paving_mesh_retained'] and row['actual_original_query_body_retained'] and row['actual_ground_source_pixels']==[2048,2048] and row['actual_earth_atlas_samples']==309 and row['actual_stone_atlas_samples']==35
for f in r['courtyard_additive_delta']:assert sha(SRC/f)==sha(P/'project'/f)==r['courtyard_additive_delta'][f]['after']
a={'schema':'vc-r91-native-duel-courtyard-binding-receipt/1','actual_native_pass':True,'actual_attempts':1,'actual':actual,'native_log_sha256':sha(P/'native.log'),'fixture_sha256':sha(P/'project/proof_r89_courtyard.gd'),'check_only':{f:sha(P/(f+'.check.log')) for f in ['frontier_r62_duel_art_view.gd','proof_r89_courtyard.gd']},'source_view_sha256':sha(SRC/'frontier_r62_duel_art_view.gd'),'actual_raster':False,'browser':False,'phone':False}
ap=P/'actual-native-receipt.json';ap.write_text(json.dumps(a,indent=2,sort_keys=True)+'\n')
r.update({'actual_courtyard_native_runtime_verified':True,'courtyard_native_actual_receipt_sha256':sha(ap),'courtyard_native_log_sha256':sha(P/'native.log'),'courtyard_native_fixture_attempts':1,'actual_courtyard_raster_verified':False})
REC.write_text(json.dumps(r,indent=2,sort_keys=True)+'\n')
print('source receipt',sha(REC),'actual courtyard receipt',sha(ap))
