extends SceneTree
const C=preload("res://front_construction.gd")
const G=preload("res://frontier_grid.gd")
class Labor:
	var roster=[[],[]]
	var units=[]
	func walk(w,t,dt):w.pos=w.pos.move_toward(t,37*dt);return w.pos==t
func _initialize():
	var l=Labor.new();var c=C.new(l,G.new())
	var a={"id":3,"pos":Vector2(100,100),"carry":6.0,"phase":"home"}
	var b={"id":5,"pos":Vector2(90,100),"carry":0.0,"phase":"out"}
	var e={"id":8,"pos":Vector2(800,100),"carry":0.0,"phase":"out"}
	l.roster=[[a,b],[e]];l.units=[a,b,e]
	var p={"position":Vector3(110,0,100),"team":0,"remaining":2.0}
	var x={"position":Vector3(800,0,100),"team":1,"remaining":2.0}
	var q={"position":Vector3(100,0,100),"team":0,"remaining":4.0}
	var jobs=[p,x,q];var board=func(v):return Vector2(v.x,v.z)
	c.bind_jobs(jobs,board)
	assert(p.worker_id==5 and x.worker_id==8 and q.worker_id==-1)
	assert(not c.worker_tick(a,0.1))
	assert(c.worker_tick(b,0.1) and p.remaining==2.0)
	for k in 35:c.worker_tick(b,0.1)
	assert(p.remaining==0.0 and not b.building and b.phase=="out")
	a.carry=0.0;a.phase="out"
	l.roster[0].reverse()
	c.bind_jobs(jobs,board)
	assert(q.worker_id>=0 and x.worker_id==8)
	var former=l.roster[0].filter(func(w):return w.id==q.worker_id)[0]
	former.relocating=true
	var old_id:int=q.worker_id
	c.bind_jobs(jobs,board)
	assert(q.worker_id!=old_id and not c.worker_tick(former,0.1) and x.worker_id==8)
	print("Construction contract passed")
	quit()
