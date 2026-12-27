from pathlib import Path
import hashlib,json,sys,shutil
H=lambda b:hashlib.sha256(b).hexdigest()
base,bmf,pck,priorref,newref,officialpin,out=map(Path,sys.argv[1:8]);pin_sha=sys.argv[8]
B="a499b4d9635d024799834819f1bb96b9812bda3f2d3f0b0f2ef2b1341fc41347";P="391e98def1b00b24b50e896b5ded461d1e1a13d81460683f1869fe6739c2d4b0";PR="fc2e6f418376b698fb4f47135c246adf94ec4d35ed959a6066e078be49a3c1b8"
expected={'frontier_spacious_civic_atlas.gdc','frontier_v22_current_terrain_authority.gdc','frontier_v21_crossroads_webgpu_bridge.gdc'}
def row(b):return {'bytes':len(b),'sha256':H(b)}
def check(root,files):
 assert {p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file()}==set(files)
 for n,x in files.items():assert row((root/n).read_bytes())==x,n
def rep(s,a,b):
 assert s.count(a)==1,(a,s.count(a));return s.replace(a,b)
raw=bmf.read_bytes();assert H(raw)==B;m=json.loads(raw);assert m['file_count']==len(m['files'])==829 and m['files']['index.pck']['sha256']==P and not m['public'] and not m['publish']
assert H(priorref.read_bytes())==PR
old=json.loads(priorref.read_bytes());nr=newref.read_bytes();new=json.loads(nr)
assert H(officialpin.read_bytes())==pin_sha
ip=json.loads(officialpin.read_bytes());assert ip['schema']=='vc-private-current-native-cpu-backing-official-actual/1' and ip['actual_native_compiled'] and not ip['public'] and not ip['actual_browser']
assert old['entry_count']==new['entry_count']==1761 and old['uid_count']==new['uid_count']==849 and len(old['entries'])==len(new['entries'])==1761 and set(old['entries'])==set(new['entries'])
assert {n for n in old['entries'] if old['entries'][n]!=new['entries'][n]}==expected
assert not new['publish'] and not new['release_ready'] and new['pack']==row(pck.read_bytes())==ip['pack'] and new['pack']['sha256']!=P
assert new['all_prior_46_scene_raw_exact'] and new['all_22_notice_bytes_unchanged'] and new['actual_native_direct_cpu_backing_4p_scope_qualified'] and new['actual_native_direct_cpu_paid_scope_sha256']=='8bd6d4c623210caa8c8bfd71d8428f8b717f77a1b38745f2a025388fe74da591' and new['actual_native_direct_cpu_apron_scope_sha256']=='1880df0cb08f34cf7b19cce7aadf84409327dd24245bc66bb08751d6ccdb86aa'
check(base,m['files']);assert not out.exists()
html=(base/'index.html').read_bytes().decode('utf-8')
cfg=(base/'vc-static-config.js').read_bytes().decode('utf-8')
launch=(base/'vc-launch.js').read_bytes().decode('utf-8');assert H(launch.encode())=='a986fd739a12217594ff7e3f126d1d01e1a05aa1bf085fac184ef010c7fd819e'
common={'index.pck':pck.read_bytes(),'index.html':rep(html,'"index.pck":57964884','"index.pck":'+str(new['pack']['bytes'])).encode(),'vc-static-config.js':rep(cfg,'"pck_sha256":"'+P+'"','"pck_sha256":"'+new['pack']['sha256']+'"').encode()}
needle='const drawLease=createNativeDrawLease(host);host.native_draw_profile="";'
candidate=rep(launch,needle,'Object.defineProperty(host,"exact_cpu_terrain_backing_profile",{value:"vc-current-native-cpu-terrain-backing/1",writable:false,configurable:false});\n'+needle).encode()
manifests={}
for arm in ['baseline','candidate']:
 dst=out/arm;shutil.copytree(base,dst/'package')
 f=dict(m['files']);changes={};writes=dict(common)
 if arm=='candidate':writes['vc-launch.js']=candidate
 for n,z in writes.items():changes[n]={'preimage':f[n]['sha256'],**row(z)};f[n]=row(z);(dst/'package'/n).write_bytes(z)
 assert set(f)==set(m['files']) and sum(f[k]!=m['files'][k] for k in f)==(3 if arm=='baseline' else 4)
 t=m|dict(schema='vc-private-829-native-cpu-backing-same-pack-profile-pair/1',files=f,payload_bytes=sum(x['bytes'] for x in f.values()),actual_prior_stage_profile_manifest_sha256=B,actual_native_cpu_backing_official_pack=new['pack'],actual_native_cpu_backing_actual_independent_official_pin_sha256=pin_sha,actual_native_cpu_backing_actual_reference_audit_sha256=H(nr),actual_native_cpu_backing_arm=arm,actual_native_cpu_profile_opt_in=(arm=='candidate'),actual_native_cpu_backing_changes=changes,actual_native_cpu_backing_browser_pending=True,public=False,publish=False)
 check(dst/'package',f);rb=(json.dumps(t,sort_keys=True,indent=2,ensure_ascii=False)+'\n').encode();(dst/'manifest.json').write_bytes(rb);manifests[arm]=(t,H(rb))
a,b=manifests['baseline'][0],manifests['candidate'][0]
assert a['files']['index.pck']==b['files']['index.pck'] and {k for k in a['files'] if a['files'][k]!=b['files'][k]}=={'vc-launch.js'}
print(json.dumps({'baseline_manifest_sha256':manifests['baseline'][1],'candidate_manifest_sha256':manifests['candidate'][1],'same_native_pck':new['pack'],'actual_only_arm_file_change':'vc-launch.js'},sort_keys=True))
