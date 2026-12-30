#!/usr/bin/env python3
from pathlib import Path
import hashlib,sys,tempfile,os,difflib,json
VIEW='frontier_team_view.gd';MODEL='frontier_team_match.gd';KEEP='frontier_compact_fortified_match.gd'
NEW='frontier_r67_committed_infantry_motion.gd'
PARENTS={VIEW:['3723c14bb6423e8b6d372ef840f8cbeddbacd7ba0347e15a71e22b3c74789ea3','97e978e52e30360456791d9bb1d77091008b278276b25146ad71e6c2cc9c19de'],MODEL:['805bd2aeb7d4c8fb9006958a02633180d51d436ea380552487103ea89ea7ac5f'],KEEP:['b58cfb22a877e5b1a7aae05f04f5d28e878aada26645ac7347d9ffef0a08fff4']}
P=Path(__file__).resolve().parent
def sha(b):return hashlib.sha256(b).hexdigest()
def swap(s,a,b):
 assert s.count(a)==1,a
 return s.replace(a,b)
def patch(name,s):
 if name==MODEL:
  s=swap(s,'signal mounted_visual_action_committed(actor_id:int,source_tick:int)','signal mounted_visual_action_committed(actor_id:int,source_tick:int)\n# R67 presentation-only signal, actual post-damage only; never serialized.\nsignal infantry_visual_action_committed(actor_id:int,source_tick:int,action:String)')
  s=swap(s,'\tif a.kind=="horse" and float(target.data.hp)<actual_prior_target_hp and mounted_visual_action_committed.has_connections():','\tif float(target.data.hp)<actual_prior_target_hp and infantry_visual_action_committed.has_connections():\n\t\tif a.kind in ["spear","bow"]:infantry_visual_action_committed.emit(int(a.id),ticks,"attack")\n\t\tif order.kind=="unit" and target.data.hp>0. and target.data.kind in ["spear","bow"]:infantry_visual_action_committed.emit(int(order.id),ticks,"hit")\n\tif a.kind=="horse" and float(target.data.hp)<actual_prior_target_hp and mounted_visual_action_committed.has_connections():')
  s=swap(s,'\t\twatchtower_fired.emit(s.owner,i,target.id,dealt)','\t\tif dealt>0. and target.hp>0. and target.kind in ["spear","bow"] and infantry_visual_action_committed.has_connections():infantry_visual_action_committed.emit(int(target.id),ticks,"hit")\n\t\twatchtower_fired.emit(s.owner,i,target.id,dealt)')
 elif name==KEEP:
  s=swap(s,'\ttarget.data.hp=maxf(0.0,target.data.hp-hit*ORDINARY_KEEP_FACTOR)','\tvar r67_previous_hp:float=target.data.hp\n\ttarget.data.hp=maxf(0.0,target.data.hp-hit*ORDINARY_KEEP_FACTOR)')
  s=swap(s,'\ta.cool=spec.get("cooldown",1.0)\n\tif target.data.hp<=0.0:_lose_keep(order.id)','\ta.cool=spec.get("cooldown",1.0)\n\tif a.kind in ["spear","bow"] and target.data.hp<r67_previous_hp and infantry_visual_action_committed.has_connections():infantry_visual_action_committed.emit(int(a.id),ticks,"attack")\n\tif target.data.hp<=0.0:_lose_keep(order.id)')
 elif name==VIEW:
  s=swap(s,'const MatchModel=preload("res://frontier_team_match.gd")','const MatchModel=preload("res://frontier_team_match.gd")\nconst R67InfantryMotion=preload("res://frontier_r67_committed_infantry_motion.gd")')
  s=swap(s,'\trefresh_order_feedback(delta)\n\tvar lazy_actors:=realm_actor_lifecycle_enabled()','\trefresh_order_feedback(delta)\n\tvar r67_motion=R67InfantryMotion.prepare(self)\n\tvar lazy_actors:=realm_actor_lifecycle_enabled()')
  s=swap(s,'\t\telse:\n\t\t\tpresent_troop(view,a,delta)\n\tfor k in sim.players.size():','\t\telse:\n\t\t\tif r67_motion==null or not r67_motion.present(self,view,a,delta):present_troop(view,a,delta)\n\tfor k in sim.players.size():')
 return s
def payload(root):
 out={}
 for n,parents in PARENTS.items():
  f=root/n
  raw=f.read_bytes();assert sha(raw) in parents and not f.is_symlink(),f'HOLD wrong parent {n}'
  out[n]=patch(n,raw.decode()).encode()
 assert not (root/NEW).exists()
 out[NEW]=(P/NEW).read_bytes()
 return out
def run(root,mode):
 root=Path(root).resolve();out=payload(root)
 receipt={n:{'old_sha256':sha((root/n).read_bytes()) if (root/n).exists() else None,'new_sha256':sha(b),'bytes':len(b)} for n,b in out.items()}
 if mode=='diff':
  for n in PARENTS:
   (P/(n+'.patch')).write_text(''.join(difflib.unified_diff((root/n).read_text().splitlines(True),out[n].decode().splitlines(True),fromfile='a/'+n,tofile='b/'+n)))
 elif mode=='apply':
  for n,b in out.items():
   with tempfile.NamedTemporaryFile(dir=root,delete=False) as f:f.write(b);tmp=f.name
   os.chmod(tmp,0o644);os.replace(tmp,root/n)
 print(json.dumps(receipt,indent=2))
if __name__=='__main__':
 if len(sys.argv)!=3 or sys.argv[2] not in ('diff','apply'):raise SystemExit('Usage: compose.py <exact project> diff|apply')
 run(sys.argv[1],sys.argv[2])
