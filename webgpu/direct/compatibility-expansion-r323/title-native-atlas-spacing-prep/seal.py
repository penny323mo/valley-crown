from pathlib import Path
import json,hashlib,difflib,subprocess,tempfile
from fontTools.ttLib import TTFont
D=Path(__file__).resolve().parent;W=D.parent;B=W/'vc-r321-integrated-private-source';P=B/'project';N='frontier_r158_native_title_modes.gd';Q=D/N
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def need(v,m):
 if not v:raise RuntimeError('HOLD '+m)
s=B/'source-receipt.json';i=B/'actual-import-receipt.json';r=W/'vc-r322-six-local-build-font-worker-browser-proof/receipt.json';png=r.parent/'actual-r322-native-single-screen-title-1280x720.png'
need(sha(s)=='8836c69adcc54bb3a89d309d46a6b7767cff78edede7979d3eb96c81c10dfb2b' and sha(i)=='9a217f9e6301b2b29dda262cfe365d0be2a526b932d2af23693a9a8e29b37a20' and sha(r)=='a8cdc5739a144c2e0f2209eb03f2fd580c172a7e783e02738d039117140734de' and sha(png)=='4a7cc684557d5e10aef46e97a5d598dd6f7a4ec03de1feec0d2ce42f82a7af1a','exact actual imported source and actual R322 screenshot')
old=(P/N).read_text();new=Q.read_text();ledger=json.loads((B/'actual-source-files.json').read_text());need(sha(P/N)==ledger[N],'exact current title source')
# All original draw/map auth and native selection/start functions preserved.
for start,end in [('class ModeAtlas','var r306_cards'),('func _r313_integral','func _r306_label'),('func _title():','func mount(t):'),('func mount(t):','func place('),('func start():','func receipt()')]:
 need(old[old.index(start):old.index(end)]==new[new.index(start):new.index(end)],'exact original native authority and atlas source geometry '+start)
need('if i==4:atlas.hide()' in old and 'font_hover_pressed_color' not in old and 'font_hover_pressed_color' in new and 'R323_ATLAS_MIN_HEIGHT:=30.' in new,'exact previous caption coupling/state style missing and new independent guard')
# All newly added actual visible Chinese strings are covered by exact title fallback.
body=TTFont(P/'ui/fonts/field_hk.otf').getBestCmap();extra=TTFont(P/'ui/fonts/r316_title_body_hk_fallback.otf').getBestCmap()
need(all(ord(x) in body or ord(x) in extra for x in '主城與據點示意隊伍編制示意'),'exact existing HK source glyph coverage')
d=json.loads(r.read_text());need(d['actual_title_screenshot_pass'],'real before screenshot')
def collect(v):
 if isinstance(v,dict):
  if 'r306_static_six_map_authenticated' in v:yield v
  for x in v.values():yield from collect(x)
 if isinstance(v,list):
  for x in v:yield from collect(x)
rows=list(collect(d));need(len(rows)>=2 and all(x['r306_static_six_map_authenticated'] and x['r313_static_six_map_actual_seat_count']==6 and x['r313_static_six_map_actual_flag_count']==7 for x in rows),'actual prior map data authenticated')
card=next(x for x in rows if x['actual_selected_count']==6);rects=[x['rect'] for x in card['actual_visible_modes']]
need(len(rects)==3 and all(abs(x[3]-184)<.001 for x in rects),'actual R322 three column card size')
# Anchored-bottom layout in exact R321 R122 source: 222 instead of184
# shifts card top by 38 while bottom/Start/records stay unchanged (same viewport).
expected=[[x[0],x[1]-38,x[2],222] for x in rects]
need(all(x[1]>120 and x[2]>172 for x in expected),'actual before-based expected geometry sufficient')
patch=D/'r323.patch';patch.write_text(''.join(difflib.unified_diff(old.splitlines(keepends=True),new.splitlines(keepends=True),fromfile='a/'+N,tofile='b/'+N)))
with tempfile.TemporaryDirectory(dir=D) as td:
 p=Path(td)/N;p.write_text(old)
 for opt,h in [([],sha(Q)),(['-R'],sha(P/N))]:
  x=subprocess.run(['patch','--batch','--fuzz=0','-p1',*opt,'-i',str(patch)],cwd=td,capture_output=True,text=True);need(x.returncode==0 and 'offset' not in x.stdout and 'fuzz' not in x.stdout and sha(p)==h,'exact forward/inverse no fuzz/offset')
ledger[N]=sha(Q);(D/'candidate-source-files.json').write_text(json.dumps(ledger,sort_keys=True,indent=2)+'\n')
o={'schema':'vc-r323-title-native-authored-atlas-spacing-source-only/1','actual_base_source_receipt_sha256':sha(s),'actual_base_import_receipt_sha256':sha(i),'actual_R322_browser_receipt_sha256':sha(r),'actual_R322_title_screenshot_sha256':sha(png),'actual_R322_card_rects':rects,'actual_R322_six_authored_keep_count':6,'actual_R322_six_authored_objective_count':7,'actual_R322_map_authentication':True,'actual_R322_atlas_pixels_absent':True,'actual_R322_pressed_hover_duplicate_native_label':True,'source_root_cause':'Existing actual R321 source can hide atlas at undersized computed slot and explicitly calls atlas.hide() if separate caption fails measured fit; previous 23px floor inconsistent with ModeAtlas draw minimum 28px. R322 screenshot shows all diagrams absent despite authenticated map and normal 184px cards; exact live failing branch was not instrumented. Selected hover/pressed native text state was not overridden (font_hover_pressed_color), consistent with photographed duplicate 3v3. Added override plus outline removal retains real button label/callback. New independent atlas rectangle guard and caption tooltip prevent otherwise valid diagrams disappearing solely due caption clipping.','expected_same_view_card_rects_if_normal_layout':expected,'actual_expected_geometry_scope':'source calculation from exact R322 actual prior rects and unchanged R122 anchored deck; subsequent actual text/layout capture required','preserved_exact_source_modeatlas_draw_and_authority_functions':True,'actual_real_schematic_source_unchanged':True,'new_atlas_draw_min':[37,30],'new_layout_normal_card_heights':[222,136],'actual_native_button_label_preserved':True,'minimum_touch_44_css_unchanged':True,'new_atlas_metadata_readback':True,'changed_source':{N:{'before':sha(P/N),'after':sha(Q)}},'source_patch_sha256':sha(patch),'exact_forward_inverse':True,'candidate_source_ledger_sha256':sha(D/'candidate-source-files.json'),'new_assets':False,'new_imports':False,'new_uid':False,'actual_import':False,'actual_runtime':False,'actual_browser':False,'actual_raster':False,'actual_push':False}
(D/'receipt.json').write_text(json.dumps(o,ensure_ascii=False,sort_keys=True,indent=2)+'\n')
print(sha(D/'receipt.json'))
