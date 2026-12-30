from pathlib import Path
import hashlib,json
D=Path(__file__).parent
S=Path('/workspace/scratch/539b1a9434de/vc-r114-four-authored-market-private-source/project')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def patch_view(t):
 def ins(a,b):
  nonlocal t
  assert t.count(a)==1,(a,t.count(a));t=t.replace(a,b,1)
 ins('var r114_authored_market=R114AuthoredMarket.new()','var r114_authored_market=R114AuthoredMarket.new()\nconst R115MarketWitness=preload("res://frontier_r115_paid_market_witness.gd")\nvar r115_paid_market_witness=R115MarketWitness.new()')
 ins('\t\tresult["native_original_cobblestone"]=r106_cobblestone.receipt(self)','\t\tresult["native_original_cobblestone"]=r106_cobblestone.receipt(self)\n\t\tresult["native_paid_market_witness"]=r115_paid_market_witness.receipt(self)')
 ins('\tsuper.command(action)\nfunc return_to_launch_title():','\tvar before_event:Dictionary=r115_paid_market_witness.before(self,action) if action=="grand_age" else {}\n\tsuper.command(action)\n\tr115_paid_market_witness.after(self,before_event)\nfunc point(screen:Vector2):\n\tvar before_event:Dictionary=r115_paid_market_witness.before(self,pending,screen)\n\tsuper.point(screen)\n\tr115_paid_market_witness.after(self,before_event)\nfunc return_to_launch_title():')
 ins('func _r53_release_landscape():','func _r53_release_landscape():\n\tr115_paid_market_witness.reset()')
 return t
v=S/'frontier_r51_spacing_view.gd';out=D/v.name;out.write_text(patch_view(v.read_text()))
r={'schema':'vc-r115-paid-market-web-observer-source/1','base_view_sha256':sha(v),'candidate_view_sha256':sha(out),'new_helper_sha256':sha(D/'frontier_r115_paid_market_witness.gd'),'prior_actual_native_market_receipt_sha256':'6203b2d075d226f59d7b0749a9ff649bd7b25be5a884e47dff15f44f9fa665d2','source_only':True,'actual_browser':False,'public':False,'notes':'Additive exact patch_view; do not overwrite later R59 authored-art readback. Atomic debit from native existing UI callback only; actual trusted browser down/up separate. Local visible static known fixture plots only, native route acceptance still actual callback.'}
(D/'source-receipt.json').write_text(json.dumps(r,sort_keys=True,indent=2)+'\n')
