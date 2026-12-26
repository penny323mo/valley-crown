from pathlib import Path
import hashlib,json,struct,zlib,sys
A,D=map(Path,sys.argv[1:]);H=lambda b:hashlib.sha256(b).hexdigest();J=lambda p:json.loads(p.read_bytes());r=J(A/'receipt.json')
assert (A/'actual.exit').read_text().strip()=='0' and not any(x in (A/'actual.log').read_bytes() for x in [b'SCRIPT ERROR',b'ERROR:',b'Parse Error',b'VC_NATIVE_STAGE_TEXTURE HOLD'])
assert r['schema']=='vc-actual-native-paid-stage-texture-resources/1' and r['actual_no_gameplay_or_scene'] and r['actual_no_pck_mutation'] and r['actual_native_only'] and not r['public'] and not r['actual_webgpu_material_equivalence']
assert r['actual_donor_pck_sha256']=='8ed9bae2cdd6a20bebbfd9998f5ccd6c5307a507514f6b89115513bd5708140d' and r['actual_godot_version']['major']==4 and r['actual_godot_version']['minor']==6 and r['actual_godot_version']['patch']==3 and r['actual_godot_version']['status']=='stable'
stage=D/'actual-stage-tree-audit.json';assert H(stage.read_bytes())==r['actual_stage_tree_audit_sha256']=='447dbd77ad1420d75abb42ed65ed69a5c656d133b5b32ef6f719e6c9251d1cfa';stage=J(stage);assert stage['actual_paid_once'] and stage['actual_stage_enabled'] and stage['actual_stage_exists'] and not stage['public']
shader=A/'frontier_realm_construction_soil.gdshader';assert shader.stat().st_size==r['actual_shader_source_bytes']==848 and H(shader.read_bytes())==r['actual_shader_source_sha256']=='fb969da48d633b18d818f06f377b114d363ca98c2d6a3a72c2bfebfa498632eb'
credits={'native-art-credit-exact.md':'270242e07a57e983c1ad24ec01bd2589bf240b2b14811afd45de7285645e615e','civic-original-provenance.json':'c39f44067b28aaf569cd544e8a5b6bed709774dce25c5a2e63a9e83dda79b206','civic-derived-provenance.json':'45b7583e41b8f42ab2a0fc64f7f364176e10f7a7118457c5d5af71abf383aaa1','R132-COMPACT-PRODUCTION-PROVENANCE.json':'a02feb36577e96d4bf0a613eb4244b5b8229f3161b81ae3505876f92b3fb198b'}
for k,v in credits.items():assert H((D/k).read_bytes())==v
civic=J(D/'civic-derived-provenance.json')['earth'];assert civic['derived_sha256']=='25900218d94eaba1d7ab76b33ea9e342cebccf3c8a7d5f19c4737f7d2dc2eece'
v132=J(D/'R132-COMPACT-PRODUCTION-PROVENANCE.json');sources={x['path']:x['sha256'] for x in v132['source_assets']};assert sources['art/settlement/barracks_boards.jpg']=='291dde104486e6a0c7f41d2ca50fd6e26fb46d93cebbb4abfc0948e2d5cdb98f' and sources['art/settlement/barracks_ashlar.jpg']=='c3b4ed456ba8f899fa311afa8b7401eaa1e6ed37c0a15683ddc0486746ac66a4'
def decode_png(b):
 assert b[:8]==b'\x89PNG\r\n\x1a\n';i=8;idat=[];head=None;end=False
 while i<len(b):
  n=struct.unpack_from('>I',b,i)[0];tag=b[i+4:i+8];x=b[i+8:i+8+n];assert len(x)==n and zlib.crc32(tag+x)==struct.unpack_from('>I',b,i+8+n)[0];i+=n+12
  if tag==b'IHDR':assert head is None and n==13;head=struct.unpack('>IIBBBBB',x)
  elif tag==b'IDAT':idat.append(x)
  elif tag==b'IEND':assert n==0 and i==len(b);end=True;break
 assert head and end and idat
 w,h,depth,typ,compression,filtermode,interlace=head;assert 0<w<=4096 and 0<h<=4096 and depth==8 and typ in (2,6) and compression==filtermode==interlace==0
 c=4 if typ==6 else 3;stride=w*c;raw=zlib.decompress(b''.join(idat));assert len(raw)==h*(stride+1)
 prev=bytearray(stride);rgba=bytearray()
 for y in range(h):
  k=y*(stride+1);ft=raw[k];assert 0<=ft<=4;row=bytearray(raw[k+1:k+1+stride])
  for j in range(stride):
   a=row[j-c] if j>=c else 0;u=prev[j];ul=prev[j-c] if j>=c else 0
   q=a+u-ul;pa=abs(q-a);pb=abs(q-u);pc=abs(q-ul);p=a if pa<=pb and pa<=pc else (u if pb<=pc else ul)
   f=(0,a,u,(a+u)//2,p)[ft];row[j]=(row[j]+f)&255
  if c==4:rgba.extend(row)
  else:
   for j in range(0,stride,3):rgba.extend(row[j:j+3]);rgba.append(255)
  prev=row
 return w,h,bytes(rgba)
rows=r['actual_rows'];assert set(rows)=={'soil','timber','stone'}
actual={}
for k,m in rows.items():
 spec=m['material'];match=[x for x in stage['actual_visible_meshes'] if x['path']==spec['stage']]
 assert len(match)==1 and match[0]['class']=='ArrayMesh' and match[0]['triangles']==spec['triangles'] and len(match[0]['materials'])==1
 mat=match[0]['materials'][0];assert mat['class']==spec['material_class'];texture=(mat['shader_parameters'] if k=='soil' else mat)[spec['slot']];assert texture['class']==m['actual_resource_class']=='CompressedTexture2D' and texture['path']==spec['resource']==m['actual_resource_path']
 if k=='soil':assert mat['shader_code_sha256']==r['actual_shader_source_sha256'] and mat['shader_parameters']['halted'] is False
 b=(A/(k+'.png')).read_bytes();x=(A/(k+'.rgba')).read_bytes();w,h,p=decode_png(b)
 assert w==m['actual_width'] and h==m['actual_height'] and len(x)==w*h*4==m['actual_rgba8_bytes'] and H(x)==m['actual_rgba8_sha256'] and len(b)==m['actual_png_bytes'] and H(b)==m['actual_png_sha256'] and p==x and m['actual_png_rgba_exact']
 actual[k]={'native_resource_path':spec['resource'],'native_ctex_sha256':spec['ctex_sha'],'native_import_sha256':spec['import_sha'],'native_material':mat,'actual_stage_mesh_triangles':spec['triangles'],'actual_rgba8_sha256':H(x),'actual_png_sha256':H(b),'actual_png_bytes':len(b),'actual_width':w,'actual_height':h,'actual_independent_png_rgba_exact':True}
out={'schema':'vc-actual-independent-native-stage-texture-export/1','actual_native_only':True,'actual_no_gameplay_or_scene':True,'actual_original_pck_sha256':r['actual_donor_pck_sha256'],'actual_godot_version':r['actual_godot_version'],'actual_native_stage_audit_sha256':r['actual_stage_tree_audit_sha256'],'actual_original_shader_sha256':r['actual_shader_source_sha256'],'actual_original_credits_pins':credits,'actual_source_original_derivation_refs':{'soil':civic,'timber':sources['art/settlement/barracks_boards.jpg'],'stone':sources['art/settlement/barracks_ashlar.jpg']},'actual_receipt_sha256':H((A/'receipt.json').read_bytes()),'actual_all_three_exact_rgba8':True,'actual_rows':actual,'actual_webgpu_material_equivalence':False,'public':False}
(A/'independent-native-stage-textures.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
print(json.dumps(out,sort_keys=True))
