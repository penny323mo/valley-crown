extends "res://frontier_v15_civic_crossroads_product_district_contact.gd"
## Separate current-only Timber V3 visual mask. No model, spatial geometry,
## terrain topology, occupation, navigation, fog or gameplay writes.
const Timber=preload("res://frontier_v17_civic_crossroads_timber_match.gd")
const StanceModel=preload("res://frontier_current_timber_military_stance_match.gd")
const StanceGate=preload("res://frontier_current_timber_military_stance_route_gate.gd")
func _timber_native_model(g)->bool:
 return g!=null and (g.get_script()==Timber or (g.get_script()==StanceModel and StanceGate.count_allowed(g.players.size()) and g.current_military_stance_scope()))
const ApronGround=preload("res://frontier_v19_timber_gate_forecourt_ground.gdshader")
const FINE:=6
var apron_texture:ImageTexture
var apron_authority:ImageTexture
var apron_bytes:PackedByteArray
var apron_cells:PackedByteArray
var apron_signature:Array=[]
var apron_plans:Array=[]
var apron_uploads:=0
var apron_initialized:=false

func mount(view)->bool:
 if view.sim==null or not _timber_native_model(view.sim) or not super.mount(view):return false
 var size:int=layout.width*FINE
 var initial_detail:=Image.create_empty(size,size,false,Image.FORMAT_RG8);initial_detail.fill(Color.BLACK)
 apron_texture=ImageTexture.create_from_image(initial_detail)
 var initial_authority:=Image.create_empty(layout.width,layout.width,false,Image.FORMAT_R8);initial_authority.fill(Color.BLACK)
 apron_authority=ImageTexture.create_from_image(initial_authority)
 if apron_texture==null or apron_authority==null:
  restore();return false
 # Copy every bound parameter from the base qualified shader, check it
 # after shader swap; no previous parameter loss.
 var bound:Dictionary={}
 for u:Dictionary in material.shader.get_shader_uniform_list():
  var value:Variant=material.get_shader_parameter(u.name)
  if value!=null:bound[u.name]=value
 material.shader=ApronGround
 for k:String in bound:material.set_shader_parameter(k,bound[k])
 for k:String in bound:
  if material.get_shader_parameter(k)!=bound[k]:
   failure="Timber apron inherited shader parameter mismatch "+k;restore();return false
 material.set_shader_parameter("timber_gate_mask",apron_texture)
 material.set_shader_parameter("timber_gate_authority",apron_authority)
 return true

func courtyard_ready(seat_id:int)->bool:
 # Base explicitly checks exact shader identity. Preserve its original
 # courtyard gate with only the Timber replacement shader identity.
 if not has_signature or material==null or material.shader!=ApronGround or texture==null or authority==null:return false
 var cached:Dictionary=sparse_cache.get("keep:"+str(seat_id),{})
 return not cached.is_empty() and bool(cached.sparse.get("keep_courtyard",false))

func _allowed(view,id:int,c:Vector2i,keep:Dictionary)->bool:
 if layout.distance(c)>=layout.radius or not current(view,c):return false
 if keep.has(c):return true
 # Outside keep, only actual authored district / arterial cells that
 # are BOTH historically clear and currently clear. Stock masks that
 # were depleted remain excluded by the static civic road authorization.
 if not (layout.district_cells[id].has(c) or layout.artery_cells.has(c)):return false
 if not layout.can_walk(c) or not view.terrain_art.civic_atlas.can_walk(c):return false
 return true

func _plan(view,id:int)->Dictionary:
 var p:Dictionary=view.sim.players[id]
 if not current(view,p.keep):return {}
 var cells:Array=view.sim.civic_keep_footprint(id)
 if not full(view,cells) or p.hp<=0.:return {}
 var real:Node3D=view.keep_views[id].get_node_or_null("LicensedCompleteCastle")
 if real==null or not real.is_visible_in_tree():return {}
 # Licensing-identified physical door axis; genuine current castle
 # transform, unchanged historical orientation. Never project extra mesh.
 var point:Vector3=real.to_global(Vector3(0.,0.,2.04 if p.team==1 else 1.99))
 var target:Vector3=view.where(p.entry)
 var start:=Vector2(point.x,point.z);var end:=Vector2(target.x,target.z)
 var length:=start.distance_to(end)
 if length<.9 or length>4.2 or layout.artery_paths[id].is_empty() or layout.artery_paths[id][0].is_empty() or layout.artery_paths[id][0][0]!=p.entry:return {}
 var gate_forward:Vector3=real.global_transform.basis.z.normalized()
 if Vector2(gate_forward.x,gate_forward.z).dot((end-start).normalized())<.96:return {}
 var keep:Dictionary={}
 for c:Vector2i in cells:keep[c]=true
 # Entire real centerline must be currently authorized. A broken chain
 # holds the whole approach, rather than revealing a hidden continuation.
 var centerline:Array[Vector2i]=[]
 var free_count:=0
 var preceding_keep:=true
 for step:int in range(65):
  var c:Vector2i=_cell(start.lerp(end,float(step)/64.))
  if not _allowed(view,id,c,keep):return {}
  if keep.has(c) and not preceding_keep:return {}
  if c not in centerline:
   centerline.append(c)
   if not keep.has(c):free_count+=1;preceding_keep=false
 if free_count<1 or centerline[-1]!=p.entry:return {}
 var permitted:Dictionary={}
 for c:Vector2i in centerline:
  for q:Vector2i in layout.area(c,1):
   if _allowed(view,id,q,keep):permitted[q]=true
 return {"seat":id,"start":start,"end":end,"length":length,"centerline":centerline,"keep":keep,"allowed":permitted}

func bake_apron(plans:Array)->void:
 var size:int=layout.width*FINE
 apron_bytes.resize(size*size*2);apron_bytes.fill(0)
 apron_cells.resize(layout.width*layout.width);apron_cells.fill(0)
 for plan:Dictionary in plans:
  var start:Vector2=plan.start;var end:Vector2=plan.end
  var d:Vector2=end-start;var l:float=plan.length
  var lo:Vector2=_axis(start).min(_axis(end))-Vector2(2.,2.)
  var hi:Vector2=_axis(start).max(_axis(end))+Vector2(2.,2.)
  var low:Vector2i=Vector2i(floor((lo.x+layout.radius+.5)*FINE),floor((lo.y+layout.radius+.5)*FINE))
  var high:Vector2i=Vector2i(ceil((hi.x+layout.radius+.5)*FINE),ceil((hi.y+layout.radius+.5)*FINE))
  for y:int in range(maxi(0,low.y),mini(size,high.y)):
   for x:int in range(maxi(0,low.x),mini(size,high.x)):
    var p:Vector2=_world(Vector2(x+.5,y+.5)/FINE-Vector2.ONE*(layout.radius+.5))
    var c:Vector2i=_cell(p)
    if not plan.allowed.has(c):continue
    var t:float=(p-start).dot(d)/(l*l)
    if t<-.10 or t>1.15:continue
    var side:float=absf((p-start).cross(d))/l
    # Broad grounded threshold, narrower weather-worn lane meeting
    # existing arterial road. Authentic texture mass, irregular edges.
    var jitter:float=.035*sin(p.x*5.71+p.y*3.27)*cos(p.x*2.66-p.y*4.03)
    var width:float=lerpf(.78,.53,clampf(t,0.,1.))+jitter
    var length_fade:float=smoothstep(-.10,.04,t)*(1.-smoothstep(.86,1.15,t))
    var earth:float=(1.-smoothstep(width*.65,width,side))*length_fade
    var stone:float=(1.-smoothstep(width*.40,width*.78,side))*length_fade*(1.-smoothstep(.33,.90,t))
    if maxf(earth,stone)<.003:continue
    var at:int=(y*size+x)*2
    apron_bytes[at]=maxi(apron_bytes[at],roundi(earth*255.))
    apron_bytes[at+1]=maxi(apron_bytes[at+1],roundi(stone*255.))
    apron_cells[layout.index(c)]=255
 apron_texture.update(Image.create_from_data(size,size,false,Image.FORMAT_RG8,apron_bytes))
 apron_authority.update(Image.create_from_data(layout.width,layout.width,false,Image.FORMAT_R8,apron_cells))
 apron_uploads+=1

func refresh(view)->bool:
 if not super.refresh(view):return false
 if not _timber_native_model(view.sim) or material.shader!=ApronGround:return false
 var next:Array=[]
 if not view.staff_overview:
  for id:int in view.keep_views:
   var plan:Dictionary=_plan(view,id)
   if not plan.is_empty():next.append(plan)
 next.sort_custom(func(a,b):return a.seat<b.seat)
 # Only tiny current legal cell plans compared; no texture rebuild
 # on unchanged tick/pan. Dynamic placement/current fog invalidates.
 if not apron_initialized or next!=apron_signature:
  bake_apron(next)
  apron_signature=next;apron_plans=next;apron_initialized=true
 return true

## Distinct Timber V3 real garrison ground: existing paid current-only
## authority and existing texture atlas, no new texture or world draw.
func sources(view)->Array:
 var items:Array=super.sources(view)
 if not _timber_native_model(view.sim):return items
 var guard=view.civic_guard_tower
 if guard==null or not guard.get_script().resource_path.ends_with("frontier_v20_timber_garrison_compound.gd"):return items
 for item:Dictionary in items:
  if item.kind!="barracks" or not str(item.id).begins_with("paid:"):continue
  var id:int=int(str(item.id).get_slice(":",1))
  if not guard.records.has(id):continue
  var r:Dictionary=guard.records[id]
  if not r.get("active",false) or not r.has("compound") or r.compound_facts.get("real_joint_witnesses",{}).size()!=5:continue
  var holder:Node3D=r.holder
  if not is_instance_valid(holder) or not holder.is_visible_in_tree():continue
  item["garrison_court"]=true
  item["garrison_scale"]=holder.scale.x
 return items

func source_sparse(item:Dictionary)->Dictionary:
 var result:Dictionary=super.source_sparse(item)
 if not item.get("garrison_court",false):return result
 var size:int=layout.width*SUB
 var mask:Dictionary={}
 var low:Vector2i=item.cells[0];var high:Vector2i=low
 for c:Vector2i in item.cells:mask[c]=true;low=low.min(c);high=high.max(c)
 var start:Vector2i=(low+Vector2i.ONE*layout.radius-Vector2i.ONE)*SUB
 var finish:Vector2i=(high+Vector2i.ONE*layout.radius+Vector2i.ONE*2)*SUB
 var stone_count:=0
 var bytes:Dictionary=result.bytes
 for y:int in range(maxi(0,start.y),mini(size,finish.y)):
  for x:int in range(maxi(0,start.x),mini(size,finish.x)):
   var p:=_world(Vector2(x+.5,y+.5)/SUB-Vector2.ONE*(layout.radius+.5))
   if not mask.has(_cell(p)):continue
   var local:Vector3=item.inverse*Vector3(p.x,0.,p.y)*float(item.garrison_scale)
   # Exact interior between left wing and right return; slightly widened
   # front threshold through authenticated actual arch. No outside path.
   var width:float=.48
   var side:float=1.-smoothstep(.34,width,absf(local.x))
   var forward:float=smoothstep(.10,.23,local.z)*(1.-smoothstep(1.20,1.37,local.z))
   var coverage:float=side*forward
   if coverage<=.005:continue
   var at:int=(y*size+x)*4
   bytes[at+1]=maxi(int(bytes.get(at+1,0)),roundi(coverage*210.))
   bytes[at+3]=maxi(int(bytes.get(at+3,0)),roundi(coverage*255.))
   stone_count+=1
 result["garrison_courtyard_samples"]=stone_count
 return result
