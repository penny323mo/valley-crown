from pathlib import Path
import hashlib,json,zipfile,io,sys,subprocess
H=lambda b:hashlib.sha256(b).hexdigest();R=lambda b:{'bytes':len(b),'sha256':H(b)};J=lambda x:(json.dumps(x,sort_keys=True,indent=2,ensure_ascii=False)+'\n').encode()
BASE='8bf4bef094f5edae6df154e721d6c6d39fe5e42a0f016f10c95bc3ba7e933c04';OLD='910c24722ce0fb20f65b5bce683b820192e600705584140d829745fae61185d8';NEW='0616db4e0882823b6ba0ee48b5330f28af03edc60d1f8c1f2cf00d5dfdc5c344';PIN='2fafe2f89520668123752df6a968ca62f43d896409cbe06acbb4304a290f5709';OLDPIN='64dabf2620b84ee640eee2b80434f1299d14c25286a4f271a985d308022964dc';KEY='assets/current-mounted-native/ACTUAL-COMPILED-COUNT-UNION-PROOF.json'
def one(b,a,c):
 assert b.count(a)==1,(a,b.count(a));return b.replace(a,c)
def bind(m,launch,cfg,html,oldproof,pin,ref,proof):
 assert H(J(m))==BASE and m['file_count']==847 and m['payload_bytes']==163274158 and m['actual_native_outpost_cache_opt_in'] and m['actual_native_outpost_cache_integrated_browser_pending'] and m['private'] and not m['public'] and not m['publish']
 assert all(m['files'][n]==R(b) for n,b in [('vc-launch.js',launch),('vc-static-config.js',cfg),('index.html',html),('assets/current-mounted-native/ACTUAL-COMPILED-UNION-PROOF.json',oldproof)])
 assert H(oldproof)==OLDPIN and H(pin)==PIN;q=json.loads(pin);assert q['actual_prior_seven_proof_sha256']==OLDPIN and q['actual_prior_pck']==m['files']['index.pck'] and q['actual_prior_pck']['sha256']==OLD and q['actual_pck']['sha256']==NEW and q['actual_native_compiled_paid_2_4_6']['checks']==728 and q['actual_old4_cold_canonical_packet_exact'] and q['actual_native_compiled_mounted']['actual_exact_JS_source_wire_validator_pass'] and not q['actual_browser'] and not q['public']
 assert R(ref)==q['actual_reference_zip'] and R(proof)==q['actual_proof_zip']
 with zipfile.ZipFile(io.BytesIO(ref)) as z:
  assert z.testzip() is None and R(z.read('reference/reference-audit.json'))==q['actual_reference_audit'] and R(z.read('pack-audit.json'))==q['actual_pack_audit']
  inner=z.read('reference/reference.zip');assert R(inner)==q['actual_reference_inner']
  with zipfile.ZipFile(io.BytesIO(inner)) as w:
   assert w.testzip() is None and len(w.namelist())==60;pack=w.read('index.pck');assert R(pack)==q['actual_pck'] and R(w.read('index.wasm'))==m['files']['index.wasm']
 with zipfile.ZipFile(io.BytesIO(proof)) as z:
  assert z.testzip() is None;ex=[n for n in z.namelist() if n.endswith('.exit')];assert len(ex)==306 and all(z.read(n)==b'0\n' for n in ex)
  for key,path in [('actual_native_compiled_mounted','mounted-compiled/actual/receipt.json'),('actual_native_compiled_armour','armour-compiled/actual/receipt.json'),('actual_native_compiled_cold4','actual-cold-gate-compiled/cold/receipt.json'),('actual_native_compiled_cold2','actual-count-cold-gate-compiled/cold2/receipt.json'),('actual_native_compiled_new2','actual-count-cold-gate-compiled/new2/receipt.json'),('actual_native_compiled_new4','actual-count-cold-gate-compiled/new4/receipt.json'),('actual_native_compiled_new6','actual-count-cold-gate-compiled/new6/receipt.json')]:
   b=z.read(path);assert R(b)=={k:q[key][k] for k in ['bytes','sha256']} and json.loads(b)['checks']==q[key]['checks'] and not json.loads(b)['failures']
  assert H(z.read('paid-native-replay/actual-compiled-audit.json'))==q['actual_native_compiled_paid_2_4_6']['audit_sha256']
 assert launch.count(OLD.encode())==5
 newlaunch=launch.replace(OLD.encode(),NEW.encode())
 # Historic 847c/847d old armour+mounted asset proof retains exact prior pin, not re-stamped.
 newlaunch=one(newlaunch,b'union.json.actual_pck.sha256!==cfg.pck_sha256',b'union.json.actual_pck.sha256!=="'+OLD.encode()+b'"')
 anchor=b' const q=await exactJSON("current-armour/ACTUAL-NATIVE-AND-DETACHED-PROOF.json");'
 newgate=b''' const countUnion=await exactJSON("current-mounted-native/ACTUAL-COMPILED-COUNT-UNION-PROOF.json");
 if(countUnion.sha256!=="'''+PIN.encode()+b'''"||countUnion.json.actual_pck.sha256!==cfg.pck_sha256||countUnion.json.actual_prior_pck.sha256!==union.json.actual_pck.sha256||countUnion.json.actual_prior_seven_proof_sha256!==union.sha256||countUnion.json.actual_binary_exact_other_entries!==1759||countUnion.json.actual_uid_count!==849||countUnion.json.actual_scene_count!==46||countUnion.json.actual_notice_count!==22||!countUnion.json.actual_uid_raw_exact||!countUnion.json.actual_all_scene_raw_exact||!countUnion.json.actual_all_notice_raw_exact||countUnion.json.actual_native_compiled_paid_2_4_6.checks!==728||countUnion.json.actual_native_compiled_mounted.checks!==73||!countUnion.json.actual_native_compiled_mounted.actual_exact_JS_source_wire_validator_pass||countUnion.json.actual_native_compiled_armour.checks!==65||countUnion.json.actual_native_compiled_cold4.checks!==27||!countUnion.json.actual_old4_cold_canonical_packet_exact||countUnion.json.public!==false||countUnion.json.actual_browser!==false)throw Error("HOLD exact compiled count native union, historical 847d asset proofs preserved");
'''
 newlaunch=one(newlaunch,anchor,newgate+anchor)
 assert newlaunch.count(NEW.encode())==5 and newlaunch.count(OLD.encode())==1 and b'qualifiedTimber4Only:true' in newlaunch
 newhtml=one(html,b'"index.pck":57977876',b'"index.pck":57980276')
 prefix='(()=>{const q=';txt=cfg.decode();assert txt.startswith(prefix);c,i=json.JSONDecoder().raw_decode(txt[len(prefix):]);tail=txt[len(prefix)+i:];assert json.dumps(c,separators=(',',':'),ensure_ascii=False)==txt[len(prefix):len(prefix)+i] and c['pck_sha256']==OLD and c['private_actual_native_outpost_support_cpu_cache_opt_in'] is True
 c['pck_sha256']=NEW;c['assets'][KEY.removeprefix('assets/')]=R(pin)
 newcfg=(prefix+json.dumps(c,separators=(',',':'),ensure_ascii=False)+tail).encode()
 changes={'index.pck':pack,'index.html':newhtml,'vc-launch.js':newlaunch,'vc-static-config.js':newcfg,KEY:pin}
 prior=dict(m['files']);m['actual_prior_847d_cache_on_manifest_sha256']=BASE;m['actual_prior_seven_native_union_official_pack']=m['actual_native_union_official_pack'];m['actual_prior_seven_native_union_proof_sha256']=m['actual_native_union_independent_pin_sha256'];m['actual_native_union_official_pack']=q['actual_pck'];m['actual_native_union_independent_pin_sha256']=PIN
 m['actual_native_count_paid_cold_union_compiled']=True;m['actual_native_count_2_6_browser_routes_not_enabled_in_this_4p_product']=True;m['actual_new_native_union_4p_live_browser_pending']=True
 for n,b in changes.items():
  m['files'][n]=R(b)
  if n in prior:m['actual_native_union_changes'][n]['candidate']=R(b)
  else:m['actual_native_union_additions'][n]=R(b)
 assert set(m['files'])-set(prior)=={KEY} and {k for k in prior if m['files'][k]!=prior[k]}=={'index.pck','index.html','vc-launch.js','vc-static-config.js'}
 m['file_count']=len(m['files']);m['payload_bytes']=sum(r['bytes'] for r in m['files'].values());assert m['file_count']==848
 return m,changes
if __name__=='__main__':
 root,pin,ref,proof,out=map(Path,sys.argv[1:]);assert not out.exists();m=json.loads((root/'manifest.json').read_bytes());p=root/'package';assert {k.relative_to(p).as_posix() for k in p.rglob('*') if k.is_file()}==set(m['files'])
 for n,r in m['files'].items():assert R((p/n).read_bytes())==r,n
 m,changes=bind(m,(p/'vc-launch.js').read_bytes(),(p/'vc-static-config.js').read_bytes(),(p/'index.html').read_bytes(),(p/'assets/current-mounted-native/ACTUAL-COMPILED-UNION-PROOF.json').read_bytes(),pin.read_bytes(),ref.read_bytes(),proof.read_bytes())
 for n in ['vc-launch.js','vc-static-config.js']:assert subprocess.run(['node','--input-type=module','--check'],input=changes[n],capture_output=True).returncode==0
 out.mkdir()
 for n,b in changes.items():q=out/n;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(b)
 (out/'manifest.json').write_bytes(J(m));print(H(J(m)),m['file_count'],m['payload_bytes'])
