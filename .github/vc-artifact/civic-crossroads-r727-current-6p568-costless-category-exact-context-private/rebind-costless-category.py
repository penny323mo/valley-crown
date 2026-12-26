from pathlib import Path
import sys,json,hashlib
base,fix,out=map(Path,sys.argv[1:4]);H=lambda b:hashlib.sha256(b).hexdigest();row=lambda b:{'bytes':len(b),'sha256':H(b)}
co=(base/'combined-count-overlay-receipt.json').read_bytes();uo=(base/'combined-compact-ui-receipt.json').read_bytes()
assert H(co)=='4aae8ee35f4964e56a4beb599594325a9196efce518ece426e3377b930a9180e' and H(uo)=='43ff3244e10306667a58af9ab8859f2334b638dd394980834ea181bd315ab512'
c,o=map(json.loads,(co,uo));assert len(c['added'])==18 and len(o['added'])==3 and c['changed']==o['changed']=={} and o['actual_existing_count_overlay_sha256']==H(co)
count={k:(base/'count-delta'/k).read_bytes() for k in c['added']};ui={k:(base/'ui-delta'/k).read_bytes() for k in o['added']}
assert all(row(v)==c['added'][k] for k,v in count.items()) and all(row(v)==o['added'][k] for k,v in ui.items())
n='runtime/battle-console-count-v2.mjs';f=fix.read_bytes();assert H(ui[n])=='e3088166f43dac13776773f54d89e644e35cdc293b2cb82359edaa069a791c8f' and H(f)=='74cddb8ca46d6ab1d0e33f859656d80929e4a6196a4e0189d71ea2f6b6dbc4ce'
old=b'const presentationOnly=row.method==="presentation_control"&&["deck_open","deck_close","deck_next","deck_prev"].includes(action)&&row.display_cost==null;';new=b'const presentationOnly=row.display_cost==null&&((row.method==="presentation_control"&&["deck_open","deck_close","deck_next","deck_prev"].includes(action))||(row.method==="set_deck_category"&&["build","train","economy"].includes(action)));'
assert ui[n].count(old)==1 and ui[n].replace(old,new)==f
ui[n]=f;o.update({'schema':'vc-r727-private-combined-count-costless-exact-category-context-source/1','actual_prior_combined_fixed_ui_receipt_sha256':H(uo),'actual_prior_6p568_military_category_hold_run':52010083764,'actual_prior_6p568_military_category_hold_receipt_sha256':'dd624b757727f101aefccf4c83277b605cf5dc192801c795b4bd1c2406d181ea','actual_only_changed_combined_module':n,'actual_costless_category_exact_opt_in_pending':True,'actual_costless_category_allowlist':['build','train','economy'],'actual_category_requires_same_current_native_displayed_bank_fog_each_endpoint':True,'actual_paid_guard_unchanged':True,'added':{k:row(v) for k,v in ui.items()}})
b=(json.dumps(o,sort_keys=True,indent=2)+'\n').encode()
if str(out)!='--dry-run':
 for tag,files in [('count-delta',count),('ui-delta',ui)]:
  for k,v in files.items():
   a=out/tag/k;a.parent.mkdir(parents=True,exist_ok=True);a.write_bytes(v)
 (out/'combined-count-overlay-receipt.json').write_bytes(co);(out/'combined-compact-ui-receipt.json').write_bytes(b)
print(H(b),len(b),H(f),len(f))
