from pathlib import Path
import hashlib,json,subprocess,tempfile,difflib
D=Path(__file__).resolve().parent;W=D.parent;B=W/'vc-r314-integrated-private-source';P=B/'project';Q=D/'project'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def need(ok,m):
 if not ok:raise RuntimeError('HOLD '+m)
s=B/'source-receipt.json';i=B/'actual-import-receipt.json';r=W/'vc-r315-six-title-paid-native-dispatch-browser-proof/receipt.json';png=r.parent/'actual-r312-native-single-screen-title-1280x720.png'
need(sha(s)=='cffc78a3b72d3d3075cc14d28d70bc096c0b241feafa801ad0624ca7f2557e29' and sha(i)=='4e9227d2303defff5f70097aa52344d190bdbcd032ab01a55436449eb271d8a2' and sha(r)=='6238ab1cedef58a5af39f66ec7d64b7f4ae5c83a2b69f5d996646dd1de89f85b' and sha(png)=='555e684185ca22dff676b0041ed9a4d70b63348adb99cfaf3827e1a9c4b39dba','exact actual source/import and R315 screenshot')
source=json.loads((B/'actual-source-files.json').read_text());coverage=json.loads((D/'font-coverage.json').read_text())
need(all(sha(P/v['base_file'])==source[v['base_file']]==v['base_sha256'] and sha(Q/v['file'])==v['sha256'] and v['all_required_covered'] and v['exact_original_outline_and_advance_per_glyph_verified'] for v in coverage['fonts']),'exact source original and glyph coverage')
need(sha(P/coverage['existing_license_file'])==source[coverage['existing_license_file']]==coverage['existing_license_sha256'] and sha(Q/coverage['credits_path'])==coverage['credits_sha256'],'exact source OFL notice')
changes={}
for k in ['frontier_r122_cinematic_direct_title.gd','frontier_r158_native_title_modes.gd','export_presets.cfg']:
 a=P/k;b=Q/k;need(sha(a)==source[k] and sha(a)!=sha(b),'exact changed existing source '+k)
 p=D/(k+'.patch');p.write_text(''.join(difflib.unified_diff(a.read_text().splitlines(keepends=True),b.read_text().splitlines(keepends=True),fromfile='a/'+k,tofile='b/'+k)))
 with tempfile.TemporaryDirectory(dir=D) as td:
  y=Path(td)/k;y.write_bytes(a.read_bytes())
  for opt,ref in [([],b),(['-R'],a)]:
   x=subprocess.run(['patch','--batch','--fuzz=0','-p1',*opt,'-i',str(p)],cwd=td,capture_output=True,text=True)
   need(x.returncode==0 and 'offset' not in x.stdout and 'fuzz' not in x.stdout and sha(y)==sha(ref),'exact forward inverse '+k)
 changes[k]={'before':sha(a),'after':sha(b),'bytes':b.stat().st_size,'patch_sha256':sha(p)}
for row in coverage['fonts']+[{'file':coverage['credits_path'],'sha256':coverage['credits_sha256']}]:
 k=row['file'];need(k not in source and sha(Q/k)==row['sha256'],'new exact raw '+k);changes[k]={'before':None,'after':row['sha256'],'bytes':(Q/k).stat().st_size}
old=(P/'frontier_r158_native_title_modes.gd').read_text();new=(Q/'frontier_r158_native_title_modes.gd').read_text()
need(old[old.index('func _title():'):]==new[new.index('func _title():'):],'native callback route/auth/save and readback unchanged')
old=(P/'export_presets.cfg').read_text();new=(Q/'export_presets.cfg').read_text();need(new==old.replace('ui/fonts/ROYAL-FONT-CREDITS.md','ui/fonts/ROYAL-FONT-CREDITS.md,ui/fonts/R316-TITLE-HK-FONT-CREDITS.md'),'only explicit OFL credits addition')
# Conservative source-only line-height calculation from installed actual field
# font's hhea metrics; Godot measures actual label minimum at runtime.
from fontTools.ttLib import TTFont
f=TTFont(P/'ui/fonts/field_hk.otf');ratio=(f['hhea'].ascent-f['hhea'].descent)/f['head'].unitsPerEm
import math
hs={str(v):math.ceil(ratio*v)+2 for v in [12,13,14,19,20,21]}
three=(184-16-(hs['21']+hs['14']+2*hs['13']+hs['12'])-12)
one=(124-16-(hs['19']+2*hs['13']+hs['12'])-9)
compact=70-16-hs['20']-hs['13']
need(three>=23 and one>=0 and compact>=0,'conservative metric-based nonoverlap')
ledger=source|{k:v['after'] for k,v in changes.items()};(D/'candidate-source-files.json').write_text(json.dumps(ledger,sort_keys=True,indent=2)+'\n')
o={'schema':'vc-r316-native-title-hk-glyph-spacing-source-only/1','base_actual_source_receipt_sha256':sha(s),'base_actual_import_receipt_sha256':sha(i),'actual_R315_browser_receipt_sha256':sha(r),'actual_R315_before_screenshot_sha256':sha(png),'actual_before_screenshot_missing_glyphs':['均','衡','編','腦','紀','錄','非'],'font_coverage_sha256':sha(D/'font-coverage.json'),'font_glyph_count_per_fallback':coverage['fonts'][0]['missing_glyph_count'],'all_static_title_scope_codepoints_covered':True,'required_static_codepoint_count':coverage['required_codepoint_count'],'exact_source_changes':changes,'candidate_source_files_sha256':sha(D/'candidate-source-files.json'),'expected_preimport_source_count':len(ledger),'expected_new_font_imports':'two new generated .otf.import sidecars and exact corresponding .godot/imported font resources to validate after real import; not claimed now','prior_imports_unchanged_expected':806,'static_layout_metrics':{'line_height_conservative_hhea':hs,'three_column_normal_h':184,'three_column_min_atlas_remaining':three,'one_column_normal_h':124,'one_column_remaining':one,'compact_h':70,'compact_remaining':compact,'actual_native_label_metrics_runtime_required':True,'minimum_native_touch_44_css_unchanged':True},'native_callbacks_auth_admission_save_unchanged':True,'title_local_font_only_shared_body_display_unmutated':True,'source_only':True,'actual_import':False,'actual_parser':False,'actual_runtime':False,'actual_browser':False,'actual_raster':False,'actual_push':False}
(D/'receipt.json').write_text(json.dumps(o,ensure_ascii=False,sort_keys=True,indent=2)+'\n')
print(sha(D/'receipt.json'))
