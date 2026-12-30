from pathlib import Path
import hashlib
d=Path(__file__).parent
s=(d.parent/'vc-r113-native-staged-forest-web/recipe.py').read_text().replace('R113','R115').replace('r113','r115')
s=s.replace("BOOT:'fb6b81b4701e8061a54e1d73ccd95d17ea91fe0e3fc9bc7566409807de7ba7c2'","BOOT:'"+hashlib.sha256((d/'native-only-boot.template.mjs').read_bytes()).hexdigest()+"'")
a=s.index(" oldsrc=W/'vc-r112-four-hd-performance-private-source'");b=s.index(" return r",a)
s=s[:a]+''' oldsrc=W/'vc-r114-four-authored-market-private-source'
 need(sha(oldsrc/'actual-import-receipt.json')=='27782b2aeae81c82b07fc507f492ba04118b86f4831b1a2020f80810bb91d170','exact prior paid-market source/import provenance')
 b=get(oldsrc/'actual-source-files.json');ns=sub(r,'source');pre_source=sub(pre,'source')
 delta={k:{'before':b.get(k),'after':v} for k,v in pre_source.items() if b.get(k)!=v}
 need(set(b)<=set(ns) and delta==a['changed_source'] and len(delta)==12,'exact additive current witness and worker source delta, no old source removal')
 need(ns['frontier_r115_paid_market_witness.gd']=='ffdccbe8edfb52161632378f3b5444ee21122070a64b0cb0b1806545c0843f91' and ns['frontier_r51_spacing_view.gd']=='d8d1a31c8455f18e73f76043364269c58407bcc9546a500ba56f8ed02522939b' and ns['frontier_r82_native_environment.gd']=='705f7242127e76aa016c523a8056a3375a3c0b673b063122c722a238dba418b8' and ns['project.godot']=='2ffbdb43878d530ebecd59cd1e59020f5ea2ddacf4c6cb01d5b8720f7d534d42' and sub(r,'import')==get(oldsrc/'actual-import-files.json'),'exact current observation helper, prior staged forest/no-AA and unchanged imported market resources')
 prior113=W/'vc-r113-native-only-browser-proof/receipt.json'
 need(sha(prior113)==PINDATA['prior_r113_browser_receipt_sha256'] and get(prior113)['pass'] and get(prior113)['screenshot']['qualified'],'actual prior R113 real native 960 raster baseline')
'''+s[b:]
s=s.replace("'frontier_r106_native_cobblestone.gd','frontier_r66","'frontier_r106_native_cobblestone.gd','frontier_r114_authored_market.gd','frontier_r115_paid_market_witness.gd','frontier_market.gd','frontier_r66")
s=s.replace("'art/native-r110-thatch/'))","'art/native-r110-thatch/','art/native-r114-market/','art/native-r115-worker-clothing/'))")
s=s.replace("'art/native-r110-thatch/SOURCE-RECEIPT.json' in raw","'art/native-r110-thatch/SOURCE-RECEIPT.json' in raw and 'art/native-r114-market/SOURCE-CREDITS.md' in raw and 'art/native-r115-worker-clothing/SOURCE-CREDITS.md' in raw and 'art/native-r115-worker-clothing/SOURCE-RECEIPT.json' in raw")
s=s.replace("sum(k.endswith('.bin') for k in raw)==45","sum(k.endswith('.bin') for k in raw)==51").replace("actual forty-five exact","actual fifty-one exact")
s=s.replace("'art/native-r102-civic/')):continue","'art/native-r102-civic/','art/native-r114-market/')):continue")
s=s.replace("sum(k.startswith('art/native-r102-civic/') for k in remaps)==47","sum(k.startswith('art/native-r102-civic/') for k in remaps)==47 and sum(k.startswith('art/native-r114-market/') for k in remaps)==8").replace('exact 69 relevant runtime remaps','exact 77 relevant runtime remaps')
a=s.index('NATIVE_RECEIPT=');b=s.index('def stage(',a)
s=s[:a]+'''NATIVE_RECEIPT='6203b2d075d226f59d7b0749a9ff649bd7b25be5a884e47dff15f44f9fa665d2'
def verify_native_art(proof,psha):
 need(psha==NATIVE_RECEIPT and sha(proof/'actual-native-receipt.json')==psha,'exact prior R114 native paid market proof')
 v=get(proof/'actual-native-receipt.json');a=v['actual']
 need(v['actual_native_exit']==0 and v['actual_check_exit']==0 and v['actual_project_bytes_unchanged'] and v['raw_native_log_sha256']==sha(proof/'actual-native.log') and a['pass'] and not a['failures'] and not a['actual_raster'] and not a['hd_quality_ready'],'actual prior paid native market PASS; original atlas quality held')
 p=a['market_payment'];m=a['actual_art_before_reset']['actual_markets'];need(p['accepted'] and p['delta']==[0,90,25] and len(p['cells'])==21 and a['age2_payment']['cost']==[80,60,30] and a['construction']['done'] and a['construction']['ticks']==226 and a['actual_visual_reset'] and len(m)==1 and m[0]['actual_query_mesh_preserved'] and len(m[0]['actual_merchant_rows'])==2,'actual paid ordinary native market, exact source artifact and query')
 prior=W/'vc-r113-four-hd-staged-forest-private-source/actual-native-receipt.json';need(sha(prior)=='2362de04c807b92fa5d8ccce28f6922eeeb0dd08808b7ef6c2df83e5b818d4de' and get(prior)['actual']['pass'],'actual prior staged forest native proof')
 r=audit_source();need(r['frontier_r114_authored_market.gd']==get(proof/'actual-source-files.json')['frontier_r114_authored_market.gd'] and r['frontier_market.gd']==get(proof/'actual-source-files.json')['frontier_market.gd'],'exact prior market presentation source unchanged')
 return {'prior_r114_native_paid_market_pass':True,'prior_r113_native_staged_forest_pass':True,'current_r115_actual_native_paid_ui_witness':False,'current_optional_worker_material_qualified':False,'full_current_market_browser_pass':False,'native_observation_engine':v['actual_engine'],'target_engine':'Godot 4.6.3.stable.official.7d41c59c4','native_receipt_sha256':psha,'quality_admitted':False,'actual_native_raster':False,'actual_ordinary_paid_market_browser_required':True,'current_capture_backing_target':[960,540]}
'''+s[b:]
(d/'recipe.py').write_text(s)
