#!/usr/bin/env python3
"""Exact R87 two/four route targeted organic court source overlay; no runtime."""
from pathlib import Path
import hashlib,json
D=Path(__file__).resolve().parent;W=D.parent
Duel=W/'vc-r87-duel-camera-web-source';Four=W/'vc-r87-four-camera-worker-source/project'
PIN={
 'duel':(Duel,'frontier_r62_duel_art_view.gd','c17092fc28b4b3fb9173d4b0b027f5142b58a6337164aa986b4e50c4e27517d8','frontier_r62_duel_district_contact.gd','3c223174415d3216f0c66d8bf89ddc91ad78ef6c2d9f9eba0b37a9571c0f60ff'),
 'four':(Four,'frontier_r51_spacing_view.gd','8345a698e8c035904a002be149b70a898ac1cbe0397870a1875fa18035efc0b2','frontier_r53_spacing_district_contact.gd','de86eccc600e1180f71e006a0917ac6e82a8e74484400d37507c10b1ff285190')
}
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def replace(s,a,b):
 assert s.count(a)==1,a
 return s.replace(a,b)
def patch_court(s):
 a=s.index('   var rim:=smoothstep(.07,.82,dist)',s.index('func keep_yard_sparse'))
 b=s.index('   var at:=(y*size+x)*4',a)
 old=s[a:b]
 assert 'var packed_earth' in old and 'var gate_stone' in old
 # Irregular oval world-space, not distance-only square fill. Inward
 # full-current authorized mask remains untouched; no topology change.
 new='''   var rim:=smoothstep(.03,.86,dist)
   var delta:=p-Vector2(item.center.x,item.center.z)
   var basis:Basis=item.inverse.affine_inverse().basis
   var forward3:Vector3=basis.z.normalized()
   var forward:=Vector2(forward3.x,forward3.z).normalized()
   var side:=Vector2(forward.y,-forward.x)
   var local_world:=Vector2(delta.dot(side),delta.dot(forward))
   # Broad worn working oval around actual keep; the real entry lane is
   # narrower and asymmetrical, not a full beige paved square. Physical
   # 0.85m cell support and exact nearest authority remain unchanged.
   var breakup:=.13*sin(p.x*1.57+p.y*.64)+.078*cos(p.y*2.04-p.x*.38)
   var oval:=Vector2(local_world.x/2.76,local_world.y/2.43).length()
   var court:=1.-smoothstep(.54,1.10,oval+breakup)
   var entry_width:=lerpf(.86,.53,smoothstep(1.1,3.45,local_world.y))
   var entry_side:=1.-smoothstep(entry_width*.48,entry_width,absf(local_world.x)+breakup*.23)
   var entry_ahead:=smoothstep(.68,1.28,local_world.y)*(1.-smoothstep(3.02,3.69,local_world.y))
   var earth:=maxf(court,entry_side*entry_ahead)
   var patch:=.88+.08*sin(p.x*2.13+p.y*.87)*cos(p.y*1.46-p.x*.55)
   var packed_earth:=roundi(255.*rim*earth*patch*.81)
   # Same authored source stone: local small gate threshold only. Most
   # visible courtyard/road edge now uses actual original 2K worn track.
   var local:Vector3=item.inverse*Vector3(p.x,0.,p.y)
   var sideways:=1.-smoothstep(.34,.73+(.08*sin(local.z*2.3)),absf(local.x))
   var ahead:=smoothstep(.60,1.35,local.z)*(1.-smoothstep(1.95,2.65,local.z))
   var gate_stone:=roundi(255.*rim*sideways*ahead*.76)
'''
 s=s[:a]+new+s[b:]
 s=replace(s,'func keep_yard_sparse(item:Dictionary,mask:Dictionary,low:Vector2i,high:Vector2i,bytes:Dictionary)->bool:', 'func keep_yard_sparse(item:Dictionary,mask:Dictionary,low:Vector2i,high:Vector2i,bytes:Dictionary)->Dictionary:')
 s=replace(s,' if edges.is_empty():return false\n',' if edges.is_empty():return {"ok":false,"earth":0,"stone":0}\n')
 s=replace(s,' return earthen>0 and stone>0\n',' return {"ok":earthen>0 and stone>0,"earth":earthen,"stone":stone}\n')
 s=replace(s,'  return {"bytes":bytes,"points":points.size(),"keep_courtyard":yard}','  return {"bytes":bytes,"points":points.size(),"keep_courtyard":yard.ok,"r89_earth_samples":yard.earth,"r89_stone_samples":yard.stone}')
 return s
def patch_view(s,route):
 if route=='duel':
  s=replace(s,'var duel_product_materials=R67Materials.new()','var duel_product_materials=R67Materials.new()\nconst R89Court=preload("res://frontier_r89_native_courtyard.gd")\nvar r89_courtyard=R89Court.new()')
  s=replace(s,'func _r62_release_landscape():\n','func _r62_release_landscape():\n\tr89_courtyard.reset()\n')
  s=replace(s,'\t\tr84_sample_actual_pose()\n','\t\tr84_sample_actual_pose()\n\tr89_courtyard.sync(self,DuelScope.active_view(self))\n')
  # Add current passive receipt without changing old readback fields.
  s=replace(s,'"native_tactical_camera":r87_tactical_camera_receipt.duplicate(true),','"native_tactical_camera":r87_tactical_camera_receipt.duplicate(true),"native_organic_courtyard":r89_courtyard.receipt(self,DuelScope.active_view(self)),')
 else:
  s=replace(s,'var r86_tactical_camera_receipt:Dictionary={}','var r86_tactical_camera_receipt:Dictionary={}\nconst R89Court=preload("res://frontier_r89_native_courtyard.gd")\nvar r89_courtyard=R89Court.new()')
  s=replace(s,'func _r53_release_landscape():\n','func _r53_release_landscape():\n\tr89_courtyard.reset()\n')
  s=replace(s,'\tr83_worker_detail.tick(self)\n','\tr83_worker_detail.tick(self)\n\tr89_courtyard.sync(self,SpacingScope.active_view(self))\n')
  s=replace(s,'\tif product_landscape.refresh(self):return true','\tif product_landscape.refresh(self):\n\t\tr89_courtyard.sync(self,SpacingScope.active_view(self))\n\t\treturn true')
  s=replace(s,'\t\tresult["native_tactical_camera"]=r86_tactical_camera_receipt.duplicate(true)','\t\tresult["native_tactical_camera"]=r86_tactical_camera_receipt.duplicate(true)\n\t\tresult["native_organic_courtyard"]=r89_courtyard.receipt(self,SpacingScope.active_view(self))')
 return s
def main():
 result={}
 for route,(root,view,vhash,court,chash) in PIN.items():
  assert h(root/view)==vhash and h(root/court)==chash
  output={view:patch_view((root/view).read_text(),route),court:patch_court((root/court).read_text())}
  for n,s in output.items():(D/route/n).write_text(s)
  result[route]={'exact_base':{view:vhash,court:chash},'exact_output':{n:h(D/route/n) for n in output}}
 f=D/'source-receipt.json'
 f.write_text(json.dumps({'schema':'vc-r89-native-organic-courtyard-source-only/1','routes':result,'shared_helper_sha256':h(D/'frontier_r89_native_courtyard.gd'),'actual_prior_r87_duel_screenshot_sha256':h(W/'vc-r87-duel-camera-web-actual/actual-r87-native-duel-opening.png'),'no_gameplay_or_query_change':True,'no_new_asset_or_upscale':True,'source_only':True,'actual_runtime':False,'actual_raster':False,'browser':False,'export':False,'push':False},indent=2,sort_keys=True)+'\n')
 print(h(f))
if __name__=='__main__':main()
