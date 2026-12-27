#!/usr/bin/env python3
"""Source-only exact 842 -> 847b runtime delta. New official PCK fetched independently, never embedded."""
from pathlib import Path,PurePosixPath
import base64,hashlib,json,sys,os,zipfile,io,stat
H=lambda b:hashlib.sha256(b).hexdigest();R=lambda b:{'bytes':len(b),'sha256':H(b)}
BASE='b0e1a3f7e03548c8e6601094220b850c490cd0ae2b20a2943f8ec02f0735bd2d'
FINAL='055bbd666824b14afa93ec560bf26857ebfcd887bf81e2f70db9902d242e843d'
OLD={'bytes':57966004,'sha256':'b1ce164dbc5a5e663c3208198994bd54cac12729c57f7a1ba281dc2e7e776db0'}
NEW={'bytes':57977876,'sha256':'910c24722ce0fb20f65b5bce683b820192e600705584140d829745fae61185d8'}
CHANGED={'assets/verified-assets.json','index.html','index.pck','runtime/current-public-safe-mounted-role.mjs','runtime/dynamic-battle-scene.mjs','runtime/hosted-integrate.mjs','vc-launch.js','vc-static-config.js'}
ADDED={'assets/current-armour/ACTUAL-NATIVE-AND-DETACHED-PROOF.json','assets/current-mounted-native/ACTUAL-COMPILED-UNION-PROOF.json','runtime/current-live-armour-authority.mjs','runtime/current-mounted-arm-source-authority.mjs','runtime/current-mounted-native-arm-retarget.mjs'}
def valid(n):
 q=PurePosixPath(n);return n==q.as_posix() and not q.is_absolute() and '..' not in q.parts and '\\' not in n and ':' not in n and bool(q.name)
def inventory(p):
 assert p.is_dir() and not p.is_symlink() and not any(x.is_symlink()for x in p.rglob('*'))
 return {x.relative_to(p).as_posix():R(x.read_bytes())for x in p.rglob('*')if x.is_file()}
def manifest(b,base):
 x=json.loads(b);assert H(b)==(BASE if base else FINAL) and x['private'] and not x['public'] and not x['publish'] and x['file_count']==(842 if base else 847) and len(x['files'])==x['file_count'] and sum(r['bytes']for r in x['files'].values())==x['payload_bytes'] and all(valid(n)for n in x['files']) and len({n.casefold()for n in x['files']})==len(x['files']) and x['files']['index.pck']==(OLD if base else NEW)
 if not base:assert x['payload_bytes']==163273444 and x['actual_native_exact_clip_no_local_frame_time_advance_source_only'] and x['actual_native_cpu_profile_opt_in'] and x['actual_native_outpost_cache_opt_in'] is False
 return x
def delta(old,new):
 a,b=old['files'],new['files'];assert set(a)<=set(b)
 assert {n for n in a if a[n]!=b[n]}==CHANGED and set(b)-set(a)==ADDED
 return (CHANGED|ADDED)-{'index.pck'}
def pack(ref):
 b=ref.read_bytes();assert R(b)=={'bytes':67497681,'sha256':'7627084e45c3d061b6596558c2853cdbe268e3e6a2f0a489caf98a099c15eb2f'}
 with zipfile.ZipFile(io.BytesIO(b))as z:
  assert z.testzip()is None and sorted(z.namelist())==['cache-application.json','pack-audit.json','reference/reference-audit.json','reference/reference.zip']
  a=z.read('reference/reference-audit.json');assert R(a)=={'bytes':385214,'sha256':'84a3db86118a245d99597cdfd14688a8f453d0c27e0c9620e9e624ed93f70c67'};q=json.loads(a);assert q['pack']==NEW and q['exact_other_old_entries']==1759 and q['change'+'d_old_non_scene']==['frontier_team_match.gdc','frontier_v21_crossroads_webgpu_bridge.gdc'] and not q['publish']
  i=z.read('reference/reference.zip');assert R(i)=={'bytes':66762077,'sha256':'aff8292e70aeaf9e29ad96921bc5067e927721d9b02ebfb3ee92fdd91a7354c7'}
 with zipfile.ZipFile(io.BytesIO(i))as z:
  assert z.testzip()is None and len(z.namelist())==60;b=z.read('index.pck')
 assert R(b)==NEW;return b
def encode(bp,bm,fp,fm,out):
 b=bm.read_bytes();f=fm.read_bytes();old=manifest(b,True);new=manifest(f,False);assert inventory(bp)==old['files'] and inventory(fp)==new['files'];files=delta(old,new)
 q=io.BytesIO()
 with zipfile.ZipFile(q,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9)as z:
  for n,data in [('manifest.json',f)]+[(n,(fp/n).read_bytes())for n in sorted(files)]:
   i=zipfile.ZipInfo(n,date_time=(1980,1,1,0,0,0));i.create_system=3;i.external_attr=(stat.S_IFREG|0o644)<<16;i.compress_type=zipfile.ZIP_DEFLATED;z.writestr(i,data,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
 raw=q.getvalue();s=base64.b64encode(raw);assert not out.exists();out.mkdir()
 chunks={}
 for j,i in enumerate(range(0,len(s),48000)):
  n=f'overlay-{j:03d}.b64';b=s[i:i+48000]+b'\n';(out/n).write_bytes(b);chunks[n]=R(b)
 rec={'schema':'vc-current-842-to-847b-source-only-union-overlay/1','private':True,'public':False,'publish':False,'base_manifest_sha256':BASE,'final_manifest_sha256':FINAL,'actual_native_pck_from_separate_exact_reference':NEW,'actual_native_reference_artifact':17948842696,'final_file_count':847,'final_payload_bytes':163273444,'actual_overlay_raw':R(raw),'chunks':chunks,'changed':sorted(CHANGED),'added':sorted(ADDED),'actual_pck_not_transferred':True}
 (out/'overlay-transport.json').write_bytes((json.dumps(rec,sort_keys=True,indent=2)+'\n').encode());print(json.dumps(rec,sort_keys=True))
def apply(bp,bm,transport,t_sha,ref,out):
 old=manifest(bm.read_bytes(),True);assert inventory(bp)==old['files'];r=(transport/'overlay-transport.json').read_bytes();assert H(r)==t_sha;t=json.loads(r);assert t['schema']=='vc-current-842-to-847b-source-only-union-overlay/1' and t['private'] and not t['public'] and not t['publish'] and t['base_manifest_sha256']==BASE and t['final_manifest_sha256']==FINAL and t['actual_native_pck_from_separate_exact_reference']==NEW and t['actual_pck_not_transferred'] and not out.exists()
 parts=[]
 for n,v in sorted(t['chunks'].items()):
  b=(transport/n).read_bytes();assert R(b)==v and b.endswith(b'\n');parts.append(b[:-1])
 raw=base64.b64decode(b''.join(parts),validate=True);assert R(raw)==t['actual_overlay_raw'];pck=pack(ref)
 with zipfile.ZipFile(io.BytesIO(raw))as z:
  assert z.testzip()is None and len(z.namelist())==len(set(z.namelist()));f=z.read('manifest.json');new=manifest(f,False);files=delta(old,new);assert set(z.namelist())=={'manifest.json'}|files and sorted(CHANGED)==t['changed'] and sorted(ADDED)==t['added']
  out.mkdir();pkg=out/'package';pkg.mkdir()
  for n in sorted(new['files']):
   p=pkg/n;p.parent.mkdir(parents=True,exist_ok=True)
   if n=='index.pck':p.write_bytes(pck)
   elif n in files:b=z.read(n);assert R(b)==new['files'][n];p.write_bytes(b)
   else:os.link(bp/n,p)
  assert inventory(pkg)==new['files'];(out/'manifest.json').write_bytes(f);print('Exact 847b static private reconstructed, actual official PCK separate, no binary retransfer',H(f),847,163273444)
if __name__=='__main__':
 if sys.argv[1]=='encode':encode(*(Path(x)for x in sys.argv[2:]))
 elif sys.argv[1]=='apply':apply(Path(sys.argv[2]),Path(sys.argv[3]),Path(sys.argv[4]),sys.argv[5],Path(sys.argv[6]),Path(sys.argv[7]))
 else:raise SystemExit('encode/apply')
