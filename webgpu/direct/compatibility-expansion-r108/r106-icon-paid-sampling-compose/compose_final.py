from pathlib import Path
import hashlib,json
D=Path(__file__).parent;R=Path('/workspace/scratch/539b1a9434de');BASE=R/'vc-r106-art-quality-private-source';P=BASE/'project';S=Path('/tmp/vc-r106-prep/native-texture-sampling');PAID=R/'vc-r107-paid-source-material-audit';O=D/'overlay-final'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def exact_json(p,h):assert sha(p)==h,(p,sha(p));return json.loads(p.read_text())
icons=exact_json(BASE/'r106-icon-post-import-receipt.json','fbea00d8c402d1be960fb46af7c4d6119125099127cf6751abb9e1dea8ac90c9')
assert icons['actual_import_exit']==0 and (BASE/'r106-icon-import.exit').read_text().strip()=='0' and sha(BASE/'r106-icon-import.log')==icons['actual_import_log_sha256']
assert icons['actual_source_rows']==2219 and icons['actual_import_rows']==676 and icons['old_exact_import_rows']==666 and icons['new_import_rows']==10
preset=P/'export_presets.cfg';assert sha(preset)=='ae2db159a98e54bdcd8eb4b0cd8a70abee131520a1cf86d010a494dc7a5a26d6'
for n in ('SOURCE-CREDITS.md','SOURCE-RECEIPT.json'):assert 'ui/portraits/r104/'+n in preset.read_text() and (P/'ui/portraits/r104'/n).is_file()
assert 'art/native-r106-shingle/' not in preset.read_text()
for role,row in icons['actual_binding_remaps'].items():
 p=P/row['actual_import_remap'];assert sha(p)==row['actual_import_sha256']
 assert sha(p.with_suffix('.md5'))==row['actual_import_md5file_sha256']
 assert sha(P/'ui/portraits/r104'/(role+'.png'))==row['actual_source_sha256']
rs=exact_json(S/'source-receipt.json','2235cf231ce2ef246d2430f4f7d5b85c8f74e84e0d3902ed4069b670f9c93810')
rp=exact_json(PAID/'receipt.json','aa1f9f95b5819b7dec4f065a1aee5e18858b2fa82f42ebd250e3ffcc65903e21')
assert rp['source_only'] and not rp['actual_native_runtime'] and rp['new_raw_assets']==0 and sha(PAID/'source-material-inventory.json')==rp['inventory_sha256']
expanded=exact_json(PAID/'expanded-receipt.json','2614c98411a38e389a56a3d211f9216c8506b7fa0821f8e2c2d1e1f7b9c9cebc')
assert expanded['source_only'] and expanded['no_new_raw_assets'] and expanded['base_r105_helper_sha256']==rp['helper_before'] and expanded['storehouse_patch_sha256']==rp['helper_after'] and sha(PAID/'frontier_r82_native_architecture.gd')==rp['helper_after']
N='frontier_r82_native_architecture.gd';patches={n:{'old_sha256':q['old_sha256'],'new_sha256':q['new_sha256'],'from':str(S/'overlay'/n)} for n,q in rs['patches'].items() if n!='frontier_r102_private_civic_precinct.gd'}
assert len(patches)==6
patches[N]={'old_sha256':expanded['base_r105_helper_sha256'],'new_sha256':expanded['expanded_patch_sha256'],'from':str(PAID/'frontier_r82_native_architecture.storehouse-hall.gd')}
for n,q in patches.items():assert sha(P/n)==q['old_sha256'] and sha(Path(q['from']))==q['new_sha256'],n
assert 'export_presets.cfg' not in patches and 'frontier_r102_private_civic_precinct.gd' not in patches
assert not O.exists();O.mkdir()
for n,q in patches.items():(O/n).write_bytes(Path(q['from']).read_bytes())
q={'schema':'vc-r108-icon-paid-sampling-combined-source-overlay/1','base_project':str(P),'base_icon_actual_import_receipt_sha256':sha(BASE/'r106-icon-post-import-receipt.json'),'base_icon_actual_import_log_sha256':sha(BASE/'r106-icon-import.log'),'actual_icon_source_imports_rehashed':5,'actual_icon_imported_md5files_rehashed':5,'base_icon_source_rows':2219,'base_icon_import_rows':676,'base_export_preset_sha256_unchanged':sha(preset),'portrait_r104_credits_pins':{n:sha(P/'ui/portraits/r104'/n) for n in ('SOURCE-CREDITS.md','SOURCE-RECEIPT.json')},'sampling_source_receipt_sha256':sha(S/'source-receipt.json'),'paid_storehouse_source_receipt_sha256':sha(PAID/'receipt.json'),'paid_final_expanded_source_receipt_sha256':sha(PAID/'expanded-receipt.json'), 'paid_house_material_held':True,'patches':{n:{'old_sha256':v['old_sha256'],'new_sha256':sha(O/n)} for n,v in patches.items()},'private_civic_helper_excluded':True,'private_roof_raw_folder_excluded':True,'private_roof_donor_receipt_sha256':'dd1d6d0a256524149c517f2114f47b9e64942393c4e53fa092118c8e658359e7','strong_keep_restore_separate_agent':True,'source_asset_changes':0,'actual_compile_runtime_or_raster':False,'public':False}
(D/'source-receipt-final.json').write_text(json.dumps(q,sort_keys=True,indent=2)+'\n');print('receipt',sha(D/'source-receipt-final.json'))
