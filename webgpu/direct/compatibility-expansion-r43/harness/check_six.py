#!/usr/bin/env python3
"""Detached R43 art and input gate tests. Synthetic fixture records are not actual screenshots."""
import ast,copy,hashlib,json,struct,sys
from pathlib import Path
home=Path(__file__).resolve().parent
tree=ast.parse((home/'smoke_bridge.py').read_text())
names={'trusted','valid_preview','on_screen','actual_static_rows','fixed_stock_ids','art_marker','named_scope','same_static','visual_bracket','baseline_compare','interaction_proof'}
constants={'FIXED_STOCK_IDS','WOOD_SHA','WOOD_FIT_REV','WOOD_YAW','KEEP_SHA','KEEP_FINISH_PROFILE'}
defs=[x for x in tree.body if (isinstance(x,ast.FunctionDef) and x.name in names) or (isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id in constants for t in x.targets))]
ns={'json':json,'hashlib':hashlib,'struct':struct};exec(compile(ast.Module(body=defs,type_ignores=[]),'<detached-six-proof>','exec'),ns)
checks={}
p=Path('/tmp/vc-r42-six-smoke/receipt.json');old=json.loads(p.read_text());a=old['preview_before'];b=old['preview_after']
checks['r42_actual_not_r43_keep_finish']=not ns['visual_bracket'](a,b)['pass']
checks['r42_actual_expired_pointer_not_pinching_pass']=not ns['interaction_proof'](old['interaction_observation'])['exact_native_camera_ack']
f=json.load(open('/tmp/vc-r43-prep/six-art/fixture-result.json'))['report']
def add_finish(d):
    q=copy.deepcopy(d);r=q['presentation']['renderer'];r['actualR43SixKeepFinish']={**copy.deepcopy(f),'actualAdmittedKeepIds':['keep:0']};return q
aa,bb=add_finish(a),add_finish(b)
checks['detached_fixture_exact_keep_finish_both']=ns['visual_bracket'](aa,bb)['pass']
checks['actual_r42_old_png_exact_and_new_synthetic_bracket_comparable_in_fixture']=ns['baseline_compare'](p,aa,bb)['eligible']
checks['new_art_after_capture_only_rejected']=not ns['visual_bracket'](a,bb)['pass']
bad=copy.deepcopy(bb);bad['presentation']['renderer']['actualR43SixKeepFinish']['sourceSha']='0'*64
checks['wrong_pinned_keep_source_rejected']=not ns['visual_bracket'](aa,bad)['pass']
bad=copy.deepcopy(bb);bad['presentation']['renderer']['actualR43SixKeepFinish']['materialGrades'][0]['retainedMaps']=['map']
checks['lost_pbr_maps_rejected']=not ns['visual_bracket'](aa,bad)['pass']
bad=copy.deepcopy(bb);bad['presentation']['renderer']['actualR43SixKeepFinish']['addedTriangles']=1
checks['changed_geometry_rejected']=not ns['visual_bracket'](aa,bad)['pass']
bad=copy.deepcopy(bb);bad['presentation']['renderer']['actualCamera']['position'][0]+=1
checks['changed_camera_rejected']=not ns['visual_bracket'](aa,bad)['pass']
bad=copy.deepcopy(aa);bad['presentation']['renderer']['actualCamera']['position'][0]+=1
# Actual old camera proof must fail if both new brackets use a different view.
checks['old_baseline_camera_mismatch_rejected']=not ns['baseline_compare'](p,bad,bad)['eligible']
q={'session':1,'sequence':21,'tick':24};t=[{'event':k,'pointerId':i,'predicate':'exact-current','enabled':True,'pending':False,'cameraMatches':True,'inputAllowed':True,'packetAgeMs':150,'native':q,'projection':q} for k,i in [('pointerdown',1),('pointerdown',2),('pointerup',2)]]
i={'sent':1,'accepted':1,'nativeDrawLease':False,'lastRequest':{**q,'projection':q,'type':'camera','id':1,'zoom':.75,'camera':{'orthographic_size':31},'packetAgeMs':150,'packetReceivedAt':1,'drawBeganAt':2,'drawCommittedAt':3},'lastReply':{'session':1,'request_id':1,'accepted':True,'sequence':22,'camera':{'orthographic_size':23}},'pointerTrace':t}
w={'presentation':{'interaction':i,'renderer':{'sequence':22}},'touches':[{'id':z,'trusted':True,'type':'touch'} for z in ('vc-r41-six-input-mode','vc-r39-six-render','vc-r39-six-render')]}
checks['fixture_exact_fresh_native_zoom_ack']=ns['interaction_proof'](w)['exact_native_camera_ack']
bad=copy.deepcopy(w);bad['presentation']['interaction']['lastReply']['camera']['orthographic_size']=35
checks['wrong_zoom_direction_rejected']=not ns['interaction_proof'](bad)['exact_native_camera_ack']
bad=copy.deepcopy(w);bad['presentation']['interaction']['pointerTrace'][-1]['predicate']='gesture-expired'
checks['expired_pointer_stays_rejected']=not ns['interaction_proof'](bad)['exact_native_camera_ack']
out={'scope':'detached gate tests only; actual R42 negatives and synthetic R43 fixture; no R43 browser or screenshot','checks':checks,'pass_count':sum(checks.values()),'pass':all(checks.values())}
(home/'check-six-result.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2));sys.exit(0 if out['pass'] else 1)
