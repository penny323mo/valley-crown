from pathlib import Path
import hashlib,json,difflib,subprocess,math
D=Path(__file__).resolve().parent;W=D.parent;B=W/'vc-r302-integrated-private-source';P=B/'project'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
assert sha(B/'actual-import-receipt.json')=='34395ec61e4e4fcef038cfb1db6629d9796ee244345696f7940e667bc72b4840'
assert sha(B/'source-receipt.json')=='2252686b371ed7e6a6855f8ee8878de181109d87f3c09916007005b601b1b93b'
m='frontier_r158_native_title_modes.gd';t='frontier_r122_cinematic_direct_title.gd';before={m:'caf5b01b739c56987f9570af7b31dfc94b1541e013f8425baf06f43b2fa37a55',t:'75bc30165b7d5bda6548f5578d6892cf8ec684a0eeea727583031726e8f59034'}
assert all(sha(P/k)==v for k,v in before.items())
s=(P/m).read_text()
s=s.replace('func _title():', (D/'modes_additions.gd.txt').read_text()+'\nfunc _title():',1)
s=s.replace('\t\tbuttons[count]=b\n\t_update_copy()','\t\tbuttons[count]=b\n\t_r306_mount_cards(t)\n\t_update_copy()',1)
s=s.replace('t.mode_meta.tooltip_text=rows[chosen].detail\n\tt.records_button.text="四人存檔"','t.mode_meta.tooltip_text=rows[chosen].detail\n\t_r306_refresh_cards()\n\tt.records_button.text="四人存檔紀錄"',1)
s=s.replace('t.records_button.tooltip_text="四人戰局手動存檔紀錄"','t.records_button.tooltip_text="四人戰局手動存檔紀錄；續玩須經核驗" if t.r148_feature() else "四人戰局手動存檔紀錄；續玩未開放"',1)
# Legacy layout remains safe for very small screens. Revert decorative child
# visibility/text only; never change real route button callbacks or toggles.
s=s.replace('\tlayout_visible=show_choices and can_layout(width,minimum,gap)','''\tfor count:int in r306_cards:
\t\tvar card:Control=r306_cards[count]
\t\tif not buttons.has(count):card.hide()
\t\tfor label:Label in r306_card_labels[count]:label.hide()
\t\tr306_atlas[count].hide()
\t\tif buttons.has(count):
\t\t\tvar b:Button=buttons[count]
\t\t\tb.add_theme_color_override("font_color",Color("#e5d8b6"))
\t\t\tb.add_theme_color_override("font_hover_color",Color("#fff2cc"))
\t\t\tb.add_theme_color_override("font_pressed_color",Color("#fff2cc"))
\t\tlayout_visible=show_choices and can_layout(width,minimum,gap)''',1)
# indentation for layout_visible is function scope, not loop
s=s.replace('\t\tlayout_visible=show_choices and can_layout(width,minimum,gap)','\tlayout_visible=show_choices and can_layout(width,minimum,gap)',1)
s=s.replace('\t\tvar labels:Array=r306_card_labels[count];var atlas:Control=r306_atlas[count]\n','''\t\tvar labels:Array=r306_card_labels[count];var atlas:Control=r306_atlas[count]
\t\tfor label:Label in labels:label.show()
\t\tif buttons.has(count):
\t\t\tfor key:String in ["font_color","font_hover_color","font_pressed_color","font_focus_color","font_disabled_color"]:buttons[count].add_theme_color_override(key,Color.TRANSPARENT)
''',1)
s=s.replace('"public_admission_changed":false}', '"public_admission_changed":false,"r306_battlefield_cards":r306_cards.size(),"r306_static_six_map_authenticated":r306_map_source_authenticated,"r306_columns":r306_columns,"r306_compact":r306_compact,"r306_actual_raster_verified":false}',1)
# Preserve button name, original dispatch proof block and route exact rows.
old=(P/m).read_text()
assert s[s.index('func start():'):s.index('func receipt()')]==old[old.index('func start():'):old.index('func receipt()')]
assert s[s.index('func _exact_rows()'):s.index('func mount(t)')]==old[old.index('func _exact_rows()'):old.index('func mount(t)')]
assert s.count('b.pressed.connect(_choose.bind(count))')==1
q=(P/t).read_text()
q=q.replace('func _layout():',(D/'title_additions.gd.txt').read_text()+'\nfunc _layout():',1)
q=q.replace('\tif not safe.has_area():return\n\tvar x:=safe.position.x','\tif not safe.has_area():return\n\tif _r306_layout_battlefield(area):return\n\tmode_name.show();mode_meta.show()\n\tvar x:=safe.position.x',1)
assert q.count('r158_modes.start()')==1
rows={}
for k,text in [(m,s),(t,q)]:
 p=D/k;p.write_text(text);orig=P/k;patch=D/(k+'.patch')
 patch.write_text(''.join(difflib.unified_diff(orig.read_text().splitlines(keepends=True),text.splitlines(keepends=True),fromfile='a/'+k,tofile='b/'+k)))
 assert subprocess.check_output(['patch','--silent','--fuzz=0','-o','-','-i',str(patch),str(orig)])==p.read_bytes()
 assert subprocess.check_output(['patch','--silent','--fuzz=0','-R','-o','-','-i',str(patch),str(p)])==orig.read_bytes()
 rows[k]={'before':before[k],'after':sha(p),'patch_sha256':sha(patch),'exact_forward_inverse':True}
# Static exact authored six starting positions. 2/4 illustrated team positions
# explicitly not actual coordinates; no unlicensed imagery or generated preview.
maps={}
for key,digest in [('r218','8ea6980ea1149125344aefafb012b066d59b30af3f8e9e660e813d1949c8eeaf'),('r102','c7fa574901421f4dfe15f4d37d30956362c8204cd01a8dc6625680ec69c441c2')]:
 p=P/('candidate-layout-balanced-'+key+'.json');assert sha(p)==digest;obj=json.loads(p.read_text())
 assert len(obj['seats'])==6 and len(obj['flags'])==7 and obj['map_size']==337 and obj['radius']==168 and all(max(abs(a['keep'][0]),abs(a['keep'][1]),abs(sum(a['keep'])))<=168 for a in obj['seats'])
 maps[key]={'sha256':digest,'actual_static_keeps':[{'keep':a['keep'],'team':a['team']} for a in obj['seats']],'actual_static_flags':obj['flags']}
assets={}
for rel,d in [('art/native-r76-title/valley-title-artwork.webp','5749d0bb507dba4dabae093115ba412deca5db65339a1c26618ed02c4d96a4f5'),('art/native-r76-title/royal-emblem.png','ccaea38fad542c1330f35a06c9468ca44cc8c520731ab6b5bed498c3d0995964')]:
 assert sha(P/rel)==d;assets[rel]=d
# Offline geometry math examples only (logical units, assumed CSS scales).
cases=[]
for w,h,scale in [(928,508,1.),(508,928,.65),(360,760,.5),(900,400,.75),(280,520,.5)]:
 touch=max(54,math.ceil(44/scale));gap=max(6,min(10,h*.012));deck=min(w,850);hero=max(58,min(h*.19,104));status=max(22,max(13,min(20,h*.029))*1.5);action=max(touch,58)
 columns=3 if deck>=3*max(touch,126)+2*gap else 1
 n=1 if columns==3 else 3; normal=max(touch,142 if columns==3 else 92)
 avail=h-hero-action-status-5*gap;compact=avail<normal*n+gap*(n-1);ch=max(touch,64) if compact else normal
 cell=(deck-gap*(columns-1))/columns
 cases.append({'safe_logical':[w,h],'assumed_css_scale':scale,'columns':columns,'logical_target':touch,'calculated_css_target':touch*scale,'mode_card_height':ch,'mode_fit_math_only':cell>=max(touch,108 if columns==3 else 164) and ch*n+gap*(n-1)<=avail,'actual_browser_geometry':False})
dump(D/'source-receipt.json',{'schema':'vc-r306-native-battlefield-title-source-only/1','base_actual_r302_import_receipt_sha256':sha(B/'actual-import-receipt.json'),'base_actual_r302_source_receipt_sha256':sha(B/'source-receipt.json'),'changed_source':rows,'original_art_asset_pins':assets,'exact_static_map_preview_data':maps,'two_four_map_representation':'labelled team formation only, not actual map geometry','six_map_representation':'authenticated authored static keep and flag points; fallback explicitly labelled team formation','original_route_gate_source_sha256':sha(P/'frontier_r121_native_match_router.gd'),'original_save_route_source_sha256':sha(P/'frontier_r118_spacing_records_title.gd'),'native_mode_exact_button_and_callback_unchanged':True,'native_mode_start_and_admission_functions_byte_identical':True,'unavailable_mode_is_noninteractive_panel_not_button':True,'math_only_safe_geometry_examples':cases,'new_assets':0,'new_uid':False,'new_imports':0,'actual_native':False,'actual_runtime':False,'actual_import':False,'actual_raster':False,'actual_browser':False,'public':False,'scope':'Single native cinematic title layout with actual native 1v1/2v2/3v3 mode buttons and roster/map schematic cards; original approved decorative hero, actual six static positions, explicit unavailable and save status. Existing start, record verifier, admission and gameplay authority untouched. No actual render, no iPhone proof, no browser landing-page claim.'})
print(sha(D/'source-receipt.json'),rows)
