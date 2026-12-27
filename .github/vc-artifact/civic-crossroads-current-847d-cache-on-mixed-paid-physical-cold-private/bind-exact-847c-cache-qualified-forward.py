#!/usr/bin/env python3
"""Exact private 847c source-only cache flag forward binding; no public or native pack changes."""
from pathlib import Path
import hashlib,json,sys,subprocess
H=lambda b:hashlib.sha256(b).hexdigest()
J=lambda x:(json.dumps(x,sort_keys=True,indent=2,ensure_ascii=False)+'\n').encode()
R=lambda b:{'bytes':len(b),'sha256':H(b)}
BASE='e1fb6f9e7f50e649a74c162a8a606651f567675f55e38676e5e8ab69443a39a0'
L='7ab755e58f89cc4bf1170c316275a6a7ebe2f65a5f8edd86f155d54d1a015296'
C='36d02fc7605b731dbf0782688866b4354f9976c40fbcfc1b581873757d9db7ee'
P='910c24722ce0fb20f65b5bce683b820192e600705584140d829745fae61185d8'
A='1955c18d3a210547fd53121d4e0dd00993024bb22ee31f610ed85572bdbc0d17'
def one(b,a,c):
 assert b.count(a)==1,a
 return b.replace(a,c)
def bind(x,launch,cfg,proof,union):
 assert H(J(x))==BASE and x['file_count']==len(x['files'])==847 and x['payload_bytes']==163273744 and x['private'] and not x['public'] and not x['publish'] and x['actual_native_cpu_profile_opt_in'] is True and x['actual_native_outpost_cache_opt_in'] is False
 assert H(launch)==L and H(cfg)==C and x['files']['index.pck']=={'bytes':57977876,'sha256':P} and x['actual_native_union_official_pack']==x['files']['index.pck']
 assert H(proof)==A;ar=json.loads(proof)
 assert ar['schema']=='vc-independent-actual-829-native-outpost-cache-cold-union-signed-browser-pair-R2/1' and ar['actual_artifact']==17949413513 and ar['actual_pair_receipt']['sha256']=='ae230b22fe3bdac484e1563b286131a0b447e9f9162fa557710f67d72c632d6d' and ar['actual_same_pck_only_cache_flag'] and ar['actual_native_outpost_buffer_readback_removed_measured_windows'] and ar['actual_cpu_texture_readback_remains_zero'] and not ar['public']
 assert H(union)=='64dabf2620b84ee640eee2b80434f1299d14c25286a4f271a985d308022964dc'
 u=json.loads(union);assert u['actual_pck']['sha256']==P and u['actual_prior_five_pck']==ar['actual_pair']['actualSameOfficialPck'] and u['actual_native_compiled'] and u['actual_uid_raw_exact'] and u['actual_all_scene_raw_exact'] and u['actual_all_notice_raw_exact'] and not u['actual_browser']
 # Keep the exact measured 847c Armour source binding intact.
 assert launch.count(b'q.json.actual_official_pck_sha256!=="2fee788374a64005e16b589211739e09e9aac519665c14294bc29ae3c6df25f8"||union.json.actual_native_compiled_armour.sha256!=="8e44e21754afeaa9e0d5389245ef3ad7db11d30a317bec11f808b1831ccc2757"||union.json.actual_native_compiled_armour.independent_sha256!=="992bfe6f20575dbd5158976e77a46fd706d56257ee53bcba9d75f54ba96f125b"')==1
 assert cfg.count(b'"private_actual_outpost_stock_opt_in":true')==1 and cfg.count(b'"private_actual_native_cpu_terrain_backing_opt_in":true')==1
 old_launch=launch;old_cfg=cfg
 launch=one(launch,b'if(cfg.private_actual_native_cpu_terrain_backing_opt_in===true){',b'if(cfg.private_actual_native_outpost_support_cpu_cache_opt_in===true&&cfg.private_actual_native_cpu_terrain_backing_opt_in!==true)throw Error("HOLD exact current cache requires CPU native backing");\nif(cfg.private_actual_native_cpu_terrain_backing_opt_in===true){')
 launch=one(launch,b'cfg.private_actual_native_outpost_support_cpu_cache_opt_in!==false)throw Error("HOLD exact current private CPU native backing without cache");',b'cfg.private_actual_native_outpost_support_cpu_cache_opt_in!==true||cfg.private_actual_outpost_stock_opt_in!==true)throw Error("HOLD exact current private CPU native backing and outpost support cache");')
 launch=one(launch,b' Object.defineProperty(host,"exact_cpu_terrain_backing_profile",{value:"vc-current-native-cpu-terrain-backing/1",writable:false,configurable:false});',b' Object.defineProperty(host,"exact_cpu_terrain_backing_profile",{value:"vc-current-native-cpu-terrain-backing/1",writable:false,configurable:false});\n Object.defineProperty(host,"outpost_support_cpu_geometry_cache",{value:"vc-current-native-outpost-support-cpu-cache/1",writable:false,configurable:false});')
 cfg=one(cfg,b'"private_actual_native_outpost_support_cpu_cache_opt_in":false',b'"private_actual_native_outpost_support_cpu_cache_opt_in":true')
 assert launch.count(b'Object.defineProperty(host,"outpost_support_cpu_geometry_cache"')==1 and cfg.count(b'"private_actual_native_outpost_support_cpu_cache_opt_in":true')==1
 before=dict(x['files'])
 for n,b,prior in [('vc-launch.js',launch,old_launch),('vc-static-config.js',cfg,old_cfg)]:
  assert before[n]==x['actual_native_union_changes'][n]['candidate']==R(prior)
  x['files'][n]=R(b);x['actual_native_union_changes'][n]['candidate']=R(b)
 x['payload_bytes']=sum(v['bytes'] for v in x['files'].values())
 assert {k for k in before if x['files'][k]!=before[k]}=={'vc-launch.js','vc-static-config.js'}
 x['actual_native_outpost_cache_opt_in']=True
 x['actual_native_outpost_cache_qualified_prior_same_pck_browser_scope']={'native_pck_sha256':ar['actual_pair']['actualSameOfficialPck']['sha256'],'artifact':ar['actual_artifact'],'receipt_sha256':ar['actual_pair_receipt']['sha256'],'independent_audit_sha256':A,'actual_cache_readback_removal_measured':True,'actual_integrated_910c_browser_pending':True}
 x['actual_prior_cache_off_847c_manifest_sha256']=BASE
 x['actual_native_outpost_cache_integrated_browser_pending']=True
 return x,launch,cfg
if __name__=='__main__':
 root=Path(sys.argv[1]);proof=Path(sys.argv[2]);out=Path(sys.argv[3]);assert not out.exists()
 raw=(root/'manifest.json').read_bytes();assert H(raw)==BASE
 x=json.loads(raw);p=root/'package';assert {n.relative_to(p).as_posix() for n in p.rglob('*') if n.is_file()}==set(x['files'])
 for n,r in x['files'].items():assert R((p/n).read_bytes())==r,n
 x,l,c=bind(x,(p/'vc-launch.js').read_bytes(),(p/'vc-static-config.js').read_bytes(),proof.read_bytes(),(p/'assets/current-mounted-native/ACTUAL-COMPILED-UNION-PROOF.json').read_bytes())
 for b in [l,c]:assert subprocess.run(['node','--input-type=module','--check'],input=b,capture_output=True).returncode==0
 out.mkdir()
 for n,b in [('vc-launch.js',l),('vc-static-config.js',c),('manifest.json',J(x))]:
  (out/n).write_bytes(b);print(n,R(b))
 print('prospective 847c cache on',x['file_count'],x['payload_bytes'],'actual browser pending')
