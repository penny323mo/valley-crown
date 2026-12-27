from pathlib import Path
import hashlib,json,sys,shutil
H=lambda b:hashlib.sha256(b).hexdigest()
base,bmf,pck,priorref,newref,officialpin,out=map(Path,sys.argv[1:8]);pin_sha=sys.argv[8]
B="a499b4d9635d024799834819f1bb96b9812bda3f2d3f0b0f2ef2b1341fc41347";P="391e98def1b00b24b50e896b5ded461d1e1a13d81460683f1869fe6739c2d4b0";PR="fc2e6f418376b698fb4f47135c246adf94ec4d35ed959a6066e078be49a3c1b8"
expected={'frontier_v22_current_terrain_authority.gdc','frontier_v15_civic_crossroads_product_district_contact.gdc','frontier_v26_current_outpost_stock_presentation.gdc','frontier_v21_crossroads_webgpu_bridge.gdc'}
def row(b):return {'bytes':len(b),'sha256':H(b)}
def check(root,files):
 assert {p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file()}==set(files)
 for n,x in files.items():assert row((root/n).read_bytes())==x,n
def rep(s,a,b):
 assert s.count(a)==1,(a,s.count(a));return s.replace(a,b)
raw=bmf.read_bytes();assert H(raw)==B;m=json.loads(raw);assert m['file_count']==829 and len(m['files'])==829 and m['files']['index.pck']['sha256']==P and not m['public'] and not m['publish']
assert H(priorref.read_bytes())==PR
old=json.loads(priorref.read_bytes());nr=newref.read_bytes();new=json.loads(nr)
assert H(officialpin.read_bytes())==pin_sha # independently verified actual native official pin is a required external input
assert old['entry_count']==new['entry_count']==1761 and old['uid_count']==new['uid_count']==849 and len(old['entries'])==len(new['entries'])==1761 and set(old['entries'])==set(new['entries'])
assert {n for n in old['entries'] if old['entries'][n]!=new['entries'][n]}==expected
assert not new['publish'] and not new['release_ready'] and new['pack']==row(pck.read_bytes()) and new['pack']['sha256']!=P
assert new['all_prior_46_scene_raw_exact'] and new['all_22_notice_bytes_unchanged']
check(base,m['files']);assert not out.exists();shutil.copytree(base,out/'package')
f=dict(m['files']);changes={}
def write(n,z):
 changes[n]={'preimage':f[n]['sha256'],**row(z)};f[n]=row(z);(out/'package'/n).write_bytes(z)
write('index.pck',pck.read_bytes())
html=(base/'index.html').read_bytes().decode('utf-8');write('index.html',rep(html,'"index.pck":57964884','"index.pck":'+str(new['pack']['bytes'])).encode())
cfg=(base/'vc-static-config.js').read_bytes().decode('utf-8');write('vc-static-config.js',rep(cfg,'"pck_sha256":"'+P+'"','"pck_sha256":"'+new['pack']['sha256']+'"').encode())
launch=(base/'vc-launch.js').read_bytes().decode('utf-8');assert H(launch.encode())=='a986fd739a12217594ff7e3f126d1d01e1a05aa1bf085fac184ef010c7fd819e'
needle='const drawLease=createNativeDrawLease(host);host.native_draw_profile="";'
write('vc-launch.js',rep(launch,needle,'Object.defineProperty(host,"native_readback_diagnostic_profile",{value:"vc-native-readback-call-counts/1",writable:false,configurable:false});\n'+needle).encode())
assert set(f)==set(m['files']) and sum(f[k]!=m['files'][k] for k in f)==4
m.update(schema='vc-private-829-native-readback-observer-profile/1',files=f,payload_bytes=sum(x['bytes'] for x in f.values()),actual_prior_stage_profile_manifest_sha256=B,actual_native_readback_observer_official_pack=new['pack'],actual_native_readback_observer_actual_reference_audit_sha256=H(nr),actual_native_readback_observer_actual_independent_official_pin_sha256=pin_sha,actual_native_readback_observer_changes=changes,actual_diagnostic_observer_only=True,actual_native_readback_integrated_browser_pending=True,public=False,publish=False)
check(out/'package',f);result=(json.dumps(m,sort_keys=True,indent=2,ensure_ascii=False)+'\n').encode('utf8');(out/'manifest.json').write_bytes(result);print(json.dumps({'manifest_sha256':H(result),'changes':changes,'file_count':829},sort_keys=True))
