extends RefCounted
## Original fieldstone watch compound. Decorative geometry only.
const STONE=[Color("#6b6458"),Color("#777066"),Color("#645f54"),Color("#817767")]
const MORTAR=Color("#625d52")
const OAK=Color("#503d30")
const SLATE=[Color("#344044"),Color("#39454b"),Color("#414b4d")]
const SurfaceFinish=preload("res://frontier_masonry_finish.gdshader")
const WOOD=1.0
const SLATE_FACE=2.0
const FABRIC=3.0
var st:SurfaceTool

func start():
	st=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES)

func triangle(a:Vector3,b:Vector3,c:Vector3,tint:Color,kind:float=0.0):
	var n:Vector3=(c-a).cross(b-a).normalized()
	for v in [a,b,c]:
		st.set_normal(n);st.set_color(tint);st.set_uv(Vector2(kind,0.0));st.add_vertex(v)

func quad(a:Vector3,b:Vector3,c:Vector3,d:Vector3,tint:Color,kind:float=0.0):
	triangle(a,b,c,tint,kind);triangle(a,c,d,tint,kind)

func block(p:Vector3,sz:Vector3,tint:Color,kind:float=0.0):
	var h:=sz*0.5
	for f in [[Vector3.RIGHT,Vector3.UP,Vector3.BACK],[Vector3.LEFT,Vector3.UP,Vector3.FORWARD],[Vector3.UP,Vector3.BACK,Vector3.RIGHT],[Vector3.DOWN,Vector3.FORWARD,Vector3.RIGHT],[Vector3.BACK,Vector3.RIGHT,Vector3.UP],[Vector3.FORWARD,Vector3.LEFT,Vector3.UP]]:
		var n:Vector3=f[0];var a:Vector3=f[1];var b:Vector3=f[2]
		var c:=p+n*h;var u:=a*h;var v:=b*h
		quad(c-u-v,c-u+v,c+u+v,c+u-v,tint.darkened(0.10 if n.y<0.75 else 0.0),kind)

func tower_course(center:Vector3,bottom:float,top:float,lo:float,hi:float,row:int):
	# Stone widths vary by course while their angular support stays closed.
	# A broad damp streak plus subdued joint-to-joint variation avoids a
	# checkerboard when many blocks are close to one pixel.
	for i in 12:
		var a:=TAU*(float(i)+0.15)/12.0;var b:=TAU*(float(i)+1.15)/12.0
		var u:=Vector3(cos(a),0,sin(a));var v:=Vector3(cos(b),0,sin(b))
		var x:=sin(float(i)*1.2+float(row)*0.83)
		var mid:=TAU*(float(i)+0.70+0.14*x)/12.0
		# Linear chords keep all vertical tiers attached to each other.
		var mix_at:=clampf((mid-a)/(b-a),0.24,0.76)
		var joint:=u.lerp(v,mix_at)
		var streak:=0.5+0.5*sin(a*1.3+row*0.29)
		var tint:=STONE[0].lerp(STONE[2],0.21+0.56*streak)
		var fleck:=0.5+0.5*sin(float(i)*23.11-row*8.67)
		var color:=tint.lightened(fleck*0.12)
		quad(center+u*lo+Vector3.UP*bottom,center+joint*lo+Vector3.UP*bottom,center+joint*hi+Vector3.UP*top,center+u*hi+Vector3.UP*top,color)
		quad(center+joint*lo+Vector3.UP*bottom,center+v*lo+Vector3.UP*bottom,center+v*hi+Vector3.UP*top,center+joint*hi+Vector3.UP*top,tint.lightened((1.0-fleck)*0.07))

func slate_roof(center:Vector3):
	# A narrow steep roof in eight facets. Courses are separate layered
	# profiles, not alternating bright flat strips on a broad shallow cap.
	const EAVE=1.642
	const PEAK=2.231
	var levels:=7
	for side in 8:
		var a:=TAU*(float(side)+0.18)/8.0
		var b:=TAU*(float(side)+1.18)/8.0
		var u:=Vector3(cos(a),0,sin(a));var v:=Vector3(cos(b),0,sin(b))
		var face_tint:Color=SLATE[0].lerp(SLATE[2],0.13+0.61*(0.5+0.5*sin(a+2.2)))
		for row in levels:
			var a0:=float(row)/levels
			var a1:=float(row+1)/levels
			var low_y:=lerpf(EAVE,PEAK,a0)
			var high_y:=lerpf(EAVE,PEAK,a1)
			var outer:=lerpf(0.481,0.018,a0)
			var inner:=lerpf(0.481,0.018,a1)
			# Three offset pieces per cheek. The small overlaps make a readable
			# stepped eave without giving the cone a mushroom profile.
			var edges: Array[float]=[0.0,0.31+0.064*sin(float(row)*2.7+side),0.64+0.052*sin(float(row)*3.9),1.0]
			for i in 3:
				var va:=u.lerp(v,float(edges[i]));var vb:=u.lerp(v,float(edges[i+1]))
				var wear:=0.5+0.5*sin(float(side)*8.1+float(row)*17.7+float(i)*13.3)
				var tint:=face_tint.lightened(0.018+0.12*wear)
				var down_a:=center+va*outer+Vector3.UP*low_y
				var down_b:=center+vb*outer+Vector3.UP*low_y
				quad(down_a,down_b,center+vb*inner+Vector3.UP*high_y,center+va*inner+Vector3.UP*high_y,tint,SLATE_FACE)
				quad(down_b,down_a,down_a-Vector3.UP*0.016,down_b-Vector3.UP*0.016,tint.darkened(0.31),SLATE_FACE)

func pennant(center:Vector3,banner:Color):
	block(center+Vector3(0,2.300,0),Vector3(0.033,0.294,0.033),OAK,WOOD)
	var p:=center+Vector3(0.006,2.429,0.028)
	var q:=p+Vector3(0.205,-0.017,0.020)
	var r:=p+Vector3(0.628,-0.088,0.069)
	var t:=p+Vector3(0.379,-0.186,0.055)
	var low:=p+Vector3(0.0,-0.269,0.019)
	var strong:=banner.lightened(0.22)
	triangle(p,q,low,strong,FABRIC)
	triangle(q,t,low,strong.darkened(0.17),FABRIC)
	triangle(q,r,t,strong.lightened(0.06),FABRIC)
	quad(p,p+Vector3(0.031,-0.004,0.003),low+Vector3(0.031,0.008,0.006),low,Color("#ad9770"),FABRIC)

func strip(lo:float,hi:float,z:float,row_count:int,rng:RandomNumberGenerator):
	for row in row_count:
		var x:=lo
		while x<hi-0.006:
			var end:=minf(hi,x+rng.randf_range(0.13,0.246))
			if end-x>0.01:
				block(Vector3((end+x)*0.5,0.052+row*0.094,z+rng.randf_range(-0.005,0.006)),Vector3(end-x-0.006,0.087,0.126),STONE[rng.randi_range(0,3)])
			x=end

func arch():
	# Individual voussoirs surround a true aperture, with dark inner stone.
	var depth:=Vector3(0,0,-0.237)
	var center:=Vector3(0.14,0.65,0.399)
	for i in 9:
		var aa:=PI*(float(i)+0.025)/9.0
		var bb:=PI*(float(i)+0.975)/9.0
		var u:=Vector3(cos(aa),sin(aa),0)
		var v:=Vector3(cos(bb),sin(bb),0)
		var ai:=center+u*0.206;var bi:=center+v*0.206
		var ao:=center+u*0.337;var bo:=center+v*0.337
		var color:Color=STONE[3] if i==4 else STONE[i%4]
		quad(ai,bi,bo,ao,color)
		quad(ai+depth,ao+depth,bo+depth,bi+depth,color.darkened(0.16))
		quad(bi,ai,ai+depth,bi+depth,color.darkened(0.29))
		quad(ao,bo,bo+depth,ao+depth,color.lightened(0.05))
		quad(ai,ao,ao+depth,ai+depth,color.darkened(0.13))
		quad(bo,bi,bi+depth,bo+depth,color.darkened(0.13))

func hall():
	# The gable points into the gate approach. The longer, broader slate
	# cheeks read at field zoom; window recesses and rafters are secondary.
	const X0:float=-0.467
	const X1:float=0.965
	const RIDGE:float=0.313
	const BACK:float=-1.043
	const FRONT:float=-0.170
	const EAVE:float=1.155
	const PEAK:float=1.935
	var stone:=Color("#887963")
	block(Vector3(0.260,0.56,-0.608),Vector3(1.30,1.12,0.76),stone)
	for z in [-1.00,-0.225]:
		var left:=Vector3(-0.393,EAVE,z)
		var right:=Vector3(0.919,EAVE,z)
		var apex:=Vector3(RIDGE,PEAK-0.09,z)
		if z>-0.50:
			triangle(right,left,apex,stone)
		else:
			triangle(left,right,apex,stone.darkened(0.12))
		block(Vector3(RIDGE,1.34,z),Vector3(0.225,0.28,0.035),OAK.darkened(0.43),WOOD)
		block(Vector3(RIDGE,1.197,z),Vector3(0.34,0.043,0.055),STONE[3])
	for side in 2:
		var low:float=X0 if side==0 else X1
		var slate:=Color("#536470") if side==0 else Color("#34464d")
		for i in 6:
			var a:=float(i)/6.0
			var b:=float(i+1)/6.0
			var x0:=lerpf(low,RIDGE,a)
			var x1:=lerpf(low,RIDGE,b)
			var y0:=lerpf(EAVE,PEAK,a)
			var y1:=lerpf(EAVE,PEAK,b)
			var v0:=Vector3(x0,y0,BACK)
			var v1:=Vector3(x0,y0,FRONT)
			var v2:=Vector3(x1,y1,FRONT)
			var v3:=Vector3(x1,y1,BACK)
			var tint:=slate.lightened(0.024*sin(float(i)*2.9))
			if side==0:
				quad(v1,v0,v3,v2,tint,SLATE_FACE)
			else:
				quad(v0,v1,v2,v3,tint,SLATE_FACE)
			block(Vector3(x0,y0-0.014,(BACK+FRONT)*0.5),Vector3(0.037,0.027,FRONT-BACK),tint.darkened(0.23),SLATE_FACE)
		block(Vector3(low,EAVE-0.045,(BACK+FRONT)*0.5),Vector3(0.062,0.101,FRONT-BACK),OAK,WOOD)
	block(Vector3(RIDGE,PEAK-0.003,(BACK+FRONT)*0.5),Vector3(0.082,0.051,FRONT-BACK+0.022),Color("#655950"),SLATE_FACE)

func finish(holder:Node3D,part_name:String):
	var m:=ShaderMaterial.new()
	m.shader=SurfaceFinish
	st.set_material(m);st.index()
	var view:=MeshInstance3D.new();view.name=part_name;view.mesh=st.commit();holder.add_child(view)

func attach(holder:Node3D,banner:Color):
	var rng:=RandomNumberGenerator.new();rng.seed=16374
	var p:=Vector3(-0.80,0,-0.49)
	start()
	tower_course(p,0.0,0.16,0.56,0.51,0)
	for row in 14:
		var a:=0.16+float(row)*0.102;var r:=0.510-float(row)*0.005
		tower_course(p,a,a+0.102,r,r-0.005,row+1)
	tower_course(p,1.588,1.657,0.440,0.470,15)
	slate_roof(p)
	hall()
	pennant(p,banner)
	block(Vector3(-0.80,1.276,-0.018),Vector3(0.076,0.28,0.027),OAK.darkened(0.32),WOOD)
	block(Vector3(-0.80,1.125,0.0),Vector3(0.171,0.042,0.051),STONE[3])
	# Roofed lookout, gate court and a low return remain joined.
	block(Vector3(-0.236,0.37,-0.235),Vector3(0.303,0.738,0.724),MORTAR)
	block(Vector3(0.53,0.39,-0.205),Vector3(0.292,0.775,0.742),MORTAR)
	strip(-0.402,-0.057,0.264,9,rng);strip(0.371,0.685,0.264,9,rng)
	arch()
	block(Vector3(0.138,0.992,0.236),Vector3(1.01,0.064,0.150),STONE[1])
	block(Vector3(0.14,1.037,0.241),Vector3(1.09,0.078,0.211),STONE[3])
	block(Vector3(0.691,0.28,-0.36),Vector3(0.12,0.52,0.214),MORTAR)
	block(Vector3(0.855,0.26,-0.282),Vector3(0.271,0.521,0.66),MORTAR)
	block(Vector3(0.852,0.221,-0.738),Vector3(0.22,0.44,0.438),MORTAR)
	for i in 4:
		block(Vector3(0.856,0.563,-0.525+i*0.158),Vector3(0.330,0.091,0.150),STONE[i])
	block(Vector3(0.528,0.637,0.357),Vector3(0.187,0.285,0.023),banner.darkened(0.18),FABRIC)
	block(Vector3(0.528,0.790,0.357),Vector3(0.231,0.035,0.040),OAK,WOOD)
	finish(holder,"WatchAndGateCourt")

	start()
	block(Vector3(-0.025,0.194,-1.006),Vector3(1.827,0.386,0.155),MORTAR)
	for row in 4:
		var x:float=-0.939
		while x<0.887:
			var end:=minf(0.887,x+rng.randf_range(0.268,0.430))
			if end-x>0.01:
				block(Vector3((x+end)*0.5,0.064+0.091*row,-1.003),Vector3(end-x-0.006,0.086,0.215),STONE[rng.randi_range(0,3)])
			x=end
	block(Vector3(-0.025,0.414,-1.001),Vector3(1.875,0.059,0.244),STONE[3])
	finish(holder,"RearBoundaryWall")


# Original Team seat architecture: compact gate courts with opposite ridge and
# watch silhouettes. Local mesh envelope is held to the old fieldstone compound.
func court_roof(lo:float,hi:float,near:float,far:float,eave:float,top:float,hip:float,roof:Color):
	var l:=Vector3(lo,eave,near)
	var r:=Vector3(hi,eave,near)
	var nl:=Vector3(lo,eave,far)
	var nr:=Vector3(hi,eave,far)
	var peak_l:=Vector3(lo+hip,top,(near+far)*0.5)
	var peak_r:=Vector3(hi-hip,top,(near+far)*0.5)
	if hip>0:
		triangle(l,nl,peak_l,roof.darkened(.10),SLATE_FACE)
		triangle(nr,r,peak_r,roof.lightened(.07),SLATE_FACE)
	else:
		triangle(l,nl,peak_l,STONE[3])
		triangle(nr,r,peak_r,STONE[3])
	for row in 4:
		var a:=float(row)/4.0
		var b:=float(row+1)/4.0
		var tint:=roof.lightened(float(row)*.018)
		quad(l.lerp(peak_l,a),r.lerp(peak_r,a),r.lerp(peak_r,b),l.lerp(peak_l,b),tint,SLATE_FACE)
		quad(nr.lerp(peak_r,a),nl.lerp(peak_l,a),nl.lerp(peak_l,b),nr.lerp(peak_r,b),tint.darkened(.19),SLATE_FACE)
	var length:=hi-lo
	block(Vector3((lo+hi)*.5,eave-.017,near-.014),Vector3(length,.049,.044),OAK,WOOD)
	block(Vector3((lo+hi)*.5,eave-.017,far+.016),Vector3(length,.049,.040),OAK,WOOD)
	block((peak_l+peak_r)*.5,Vector3(maxf(.08,peak_r.x-peak_l.x),.046,.056),roof.lightened(.16),SLATE_FACE)

func seat_court_arch(x:float,z:float,stone:Color):
	# Visible shadow opening, large enough to resolve on landscape without a
	# bright door icon. Only the two shoulders are solid below the arch.
	var width:=.252
	var spring:=Vector3(x,.57,z)
	var front:=Vector3(0,0,.083)
	for i in 8:
		var a:=PI*float(i)/8.0
		var b:=PI*float(i+1)/8.0
		var ai:=spring+Vector3(cos(a),sin(a),0)*width
		var bi:=spring+Vector3(cos(b),sin(b),0)*width
		var ao:=spring+Vector3(cos(a),sin(a),0)*.370
		var bo:=spring+Vector3(cos(b),sin(b),0)*.370
		quad(ai+front,bi+front,bo+front,ao+front,stone.lightened(.055 if i==3 else .0))
		quad(bi+front,ai+front,ai-front,bi-front,stone.darkened(.32))
	for side in [-1.0,1.0]:
		block(Vector3(x+float(side)*.303,.295,z),Vector3(.125,.60,.190),stone)
	block(Vector3(x,.35,z-.094),Vector3(.479,.70,.035),Color("#382d24"),WOOD)

func court_standard(x:float,y:float,z:float,banner:Color):
	block(Vector3(x,y+.12,z),Vector3(.022,.295,.022),OAK,WOOD)
	var p:=Vector3(x+.015,y+.24,z)
	var q:=p+Vector3(.334,-.040,.037)
	var r:=p+Vector3(.26,-.152,.030)
	var s:=p+Vector3(0,-.184,0)
	quad(p,q,r,s,banner.lightened(.18),FABRIC)

func attach_team_gatecourt(holder:Node3D,banner:Color):
	var riders:=banner.r>banner.b
	var stone:=Color("#a5957b") if riders else Color("#90928b")
	var shade:=Color("#736b59") if riders else Color("#626763")
	var roof:=Color("#9d5c47") if riders else Color("#516978")
	start()
	# Slight plinth and joined masonry walls, no outlying objects.
	block(Vector3(-.15,.076,-.38),Vector3(2.30,.151,1.47),shade)
	block(Vector3(.246,.55,-.568),Vector3(1.418,.968,.976),stone)
	court_roof(-.510,.998,.045,-1.085,1.066,1.783,.278 if riders else 0.0,roof)
	for side in [-1.0,1.0]:
		var x:=.245+float(side)*.455
		block(Vector3(x,.55,-.052),Vector3(.124,.235,.034),shade.darkened(.22))
		block(Vector3(x,.421,-.028),Vector3(.219,.043,.081),shade)
	# Compact projecting gate, kept inside existing local z envelope.
	block(Vector3(.229,.79,.164),Vector3(.849,.153,.291),stone)
	seat_court_arch(.23,.241,stone.lightened(.08))
	block(Vector3(.23,.937,.172),Vector3(.875,.055,.345),roof.darkened(.23),SLATE_FACE)
	for x in [-.06,.23,.52]:
		block(Vector3(x,1.014,.224),Vector3(.158,.105,.132),stone)
	# Two genuinely different side silhouettes: octagonal fired roof over
	# limestone for Ash, squared parapet and slot windows for Stone.
	var center:=Vector3(-.829,0,-.502)
	if riders:
		for i in 8:
			var a:=TAU*(float(i)+.12)/8.
			var b:=TAU*(float(i)+1.12)/8.
			var u:=Vector3(cos(a),0,sin(a))
			var v:=Vector3(cos(b),0,sin(b))
			var wall_tint:=stone.darkened(.065*float(i%3))
			quad(center+u*.463,center+v*.463,center+v*.438+Vector3.UP*1.55,center+u*.438+Vector3.UP*1.55,wall_tint)
			quad(center+u*.438+Vector3.UP*1.53,center+v*.438+Vector3.UP*1.53,center+v*.504+Vector3.UP*1.61,center+u*.504+Vector3.UP*1.61,shade)
			var tint:=roof.darkened(.10*float(i%3))
			quad(center+u*.505+Vector3.UP*1.60,center+v*.505+Vector3.UP*1.60,center+v*.281+Vector3.UP*1.995,center+u*.281+Vector3.UP*1.995,tint,SLATE_FACE)
			triangle(center+u*.281+Vector3.UP*1.995,center+v*.281+Vector3.UP*1.995,center+Vector3.UP*2.209,tint.lightened(.09),SLATE_FACE)
		court_standard(center.x,2.154,center.z,banner)
	else:
		block(center+Vector3.UP*.951,Vector3(.852,1.753,.879),stone)
		block(center+Vector3.UP*1.813,Vector3(1.01,.144,1.03),shade)
		block(center+Vector3.UP*1.901,Vector3(.926,.052,.955),roof,SLATE_FACE)
		var top:=center+Vector3.UP*1.995
		for side in [-1.0,1.0]:
			for offset in [-.353,0.0,.353]:
				block(top+Vector3(float(offset),0,float(side)*.411),Vector3(.198,.175,.141),stone.lightened(.09))
			block(top+Vector3(float(side)*.410,0,0),Vector3(.143,.175,.203),stone.lightened(.09))
		for side in [-1.0,1.0]:
			block(center+Vector3(float(side)*.432,1.323,0),Vector3(.020,.292,.108),shade.darkened(.54))
			block(center+Vector3(0,1.323,float(side)*.447),Vector3(.115,.300,.018),shade.darkened(.54))
		court_standard(center.x,2.134,center.z,banner)
	# Broad team fabric at the left shoulder remains legible at 16–22 pixels.
	block(Vector3(-.222,.696,.263),Vector3(.208,.326,.020),banner,FABRIC)
	block(Vector3(-.222,.858,.265),Vector3(.251,.030,.034),OAK,WOOD)
	finish(holder,"TeamCourt")
