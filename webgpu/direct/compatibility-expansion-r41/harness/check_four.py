#!/usr/bin/env python3
"""No browser, no game; syntactic and synthetic evidence-gate checks only."""
from pathlib import Path
import ast, symtable, builtins, subprocess, tempfile, json, copy, sys, hashlib
from four_proof import gate,bracket,baseline_compare,order_gate,cargo_gate
D=Path(__file__).parent
global_unknown=[]
js_checks=0
for name in ('smoke_four.py','four_proof.py'):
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
assert js_checks>=12,js_checks
# Detached synthetic, never claimed as browser evidence.
camera={'basis':[[.707,0,.707],[.5,.707,-.5],[-.5,.707,.5]],'focus':[60.3,0,-6.3],'logical_rect':[0,0,1168,540],'orthographic_size':29,'position':[34.1,37,19.8],'keep_aspect':1}
k={'id':0,'team':0,'alive':True,'world':[61.2,0,0],'yaw':-1.5708,'cell':[72,0]}
a={'id':0,'key':'keep:0','kind':'town_center','complete':True,'team':0,'cell':[72,0],'pose':{'world':k['world'],'yaw':k['yaw']},'cells':[[x,z] for z in range(-4,5) for x in range(68,77)]}
marker={'actualHallGallery':1,'actualDeepGabledDormers':2,'actualGalleryOpenFrontBays':3,'actualGalleryAndDormerRoofTiles':176,'actualAddedTriangles':1629}
row={'id':'keep:0','kind':'town_center','actual_current_occupied_cells':81,'actual_full_triangle_sat':True,'world':k['world'],'yaw':k['yaw'],'triangles':38042,'actual_keep_court':{'actualR39HallGallery':marker,'actualR39QualifiedTotalTriangles':38042,'actualR40MasonDaylight':{'actualArchitecturalMaterialProfile':'r40-silver-slate-limewashed-ashlar','actualRoofBatches':4,'actualAddedTriangles':0,'actualAddedDraws':0,'actualGeometryPositionNormalIndexByteExact':True}}}
n={'session':1,'tick':20,'sequence':100,'active':True,'paused':False,'input_allowed':True,'held':False,'seat':0,'lineage':3,'map_width':257,'camera':camera,'keep':k,'authority':a,'authority_current_cells':81,'authority_eligible':True}
obs={'native':copy.deepcopy(n),'displayed':copy.deepcopy(n),'render':{'session':1,'tick':20,'sequence':100,'backend':'webgl2','status':'PRIVATE_PLAYABLE_RENDERER_RESEARCH','missing':[],'row':row,'static_row':{'id':'keep:0','kind':'actual-tevy:keep'},'lighting':{'actual_source_session':1,'actual_source_sequence':100,'lighting':{'actualR40BalancedDaylight':True}}},'fatal':False,'nativeFallback':False}
checks={}
def ck(label,value):
    checks[label]=bool(value);assert value,label
ck('matched exact current R40 keep material',gate(obs)['pass'])
for label,path,value in [('stale sequence',['render','sequence'],99),('wrong map',['native','map_width'],337),('unknown cell',['displayed','authority_current_cells'],80),('wrong material marker',['render','row','actual_keep_court','actualR40MasonDaylight','actualRoofBatches'],3),('wrong lighting source',['render','lighting','actual_source_sequence'],99),('wrong triangle count',['render','row','triangles'],38041),('different camera',['native','camera','orthographic_size'],30)]:
    m=copy.deepcopy(obs);z=m
    for k in path[:-1]:z=z[k]
    z[path[-1]]=value
    ck(label,not gate(m)['pass'])
ck('exact actual visual bracket',bracket(obs,obs)['pass'])
base={'actual_capture_checkpoints':{'actual-r39-opening.png':{'actual_screenshot':True,'active_after':True,'same_live_keep_bracket':{'pass':True},'before':obs,'after':obs}}}
ck('exact archived camera comparison',baseline_compare(base,obs,obs)['eligible'])
w={'id':5,'kind':'worker','seat':0,'has_cargo':False,'amount':0,'material':-1,'mode':'gather','world':[52,0,-5]}
x={'session':1,'tick':20,'sequence':101,'active':True,'paused':False,'inputAllowed':True,'hold':False,'selected':[5],'facility':-1,'seat':0,'actors':[w],'stocks':[{'id':2,'kind':2,'owner':0,'cell':[58,-9],'left':112}]}
before={'native':copy.deepcopy(x),'displayed':copy.deepcopy(x),'render':{'session':1,'tick':20,'sequence':101,'backend':'webgl2','status':'PRIVATE_PLAYABLE_RENDERER_RESEARCH','missing':[]}}
rq={'type':'r40-native-resource-order','request_id':3,'session':1,'resource_kind':2,'stock_id_intended':2,'cell':[58,-9],'selected_ids':[5],'eligible_empty_ids':[5],'native_world_tap_only':True}
ack={'request_id':3,'session':1,'accepted':True,'reason':'routed_native_input','selected':[5],'native_status':'村民已出發採集鐵礦。','own_selected_workers':[{'id':5,'mode':'gather'}],'tick':21,'sequence':102}
post={'requests':[rq,{'type':'r40-native-resource-order-receipt','request_id':3,'session':1,'sequence':102,'tick':21,'resource_kind':2,'stock_id_intended':2,'selected_ids':[5],'actualAccepted':True,'native_status':ack['native_status'],'gather_ack_confirmed':True,'observed_gather_mode_ids':[5],'target_verified':False,'individual_assignment_verified':False}]}
ck('exact native shortcut ACK + UI receipt',order_gate(before,post,rq,ack,5,2,2,2)['pass'])
ck('missing shortcut receipt declines',not order_gate(before,{'requests':[rq]},rq,ack,5,2,2,2)['pass'])
ck('wrong selected ID declines',not order_gate(before,post,rq,{**ack,'selected':[4]},5,2,2,2)['pass'])
a=copy.deepcopy(before)
for side in ('native','displayed'):
    a[side]['tick']=22;a[side]['sequence']=103;a[side]['actors'][0].update({'has_cargo':True,'amount':7,'material':2})
a['render'].update({'tick':22,'sequence':103,'actors':[{'id':5,'kind':'worker','position':w['world'],'exact':True,'cargo':{'actor_id':5,'material':2,'amount':7,'status':'ACTUAL_R35_OWN_NATIVE_CARGO_MODEL','native_sequence':103,'triangle_count':4,'source_world':w['world']}}]})
ck('same worker new matching rendered cargo',cargo_gate(before,a,ack,5,2)['pass'])
for label,path,val in [('wrong cargo material',['native','actors',0,'material'],1),('foreign render',['render','actors',0,'id'],6),('stale cargo source',['render','actors',0,'cargo','native_sequence'],102),('positive cargo before ACK',['native','tick'],21)]:
    m=copy.deepcopy(a);z=m
    for k in path[:-1]:z=z[k]
    z[path[-1]]=val
    ck(label,not cargo_gate(before,m,ack,5,2)['pass'])
output={'pass':all(checks.values()),'scope':'detached syntax/symbol checks and synthetic positive/negative evidence gates only; NO browser/game proof','unknown_globals':global_unknown,'embedded_js_parse_checks':js_checks,'synthetic_gates':checks,'smoke_sha256':hashlib.sha256((D/'smoke_four.py').read_bytes()).hexdigest(),'proof_sha256':hashlib.sha256((D/'four_proof.py').read_bytes()).hexdigest()}
(D/'four-harness-check-result.json').write_text(json.dumps(output,indent=2)+'\n')
print(json.dumps(output))
