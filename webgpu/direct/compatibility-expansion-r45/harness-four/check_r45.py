"""Small detached proof contract fixtures and JS parse checks, no browser."""
import json,copy,ast,subprocess,tempfile
from pathlib import Path
from r45_proof import current,physical_edges,belt_gate,roof_gate,roof_bracket,belt_bracket,DONOR
checks=[]
def ck(name,ok):
 checks.append({'name':name,'pass':bool(ok)})
 if not ok:raise AssertionError(name)
v={'basis':[[1,0,0],[0,1,0],[0,0,1]],'position':[0,0,0],'focus':[0,0,0],'logical_rect':[0,0,844,390],'orthographic_size':31,'keep_aspect':1}
q={'visible':True,'fatal':False,'nativeFallback':False,'canvas':[0,0,844,390],'viewport':[844,390]}
rows=[{'token':str(i),'action':'housing' if i==0 else 'nav'+str(i),'method':'command' if i==0 else 'presentation_control','label':str(i),'rect':[0,0,10,10]} for i in range(5)]
paid={'id':3,'owner':0,'kind':'housing','cell':[20,10],'footprint':[[20+x,10+y] for y in range(-1,2) for x in range(-1,2)],'done':False}
s={**paid,'done':True,'world':[17,0,8.5],'yaw':1.57}
q['native']={'session':1,'sequence':10,'tick':5,'view':v,'active':True,'paused':False,'input_allowed':True,'facility':-1,'selected':[3],'pending':'','category':'build','commands':rows,'sites':[s]}
q['displayed']=copy.deepcopy(q['native'])
marker={'schema':'vc-r45-actual-source-thatch-house/1','actualSiteId':3,'actualStableRoofVariant':True,'actualLicensedGeometrySourceSHA':DONOR,'actualSourceMesh':'body_thatch','actualSourcePbrMaterial':'thatch_l1','actualSourceRoofTriangles':824,'actualRemovedRoofTriangles':912,'actualWholeHouseTriangles':6898,'actualNetTriangleDelta':-88,'actualSourceUvColorsRetained':True,'actualNativeNineCellsUnchanged':True,'actualNoSelectionCollisionResourceMutations':True,'visualAdmission':False}
q['render']={'session':1,'sequence':10,'tick':5,'status':'PRIVATE_PLAYABLE_RENDERER_RESEARCH','backend':'webgl2','missing':[],'raster':{'actualFramebuffer':[844,390]},'houses':[{'id':'site:3','actual_asset_sha':DONOR,'triangles':6898,'kind':'housing','world':s['world'],'yaw':s['yaw'],'actual_full_triangle_sat':True,'actual_current_occupied_cells':9,'actual_paid_house_mass':{'actual_total_triangles':6898,'actualR45RoofSource':marker}}]}
q['lease']={'session':1,'sequence':10,'tick':5,'presented':True,'visible':True,'status':'PRIVATE_PLAYABLE_RENDERER_RESEARCH'}
q['belt']={'state':'active','head':{'visible':True,'context':'worker','last':'5','rect':{'x':0,'y':250,'width':300,'height':30}},'deck':{'visible':True,'rect':{'x':0,'y':250,'width':400,'height':140}},'buttons':[{'rect':[i*50,290,48,44],'visible':True,'hit':True,'fits':True,'ariaLabel':r['label'],'attrs':{'actualToken':r['token'],'actualAction':r['action'],'actualMethod':r['method']}} for i,r in enumerate(rows)]}
ck('current fixture accepted',current(q));ck('exact native belt accepted',belt_gate(q)['pass']);ck('actual roof fixture accepted',roof_gate(q,paid,1)['thatch_pass']);ck('exact roof pair admitted',roof_bracket(q,q,paid,1)['pass']);ck('exact belt enqueue pair admitted',belt_bracket(q,q,'5')['pass'])
z=copy.deepcopy(q);z['lease']['tick']=4;ck('stale visible lease rejected',not current(z))
z=copy.deepcopy(q);z['belt']['buttons'][2]['rect']=[51,290,48,44];ck('button overlap rejected',not belt_gate(z)['pass'])
z=copy.deepcopy(q);z['belt']['buttons'][0]['ariaLabel']='Invented';ck('wrong native label rejected',not belt_gate(z)['pass'])
z=copy.deepcopy(q);z['belt']['buttons'][0]['attrs']['actualToken']='fake';ck('fake token rejected',not belt_gate(z)['pass'])
z=copy.deepcopy(q);z['belt']['state']='fallback';ck('source fallback not belt pass',not belt_gate(z)['pass'])
z=copy.deepcopy(q);z['native']['sites'][0]['done']=False;ck('uncompleted native site rejected',not roof_gate(z,paid,1)['site_model_pass'])
z=copy.deepcopy(q);z['render']['houses'][0]['actual_paid_house_mass']['actualR45RoofSource']['actualSiteId']=9;ck('wrong source site rejected',not roof_gate(z,paid,1)['thatch_pass'])
z=copy.deepcopy(q);z['render']['houses'][0]['actual_full_triangle_sat']=False;ck('out of occupied cells rejected',not roof_gate(z,paid,1)['site_model_pass'])
z=copy.deepcopy(q);z['displayed']['view']['orthographic_size']=17;ck('camera change rejected',not roof_bracket(q,z,paid,1)['pass'])
z=copy.deepcopy(q);z['belt']['head']['last']='6';ck('different historical enqueue rejected',not belt_bracket(q,z,'5')['pass'])
# Retained slate is deliberate, not a new roof success; no extra scenario to try a different ID.
z=copy.deepcopy(q);paid2={**paid,'id':2}
for k in ('native','displayed'):z[k]['sites'][0]['id']=2
r=z['render']['houses'][0];r['id']='site:2';r['triangles']=6986;r['actual_paid_house_mass']={'actual_total_triangles':6986,'actualR45RoofVariant':{'profile':'retained slate','actualSiteId':2,'actualStableRoofVariant':True}}
g=roof_gate(z,paid2,1);ck('retained slate honest independent pass',g['site_model_pass'] and g['retained_slate_observed'] and not g['thatch_pass'])
a={'target':'battlefield','point':[10,10],'eventFloor':1}
z={'trustedEvents':[{'event':e,'target':'battlefield','type':'touch','trusted':True,'point':[10,10],'at':t} for e,t in [('pointerdown',2),('pointerup',3)]]}
ck('real edge fixture accepted',physical_edges(a,z)['pass'])
z['trustedEvents'][1]['trusted']=False;ck('synthetic edge rejected',not physical_edges(a,z)['pass'])
# Parse all new JS expressions as actual JS, but do not execute a page or scenario.
script=Path(__file__).with_name('smoke_four.py').read_text()
tree=ast.parse(script)
from aim_readiness import READY_FN
exprs=[]
for node in ast.walk(tree):
 if isinstance(node,ast.Constant) and isinstance(node.value,str):
  t=node.value.strip()
  if ('ValleyCrownRenderStatus' in t or 'window.__vcR45Trusted=' in t) and (t.startswith(('()=>','() =>','(id)=>','({','async ','history=>','id=>','detail=>','(arg)=>','window.__vcR45Trusted='))):
   if 'EXPR' in t:continue
   t=t.replace('READY_FN',READY_FN)
   exprs.append(t)
with tempfile.TemporaryDirectory() as td:
 for i,t in enumerate(exprs):
  f=Path(td)/f'{i}.mjs';f.write_text(t+';' if t.startswith('window.__vcR45Trusted=') else '('+t+');')
  r=subprocess.run(['node','--check',str(f)],capture_output=True,text=True)
  ck('JS syntax '+str(i),r.returncode==0 or print(r.stderr))
print(json.dumps({'checks':checks,'count':len(checks),'passed':sum(x['pass'] for x in checks),'detached_only':True},indent=2))
