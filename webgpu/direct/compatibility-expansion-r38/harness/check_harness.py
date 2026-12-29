#!/usr/bin/env python3
"""No browser, no game; syntactic and synthetic evidence-gate checks only."""
from pathlib import Path
import ast, symtable, builtins, subprocess, tempfile, json, copy, sys, hashlib
from proof import gate,bracket,baseline_compare,projected_bounds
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
# Synthetic fixture derived from the known schema, strictly not actual R38 runtime.
paid={'id':3,'owner':0,'kind':'barracks','cell':[62,-10],'footprint':[[x,z] for z in range(-12,-7) for x in range(60,65) if abs(x-62)+abs(z+10)<=3],'done':False}
assert len(paid['footprint'])==21
old={'actualOriginalAttachedHallDripMoulds':4,'actualAddedTriangles':148}
new={'actualDressedArchVoussoirs':12,'actualDressedJambBlocks':10,'actualTowerCornerQuoins':14,'actualSculptedStoneWindowHoods':2,'actualPreservedGateOpeningMetres':.84,'actualAddedTriangles':372,'actualR37GeometryRetained':True,'actualNativeTwentyOneCellsUnchanged':True}
camera={'basis':[[.7071068,0,.7071068],[.5,.7071068,-.5],[-.5,.7071068,.5]],'focus':[60.311,0,-6.328],'logical_rect':[0,0,1168,540],'orthographic_size':29,'position':[34.1482,37,19.8347],'near':.05,'far':360,'keep_aspect':1}
site={**paid,'done':True}
r={'id':'site:3','kind':'barracks','actual_current_occupied_cells':21,'actual_full_triangle_sat':True,'world':[52.7,0,-8.5],'yaw':-1.57079637,'triangles':7273,'actual_paid_barracks_mass':{'actual_original_mature_garrison':{'actual_original_gatehouse_precinct':{'actualR37ArmouryCraft':old,'actualR38GarrisonEntrance':new},'actual_max_world_y':4.46}}}
status={'session':1,'tick':300,'sequence':640,'active':True,'paused':False,'inputAllowed':True,'hold':False,'camera':camera,'site':site}
obs={'native':copy.deepcopy(status),'displayed':copy.deepcopy(status),'render':{'session':1,'tick':300,'sequence':640,'backend':'webgl2','status':'PRIVATE_PLAYABLE_RENDERER_RESEARCH','missing':[],'row':r,'staticRow':{'id':'site:3'}},'fatal':False,'nativeFallback':False,'canvas':{'width':844,'height':390,'left':0,'top':0},'viewport':[844,390]}
checks={}
def check(name,val):
    checks[name]=bool(val);assert val,name
check('complete exact receipt',gate(obs,paid,1)['pass'])
for label,path,value in [
    ('stale renderer sequence',['render','sequence'],639),
    ('different native site',['native','site','id'],4),
    ('not completed',['displayed','site','done'],False),
    ('missing static row',['render','staticRow'],None),
    ('wrong geometry marker',['render','row','actual_paid_barracks_mass','actual_original_mature_garrison','actual_original_gatehouse_precinct','actualR38GarrisonEntrance','actualDressedArchVoussoirs'],11),
    ('wrong triangles',['render','row','triangles'],7274),
    ('paused',['native','paused'],True),
    ('unmatched rendered footprint',['render','row','actual_current_occupied_cells'],20),
    ('wrong renderer session',['render','session'],2),
    ('missing actual assets',['render','missing'],['site:3'])
]:
    altered=copy.deepcopy(obs);p=altered
    for key in path[:-1]:p=p[key]
    p[path[-1]]=value
    check(label,not gate(altered,paid,1)['pass'])
later=copy.deepcopy(obs);later['native']['sequence']=660;later['displayed']['sequence']=658;later['render']['sequence']=658
check('capture both sides same site',bracket(obs,later,paid,1)['pass'])
later['displayed']['camera']['orthographic_size']=30
check('capture changed zoom rejected',not bracket(obs,later,paid,1)['pass'])
later['displayed']['camera']['orthographic_size']=29
archived={'payment':{'site':paid},'completed_same_site_mesh':{'rendered_row':{**r,'triangles':6753}},'completed_mesh_pass':True,'actual_capture_checkpoints':{'actual-r33-completed-barracks.png':{'before':{'displayed':{'camera':camera,'sites':[{'id':3,'kind':'barracks','cell':[62,-10],'done':True}]}},'actual_screenshot':True,'active_after':True}}}
check('same stage baseline comparison',baseline_compare(archived,obs,later,paid,1)['eligible_for_same_camera_completed_stage_comparison'])
archived['actual_capture_checkpoints']['actual-r33-completed-barracks.png']['before']['displayed']['sites'][0]['done']=False
check('different stage baseline rejected',not baseline_compare(archived,obs,later,paid,1)['eligible_for_same_camera_completed_stage_comparison'])
box=projected_bounds(obs)
check('nonempty bounded actual crop aid',0<=box[0]<box[2]<=844 and 0<=box[1]<box[3]<=390)
output={'pass':all(checks.values()),'scope':'syntax, symbol table unresolved global name scan, embedded arrow JS parsing, synthetic evidence reducer only; NO browser or game claim','python_files':2,'unresolved_global_names':global_unknown,'embedded_js_parse_checks':js_checks,'synthetic_gates':checks,'synthetic_crop_example':box,'smoke_sha256':hashlib.sha256((D/'smoke.py').read_bytes()).hexdigest(),'proof_sha256':hashlib.sha256((D/'proof.py').read_bytes()).hexdigest()}
(D/'harness-check-result.json').write_text(json.dumps(output,indent=2)+'\n')
print(json.dumps(output))
