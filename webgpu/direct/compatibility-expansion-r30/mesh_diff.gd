extends SceneTree
var count=0
var errors=0
func _initialize():
 for n in ["55","71","152"]:
  var a=ResourceLoader.load("/tmp/vc-r30-pack/"+n+"-old.scn","PackedScene",ResourceLoader.CACHE_MODE_IGNORE).instantiate()
  var b=ResourceLoader.load("/tmp/vc-r30-pack/"+n+"-new.scn","PackedScene",ResourceLoader.CACHE_MODE_IGNORE).instantiate()
  compare_nodes(a,b,n)
  a.free()
  b.free()
 print("DIFF count ",count," errors ",errors)
 quit(0 if errors==0 else 1)
func compare_nodes(a:Node,b:Node,path:String):
 if a.name!=b.name or a.get_class()!=b.get_class() or a.get_child_count()!=b.get_child_count():
  print("NODE mismatch", path); errors+=1; return
 if a is MeshInstance3D:
  var x=a.mesh.get("_surfaces"); var y=b.mesh.get("_surfaces")
  for s in x.size():
   for k in x[s]:
    var xx=x[s][k]; var yy=y[s][k]
    if xx==yy: continue
    if xx is Resource:
     continue
    if xx is PackedByteArray and yy.size()==xx.size():
     var dif=[]
     for i in xx.size():
      if xx[i]!=yy[i]: dif.append([i,xx[i],yy[i]])
     count+=dif.size()
     print(path," surface ",s," key ",k," n=",xx.size()," dif=",dif)
     var fmt=x[s].format
     print("fmt=",fmt," vc=",x[s].vertex_count," ac=",x[s].aabb)
     for d in dif:
      var at=d[0]
      print("  data hex ",xx.slice(max(0,at-8),min(xx.size(),at+9)).hex_encode()," -> ",yy.slice(max(0,at-8),min(yy.size(),at+9)).hex_encode())
    else:
     print("UNEXPECTED ",path," s=",s," key=",k," type=",typeof(xx)," / ",typeof(yy)); errors+=1
  for s in a.mesh.get_surface_count():
   var arrays=a.mesh.surface_get_arrays(s); var by=b.mesh.surface_get_arrays(s)
   for i in arrays.size():
    if arrays[i]==by[i]:continue
    if arrays[i]==null or by[i]==null or arrays[i].size()!=by[i].size(): print("ARRAY mismatch",path," ",s," ",i);errors+=1;continue
    var nd=0;var mx=0.0
    for j in arrays[i].size():
     if arrays[i][j]!=by[i][j]:
      nd+=1
      var change=arrays[i][j]-by[i][j]
      if change is Vector2 or change is Vector3: mx=max(mx,change.length())
      elif change is float or change is int: mx=max(mx,abs(change))
      else: print("Unexpected array element type",typeof(change));errors+=1
    print(path," decoded surface ",s," array ",i," changed_count ",nd," maxdelta ",mx)
 for i in a.get_child_count(): compare_nodes(a.get_child(i),b.get_child(i),path+"/"+str(i))
