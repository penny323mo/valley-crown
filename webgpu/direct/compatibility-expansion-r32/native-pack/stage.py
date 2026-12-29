from pathlib import Path
import json,subprocess,hashlib,base64,zipfile,os
D=Path('/tmp/vc-r32-work/pack'); R=Path('/tmp/vc-r32-repo'); P=D/'project'; H=lambda b:hashlib.sha256(b).hexdigest(); row=lambda b:{'bytes':len(b),'sha256':H(b)}; canon=lambda x:json.dumps(x,sort_keys=True,separators=(',',':')).encode(); git=lambda *a:subprocess.check_output(['git','-C',str(R),*a]); old='81e7595d70ea7cceb614c85f2fb94f62af877574'
assert git('rev-parse',old+'^{tree}').strip().decode()=='2e2eb403d8d4384622a8deeea2aef27bd009d8ff'
assert git('rev-parse',old+':rebuild').strip().decode()=='24bac8b2361f00cadcc6d2d741be913045ccd254'
pre='4213b789f6cb2ca35733846b159a060d28da0bf5:.github/vc-artifact/current-native-typed-stance-nine-source-official-private/'
m=json.loads(git('show',pre+'candidate-source-manifest.json'));delta=json.loads(git('show',pre+'source-delta.json'))
assert H(canon(m))==delta['source_manifest_sha256']=='7e657fa39db24d707cdda2544da4337b1f4db0e9d7cd13fbc554fb098fd36614'
for k,v in delta['replaced_sources'].items():assert m[k]==v['candidate'];m[k]=v['prior']
for k,v in delta['added_sources'].items(): assert m.pop(k)==v
assert len(m)==1768 and H(canon(m))=='2ef4e5a0ec97c5e1bc5930ce63edcdc27c0c1bec4e0fa55f7cf6269beebb5260'
(D/'exact-base-manifest.json').write_bytes(canon(m))
with zipfile.ZipFile(D/'donor.zip') as z:
 a=z.read('reference/reference-audit.json');assert H(a)=='d24bd2477aff4bff524bef8b4f01fa1f1389a09b3bf40fef8bd0827f156e2926'; audit=json.loads(a)
 ov=audit['source_overlay_binding']['overlay_rows'];assert len(ov)==21
assert audit['source_manifest_sha256']==H(canon(m)); objs={}
for line in git('ls-tree','-r','-z',old+':rebuild').split(b'\0'):
 if line:
  v,k=line.split(b'\t');objs[k.decode()]=v.decode().split()
want={}
for k,v in m.items():
 if k in ov:
  x=ov[k];assert x['new_sha256']==v['sha256'];want[k]=x['new_git_blob']
  if x['kind']=='replace':assert objs[k][2]==x['old_git_blob']
  else:assert x['kind']=='add' and k not in objs
 else:
  mode,t,oid=objs[k];assert mode=='100644' and t=='blob';want[k]=oid
# Fetch precise missing source objects in one read-only remote transfer.
known={r.split()[0] for r in git('cat-file','--batch-all-objects','--batch-check=%(objectname)').decode().splitlines() if r}
missing=sorted(set(want.values())-known)
print('source objects',len(set(want.values())),'missing',len(missing),flush=True)
if missing:
 subprocess.run(['git','-C',str(R),'-c','fetch.negotiationAlgorithm=noop','-c','gc.auto=0','fetch','--no-tags','--no-write-fetch-head','--recurse-submodules=no','--filter=blob:none','--stdin','origin'],input=('\n'.join(missing)+'\n').encode(),check=True)
assert not P.exists();P.mkdir()
p=subprocess.Popen(['git','-C',str(R),'cat-file','--batch'],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
for k,oid in sorted(want.items()):
 p.stdin.write((oid+'\n').encode());p.stdin.flush(); line=p.stdout.readline().decode().split();assert line[:2]==[oid,'blob'],(k,line);n=int(line[2]);b=p.stdout.read(n);assert p.stdout.read(1)==b'\n' and row(b)==m[k],k
 f=P/k;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(b)
p.stdin.close();assert p.wait()==0
r29=R/'webgpu/direct/compatibility-expansion-r29';recovery=json.loads((r29/'native-current-recovery-evidence.json').read_bytes())
patch=base64.b64decode((r29/'r29-native-recovery-current-nine.patch.b64').read_bytes());subprocess.run(['patch','--batch','--fuzz=0','-p1','-d',str(P)],input=patch,check=True)
for k,v in recovery['changed_only'].items():assert m[k]==v['base'];assert row((P/k).read_bytes())==v['candidate'];m[k]=v['candidate']
a={x.relative_to(P).as_posix():row(x.read_bytes()) for x in P.rglob('*') if x.is_file()}
assert len(a)==1768 and a==m and H(canon(a))==recovery['candidate_source_manifest_sha256']=='1b024fdee80f0c8b02f6cbdae8140f218b031750c535118f44af178b315d824e'
(D/'r30-source-manifest.json').write_bytes(canon(a));print('Exact R30 source stage PASS',len(a),H(canon(a)),sum(x['bytes'] for x in a.values()),flush=True)
