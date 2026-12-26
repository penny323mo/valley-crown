extends "res://frontier_r265_cpu_district_contact.gd"
const FINE:=6
var apron_bytes:PackedByteArray
var apron_cells:PackedByteArray
var apron_uploads:=0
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
 # Exact physical raster bytes are the output; no upload or material.
 apron_uploads+=1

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
