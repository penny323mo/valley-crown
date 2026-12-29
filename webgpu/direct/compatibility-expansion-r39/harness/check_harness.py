#!/usr/bin/env python3
"""No browser, no game; syntactic and synthetic evidence-gate checks only."""
from pathlib import Path
import ast, symtable, builtins, subprocess, tempfile, json, copy, sys, hashlib
from proof import gate,bracket,baseline_compare,zoom_gate
D=Path(__file__).parent
global_unknown=[]
js_checks=0
for name in ('smoke.py','proof.py'):
    path=D/name
    code=path.read_text()
    tree=ast.parse(code,filename=name)
    compile(tree,name,'exec')
    sym=symtable.symtable(code,name,'exec')
    globals_here={x.get_name() for x in sym.get_symbols() if x.is_assigned() or x.is_imported() or x.is_namespace()} | set(dir(builtins)) | {'__file__','__name__','__package__','__annotations__'}
    def visit(tab):
        for x in tab.get_symbols():
            if x.is_referenced() and x.is_global() and x.get_name() not in globals_here:
                global_unknown.append((name,tab.get_name(),tab.get_lineno(),x.get_name()))
        for t in tab.get_children():visit(t)
    visit(sym)
    for node in ast.walk(tree):
        if not isinstance(node,ast.Constant) or not isinstance(node.value,str):continue
        expr=node.value.strip()
        if '=>' not in expr or expr.startswith('Actual') or expr.startswith('No '):continue
        if 'EXPR' in expr:expr=expr.replace('EXPR','()=>true')
        if '${' in expr and not expr.startswith(('(', 'async', 'a=>','id=>','tick=>','kind=>','prior=>','actions=>')):continue
        with tempfile.NamedTemporaryFile(mode='w',suffix='.mjs') as f:
            f.write('void ('+expr+');');f.flush()
            check=subprocess.run(['node','--check',f.name],capture_output=True,text=True)
            assert check.returncode==0,(name,node.lineno,check.stderr,expr[:160])
            js_checks+=1
assert not global_unknown,global_unknown
assert js_checks>=15,js_checks
# Detached synthetic, never claimed as browser evidence.
camera={'basis':[[.707,0,.707],[.5,.707,-.5],[-.5,.707,.5]],'focus':[60.3,0,-6.3],'logical_rect':[0,0,1168,540],'orthographic_size':29,'position':[34.1,37,19.8],'keep_aspect':1}
k={'id':0,'team':0,'alive':True,'world':[61.2,0,0],'yaw':-1.5708,'cell':[72,0]}
a={'id':0,'key':'keep:0','kind':'town_center','complete':True,'team':0,'cell':[72,0],'pose':{'world':k['world'],'yaw':k['yaw']},'cells':[[x,z] for z in range(-4,5) for x in range(68,77)]}
marker={'actualHallGallery':1,'actualDeepGabledDormers':2,'actualGalleryOpenFrontBays':3,'actualGalleryAndDormerRoofTiles':176,'actualAddedTriangles':1629}
row={'id':'keep:0','kind':'town_center','actual_current_occupied_cells':81,'actual_full_triangle_sat':True,'world':k['world'],'yaw':k['yaw'],'triangles':38042,'actual_keep_court':{'actualR39HallGallery':marker,'actualR39QualifiedTotalTriangles':38042}}
n={'session':1,'tick':20,'sequence':100,'active':True,'paused':False,'input_allowed':True,'held':False,'seat':0,'lineage':3,'map_width':257,'camera':camera,'keep':k,'authority':a,'authority_current_cells':81,'authority_eligible':True}
obs={'native':copy.deepcopy(n),'displayed':copy.deepcopy(n),'render':{'session':1,'tick':20,'sequence':100,'backend':'webgl2','status':'PRIVATE_PLAYABLE_RENDERER_RESEARCH','missing':[],'row':row,'static_row':{'id':'keep:0','kind':'actual-tevy:keep'}},'fatal':False,'nativeFallback':False}
checks={}
def ck(label,v):
    checks[label]=bool(v);assert v,label
ck('matched exact current keep receipt',gate(obs)['pass'])
for label,path,value in [('stale sequence',['render','sequence'],99),('not live',['native','paused'],True),('wrong map',['native','map_width'],337),('unknown cell',['displayed','authority_current_cells'],80),('different occupied cells',['native','authority','cells'],a['cells'][:-1]),('wrong authored marker',['render','row','actual_keep_court','actualR39HallGallery','actualGalleryAndDormerRoofTiles'],175),('wrong triangle count',['render','row','triangles'],38041),('wrong keep',['native','keep','id'],2),('missing render row',['render','static_row'],{}),('native/displayed camera differ',['native','camera','orthographic_size'],30)]:
    m=copy.deepcopy(obs);z=m
    for x in path[:-1]:z=z[x]
    z[path[-1]]=value
    ck(label,not gate(m)['pass'])
ck('same camera actual capture bracket',bracket(obs,copy.deepcopy(obs))['pass'])
zoom=copy.deepcopy(obs)
for label in ('native','displayed'):
    zoom[label]['camera']['orthographic_size']=17
    zoom[label]['tick']=22;zoom[label]['sequence']=103
zoom['render']['tick']=22;zoom['render']['sequence']=103
ck('changed scale disallows same-camera capture bracket',not bracket(obs,zoom)['pass'])
requests=[{'request_id':3,'session':1,'type':'pinch-pan','r20_frame_paired':True,'native_only':True,'zoom':.59}]
replies=[{'request_id':3,'session':1,'accepted':True,'sequence':103}]
ck('actual zoom requires accepted camera request and native pose',zoom_gate(obs,zoom,requests,replies,2)['pass'])
ck('no acknowledgement rejects',not zoom_gate(obs,zoom,requests,[],2)['pass'])
ck('accepted unchanged camera rejects',not zoom_gate(obs,obs,requests,replies,2)['pass'])
ck('other world input rejects',not zoom_gate(obs,zoom,requests+[{'request_id':4,'type':'tap','session':1}],replies,2)['pass'])
base={'opening':{'camera':camera,'settlement':{'rendered':[{**row,'triangles':36413}]}},'actual_capture_checkpoints':{'actual-r37-opening.png':{'actual_screenshot':True,'active_after':True,'before':{'displayed':{'camera':camera,'tick':19},'render':{'backend':'webgl2'}}}}}
ck('same-camera archived comparison',baseline_compare(base,obs,obs)['eligible'])
ck('unequal camera archived comparison declines',not baseline_compare(base,zoom,zoom)['eligible'])
output={'pass':all(checks.values()),'scope':'detached Python syntax/name, embedded JS parse, and synthetic positive/negative evidence gates only; NO browser or game claim','python_files':2,'unknown_globals':global_unknown,'embedded_js_parse_checks':js_checks,'synthetic_gates':checks,'smoke_sha256':hashlib.sha256((D/'smoke.py').read_bytes()).hexdigest(),'proof_sha256':hashlib.sha256((D/'proof.py').read_bytes()).hexdigest()}
(D/'harness-check-result.json').write_text(json.dumps(output,indent=2)+'\n')
print(json.dumps(output))
