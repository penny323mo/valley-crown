from pathlib import Path
import sys,json,hashlib
base,fix,fixReceipt,out=map(Path,sys.argv[1:5]);H=lambda b:hashlib.sha256(b).hexdigest();row=lambda b:{'bytes':len(b),'sha256':H(b)}
co=(base/'combined-count-overlay-receipt.json').read_bytes();uo=(base/'combined-compact-ui-receipt.json').read_bytes();uf=fixReceipt.read_bytes()
assert H(co)=='4aae8ee35f4964e56a4beb599594325a9196efce518ece426e3377b930a9180e'
assert H(uo)=='070ed69981c3c385498c4d3bd0f95df4b1c84ce50abb3bd98dd8a4e989b88fbd'
assert H(uf)=='440331007d83538059c3c43ac458fb339f2dd598680470457d4190aba31a8c16'
c,o,f=map(json.loads,(co,uo,uf))
assert len(c['added'])==18 and len(o['added'])==len(f['added'])==3 and c['changed']==o['changed']==f['changed']=={}
assert o['actual_existing_count_overlay_sha256']==H(co) and f['actual_original_console_module_sha256']=='698a9f876e09a5ea05c8c9932fc4976a78fc3f273b3ffaeeaa4b9869d1ea247a'
count={k:(base/'count-delta'/k).read_bytes()for k in c['added']};ui={k:(base/'ui-delta'/k).read_bytes()for k in o['added']};fixed={k:(fix/k).read_bytes()for k in f['added']}
assert all(row(v)==c['added'][k]for k,v in count.items()) and all(row(v)==o['added'][k]for k,v in ui.items()) and all(row(v)==f['added'][k]for k,v in fixed.items())
n='runtime/battle-console-count-v2.mjs';assert H(ui[n])=='698a9f876e09a5ea05c8c9932fc4976a78fc3f273b3ffaeeaa4b9869d1ea247a' and H(fixed[n])=='e3088166f43dac13776773f54d89e644e35cdc293b2cb82359edaa069a791c8f'
assert ui['runtime/count-console-v2.css']==fixed['runtime/count-console-v2.css']
assert H(ui['runtime/hosted-integrate-count-console-v2.mjs'])==o['added']['runtime/hosted-integrate-count-console-v2.mjs']['sha256']
ui[n]=fixed[n]
o.update({'schema':'vc-r727-private-combined-count-fixed-console-2-6-source/1','actual_568_scope_excluded':False,'actual_844_combined_browser_pending':True,'actual_568_combined_browser_pending':True,'actual_prior_fixed_568_console_run':51997238415,'actual_prior_fixed_console_receipt_sha256':H(uf),'actual_prior_combined_ui_receipt_sha256':H(uo),'actual_only_changed_combined_module':n,'actual_same_combined_world_18_file_bytes':True,'actual_prior_combined_context_hold_run':51995946658,'actual_combined_selected_context_pending':True,'added':{k:row(v)for k,v in ui.items()}})
for tag,files in [('count-delta',count),('ui-delta',ui)]:
 for k,v in files.items():
  a=out/tag/k;a.parent.mkdir(parents=True,exist_ok=True);a.write_bytes(v)
(out/'combined-count-overlay-receipt.json').write_bytes(co)
b=(json.dumps(o,sort_keys=True,indent=2)+'\n').encode();(out/'combined-compact-ui-receipt.json').write_bytes(b)
print('world',H(co),'fixed UI',H(b),'fixed module',H(ui[n]))
