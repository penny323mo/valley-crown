#!/usr/bin/env python3
"""Detached source/identity/header fixtures only. No Godot or storage touched."""
from pathlib import Path
import argparse,hashlib,json,re,zlib,base64,copy
p=argparse.ArgumentParser()
p.add_argument('--native',type=Path,default=Path('/tmp/vc-r39-work/native/project'))
p.add_argument('--r45',type=Path,default=Path('/tmp/vc-r45-prep'))
p.add_argument('--r46',type=Path,default=Path('/tmp/vc-r46-prep/native-map-integration'))
a=p.parse_args();here=Path(__file__).resolve().parent
def sha(b):return hashlib.sha256(b).hexdigest()
def canonical(v):return json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False)
checks=[]
def ck(v,name):
    if not v:raise AssertionError(name)
    checks.append(name)
pindoc=json.loads((here/'source-pins.json').read_text());pins=pindoc['source_pins']
def resolve(name):
    if name=='candidate-layout.json' or name=='frontier_v45_civic_parallel_fronts_geometry_candidate.gd':return a.r45/'six-map-native'/name
    if name=='frontier_v45_civic_parallel_fronts_match_candidate.gd':return a.r45/'native-review'/name
    if name.startswith('frontier_r46_parallel_fronts_'):return a.r46/name
    return a.native/name
ck(len(pins)==60 and all(sha(resolve(n).read_bytes())==v for n,v in pins.items()),'all 60 explicit exact source pins')
bundle=sha(canonical(pins).encode());ck(bundle==pindoc['source_bundle_sha256'],'deterministic source fingerprint')
model_src='frontier_v45_civic_parallel_fronts_match_candidate.gd';geometry='frontier_v45_civic_parallel_fronts_geometry_candidate.gd';view='frontier_r46_parallel_fronts_view.gd';ai='frontier_r46_parallel_fronts_ai.gd'
ck(pins[model_src]=='18572f4dcf3b3efe8863e7cc7222e4db952cada2aaaa33f2f63d8da494bd138e','corrected actually qualified V45 model pin, not rejected original')
qualified=json.loads((a.r46/'actual-native-route-qualification.json').read_text())
ck(qualified['pass'] and qualified['source_sha256'][view]==pins[view] and qualified['source_sha256'][ai]==pins[ai],'exact R46 native route qualification source lineage only')
model=(here/'frontier_r47_parallel_match_checkpoint_candidate.gd').read_text()
session=(here/'frontier_r47_parallel_session_checkpoint_candidate.gd').read_text()
v=(here/'frontier_r47_parallel_view_checkpoint_candidate.gd').read_text()
slot=(here/'frontier_r47_parallel_slot_candidate.gd').read_text()
resume=(here/'frontier_r47_parallel_resume_candidate.gd').read_text()
sr=(here/'frontier_r47_parallel_save_source_pins.gd').read_text()
manifest=json.loads(resolve('candidate-layout.json').read_text())
model_id=re.search(r'PARALLEL_MODEL_ID\s*:?=\s*"([^"]+)"',resolve(model_src).read_text()).group(1)
geo_id=manifest['schema'];man_sha=pins['candidate-layout.json']
ck(model_id=='v45_civic_parallel_fronts_6p_native_model_candidate_v1' and geo_id=='v45_civic_parallel_fronts_6p_native_geometry_candidate_v1' and len(manifest['seats'])==6 and len(manifest['neutral_stocks'])==48 and len(manifest['flags'])==7,'actual V45 six-player distinct map and 48 stocks')
ck(sum(x['flag']==0 for x in manifest['neutral_stocks'])>0,'center finite stocks are genuine V45 material difference, not old ring')
ck(bundle in sr and man_sha in sr and pins[model_src] in sr and pins[ai] in sr and pins[view] in sr,'source fingerprint embeds exact new qualified sources')
ck('ParallelModel.PARALLEL_MODEL_ID' in model and 'ParallelGeometry.CANDIDATE_ID' in model and 'candidate.setup(6,' in model and 'not _validate(candidate,d)' in model,'reconstruct fresh exact native geometry then inherited dynamic validation')
ck('d.roster_plan!=candidate.roster_plan' in model and 'd.home_muster_cells!=candidate.map.home_muster_cells' in model and 'd.neutral_stock_rows!=candidate.map.neutral_stock_rows' in model and 'd.ridge_sha256!=_ridge_sha(candidate)' in model,'immutable native layout/roster/ridges/drive/stock identity')
ck('candidate.map.crossroads_ridges.has(actor.pos)' in model and 'parallel_site_ridge' in model,'real immutable blocked ridge constraints preserved')
ck('typed.assign(d.people[id].path)' in model and '_typed_paths(g)!=_path_ids(g.people)' in model,'exact typed ordered paths retained')
ck('rebuilt.text!=text' in model and 'live_again.text!=wire.text' in model,'actual complete candidate reencode and live-source comparison required')
ck('not ParallelScope.controller(g,bot)' in session and 'bot.get_script()==ParallelScope.AI' in session and 'body.seed!="6"' in session and 'ParallelScope.AI.new(g,d.human,seed)' in session,'strict existing R46 controller and seed, no future strategy alias')
ck('return super._validate(g,bot,d,GuardedKind)' in session and 'return super._snapshot(bot,GuardedKind)' in session,'old checked paid/AI validation reused only as internal dispatch, not envelope identity')
old_session=(a.native/'frontier_v36_civic_crossroads_food_access_session.gd').read_text()
def block_at(s,l,r):return s[s.index(l):s.index(r,s.index(l))]
ck(block_at(old_session,'\tbot.next_tick=','\tcodec.error="";codec.nodes=0')==block_at(session,'\tbot.next_tick=','\tcodec.error="";codec.nodes=0'),'all original authoritative AI restoration assignments byte-identical')
ck('source_again' in session and 'live_model.text!=m.text' in session and 'JSON.stringify(again)!=body.ai' in session,'live model and AI replay comparison')
old_view=(a.native/'frontier_v37_food_access_view_checkpoint.gd').read_text()
old_body=block_at(old_view,'\tif g.winner>=0','\tif not m.guide is Dictionary')
new_body=block_at(v,'\tif g.winner>=0','\tif not m.guide is Dictionary')
ck(old_body==new_body,'all inherited strict fog/memory/warehouse/completeness validators byte-identical')
ck('ParallelScope.active_view(v)' in v and 'v.match_paused' in v and 'v.session_seed==6' in v,'live capture exact existing R46 paused view only')
ck('explored.hex_encode()!=d.explored' in v and 'current.hex_encode()!=d.current' in v and 'satellite_no_stock_memory' in v and 'parallel_unexpected_guide' in v,'actual current/explored fog, no hidden neutral stock art memory or practice state')
ck(slot.startswith('extends RefCounted') and 'STORAGE_QUALIFIED:=false' in slot and 'ParallelScope.FUTURE_SLOT_KEY' in slot and 'ParallelScope.FUTURE_SLOT_PATH' in slot and 'ParallelScope.FUTURE_SLOT_TMP' in slot,'namespace reserved, no inherited old storage')
ck('func read_slot()->Dictionary:return {"ok":false' in slot and 'func read_verified()->Dictionary:return {"ok":false' in slot and 'func write_slot(_text:String)->Dictionary:return {"ok":false' in slot,'all candidate storage I/O hard denied')
for name,source in [('model',model),('session',session),('view',v),('slot',slot),('resume',resume)]:
    code='\n'.join(line for line in source.splitlines() if not line.lstrip().startswith('#'))
    ck(not any(x in code for x in ('FileAccess.open(', 'JavaScriptBridge.', 'localStorage.', 'DirAccess.', 'super.read_slot(', 'super.write_slot(', 'restore_lab_text(', 'rebuild_map_view(')),'no storage or live model installation source '+name)
ck('if preset!=CANDIDATE_PRESET or count!=6' in resume and 'candidate_only' in resume,'explicit new detached resume entry only')
# Synthetic wire *header-only* fixtures: JSON canonical and identity rules.
# Not native _pack or actual state. Empty typed placeholder never claimed valid native payload.
fmt='valley-crown-match-civic-parallel-fronts-6p-candidate-v1'
body='{}'
def header_gate(raw):
    try:
        e=json.loads(raw)
        return type(e) is dict and set(e)=={'format','model','map','source','manifest','payload','sha256'} and e['format']==fmt and e['model']==model_id and e['map']==geo_id and e['source']==bundle and e['manifest']==man_sha and isinstance(e['payload'],str) and e['sha256']==sha(e['payload'].encode()) and canonical(e)==raw
    except (TypeError,ValueError):return False
env={'format':fmt,'model':model_id,'map':geo_id,'source':bundle,'manifest':man_sha,'payload':body,'sha256':sha(body.encode())}
ck(header_gate(canonical(env)),'reference header-only exact tuple accepted')
for k,other in [('format','valley-crown-match-civic-crossroads-food-access-6p-v1'),('model','7151c1aa9cb56ab54aac88f18f0d98133063ee06ce3459913ceb6ca644845e09'),('map','civic-crossroads-food-access-6p-v1'),('source','0'*64),('manifest','0'*64),('payload','{"forged":true}')]:
    d=env|{k:other}
    if k!='payload':d['sha256']=sha(d['payload'].encode())
    ck(not header_gate(canonical(d)),'reference rejects '+k+' mismatch/checksum even valid other fields')
ck(not header_gate(canonical(env|{'extra':True})) and not header_gate(json.dumps(env,sort_keys=True)),'reference rejects unknown/noncanonical envelope')
# Storage transport gate reference: synthetic bytes; no ViewCodec acceptance claim.
transport_fmt='valley-crown-slot-parallel-fronts-6p-candidate-zlib-v1'
text='{"synthetic":"header-only-fixture"}';raw=text.encode();packed=zlib.compress(raw)
tr={'format':transport_fmt,'source':bundle,'bytes':len(raw),'sha256':sha(raw),'packed_sha256':sha(packed.hex().encode()),'z':base64.b64encode(packed).decode()}
def transport_gate(s):
    try:
        x=json.loads(s)
        if type(x)is not dict or set(x)!=set(tr) or x['format']!=transport_fmt or x['source']!=bundle or canonical(x)!=s or type(x['bytes']) is not int or not 1<=x['bytes']<=8*1024*1024:return False
        zipped=base64.b64decode(x['z'],validate=True)
        if base64.b64encode(zipped).decode()!=x['z'] or sha(zipped.hex().encode())!=x['packed_sha256']:return False
        plain=zlib.decompress(zipped)
        return len(plain)==x['bytes'] and sha(plain)==x['sha256']
    except (TypeError,ValueError,zlib.error):return False
ck(transport_gate(canonical(tr)),'reference bounded compressed transport header/checksums')
ck(not transport_gate(text) and not transport_gate(canonical(tr|{'format':'valley-crown-slot-zlib-v1'})),'reference old/raw transport rejected')
ck(not transport_gate(canonical(tr|{'bytes':8*1024*1024+1})) and not transport_gate(canonical(tr|{'packed_sha256':'0'*64})) and not transport_gate(canonical(tr|{'source':'0'*64})),'reference wrong size/packed digest/source rejected')
print(json.dumps({'checks_passed':len(checks),'checks':checks,'scope':'exact source pins, static guard/validator preservation, synthetic outer envelope header and transport fixtures only; no GDScript execution, no saved model/AI/fog runtime evidence, no storage IO'},indent=2))
