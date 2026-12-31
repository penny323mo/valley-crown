#!/usr/bin/env python3
"""Source-only native single-screen R376 war-table. No engine, import, export, host."""
from pathlib import Path
import json,hashlib,re,difflib,math
D=Path(__file__).resolve().parent; W=D.parent; B=W/'vc-r366-integrated-private-source';P=B/'project'; C=W/'vc-r374-integrated-product-prep/source-receipt.json'
sha=lambda b:hashlib.sha256(b).hexdigest();fs=lambda p:sha(p.read_bytes());read=lambda p:json.loads(p.read_text())
def need(ok,msg):
 if not ok:raise ValueError(msg)
need(fs(B/'actual-import-receipt.json')=='3d89bfbe73dac4910a0805ec793df36bf0c20ab7626a42368db77afc5c1a74db' and fs(B/'source-receipt.json')=='d8d7d45428fb4d9512064ba65d1345d4fe616d5a71d4b027f2cf77418f0c5d38','exact actual R366')
parent=read(C);need(parent['base_actual_import_receipt_sha256']==fs(B/'actual-import-receipt.json'),'exact R374 candidate ancestry')
mode='frontier_r158_native_title_modes.gd';title='frontier_r122_cinematic_direct_title.gd';files=[mode,title]
for f in files:need(f not in parent['changed_source'],'R374 candidate not touching title files '+f)
orig={f:(P/f).read_text() for f in files};need(sha(orig[mode].encode())=='cc45be0e3349e67645b0b540a759967fe251971275de6e4241fdfaf4b5577385' and sha(orig[title].encode())=='fed52c1c9c9803839a2858aa65fd11dbbc39a68a2caa5cb34c719ec5599a64d2','exact current title mode and composition')
actual=W/'vc-r366-six-compact-barracks-spear-browser-proof/actual-next-native-single-screen-title-1280x720.png';need(fs(actual)=='4f41c963818ef299e89888f438895a315715fed01f408c154c542d7a32123d65','actual current R366 title raster for before assessment only')
geo='frontier_v15_civic_crossroads_geometry.gd';layout='frontier_map_layout.gd';router='frontier_r121_native_match_router.gd'
need(fs(P/geo)=='069e68047125c57ee9dd2617f089ef75e8df406d793031b72ad38e04b4204aa1' and fs(P/layout)=='b2a2b76e180c5dd41fa81963b1eaef6937ef21ff12ce8bb7307bdc655e36be5b','exact pure geometry constants and seat algorithms')
# The R366 router comes from actual source candidate, unaffected R374.
need(router not in parent['changed_source'] and fs(P/router)=='9cd453e73142756c2faa635d518a0b8ac492f7e3ed97f08a2df63d339e3835ea','exact current route admission')
g=(P/geo).read_text();l=(P/layout).read_text()
for x in ['const OPENLANDS_SPEC:={2:[false,98,64,16,3],4:[false,128,72,20,3],6:[true,168,90,24,4]}','var turns=seat_turns(i)','var keep=rotate(Vector2i(base_ring,0),turns)','neutral.append(Vector2i(0,inner_ring+7))','neutral.append(Vector2i(0,-inner_ring-7))','var sum:Vector2i=seats[i].keep+seats[(i+1)%count].keep','var midpoint=Vector2i(sum.x/2,sum.y/2)','var default_teams=contiguous_assignment()']:
 need(x in g,'exact canonical layout rule '+x)
for x in ['return seat*2 if player_count==2 else seat','p=Vector2i(-p.y,p.x+p.y) if hex else Vector2i(-p.y,p.x)','assignment.append(0 if 2*i<player_count else 1)']:need(x in l,'exact canonical helper '+x)
# Pure reproduction of exact square keep/neutral constants only, no map setup.
# These are static scenario schematics, never a screenshot, never resources,
# enemy intelligence, actual current fog or a dynamic game state.
square={}
for n,(radius,base,inner) in {2:(98,64,16),4:(128,72,20)}.items():
 keeps=[]
 for i in range(n):
  p=(base,0)
  for _ in range(i*2 if n==2 else i):p=(-p[1],p[0])
  keeps.append({'seat':i,'team':0 if 2*i<n else 1,'cell':list(p)})
 flags=[(0,0)]
 if n==2:flags += [(0,inner+7),(0,-inner-7)]
 else:
  for i in range(n):
   p=keeps[i]['cell'];q=keeps[(i+1)%n]['cell'];flags.append(((p[0]+q[0])//2,(p[1]+q[1])//2))
 square[n]={'radius':radius,'width':2*radius+1,'keeps':keeps,'neutral_objectives':[list(x) for x in flags],'identity':'v15_civic_crossroads_'+str(n)+'p_geometry_v1'}
need(square[2]['keeps']==[{'seat':0,'team':0,'cell':[64,0]},{'seat':1,'team':1,'cell':[-64,0]}] and square[4]['neutral_objectives']==[[0,0],[36,36],[-36,36],[-36,-36],[36,-36]],'exact seat/objective derivation')
# Authenticate existing six static source files, runtime re-verifies each exact
# selected variant before drawing. Existing R313 declared map source stays.
map_pins={}
for f,expected in [('candidate-layout-balanced-r102.json','c7fa574901421f4dfe15f4d37d30956362c8204cd01a8dc6625680ec69c441c2'),('candidate-layout-balanced-r218.json','8ea6980ea1149125344aefafb012b066d59b30af3f8e9e660e813d1949c8eeaf')]:
 need(fs(P/f)==expected,'exact six authored source '+f); q=read(P/f);need(len(q['seats'])==6 and len(q['flags'])==7 and q['radius']==168 and q['map_size']==337,'six actual static map shape');map_pins[f]={'sha256':expected,'schema':q['schema'],'identity':q['model_identity'],'keeps':q['seats'],'neutral_objectives':q['flags']}
def rep(s,a,b):need(s.count(a)==1,'exact source anchor '+repr(a[:120]));return s.replace(a,b)
a=orig[mode]
a=rep(a,'var last_dispatch_count:int=0\n','var last_dispatch_count:int=0\n'+'''# R376: one native roster rail and one selected map dossier. Original
# route buttons and Start callback are reused; no extra menu or scene.
const R376Geometry=preload("res://frontier_v15_civic_crossroads_geometry.gd")
var r376_panel:Panel
var r376_board:R376Board
var r376_name:Label
var r376_meta:Label
var r376_caption:Label
var r376_rail_label:Label
var r376_active:=false
var r376_board_source:=""
var r376_current_data:Dictionary={}
var r376_layout_info:Dictionary={}

class R376Board extends Control:
	# Not a screen capture, not a generated terrain image, not fog intel.
	# Orthographic strategic atlas, equal logical units on either axis.
	var hex_shape:=false
	var keeps:Array=[]
	var objectives:Array=[]
	var exact_layout:=false
	func _notification(what:int):
		if what==NOTIFICATION_RESIZED:queue_redraw()
	func _draw():
		var r:=Rect2(Vector2.ZERO,size)
		if minf(r.size.x,r.size.y)<42.:return
		draw_rect(r,Color("#17231e"))
		var c:Vector2=r.get_center();var scale:float=minf(r.size.x,r.size.y)*.405
		var base:PackedVector2Array=PackedVector2Array([Vector2(-1,-1),Vector2(1,-1),Vector2(1,1),Vector2(-1,1)])
		if hex_shape:
			base=PackedVector2Array()
			for i:int in range(6):
				var angle:float=float(i)*TAU/6.
				base.append(Vector2(cos(angle),sin(angle)))
		var outline:=PackedVector2Array()
		for p:Vector2 in base:outline.append(c+p*scale)
		draw_colored_polygon(outline,Color("#38483a"))
		outline.append(outline[0]);draw_polyline(outline,Color("#ae9b6a"),1.5,true)
		# Small cartographic crosshair and concentric border are scale
		# cues only, not painted roads/resources or a claim of terrain.
		var inner:=PackedVector2Array()
		for p:Vector2 in base:inner.append(c+p*scale*.94)
		inner.append(inner[0]);draw_polyline(inner,Color("#7c8058"),1.,true)
		if not exact_layout:return
		var mark:float=clampf(scale*.063,3.2,10.)
		for q:Vector2 in objectives:
			var at:Vector2=c+q*scale;var k:float=mark*.62
			var diamond:=PackedVector2Array([at+Vector2(0,-k),at+Vector2(k,0),at+Vector2(0,k),at+Vector2(-k,0)])
			draw_colored_polygon(diamond,Color("#d4b970"));diamond.append(diamond[0]);draw_polyline(diamond,Color("#302c20"),1.,true)
		for row:Dictionary in keeps:
			var at:Vector2=c+Vector2(row.at)*scale
			var fill:Color=Color("#9ccbd2") if row.team==0 else Color("#d9907d")
			draw_circle(at,mark*1.30,Color("#17231e"))
			# Castle pictogram centred at the source keep coordinate.
			var body:=Rect2(at-Vector2(mark*.75,mark*.40),Vector2(mark*1.50,mark*.95))
			draw_rect(body,fill)
			for dx:float in [-.60,0.,.60]:draw_rect(Rect2(at+Vector2(mark*(dx-.16),-mark*.78),Vector2(mark*.32,mark*.52)),fill)
			draw_rect(Rect2(at-Vector2(mark*.18,-mark*.12),Vector2(mark*.36,mark*.43)),Color("#26322c"))

func _r376_data(count:int)->Dictionary:
	if not rows.has(count):return {}
	var row:Dictionary=rows[count]
	if count==6:
		if not r306_map_source_authenticated or not r306_atlas.has(6):return {}
		var old:ModeAtlas=r306_atlas[6]
		if old.authored_positions.size()!=6 or old.authored_flags.size()!=7:return {}
		return {"keeps":old.authored_positions.duplicate(true),"objectives":old.authored_flags.duplicate(),"source":"authenticated_static_keep_and_objective_positions","hex":true}
	# Reproduce ONLY the exact constants/formulas in the existing civic
	# geometry source. Never instantiate or run setup/gameplay from title.
	if count not in [2,4] or row.geometry!=R376Geometry.OPENLANDS_IDS[count] or row.identity!=EXPECTED[count].identity:return {}
	var spec:Array=R376Geometry.OPENLANDS_SPEC[count]
	if spec.size()!=5 or spec[0]!=false or int(spec[1])*2+1!=row.width:return {}
	if count==2 and spec!=[false,98,64,16,3] or count==4 and spec!=[false,128,72,20,3]:return {}
	var radius:float=float(spec[1]);var keep_cells:Array[Vector2i]=[];var positions:Array=[];var flags:Array=[Vector2.ZERO]
	for i:int in range(count):
		var p:=Vector2i(int(spec[2]),0)
		for turn:int in range(i*2 if count==2 else i):p=Vector2i(-p.y,p.x)
		keep_cells.append(p);positions.append({"at":Vector2(p)/radius,"team":0 if i*2<count else 1})
	if count==2:
		var a:float=float(int(spec[3])+7)/radius
		flags.append(Vector2(0.,a));flags.append(Vector2(0.,-a))
	else:
		for i:int in range(count):flags.append((Vector2(keep_cells[i])+Vector2(keep_cells[(i+1)%count]))/(2.*radius))
	return {"keeps":positions,"objectives":flags,"source":"exact_civic_source_constant_schematic","hex":false}

func _r376_mount(t):
	r376_panel=Panel.new();r376_panel.name="R376SelectedBattleWarTable";r376_panel.mouse_filter=Control.MOUSE_FILTER_IGNORE
	var frame:StyleBoxFlat=t._button_style(Color("#111d19e6"),Color("#927d4b"));frame.shadow_size=0;frame.set_corner_radius_all(2)
	r376_panel.add_theme_stylebox_override("panel",frame);t.add_child(r376_panel);r376_panel.hide()
	r376_board=R376Board.new();r376_board.name="R376SelectedStaticMap";r376_board.mouse_filter=Control.MOUSE_FILTER_IGNORE;r376_panel.add_child(r376_board)
	r376_name=_r306_label(t,r376_panel,"",Color("#f2e4bd"))
	r376_meta=_r306_label(t,r376_panel,"",Color("#d0d9c6"))
	r376_caption=_r306_label(t,r376_panel,"",Color("#c3ba92"))
	r376_rail_label=_r306_label(t,t,"選擇戰場",Color("#f2e4bd"));r376_rail_label.hide()

func r376_clear():
	r376_active=false;r376_layout_info.clear()
	if is_instance_valid(r376_panel):r376_panel.hide()
	if is_instance_valid(r376_rail_label):r376_rail_label.hide()

func _r376_update_selected():
	if not is_instance_valid(r376_board) or not rows.has(chosen):return
	r376_current_data=_r376_data(chosen)
	r376_board_source=str(r376_current_data.get("source","source_unavailable"))
	r376_board.hex_shape=bool(rows[chosen].hex)
	r376_board.keeps=r376_current_data.get("keeps",[])
	r376_board.objectives=r376_current_data.get("objectives",[])
	r376_board.exact_layout=not r376_current_data.is_empty()
	r376_board.queue_redraw()
	var title_name:String="雙人木材前線" if chosen==2 else ("四人木材前線" if chosen==4 else ("均衡鐵礦前線" if rows[chosen].geometry=="v218_parallel_fronts_equal_service_geometry_v1" else "六人平行前線"))
	r376_name.text=title_name
	r376_meta.text="%d × %d 格 · %d 名電腦"%[rows[chosen].width,rows[chosen].width,chosen-1]
	r376_caption.text="主城與據點示意 · %d 主城 · %d 據點"%[r376_board.keeps.size(),r376_board.objectives.size()] if r376_board.exact_layout else "據點資料未能核對"
	if r376_active:
		var t=_title()
		if is_instance_valid(t):t._request_layout()

func _r376_tab_style(t,b:Button):
	for key:String in ["font_color","font_hover_color","font_focus_color","font_disabled_color"]:b.add_theme_color_override(key,Color("#e9dfc6"))
	for key:String in ["font_pressed_color","font_hover_pressed_color"]:b.add_theme_color_override(key,Color("#fbdf9b"))
	b.add_theme_color_override("font_outline_color",Color.TRANSPARENT)
	for style:String in ["normal","hover","pressed"]:
		var fill:Color=Color("#121c17c4") if style=="normal" else (Color("#2c3f2ef0") if style=="hover" else Color("#354936ed"))
		var edge:Color=Color("#8c8059") if style=="normal" else Color("#e1c785")
		var box:StyleBoxFlat=t._button_style(fill,edge);box.shadow_size=0;box.set_corner_radius_all(2)
		box.content_margin_left=4.;box.content_margin_right=4.;box.content_margin_top=4.;box.content_margin_bottom=4.
		if style=="pressed":box.border_width_bottom=4
		b.add_theme_stylebox_override(style,box)

func r376_place_rail(t,rect:Rect2,safe:Rect2,touch:float,gap:float)->bool:
	layout_visible=false;geometry_hold=false;r323_atlas_geometry.clear()
	if rows.size()<2 or rect.size.y<touch:return false
	var actual_count:int=buttons.size();var cell:float=(rect.size.x-gap*float(actual_count-1))/actual_count
	if cell<touch:return false
	var occupied:Array[Rect2]=[];var index:int=0
	for n:int in [2,4,6]:
		var card:Control=r306_cards[n]
		for label:Label in r306_card_labels[n]:label.hide()
		r306_atlas[n].hide()
		if not buttons.has(n):card.hide();continue
		var b:Button=buttons[n]
		_r376_tab_style(t,b);b.show();b.clip_text=true
		var font_size:float=clampf(rect.size.y*.42,15.,25.)
		t._font(b,font_size)
		while b.get_combined_minimum_size().x>cell and b.get_theme_font_size("font_size")>12:t._font(b,float(b.get_theme_font_size("font_size")-1))
		t._place(b,rect.position.x+float(index)*(cell+gap),rect.position.y,cell,rect.size.y)
		var live:Rect2=b.get_global_rect()
		if b.get_combined_minimum_size().x>cell or not safe.encloses(live) or minf(live.size.x,live.size.y)<touch or occupied.any(func(prev):return prev.intersects(live)):
			for button:Button in buttons.values():button.hide()
			geometry_hold=true;return false
		occupied.append(live);index+=1
		r323_atlas_geometry[n]={"source_kind":"selected_only_war_table","actual_drawable":false,"actual_rect":[],"actual_caption_visible":false,"actual_visible_label_rects":[]}
	layout_visible=true;r306_columns=actual_count;r306_compact=true
	for n:int in buttons:buttons[n].set_pressed_no_signal(n==chosen)
	return true

func r376_place_table(t,rect:Rect2,safe:Rect2)->bool:
	if not is_instance_valid(r376_panel) or not safe.encloses(rect):return false
	r376_panel.show();t._place(r376_panel,rect.position.x,rect.position.y,rect.size.x,rect.size.y)
	var pad:float=clampf(rect.size.x*.035,7.,13.);var inner:float=rect.size.x-2.*pad
	var name_h:float=_r316_line(t,r376_name,clampf(rect.size.y*.105,16.,25.),inner)
	var meta_h:float=_r316_line(t,r376_meta,clampf(rect.size.y*.067,12.,17.),inner)
	r376_caption.text="主城與據點示意 · %d 主城 · %d 據點"%[r376_board.keeps.size(),r376_board.objectives.size()] if r376_board.exact_layout else "據點資料未能核對"
	var caption_h:float=_r316_line(t,r376_caption,clampf(rect.size.y*.060,12.,15.),inner)
	if _r316_line_width(r376_caption)>inner and r376_board.exact_layout:
		r376_caption.text="%d 主城 · %d 據點（示意）"%[r376_board.keeps.size(),r376_board.objectives.size()]
		caption_h=_r316_line(t,r376_caption,12.,inner)
	var draw_h:float=rect.size.y-pad*2.-name_h-meta_h-caption_h-9.
	if draw_h<42. or inner<72. or _r316_line_width(r376_name)>inner or _r316_line_width(r376_meta)>inner or _r316_line_width(r376_caption)>inner:r376_panel.hide();return false
	var y:float=pad
	t._place(r376_name,pad,y,inner,name_h);y+=name_h+3.
	t._place(r376_meta,pad,y,inner,meta_h);y+=meta_h+3.
	t._place(r376_board,pad,y,inner,draw_h);y+=draw_h+3.
	t._place(r376_caption,pad,y,inner,caption_h)
	var actual:Rect2=r376_panel.get_global_rect();var table:Rect2=r376_board.get_global_rect()
	if not safe.encloses(actual) or not actual.encloses(table) or not r376_panel.get_global_rect().encloses(r376_caption.get_global_rect()):r376_panel.hide();return false
	return true

func r376_receipt()->Dictionary:
	return {"active":r376_active,"selected_count":chosen,"source_kind":r376_board_source,"source_current_identity":rows.get(chosen,{}).get("geometry","") if r376_active else "","exact_static_keeps":r376_board.keeps.size() if r376_active else 0,"exact_static_objectives":r376_board.objectives.size() if r376_active else 0,"actual_one_selected_map_board":r376_panel.is_visible_in_tree() if is_instance_valid(r376_panel) else false,"layout":r376_layout_info.duplicate(true),"actual_gameplay_render":false,"new_match_confirmed":false}
''')
a=rep(a,'\t_r306_mount_cards(t)\n\t_update_copy()','\t_r306_mount_cards(t)\n\t_r376_mount(t)\n\t_update_copy()')
a=rep(a,'\t_r306_refresh_cards()\n\t# Four-player records','\t_r306_refresh_cards()\n\t_r376_update_selected()\n\t# Four-player records')
# Fallback original cards need original appearance if R376 changed those styles.
a=rep(a,'func _r323_clear_native_button_ink(b:Button):\n','func _r323_clear_native_button_ink(b:Button):\n\tvar t=_title()\n\tif is_instance_valid(t):\n\t\tb.add_theme_stylebox_override("normal",t._button_style(Color("#15261ee8"),Color("#877247")))\n\t\tb.add_theme_stylebox_override("hover",t._button_style(Color("#2b4634f0"),Color("#f1d49b")))\n\t\tb.add_theme_stylebox_override("pressed",t._button_style(Color("#334934f7"),Color("#e8c982")))\n')
a=rep(a,'"r306_actual_raster_verified":false}','"r306_actual_raster_verified":false,"r376_selected_war_table":r376_receipt()}')
b=orig[title]
b=rep(b,'\tif _r306_layout_battlefield(area):return','\tif _r376_layout_war_table(area):return\n\tr158_modes.r376_clear();build_mark.show();art_mark.visible=fallback_art_live\n\tif _r306_layout_battlefield(area):return')
b+='''
# Native cinematic game composition. One selected scenario, compact real
# admitted mode controls, one Start, independent authenticated records.
# Uses existing title Art and exact router buttons, no added scene or modal.
func _r376_layout_war_table(area:Dictionary)->bool:
	if r158_modes.count()<2 or not is_instance_valid(r158_modes.r376_panel):return false
	var safe:Rect2=area.rect;var w:float=safe.size.x;var h:float=safe.size.y
	var touch:float=maxf(48.,ceilf(44./float(area.px_per_logical)))
	var gap:float=clampf(h*.015,6.,12.)
	var wide:bool=w>=maxf(580.,touch*10.+gap*3.) and h>=maxf(230.,touch*3.+70.)
	var title_size:float=clampf(minf(w*.085,h*.11),25.,60.)
	var short:bool=h<360.
	if short:title_size=minf(title_size,38.)
	var hero:float=maxf(46.,title_size*1.50)
	var crest_w:float=minf(hero*.78,72.)
	var art_h:float=maxf(17.,minf(h*.035,23.))
	var rail_head:float=maxf(20.,minf(h*.045,29.))
	var tab_h:float=maxf(touch,48.)
	var primary_h:float=maxf(touch,56.)
	var record_h:float=maxf(touch,46.)
	var status_h:float=maxf(29.,minf(h*.08,47.))
	var top:float=safe.position.y+hero+gap
	var bottom:float=safe.end.y-art_h-gap
	var left_w:float=w
	var table_rect:Rect2
	var rail_rect:Rect2
	var start_rect:Rect2
	var records_rect:Rect2
	var status_rect:Rect2
	var heading_rect:Rect2
	_font(title_new,clampf(h*.042,20.,29.));_font(records_button,clampf(h*.027,14.,19.));_font(lab_status,clampf(h*.024,12.,16.))
	if wide:
		left_w=clampf(w*.43,maxf(touch*float(r158_modes.count())+gap*2.,260.),w-maxf(250.,touch*3.)-gap*2.)
		var lw:float=left_w
		var tw:float=minf(w-left_w-gap*2.,420.)
		var same_row:bool=lw>=title_new.get_combined_minimum_size().x+records_button.get_combined_minimum_size().x+gap+16.
		var actions:float=primary_h if same_row else primary_h+gap+record_h
		var body:float=rail_head+tab_h+actions+status_h+gap*4.
		var table_h:float=minf(bottom-top,maxf(body+gap,clampf(h*.56,215.,340.)))
		if tw<220. or table_h<160. or bottom-top<body:return false
		var y:float=bottom-body
		heading_rect=Rect2(safe.position.x,y,lw,rail_head);y+=rail_head+gap
		rail_rect=Rect2(safe.position.x,y,lw,tab_h);y+=tab_h+gap
		if same_row:
			var rw:float=maxf(records_button.get_combined_minimum_size().x,touch)
			start_rect=Rect2(safe.position.x,y,lw-rw-gap,primary_h)
			records_rect=Rect2(start_rect.end.x+gap,y,rw,primary_h);y+=primary_h+gap
		else:
			start_rect=Rect2(safe.position.x,y,lw,primary_h);y+=primary_h+gap
			records_rect=Rect2(safe.position.x,y,lw,record_h);y+=record_h+gap
		status_rect=Rect2(safe.position.x,y,lw,status_h)
		table_rect=Rect2(safe.end.x-tw,bottom-table_h,tw,table_h)
	else:
		var same_row:bool=w>=title_new.get_combined_minimum_size().x+records_button.get_combined_minimum_size().x+gap+12.
		var actions:float=primary_h if same_row else primary_h+gap+record_h
		var want:float=bottom-top-rail_head-tab_h-actions-status_h-gap*5.
		var table_h:float=minf(285.,want)
		if table_h<128. or w<float(r158_modes.count())*touch+gap*2.:return false
		var y:float=bottom-(rail_head+tab_h+table_h+actions+status_h+gap*5.)
		heading_rect=Rect2(safe.position.x,y,w,rail_head);y+=rail_head+gap
		rail_rect=Rect2(safe.position.x,y,w,tab_h);y+=tab_h+gap
		table_rect=Rect2(safe.position.x,y,w,table_h);y+=table_h+gap
		if same_row:
			var rw:float=maxf(records_button.get_combined_minimum_size().x,touch)
			start_rect=Rect2(safe.position.x,y,w-rw-gap,primary_h)
			records_rect=Rect2(start_rect.end.x+gap,y,rw,primary_h);y+=primary_h+gap
		else:
			start_rect=Rect2(safe.position.x,y,w,primary_h);y+=primary_h+gap
			records_rect=Rect2(safe.position.x,y,w,record_h);y+=record_h+gap
		status_rect=Rect2(safe.position.x,y,w,status_h)
	var rects:Array[Rect2]=[heading_rect,rail_rect,table_rect,start_rect,records_rect,status_rect]
	var checked:Array[Rect2]=[]
	for r:Rect2 in rects:
		if not safe.encloses(r) or r.position.y<top or checked.any(func(other):return other.intersects(r)):return false
		checked.append(r)
	if minf(minf(start_rect.size.x,start_rect.size.y),minf(records_rect.size.x,records_rect.size.y))<touch:return false
	if start_rect.size.x<title_new.get_combined_minimum_size().x or records_rect.size.x<records_button.get_combined_minimum_size().x:return false
	if not r158_modes.r376_place_rail(self,rail_rect,safe,touch,gap):return false
	if not r158_modes.r376_place_table(self,table_rect,safe):return false
	var x:float=safe.position.x;var y:float=safe.position.y
	var brand_w:float=minf(w,560.)
	crest.show();title_en.show();build_mark.visible=wide and w>650.
	_font(title_word,title_size);title_word.horizontal_alignment=HORIZONTAL_ALIGNMENT_LEFT
	_place(crest,x,y,crest_w,crest_w)
	_place(title_word,x+crest_w+gap,y,brand_w-crest_w-gap,title_size*1.12)
	_font(title_en,clampf(title_size*.33,12.,20.));title_en.horizontal_alignment=HORIZONTAL_ALIGNMENT_LEFT
	_place(title_en,x+crest_w+gap,y+title_size*1.12,brand_w-crest_w-gap,maxf(15.,title_size*.36))
	mode_name.hide();mode_meta.hide()
	r158_modes.r376_rail_label.show();_font(r158_modes.r376_rail_label,clampf(rail_head*.78,16.,24.));_place(r158_modes.r376_rail_label,heading_rect.position.x,heading_rect.position.y,heading_rect.size.x,heading_rect.size.y)
	_place(title_new,start_rect.position.x,start_rect.position.y,start_rect.size.x,start_rect.size.y)
	_place(records_button,records_rect.position.x,records_rect.position.y,records_rect.size.x,records_rect.size.y);records_button.show()
	lab_status.horizontal_alignment=HORIZONTAL_ALIGNMENT_LEFT;_place(lab_status,status_rect.position.x,status_rect.position.y,status_rect.size.x,status_rect.size.y)
	_font(art_mark,12.);art_mark.horizontal_alignment=HORIZONTAL_ALIGNMENT_RIGHT
	_place(art_mark,safe.position.x,safe.end.y-art_h,w,art_h);art_mark.visible=fallback_art_live
	if build_mark.visible:
		_font(build_mark,12.);build_mark.horizontal_alignment=HORIZONTAL_ALIGNMENT_RIGHT;_place(build_mark,safe.end.x-205.,safe.position.y,205.,art_h)
	# Existing decorative landscape stays full bleed. Wide layout preserves
	# the castle/sunset at upper right instead of opaque 3 cards across it.
	shade_texture.height=512;shade_texture.fill_from=Vector2(.5,1.);shade_texture.fill_to=Vector2(.5,0.)
	if fallback_art_live and fallback_atlas!=null:
		var source_size:=fallback_source.get_size()
		var fw:=minf(source_size.x,source_size.y*size.x/size.y);var fh:=minf(source_size.y,source_size.x*size.y/size.x)
		var center:float=source_size.x*.5 if wide else source_size.x*.66
		fallback_atlas.region=Rect2(Vector2(clampf(center-fw*.5,0.,source_size.x-fw),(source_size.y-fh)*.5),Vector2(fw,fh))
	var actual_start:Rect2=title_new.get_global_rect();var actual_records:Rect2=records_button.get_global_rect()
	if not safe.encloses(actual_start) or not safe.encloses(actual_records) or actual_start.intersects(actual_records) or minf(minf(actual_start.size.x,actual_start.size.y),minf(actual_records.size.x,actual_records.size.y))<touch:return false
	r158_modes.r376_active=true
	r158_modes.r376_layout_info={"wide":wide,"actual_safe_rect":[safe.position.x,safe.position.y,safe.size.x,safe.size.y],"minimum_touch_logical":touch,"measured_css":area.actual_web_css_measured,"map_panel":[table_rect.position.x,table_rect.position.y,table_rect.size.x,table_rect.size.y],"mode_rail":[rail_rect.position.x,rail_rect.position.y,rail_rect.size.x,rail_rect.size.y],"actual_start_rect":[actual_start.position.x,actual_start.position.y,actual_start.size.x,actual_start.size.y],"actual_records_rect":[actual_records.position.x,actual_records.position.y,actual_records.size.x,actual_records.size.y],"no_inner_navigation":true}
	set_meta("r122_title_layout",{"actual_safe_rect":[safe.position.x,safe.position.y,safe.size.x,safe.size.y],"portrait":not wide,"actual_web_css_measured":area.actual_web_css_measured,"logical_target_minimum":touch,"actual_geometry_hold":false,"one_direct_start_button":title_new.pressed.get_connections().size()==1,"default_four_start":r158_modes.chosen==4,"records_secondary":true,"r158_inline_mode_layout":true,"r306_single_native_battlefield_deck":false,"r376_selected_war_table":true})
	if is_instance_valid(records_modal):_layout_records()
	return true
'''
# Explicit retained dispatch/selection and safe area closure. New layout
# never creates a Button, starts a simulation, or modifies saves/route.
for x in ['func _exact_rows()', 'func start():','\t\tv.request_lab_new(4,true)','if route.request_mode(chosen,v):','b.pressed.connect(_choose.bind(count))','if not _interactive() or not layout_visible','if not is_instance_valid(route) or not live.has(chosen)']:
 need(x in a,'route authority unchanged '+x)
need(a[a.index('func start():'):a.index('func receipt()->Dictionary:')]==orig[mode][orig[mode].index('func start():'):orig[mode].index('func receipt()->Dictionary:')],'exact start function bytes unchanged')
need(orig[title][orig[title].index('func _safe_logical()'):orig[title].index('func _r306_layout_battlefield')]==b[b.index('func _safe_logical()'):b.index('func _r306_layout_battlefield')],'exact original physical-safe measurement unchanged')
need(a.count('Button.new()')==orig[mode].count('Button.new()') and b.count('Button.new()')==orig[title].count('Button.new()'),'no new navigation button')
need('R376Geometry.new()' not in a and 'setup(' not in a[a.index('func _r376_data'):a.index('func _r376_mount')],'no simulated match or geometry setup')
need('r376_clear' in b and 'if _r306_layout_battlefield(area):return' in b,'preserved prior safe fallback')
# Model layout formulas only, no actual native rendered/layout claim.
def geometry(w,h,px,rows=3,start_min=125,records_min=138):
 touch=max(48,math.ceil(44/px));gap=min(max(h*.015,6),12);wide=w>=max(580,touch*10+gap*3) and h>=max(230,touch*3+70);title=min(max(min(w*.085,h*.11),25),60);title=min(title,38) if h<360 else title;hero=max(46,title*1.5);art=max(17,min(h*.035,23));railhead=max(20,min(h*.045,29));tab=max(touch,48);primary=max(touch,56);record=max(touch,46);status=max(29,min(h*.08,47));top=hero+gap;bottom=h-art-gap
 if wide:
  lw=min(max(w*.43,max(touch*rows+gap*2,260)),w-max(250,touch*3)-gap*2);tw=min(w-lw-gap*2,420);same=lw>=start_min+records_min+gap+16;actions=primary if same else primary+gap+record;body=railhead+tab+actions+status+gap*4;table=min(bottom-top,max(body+gap,min(max(h*.56,215),340)));fits=tw>=220 and table>=160 and bottom-top>=body and (lw-gap*(rows-1))/rows>=touch
 else:
  lw=w;tw=w;same=w>=start_min+records_min+gap+12;actions=primary if same else primary+gap+record;table=min(285,bottom-top-railhead-tab-actions-status-gap*5);fits=table>=128 and w>=rows*touch+gap*2 and (w-gap*(rows-1))/rows>=touch
 return {'safe_logical':[w,h],'px_per_logical':px,'wide':wide,'logical_touch':touch,'actual_model_only_fit':fits,'table_height':round(table,2),'tab_width':round((lw-gap*(rows-1))/rows,2),'old_fallback_retained':not fits}
checks=[geometry(*p) for p in [(1168,540,1),(960,540,1),(1280,720,1),(390,780,1),(390,720,.8),(846,390,1),(780,360,.8),(580,260,.5),(280,250,1),(430,830,1),(844,300,.8),(800,300,1),(780,340,.8)]]
need(all(x['actual_model_only_fit'] for x in checks[:5]) and checks[9]['actual_model_only_fit'] and all(x['actual_model_only_fit'] for x in checks[10:]) and not checks[7]['actual_model_only_fit'] and not checks[8]['actual_model_only_fit'],'layout arithmetic representative fit/fallback')
changes={};patch=''
for f,s in [(mode,a),(title,b)]:
 (D/f).write_text(s);p=''.join(difflib.unified_diff(orig[f].splitlines(True),s.splitlines(True),fromfile='a/'+f,tofile='b/'+f));patch+=p
 changes[f]={'before':sha(orig[f].encode()),'after':sha(s.encode()),'from':'vc-r376-game-shell-prep/'+f}
(D/'source.patch').write_text(patch)
guards={f:fs(P/f) for f in [geo,layout,router,'frontier_r67_native_immersive_title.gd','frontier_r118_spacing_records_title.gd','frontier_locale.gd',*map_pins.keys()]}
R={'schema':'vc-r376-native-one-selected-war-table-source/1','source_only':True,'base_actual_import_sha256':fs(B/'actual-import-receipt.json'),'base_source_receipt_sha256':fs(B/'source-receipt.json'),'r374_source_candidate_ancestry_sha256':fs(C),'unchanged_title_files_in_r374':True,'changes':changes,'guard_pins':guards,'actual_before_title_screenshot':str(actual.relative_to(W)),'actual_before_title_screenshot_sha256':fs(actual),'before_observation':'three large rectangular repeated cards occupying half screen, 2/4 generic team dots; original decorative artwork upper half; actual existing native one-screen entry present, not an allegation old route has nested screens','real_static_2_4_geometry':square,'real_six_existing_authenticated_source':map_pins,'new_composition':'wide: compact command rail and one large selected scenario atlas, direct Start and separate four-player records; portrait: adaptive stack preserving same admitted mode buttons and direct Start; explicit art disclosure; previous safe fallback stays','existing_start_route_bytes_unchanged':True,'existing_safe_area_measurement_bytes_unchanged':True,'existing_button_count_unchanged':True,'no_new_scene_import_raw_uid':True,'no_runtime_match_started':True,'layout_arithmetic_only':checks,'actual_new_parser':False,'actual_new_import':False,'actual_new_raster':False,'actual_new_native_route':False,'actual_phone_verified':False,'public':False,'limitations':'new layout is source-only. Font fit, natural size, actual viewport/touch geometry and state dispatch verified only on future actual runtime. Prior screenshot is actual old title, not new image. Maps are static authentic scenario schematics, not terrain preview or real gameplay screenshot.'}
(D/'source-receipt.json').write_text(json.dumps(R,indent=2,sort_keys=True)+'\n');lane={'lane':'R376 native game shell single selected authentic static war-table + real compact 2/4/6 mode rail direct Start/records no route change, exact source-only','base_actual_import_sha256':fs(B/'actual-import-receipt.json'),'base_source_receipt_sha256':fs(B/'source-receipt.json'),'files':changes,'guard_pins':guards,'source_only':True,'patch':'vc-r376-game-shell-prep/source.patch','patch_sha256':fs(D/'source.patch'),'receipt':'vc-r376-game-shell-prep/source-receipt.json','receipt_sha256':fs(D/'source-receipt.json')};(D/'lane.json').write_text(json.dumps(lane,indent=2,sort_keys=True)+'\n');print('PASS source only',lane['receipt_sha256'],checks)
