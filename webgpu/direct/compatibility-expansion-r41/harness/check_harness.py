#!/usr/bin/env python3
"""Detached syntax/global names/JS parser and synthetic evidence gates. NO browser."""
from pathlib import Path
import ast,symtable,builtins,subprocess,tempfile,json,copy,hashlib, time
D=Path(__file__).parent
checks={};global_unknown=[];js_checks=0
for filename in ('smoke_bridge.py','stage_web.py'):
    code=(D/filename).read_text()
    tree=ast.parse(code,filename=filename);compile(tree,filename,'exec')
    sym=symtable.symtable(code,filename,'exec')
    globals_here={x.get_name() for x in sym.get_symbols() if x.is_assigned() or x.is_imported() or x.is_namespace()}|set(dir(builtins))|{'__file__','__name__','__package__'}
    def visit(tab):
        for x in tab.get_symbols():
            if x.is_referenced() and x.is_global() and x.get_name() not in globals_here:global_unknown.append((filename,tab.get_name(),tab.get_lineno(),x.get_name()))
        for t in tab.get_children():visit(t)
    visit(sym)
    for n in ast.walk(tree):
        if not isinstance(n,ast.Constant) or not isinstance(n.value,str):continue
        expr=n.value.strip()
        if '=>' not in expr:continue
        # The init script contains two statements, others are expressions.
        js=expr if expr.startswith('window.__stageTouch=') else 'void ('+expr+');'
        with tempfile.NamedTemporaryFile(mode='w',suffix='.mjs') as f:
            f.write(js);f.flush()
            r=subprocess.run(['node','--check',f.name],capture_output=True,text=True)
            assert r.returncode==0,(filename,n.lineno,r.stderr,expr[:160])
            js_checks+=1
assert not global_unknown,global_unknown
assert js_checks>=10,js_checks
# Extract exact pure gate definitions without running the browser workload.
tree=ast.parse((D/'smoke_bridge.py').read_text())
ns={'time':time,'started':time.monotonic(),'FIXED_STOCK_IDS':{'stock:3'}}
defs=[x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name in {'trusted','valid_preview','normalized','on_screen','actual_static_rows','fixed_stock_ids','art_marker','named_scope','complete_scope','same_static','visual_bracket'}]
exec(compile(ast.Module(body=defs,type_ignores=[]),'<gates>','exec'),ns)
h={'active':True,'previewOpen':True,'hostFault':None,'packetFault':None,'previewFault':None,'authority':{'actualMapCount':6,'exactFogBytes':113569,'currentOnlyEntities':True},'session':1,'sequence':42,'tick':28,
   'renderer':{'status':'R40_ACTUAL_SIX_READ_ONLY_PROJECTION','actualFrame':True,'actualMapCount':6,'backend':'webgl2','actualTerrainTriangles':12,'unknownGeometry':False,'readOnly':True,'playable':False,'session':1,'sequence':42,'tick':28,'rendered':[{'id':3}],'diagnostics':{'stage':'presented','superseded':7,'attempted':{'session':1,'sequence':42},'newest':{'session':1,'sequence':42},'rendered':{'session':1,'sequence':42}}}}
obs={'presentation':h,'elements':{'canvas':{'connected':True,'hidden':False,'visibility':'visible','display':'block','rect':[0,0,844,390],'width':844,'height':390}},'touches':[{'id':'vc-r39-six-preview','trusted':True,'type':'touch'}]}
def ck(name,v):checks[name]=bool(v);assert v,name
ck('accept_exact_current_visible_live_preview',ns['valid_preview'](obs))
for name,path,value in [
 ('stale_renderer_sequence',['presentation','renderer','sequence'],41),('stale_renderer_tick',['presentation','renderer','tick'],27),
 ('wrong_session',['presentation','renderer','session'],2),('wrong_terrain',['presentation','authority','exactFogBytes'],113568),
 ('unknown_geometry',['presentation','renderer','unknownGeometry'],True),('non_readonly',['presentation','renderer','readOnly'],False),
 ('false_playable',['presentation','renderer','playable'],True),('hidden_canvas',['elements','canvas','visibility'],'hidden'),
 ('detached_canvas',['elements','canvas','connected'],False),('no_model',['presentation','renderer','rendered'],[]),
 ('untrusted_press',['touches',0,'trusted'],False),('preview_fault',['presentation','previewFault'],'init-failure'),
 ('packet_fault',['presentation','packetFault'],'invalid packet'),('no_actual_frame',['presentation','renderer','actualFrame'],False)
]:
    d=copy.deepcopy(obs);z=d
    for k in path[:-1]:z=z[k]
    z[path[-1]]=value
    ck('reject_'+name,not ns['valid_preview'](d))
norm=ns['normalized'](obs)
ck('normalized_supersession_and_phase',norm['scene_diagnostics']['superseded']==7 and norm['scene_stage']=='presented' and norm['attempted_sequence']['sequence']==42 and norm['rendered_sequence']['sequence']==42)
# Exact static and camera scoped gate: one actual R40-rejected named ID must
# have a verified piece-fit result and unchanged native pose/asset.
view={'logical_rect':[0,0,1168,540],'keep_aspect':1,'orthographic_size':31,'position':[0,37,0],'basis':[[1,0,0],[0,0,1],[0,1,0]]}
keep={'id':'keep:0','key':'settlement:town_center','assetSha':'1'*64,'triangles':4000,'fullStaticBounds':True,'actualWorld':[0,0,0],'actualYaw':0,'centerOnScreen':True}
stock={'id':'stock:3','key':'stock:wood','assetSha':'2'*64,'triangles':250,'fullStaticBounds':False,'fullRigidPieceBounds':True,'actualWorld':[2,0,2],'actualYaw':0,'centerOnScreen':True,
 'stockFit':{'ok':True,'classification':'PIECES_FIT_WITH_WHOLE_GAP','wholeBoundsFits':False,'failedPieceCount':0,'pieceCount':3,'sourceSha':'2'*64,'id':'stock:3','session':1,'maskCells':4,'pieceChecks':3,'maskSignature':'example-exact-mask','pose':{'world':[2,0,2],'yaw':0}}}
obs['presentation']['renderer'].update({'actualCamera':view,'rendered':[keep,stock],'actualR41SixArt':{'profile':'r41-axial-pasture-mineral-daylight'}})
ck('named keep plus formerly rejected stock',ns['complete_scope'](obs))
ck('same camera/pose/source new admitted stock capture',ns['visual_bracket'](obs,obs)['pass'])
for name,path,value in [('missing intended keep',['presentation','renderer','rendered'],[stock]),('different stock pose',['presentation','renderer','rendered',1,'actualWorld'],[2.1,0,2]),('nonvisible stock center',['presentation','renderer','rendered',1,'actualWorld'],[100,0,2]),('different camera',['presentation','renderer','actualCamera','orthographic_size'],30),('same old whole bounds fit',['presentation','renderer','rendered',1,'stockFit','wholeBoundsFits'],True),('failed piece',['presentation','renderer','rendered',1,'stockFit','failedPieceCount'],1),('unmatched asset digest',['presentation','renderer','rendered',1,'stockFit','sourceSha'],'3'*64),('missing art marker',['presentation','renderer','actualR41SixArt'],{})]:
    d=copy.deepcopy(obs);z=d
    for key in path[:-1]:z=z[key]
    z[path[-1]]=value
    ck('reject_full_scope_'+name,not ns['visual_bracket'](obs,d)['pass'])
result={'pass':True,'scope':'synthetic evidence gates and Python/embedded JS syntax only; no game/browser claim','unknown_globals':global_unknown,'embedded_js_parse_checks':js_checks,'synthetic_gates':checks,'files':{n:hashlib.sha256((D/n).read_bytes()).hexdigest() for n in ['smoke_bridge.py','stage_web.py']}}
(D/'harness-check-result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
