"""Exact native source GLB embedded JPEG image byte extraction; no new assets."""
import json,hashlib,struct,sys,subprocess,base64,os
from pathlib import Path
D=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
G=lambda b:hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def get(sha,bytes_,digest):
 q=json.loads(subprocess.check_output(['gh','api','repos/penny323mo/valley-crown/git/blobs/'+sha]))
 assert q['sha']==sha and q['encoding']=='base64';b=base64.b64decode(q['content'])
 assert len(b)==bytes_ and H(b)==digest and G(b)==sha;return b
def extract(b):
 assert len(b)==1446116 and H(b)=='f46cb7d6c031e05d42c21087cd86b08345a9a088c0161275c3aeede2720b022c' and G(b)=='6edcd4321e416494ecfe7e2fa6105b1b08f5ec2a'
 magic,version,length=struct.unpack_from('<4sII',b);assert (magic,version,length)==(b'glTF',2,len(b))
 n,t=struct.unpack_from('<I4s',b,12);assert t==b'JSON';j=json.loads(b[20:20+n]);off=20+n
 nb,t=struct.unpack_from('<I4s',b,off);assert t==b'BIN\0' and off+8+nb==len(b);base=off+8
 rows={}
 for name,indices,expected,sha in [
 ('grass_normal',[11,19],24983,'354e16625e64b81835504de46e2a4d26f51b71b6b00a8b449a907334808693c3'),
 ('earth_normal',[7,15],23534,'4542ecbb84e6d74836fe3707946c72054df2866b4b253ecf805cf4cfca2dc4d8')]:
  copies=[]
  for i in indices:
   r=j['images'][i];assert r['name']==name and r['mimeType']=='image/jpeg'
   v=j['bufferViews'][r['bufferView']];assert v.get('buffer',0)==0
   start=v.get('byteOffset',0);size=v['byteLength'];assert start+size<=nb
   data=b[base+start:base+start+size];assert len(data)==expected and H(data)==sha and data[:2]==b'\xff\xd8' and data[-2:]==b'\xff\xd9';copies.append(data)
  assert copies[0]==copies[1]
  rows['terrain-pbr/stone-keep-compound_'+name+'.jpg']=copies[0]
 return rows
if __name__=='__main__':
 assert len(sys.argv)==2 and os.environ.get('GITHUB_ACTIONS')=='true'
 assets=Path(sys.argv[1]);p=assets/'verified-assets.json';j=json.loads(p.read_bytes());assert j['schema']=='vc-r185-actual-assets-materialized-v1' and not j['public']
 b=get('6edcd4321e416494ecfe7e2fa6105b1b08f5ec2a',1446116,'f46cb7d6c031e05d42c21087cd86b08345a9a088c0161275c3aeede2720b022c')
 c=get('0ef32485c1b65066f94a7f0659ec2a088516ce71',2949,'328bf369c648afc3621a9994bc0117798e1f1cc89c027c6ab54508e77da31db4')
 assert c==(D/'actual-vinish-credit.txt').read_bytes() and b'CC BY 4.0' in c and b'vinish.dev' in c.lower()
 rows=extract(b);rows['terrain-pbr/VINISH-EXACT-SOURCE-CREDITS.txt']=c
 for name,raw in rows.items():
  assert name not in j['files'] and not (assets/name).exists();(assets/name).write_bytes(raw);j['files'][name]={'bytes':len(raw),'sha256':H(raw)}
 j['r193_exact_embedded_normals']={'glb_git_blob':G(b),'glb_sha256':H(b),'original_credit_sha256':H(c),'image_rows':[11,19,7,15],'license':'CC BY 4.0','no_new_geometry':True,'actual_browser_pending':True}
 p.write_text(json.dumps(j,indent=2,sort_keys=True)+'\n')
