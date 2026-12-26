extends "res://frontier_r265_cpu_district_contact.gd"
## Exact native gate plan source with typed authorized root transform and CPU static atlas.
var atlas
func _allowed(view,id:int,c:Vector2i,keep:Dictionary)->bool:
 if layout.distance(c)>=layout.radius or not current(view,c):return false
 if keep.has(c):return true
 # Outside keep, only actual authored district / arterial cells that
 # are BOTH historically clear and currently clear. Stock masks that
 # were depleted remain excluded by the static civic road authorization.
 if not (layout.district_cells[id].has(c) or layout.artery_cells.has(c)):return false
 if not layout.can_walk(c) or not atlas.can_walk(c):return false
 return true

func plan(view,id:int,pose:Transform3D)->Dictionary:
 var p:Dictionary=view.sim.players[id]
 if not current(view,p.keep):return {}
 var cells:Array=view.sim.civic_keep_footprint(id)
 if not full(view,cells) or p.hp<=0.:return {}
 # Licensing-identified physical door axis; genuine current castle
 # transform, unchanged historical orientation. Never project extra mesh.
 var point:Vector3=pose*Vector3(0.,0.,2.04 if p.team==1 else 1.99)
 var target:Vector3=view.where(p.entry)
 var start:=Vector2(point.x,point.z);var end:=Vector2(target.x,target.z)
 var length:=start.distance_to(end)
 if length<.9 or length>4.2 or layout.artery_paths[id].is_empty() or layout.artery_paths[id][0].is_empty() or layout.artery_paths[id][0][0]!=p.entry:return {}
 var gate_forward:Vector3=pose.basis.z.normalized()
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

