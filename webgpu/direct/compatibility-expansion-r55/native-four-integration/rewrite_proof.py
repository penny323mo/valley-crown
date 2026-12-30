from pathlib import Path
import hashlib
ROOT=Path('/tmp/vc-r55-prep/native-four-integration')
base=Path('/tmp/vc-r51-prep/native-spacing-route/proof_r51_spacing_native_route.gd')
assert hashlib.sha256(base.read_bytes()).hexdigest()=='ef4e89757730812986e679703bb6abaa3cfc361918d662573bedb0630eb5b225'
s=base.read_text()
def one(a,b):
 global s
 assert s.count(a)==1, a
 s=s.replace(a,b,1)
one('## Future one integrated real native scene + callback proof, unexecuted.','## Future R53 integrated native art and corrected model route, unexecuted.\n## Only runs on the separately disposable R55 exact overlay; no browser.')
one('const Bridge=preload("res://frontier_r51_spacing_render_bridge.gd")','const Bridge=preload("res://frontier_r53_spacing_artist_bridge.gd")\nconst Terrain=preload("res://frontier_r53_spacing_current_terrain.gd")\nconst WIRE="vc-r53-spacing-three-render/1"')
one('"R51 actual independent R50 model in native scene, current projection and real paid UI callbacks; no browser/export"','"R55 actual integrated R53 artist route with R50 authority, real current art and paid native callbacks; no browser/export"')
one('R51_SPACING_ROUTE_PROOF','R55_SPACING_THREE_NATIVE_PROOF')
s=s.replace('"schema":Scope.WIRE','"schema":WIRE').replace('p.schema==Scope.WIRE','p.schema==WIRE')
one('var current:=Marshalls.base64_to_raw(p.terrain.current_b64)\n\tvar known', 'var current:=Marshalls.base64_to_raw(p.terrain.current_b64)\n\tvar expected_current:PackedByteArray=g.sight_now.duplicate()\n\tvar model_current:Dictionary=g.sim._repair_visible_cells(g.seat)\n\tfor i:int in expected_current.size():\n\t\tif expected_current[i]>0 and not model_current.has(g.sim.map.decode(i)):expected_current[i]=0\n\tvar known')
one('current==g.sight_now and explored==g.sight_then','current==expected_current and explored==g.sight_then')
one('check(invalid==0,"current-only actual actor/site/stock/keep/flag data and explored terrain")','if not check(invalid==0,"current-only actual actor/site/stock/keep/flag data and explored terrain"):finish();return\n\tif not _art_validate(g,p,"opening",false):finish();return')
one('var first:=b.snapshot()','check(not b.dispatch(JSON.stringify({"schema":Scope.WIRE,"type":"snapshot"})).accepted,"old R51 native-only wire rejected by artist bridge")\n\tvar first:=b.snapshot()')
one('var collisions:=0\n\tfor i:int in 350:', '''g.refresh(0.0)
	var stage:Dictionary=b.snapshot(true)
	if not _art_validate(g,stage,"paid_start",true):finish();return
	var stage_row:Dictionary=_row(stage.sites,sites)
	var pose:Dictionary=stage_row.get("construction_art_pose",{})
	if not check(not pose.is_empty() and pose.get("schema")=="vc-current-native-site-construction-presentation/2" and pose.get("form")=="own_native_stage" and pose.get("actual_kind")=="barracks" and pose.get("actual_owner")==0 and pose.get("site_id")==sites and pose.get("native_footprint_cells")==21 and pose.get("native_halted")==false and pose.get("native_layer_triangles")==[84,288,72] and pose.get("construction_progress",{}).get("basis")=="actual_paid_work_milestone","actual paid construction stage mesh/material/progress witness"):finish();return
	receipt["construction_stage"]=pose
	var collisions:=0
	var cargo_witness:Dictionary={}
	for i:int in 350:''')
one('g.advance_one();collisions+=_overlaps(g.sim)\n\t\tif g.sim.sites[sites].done:break','''g.advance_one();collisions+=_overlaps(g.sim)
		if cargo_witness.is_empty() and i%8==0:
			var carrier:=-1
			for id:int in g.sim.players[0].worker_ids:
				var actor:Dictionary=g.sim.people[id]
				if actor.cargo>0 and g.sim._visible(0,actor.pos):carrier=id;break
			if carrier>=0:
				g.refresh(0.0)
				var cargo_packet:Dictionary=b.snapshot()
				var carried:=_row(cargo_packet.actors,carrier)
				var actual:Dictionary=g.sim.people[carrier]
				if not carried.is_empty() and carried.get("has_cargo")==true and carried.get("cargo_amount")==actual.cargo and carried.get("cargo_material")==actual.material and carried.cell==_cell(actual.pos):
					cargo_witness={"id":carrier,"tick":g.sim.ticks,"cargo":actual.cargo,"material":actual.material,"cell":carried.cell}
		if g.sim.sites[sites].done:break''')
one('var facility_point:Vector2=g.camera.unproject_position(g.where(g.sim.sites[sites].pos))','''if not check(not cargo_witness.is_empty(),"actual living own worker positive cargo exported on correct native cell"):finish();return
	receipt["cargo"]=cargo_witness
	var completed_packet:Dictionary=b.snapshot(true)
	if not _art_validate(g,completed_packet,"paid_complete",true):finish();return
	if not check(completed_packet.settlement_authority.rows.any(func(r):return r.kind=="barracks" and r.id==sites and r.complete),"actual paid completed native barracks source admitted"):finish();return
	var facility_point:Vector2=g.camera.unproject_position(g.where(g.sim.sites[sites].pos))''')
# Hash helper/projection checks appended before run declaration.
a='func run():'
b='''func _hash(bytes:PackedByteArray)->String:
	var h:=HashingContext.new()
	h.start(HashingContext.HASH_SHA256);h.update(bytes)
	return h.finish().hex_encode()
func _row(rows:Array,id:int)->Dictionary:
	for r:Dictionary in rows:
		if r.id==id:return r
	return {}
func _art_validate(g,p:Dictionary,label:String,paid:bool)->bool:
	# Read actual source/channel arrays; no synthetic fog or fake native ACK.
	var before_bank:Array=g.sim.bank(0).duplicate()
	var before_tick:int=g.sim.ticks
	var mask:PackedByteArray=g.sight_now.duplicate()
	var explored:PackedByteArray=g.sight_then.duplicate()
	var auth:Dictionary=p.get("r53_render_authority",{})
	var art:Dictionary=p.get("terrain_art_current",{})
	if not check(p.active and p.schema==WIRE and p.lineage==51 and auth.get("schema")=="vc-r53-current-spacing-art/1" and auth.get("model")==Scope.MODEL_ID and auth.get("geometry")==Scope.GEOMETRY_ID and auth.get("native_canvas_required")==true and auth.get("native_draw_lease")==false and auth.get("native_simulation_mutation")==false and auth.get("public")==false and not p.has("native_draw_budget") and not p.has("native_viewport_recovery") and not p.has("own_logistics_current"),label+" precise new wire and no old lease/logistics"):return false
	if not check(auth.get("actual_terrain_eligible")==true and art.get("eligible")==true and art.get("schema")==Terrain.SCHEMA and art.get("source_shader_sha")==Terrain.SOURCE_SHA and is_instance_valid(g.product_landscape) and g.product_landscape.layout==g.sim.map and g.product_landscape.has_signature and g.product_landscape.apron_initialized,label+" actual RegionalTerrain and forecourt CPU source admitted"):return false
	var sx:int=art.size[0];var sy:int=art.size[1];var ox:int=art.origin[0];var oy:int=art.origin[1]
	if not check(sx>0 and sy>0 and sx<=112 and sy<=112 and sx*sy*80<=1000000 and ox>=-128 and oy>=-128 and ox+sx<=129 and oy+sy<=129,label+" bounded exact native camera crop"):return false
	var design:=Marshalls.base64_to_raw(art.design_b64)
	var authority:=Marshalls.base64_to_raw(art.authority_b64)
	var road:=Marshalls.base64_to_raw(art.road_b64)
	var court:=Marshalls.base64_to_raw(art.court_b64)
	if not check(design.size()==sx*sy*4 and authority.size()==sx*sy*4 and road.size()==sx*sy*36 and court.size()==sx*sy*36,label+" exact crop dimensions and eight source channels"):return false
	var cpu:Dictionary=Terrain._cpu_sources(g,257)
	if not check(cpu.size()==8,label+" true CPU backing and source texture bindings"):return false
	var visible:=0
	var reserved:=0
	var paid_count:=0
	var gate_count:=0
	var errors:=0
	var native_shader:ShaderMaterial=g.product_landscape.material
	if not check(native_shader.shader.code.sha256_text()==Terrain.SOURCE_SHA,label+" exact actual shader hash"):return false
	var design_cpu:PackedByteArray=cpu.civic_atlas
	var legal_cpu:PackedByteArray=cpu.civic_legal
	var road_cpu:PackedByteArray=cpu.mature_road_atlas
	var wheel_cpu:PackedByteArray=cpu.projected_wheel_atlas
	var paid_authority:PackedByteArray=cpu.paid_court_authority
	var paid_cpu:PackedByteArray=cpu.paid_court_atlas
	var gate_authority:PackedByteArray=cpu.timber_gate_authority
	var gate_cpu:PackedByteArray=cpu.timber_gate_mask
	for y:int in sy:
		for x:int in sx:
			var cell:=Vector2i(ox+x,oy+y)
			var is_current:bool=g.visible_now(cell) and g.sim._visible(0,cell)
			var ci:int=g.sim.map.index(cell)
			var co:int=(y*sx+x)*4
			var is_reserved:bool=is_current and legal_cpu[ci]>=191 and g.sim.map.artery_cells.has(cell)
			var is_paid:bool=is_current and paid_authority[ci*2]>=128
			var is_gate:bool=is_current and gate_authority[ci]>=128
			if is_current:visible+=1
			if is_reserved:reserved+=1
			if is_paid:paid_count+=1
			if is_gate:gate_count+=1
			for i:int in 4:
				var expect_auth:int=255 if [is_current,is_reserved,is_paid,is_gate][i] else 0
				if authority[co+i]!=expect_auth or design[co+i]!=(design_cpu[ci*4+i] if is_current else 0):errors+=1
			for dy:int in 3:
				for dx:int in 3:
					var jj:int=((oy+y+128)*3+dy)*771+(ox+x+128)*3+dx
					var out:int=((y*3+dy)*sx*3+x*3+dx)*4
					for k:int in 3:
						if road[out+k]!=(road_cpu[jj*4+k] if is_reserved else 0):errors+=1
					if road[out+3]!=(wheel_cpu[jj] if is_reserved else 0):errors+=1
					for k:int in 2:
						if court[out+k]!=(paid_cpu[jj*4+k] if is_paid else 0):errors+=1
					var gate_pair:Array=[0,0]
					if is_gate:
						for j:int in 2:
							for k:int in 2:
								var gi:int=(((oy+y+128)*6+dy*2+j)*1542+(ox+x+128)*6+dx*2+k)*2
								gate_pair[0]+=gate_cpu[gi];gate_pair[1]+=gate_cpu[gi+1]
					for k:int in 2:
						if court[out+2+k]!=roundi(float(gate_pair[k])/4.0):errors+=1
	var row_errors:=0
	var keeps:=0
	var types:Dictionary={0:0,1:0,2:0}
	var settlements:Dictionary=p.get("settlement_authority",{})
	for row:Dictionary in settlements.get("rows",[]):
		var target_cells:Array=[]
		var source:Dictionary={}
		if row.kind=="town_center":
			source=_row(p.keeps,row.id)
			target_cells=g.sim.civic_keep_footprint(row.id)
			keeps+=1
		else:
			source=_row(p.sites,row.id)
			var site:Dictionary=g.sim.sites[row.id]
			target_cells=g.sim.site_footprint(site.kind,site.pos,site.get("legacy_pad",false))
		if source.is_empty() or row.cell!=source.cell or row.pose.world!=source.world or not row.complete or row.cells.size()!=target_cells.size():row_errors+=1
		for c:Vector2i in target_cells:
			if not g.visible_now(c) or not g.sim._visible(0,c) or _cell(c) not in row.cells:row_errors+=1
	for packet_name:String in ["stock_art_current","nonwood_stock_art_current"]:
		for row:Dictionary in p.get(packet_name,{}).get("rows",[]):
			var source:=_row(p.stocks,row.id)
			var stock:Dictionary=g.sim.stock[row.id]
			var target_cells:Array=g.sim.map.stock_mask.get(stock.pos,[])
			if source.is_empty() or row.kind!=source.kind or row.left!=stock.left or row.left<=0 or row.owner!=stock.owner or row.cell!=_cell(stock.pos) or row.world!=source.world or row.cells.size()!=target_cells.size() or row.kind not in [0,1,2]:row_errors+=1
			else:types[row.kind]+=1
			for c:Vector2i in target_cells:
				if not g.visible_now(c) or not g.sim._visible(0,c) or _cell(c) not in row.cells:row_errors+=1
	var counts_ok:bool=art.current_count==visible and art.reserved_count==reserved and art.paid_count==paid_count and art.gate_count==gate_count and visible>0 and reserved>0 and gate_count>0 and (not paid or paid_count>0)
	var road_current:=Marshalls.base64_to_raw(settlements.get("road_current_b64",""))
	if road_current.size()!=257*257:row_errors+=1
	else:
		for i:int in road_current.size():
			var c:Vector2i=g.sim.map.decode(i)
			var real:bool=g.visible_now(c) and g.sim._visible(0,c) and g.sim.map.artery_cells.has(c)
			if road_current[i]!=(1 if real else 0):row_errors+=1
	receipt[label+"_art"]={"tick":g.sim.ticks,"size":[sx,sy],"origin":[ox,oy],"current":visible,"reserved":reserved,"paid":paid_count,"gate":gate_count,"terrain_errors":errors,"entity_errors":row_errors,"keep_rows":keeps,"stock_rows":types,"channel_sha256":{"design":_hash(design),"authority":_hash(authority),"road":_hash(road),"court":_hash(court)},"actual_source_shader":Terrain.SOURCE_SHA}
	return check(counts_ok and errors==0 and row_errors==0 and keeps>0 and types[0]>0 and types[1]>0 and types[2]>0 and settlements.get("eligible")==true and g.sim.ticks==before_tick and g.sim.bank(0)==before_bank and g.sight_now==mask and g.sight_then==explored,label+" exact current source, no hidden art, current complete settlements/stocks, model unchanged")
func run():'''
one(a,b)
(ROOT/'overlay/proof_r55_spacing_three_native.gd').write_text(s)
