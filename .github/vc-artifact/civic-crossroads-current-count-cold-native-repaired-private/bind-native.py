from pathlib import Path
import hashlib,json,zipfile,io,sys
H=lambda b:hashlib.sha256(b).hexdigest()
pin={'artifact':17950471625,'run':52045491813,'bytes':67480212,'sha256':'78beb0191d1715890dbdd0ac26d5ebbe7a1d9bcd43179c73ade647d8ab868d91','inner':'00b8b34faac8f0280eb79dcc10437209d828abf9a52063dea30f997665c7d109','audit':'b11e14f79251bba2e230f01e523621dfbd60ba20e257285ecd07797f90a12359','pck':'92f4d4a2b8c5ef6cd8fb2559630334a53bc88c682166fb94e57e4dde59ef6d2e'}
def derive(d,a,write):
 root=d/'package';m=d/'manifest.json'
 assert H(a.read_bytes())==pin['sha256'] and a.stat().st_size==pin['bytes']
 with zipfile.ZipFile(a) as z:
  assert z.testzip() is None;rr=z.read('reference/reference.zip');assert H(rr)==pin['inner']
  b=z.read('reference/reference-audit.json');assert H(b)==pin['audit'];q=json.loads(b)
  assert q['entry_count']==1761 and q['exact_other_old_entries']==1759 and q['uid_count']==849 and q['scene_count']==46 and q['all_22_notice_bytes_unchanged'] and not q['publish']
  with zipfile.ZipFile(io.BytesIO(rr)) as w:
   assert w.testzip() is None;pck=w.read('index.pck');assert H(pck)==pin['pck'] and len(pck)==57962196
 assert H(m.read_bytes())=='37cc42e943a7936cdb831d1864f284ac5974ec54b12ef7eda6063401cba725b1'
 x=json.loads(m.read_bytes());assert x['file_count']==844 and set(x['files'])=={p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file()}
 for n,r in x['files'].items():
  b=(root/n).read_bytes();assert len(b)==r['bytes'] and H(b)==r['sha256'],n
 new={'index.pck':pck}
 for n,pre,post in [('index.html',b'"index.pck":57960340',b'"index.pck":57962196'),('vc-static-config.js',x['files']['index.pck']['sha256'].encode(),pin['pck'].encode())]:
  b=(root/n).read_bytes();assert b.count(pre)==1;new[n]=b.replace(pre,post)
 for n,b in new.items():
  if write:(root/n).write_bytes(b)
  x['payload_bytes']+=len(b)-x['files'][n]['bytes'];x['files'][n]={'bytes':len(b),'sha256':H(b)}
 x['prior_count_cold_native_manifest']=H(m.read_bytes());x['pck']=x['files']['index.pck'];x['count_cold_native_official_pin']=pin
 b=(json.dumps(x,sort_keys=True,indent=2)+'\n').encode()
 if write:m.write_bytes(b)
 return b
if __name__=='__main__':print(H(derive(Path(sys.argv[1]),Path(sys.argv[2]),True)))
