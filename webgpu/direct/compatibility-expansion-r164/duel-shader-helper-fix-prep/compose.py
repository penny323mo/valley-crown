from pathlib import Path
import hashlib,json,re
W=Path('/workspace/scratch/539b1a9434de');D=Path(__file__).resolve().parent;O=D/'overlay';O.mkdir(exist_ok=True)
A=W/'vc-r146-duel-visual-parity-prep';B=W/'vc-r143-four-chainmail-ridge-private-source/project';F=W/'vc-r157-all-map-native-actual'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p,h):assert sha(p)==h,p;return json.loads(p.read_text())
def save(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
fail=read(F/'actual-art-native-receipt.json','8199765fbed62571ca2b7e1cb368d6035c1bb3b6a5d4113d6e2e147a6163ff80')
assert fail['verdict']=='HOLD' and fail['source_errors'] and fail['native_exit']==0
assert sha(F/'art-native.log')=='41ba0a627469c47d35dc1ec1e252e0ca2aed5697f8d952e53f024558f6adcbc2'
assert "SHADER ERROR: No matching function found for: 'r101_decor_interior'." in (F/'art-native.log').read_text()
old_sha='dcab65361a6632d0fa44689926088885c8caf6ebbd16a9608eb1ba4202fd409b'
shader='frontier_r146_duel_forecourt_ground.gdshader';p=A/shader;assert sha(p)==old_sha
donor=B/'frontier_v19_timber_gate_forecourt_ground.gdshader';assert sha(donor)=='39b3c3ad798434ef6976a302261fdb4c50ade6ee8d57ad2ff923d1417433a237'
s=p.read_text();previous=s
donor_text=donor.read_text()
start='float r101_decor_cell(vec2 c){';end='vec3 photographed_meadow(vec2 p,vec3 original,float grain,vec2 surface_dx,vec2 surface_dy) {'
assert donor_text.count(start)==1 and donor_text.count(end)==1
helper=donor_text[donor_text.index(start):donor_text.index(end)]
assert helper.count('float r101_decor_interior(vec2 p,vec2 c){')==1
# Exact previous forecourt helper mathematics; namespaced symbols and
# conservative district paid-neighbour gate matches existing 2P current-cell gate.
helper=helper.replace('r101_decor_cell','r164_duel_decor_cell').replace('r101_decor_interior','r164_duel_decor_interior')
old_paid='if(realm_paid_workcourt && texelFetch(paid_court_authority,ix,0).r>.5)return 0.;'
assert helper.count(old_paid)==1
helper=helper.replace(old_paid,'if((realm_paid_workcourt || district_contact_enabled) && texelFetch(paid_court_authority,ix,0).r>.5)return 0.;')
assert s.count(end)==1 and s.count('r101_decor_interior(p,cell)')==1 and 'float r101_decor_cell' not in s and 'float r101_decor_interior' not in s
s=s.replace(end,'// R164 prior exact forecourt interior helper, namespaced to this duel shader.\n'+helper+end,1).replace('r101_decor_interior(p,cell)','r164_duel_decor_interior(p,cell)',1)
def uniforms(t):return sorted(re.findall(r'^uniform\s+[^;]+;',t,re.M))
assert uniforms(previous)==uniforms(s)
for x in ('civic_legal','atlas_radius','cell_size','paid_court_authority','timber_gate_authority','realm_paid_workcourt','district_contact_enabled'):
 assert re.search(r'^uniform\s+\w+\s+'+x+r'\b',s,re.M),x
assert s.count('float sight_at(vec2 p)')==1
assert s.count('r164_duel_decor_cell(')==4 and s.count('r164_duel_decor_interior(')==2 and 'r101_decor_interior' not in s
assert s.index('float r164_duel_decor_cell')<s.index('float r164_duel_decor_interior')<s.index(end)
(O/shader).write_text(s);new_sha=sha(O/shader)
rows={shader:{'before':old_sha,'after':new_sha}}
for n in ['frontier_r146_duel_organic_court.gd','frontier_r67_duel_product_materials.gd']:
 p=A/n;t=p.read_text();assert t.count(old_sha)==1
 (O/n).write_text(t.replace(old_sha,new_sha,1));rows[n]={'before':sha(p),'after':sha(O/n)}
fixture=A/'proof_r146_duel_native_art.gd';assert sha(fixture)=='b400ef8e6e2bc6dd3fbc52f0a9b5fbdcfa6762967f1494ff67b6692789ada02a'
text=fixture.read_text();assert text.count(old_sha)==1
text=text.replace(old_sha,new_sha,1).replace('R146_ACTUAL','R164_ACTUAL').replace('vc-r146-native-two-art-closure/1','vc-r164-native-two-art-closure/1')
new_fixture=D/'proof_r164_duel_native_art.gd';new_fixture.write_text(text)
variants={}
for label,folder in [('r157','vc-r157-all-map-native-prep'),('r162','vc-r162-all-mode-integrated-source-prep'),('r163','vc-r163-all-mode-archer-clarity-prep')]:
 v=W/folder;rec=v/('source-receipt.json' if label=='r157' else 'receipt.json');r=json.loads(rec.read_text())
 before=read(v/'expected-source-files.json',r['expected_source_sha256'])
 for n,x in rows.items():assert before[n]==x['before']
 dest=D/(label+'-corrected-source-files.json');save(dest,{**before,**{n:x['after'] for n,x in rows.items()}})
 var={'prior_recipe_sha256':sha(rec),'source_count':len(before),'source_sha256':sha(dest)}
 if label!='r157':
  full=read(v/'expected-pre-import-full-files.json',r['expected_pre_import_full_sha256']);out=D/(label+'-corrected-pre-import-full-files.json');save(out,{**full,**{n:x['after'] for n,x in rows.items()}});var.update({'full_count':len(full),'full_sha256':sha(out)})
 variants[label]=var
save(D/'receipt.json',{'schema':'vc-r164-distinct-duel-shader-helper-correction-source-only/1','prior_actual_art_hold_sha256':sha(F/'actual-art-native-receipt.json'),'prior_actual_raw_log_sha256':sha(F/'art-native.log'),'exact_prior_forecourt_helper_shader_sha256':sha(donor),'new_overlay':rows,'variants':variants,'actual_authority_uniform_set_unchanged':True,'helper_namespaced':True,'current_neighbour_paid_and_gate_exclusions_preserved':True,'future_fixture_sha256':sha(new_fixture),'actual_runtime':False,'actual_raster':False,'actual_import':False,'public':False})
print('R164',sha(D/'receipt.json'),'shader',new_sha,'fixture',sha(new_fixture),variants)
