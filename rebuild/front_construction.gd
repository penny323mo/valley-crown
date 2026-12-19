extends RefCounted
## Binds jobs by worker ID. Call bind_jobs before labor tick, worker_tick before gather.
const REACH=3.0
var jobs_by_worker={}
var labor
var grid

func _init(l,g):
	labor=l;grid=g

func bind_jobs(jobs:Array,to_board:Callable):
	jobs_by_worker.clear()
	var used={}
	# Preserve existing assignments across roster reordering and economy changes.
	for job in jobs:
		if not job.has("work_target"):
			var plot:Vector2=to_board.call(job.position)
			job.work_target=Vector2(grid.nearest(plot+Vector2(0,18)))*10.0
		var id:int=job.get("worker_id",-1)
		var worker=find_worker(job.team,id)
		if not worker.is_empty() and not worker.get("relocating",false) and not used.has(id) and job.remaining>0.0:
			used[id]=true
			jobs_by_worker[id]=job
		else:
			job.worker_id=-1
	for job in jobs:
		if job.worker_id>=0 or job.remaining<=0.0:continue
		var best={}
		var cost=INF
		for worker in labor.roster[job.team]:
			if used.has(worker.id) or worker.get("relocating",false) or worker.carry>0.0 or worker.get("phase","out")=="home":continue
			var route:PackedVector2Array=grid.route(worker.pos,job.work_target)
			if route.is_empty() and worker.pos.distance_to(job.work_target)>REACH:continue
			var length=0.0;var prev:Vector2=worker.pos
			for p in route:length+=prev.distance_to(p);prev=p
			if length<cost:cost=length;best=worker
		if not best.is_empty():
			job.worker_id=best.id
			jobs_by_worker[best.id]=job
			used[best.id]=true
	for worker in labor.units:
		if worker.get("building",false) and not jobs_by_worker.has(worker.id):
			_release(worker)

func find_worker(team:int,id:int)->Dictionary:
	if id<0:return {}
	for worker in labor.roster[team]:
		if worker.id==id:return worker
	return {}

func worker_tick(worker:Dictionary,dt:float)->bool:
	if not jobs_by_worker.has(worker.id):return false
	var job=jobs_by_worker[worker.id]
	if job.remaining<=0.0:
		_release(worker);return false
	# If roster/task state changes, let regular labor deliver the existing bundle first.
	if worker.carry>0.0 or worker.get("phase","out")=="home":return false
	var site:Vector2=job.work_target
	worker.building=true
	if worker.pos.distance_to(site)>REACH:
		worker.building_at_site=false
		labor.walk(worker,site,dt)
		return true
	worker.building_at_site=true
	job.remaining=maxf(0,job.remaining-dt)
	if job.remaining<=0.0:_release(worker)
	return true

func _release(worker:Dictionary):
	worker.building=false
	worker.building_at_site=false
	worker.target=Vector2.INF
	worker.load=0.0
	if worker.carry<=0.0:worker.phase="out"
