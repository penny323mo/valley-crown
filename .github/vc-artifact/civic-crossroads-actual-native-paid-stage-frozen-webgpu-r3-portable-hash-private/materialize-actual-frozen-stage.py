from pathlib import Path
import json,hashlib,zipfile,sys,io
D=Path(__file__).resolve().parent
P,T,O=map(Path,sys.argv[1:]);assert not O.exists()
H=lambda b:hashlib.sha256(b).hexdigest();R=lambda b:{'bytes':len(b),'sha256':H(b)}
pb=P.read_bytes();tb=T.read_bytes()
assert R(pb)=={'bytes':98272,'sha256':'251ae493e3246d4e97737e72336ae648fe810a2d531a1c1523b3b5014266e748'} and R(tb)=={'bytes':1147205,'sha256':'5a1da45fd0546e71de72847ac845e64bfbec4feab0cbef23bf7a0cefdf46f7d9'}
O.mkdir();pack=O/'candidate';pack.mkdir();stage=O/'stage';stage.mkdir();tex=stage/'stage-texture-assets';tex.mkdir()
with zipfile.ZipFile(io.BytesIO(pb)) as z:
 assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
 for n,sha,sz in [('actual-before-paid-packet.json','d447c1e390f2ebbaf761ba6a878a5a1bc692779e068307c8f6d3d9478762f271',1245057),('actual-paid-packet.json','7e1d479611b04298404e81e03167ec6161a609a428f9473fcef83bdea8f15a08',1316945)]:
  b=z.read('candidate/'+n);assert R(b)=={'bytes':sz,'sha256':sha};(pack/n).write_bytes(b)
 for n,sha in [('actual-stage-transport-audit.json','592e24cc48aba8ae85155851f4d2f131c8af8487a2d252c10b0930fdc918db57'),('actual-js-wire-contract.json','4f2d1cb141b9c097166140579a7112873e52a87c7532477ce63c65d3044043a6')]:
  b=z.read(n);assert H(b)==sha and b==(D/n).read_bytes();(O/n).write_bytes(b)
 b=z.read('candidate/receipt.json');assert H(b)=='25e2c9c04f4ca529da6f1052baf0ca4f518194470ee8371431f76285bd7b16ab'
with zipfile.ZipFile(io.BytesIO(tb)) as z:
 assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()));a=z.read('independent-native-stage-textures.json');r=z.read('receipt.json');assert a==(D/'independent-native-stage-textures.json').read_bytes() and H(a)=='70f22b4a2d2abc100fec6da6f0fac1cfd168bf1f2d62df7a9f7e2bed08990c69' and H(r)=='f9e0a8c911f38c3af8b25c0952e107917dc0075e93ad714e20ae4780ff1cbd02'
 audit=json.loads(a);manifest=(D/'actual-stage-texture-manifest.json').read_bytes();assert R(manifest)=={'bytes':2200,'sha256':'f3d2d938c504f608dec4a46fe5ceadb49063b487186837983dabefec7eab723c'};m=json.loads(manifest)
 assert audit['actual_all_three_exact_rgba8'] and not audit['public']
 for k,f in [('soil','soil'),('timber','boards'),('stone','ashlar')]:
  b=z.read(k+'.png');raw=z.read(k+'.rgba');q=m['textures'][f];assert R(b)=={w:q[w] for w in ['bytes','sha256']} and H(raw)==q['decoded_rgba_sha256'] and len(raw)==512*512*4
  (tex/q['file']).write_bytes(b)
 (tex/'manifest.json').write_bytes(manifest)
for n,sha in [('dynamic-battle-scene.mjs','6d09382182cf145f860052cb865fbd9d69eeea8de3f8181bb18ac4411f8a1922'),('native-construction-stage-contract.mjs','45e440d7214659c6930c0e9c0a653a3aa3baa94e89a7e3848984cc6ccfde24fa'),('current-native-construction-stage.mjs','97a81ca3b81568d7e231e307875c97844ebf15ca67cf625da537f95a946c0d03')]:
 b=(D/n).read_bytes();assert H(b)==sha;(stage/n).write_bytes(b)
result={'schema':'vc-actual-private-frozen-stage-source-materialization/1','actual_native_receipt_exact':True,'actual_texture_receipt_exact':True,'actual_native_source_material_bytes_exact':True,'files':{p.relative_to(O).as_posix():R(p.read_bytes())for p in sorted(O.rglob('*'))if p.is_file()},'public':False,'actual_render_pending':True}
(O/'materialization.json').write_bytes((json.dumps(result,sort_keys=True,indent=2)+'\n').encode())
print(H((O/'materialization.json').read_bytes()))
