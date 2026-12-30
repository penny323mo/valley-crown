from pathlib import Path
import hashlib,json,difflib
P=Path('/workspace/scratch/539b1a9434de')
B=P/'vc-r127-four-native-quality-hud-private-source'
W=P/'vc-r127-opening-quality-hud-web'
T=P/'vc-r130-terrain-coherent-photo'
C=P/'vc-r130-native-command-web-proof-prep'
L=Path('/tmp/vc-r130-prep/native-directional-depth')
O=Path(__file__).parent/'overlay-final'
H=lambda b:hashlib.sha256(b).hexdigest()
def verify(p,sha):
 assert p.is_file() and not p.is_symlink(),p
 b=p.read_bytes();assert H(b)==sha,(p,H(b),sha);return b
def encode(x):return (json.dumps(x,indent=2,sort_keys=True)+'\n').encode()
PINS={'source-receipt.json':'4ec1e3072085f18060c3d509aa07512f0fd3fa4c058e6d82cac61a7a36f20f86','actual-import-receipt.json':'b1b5caaafb45bfe142d856a50a436042042673ad7b97f351fa452ceb877cd8df','actual-source-files.json':'6197fd80f7c28873be4b67ebfde45b20d52d4973a0f242b29a6ad9c6e719aa6f','actual-import-files.json':'3ca7d6771121d1f2648501cab08d2ffae97645125927b78e39d01d6e1fad253b','actual-full-files.json':'0e8384b61fe2cff7787cba1217906a4e63624c9be08aece5feb2764e2a253645','actual-hud-native-receipt.json':'b555a33c837c05c60e7403c03b2e85ecf277d2d78010a63e1ea834a003d87493'}
parts={k:json.loads(verify(B/k,h)) for k,h in PINS.items()};src=parts['actual-source-files.json'];imp=parts['actual-import-files.json'];full=parts['actual-full-files.json'];ir=parts['actual-import-receipt.json']
assert len(src)==2405 and len(imp)==788 and ir['actual_import_exit']==0 and ir['source_receipt_sha256']==PINS['source-receipt.json'] and ir['source_files_sha256']==PINS['actual-source-files.json'] and ir['import_files_sha256']==PINS['actual-import-files.json'] and ir['full_files_sha256']==PINS['actual-full-files.json']
assert all(full[k]==v for k,v in src.items()) and all(full[k]==v for k,v in imp.items())
terrain_pin='935686a6e0d55717d712d45dfd5cb7ec589f20c8f688e62bd919533fec63938a';trace_pin='93c3f706064078d56389b5760e9f70321d13a23ac37e3ce5a4185d1afbf8ad10';light_pin='18980047fc0a17382ddfecd32b0a6e961608cda21b453b2187903abb7ba99d42';baseline_pin='ed89ccb3c9527978afd667971673b164b93d9301e0f87519e478e4dd5cee5029'
tr=json.loads(verify(T/'overlay-receipt.json',terrain_pin));cr=json.loads(verify(C/'source-receipt.json',trace_pin));lr=json.loads(verify(L/'overlay-final/source-overlay-receipt.json',light_pin));bl=json.loads(verify(L/'actual-r127-baseline-admission.json',baseline_pin))
assert tr['base_r127_import_receipt_sha256']==cr['exact_r127_import_receipt_sha256']==PINS['actual-import-receipt.json']
assert cr['exact_r127_source_receipt_sha256']==PINS['source-receipt.json'] and lr['actual_base_receipt_pins']['source-receipt.json']==PINS['source-receipt.json']
patches={}
guard={}
for k,h in (cr['input_pins']|lr['actual_guard_source_hashes']).items():
 assert src[k]==h;verify(B/'project'/k,h);guard[k]=h
for row in tr['changes']:
 k=row['target'];assert src[k]==row['before'] and k not in patches
 verify(B/'project'/k,row['before']);data=verify(T/k,row['after']);patches[k]=data;guard[k]=row['before']
 # Reproduce exact stated helper anchor substitutions and verify no unrelated bytes.
 if 'exact_anchor_replacements' in row:
  v=(B/'project'/k).read_text()
  for a in row['exact_anchor_replacements']:
   assert v.count(a['before'])==a['count'];v=v.replace(a['before'],a['after'])
  assert v.encode()==data
for a in tr['genuine_existing_2k_assets']:
 k=a['path'];assert src[k]==a['sha256'];verify(B/'project'/k,src[k]);guard[k]=src[k]
n='frontier_r51_spacing_view.gd'
base=verify(B/'project'/n,src[n]);light=verify(L/'overlay-final'/n,lr['changed_source'][n]['after']);trace_view=verify(C/n,cr['output_pins'][n])
# Exact two additive view lanes. Clone only trace insertions with two-line
# original context; require one occurrence in the independent light source.
# Reverse removal must exactly restore the independent directional source.
old=base.decode().splitlines(keepends=True);trview=trace_view.decode().splitlines(keepends=True);new=light.decode()
ops=[]
for op,a,b,c,d in difflib.SequenceMatcher(None,old,trview,autojunk=False).get_opcodes():
 if op=='equal':continue
 assert op=='insert' and a==b and a>0 and a<len(old)
 before=old[a-1];after=old[a];added=''.join(trview[c:d])
 anchor=before+after;assert new.count(anchor)==1,(a,anchor)
 new=new.replace(anchor,before+added+after);ops.append((before,added,after))
assert len(ops)==6
reversed_view=new
for before,added,after in reversed(ops):
 pattern=before+added+after;assert reversed_view.count(pattern)==1;reversed_view=reversed_view.replace(pattern,before+after)
assert reversed_view.encode()==light and not any(x.startswith(' ') and x.strip() for x in new.splitlines())
patches[n]=new.encode()
tn='frontier_r123_native_command_trace.gd';assert tn not in src and not (B/'project'/tn).exists()
patches[tn]=verify(C/tn,cr['output_pins'][tn])
# R127 actual boots with private SSAA arg and passive observer; retain both
# byte-identical until the new stage's existing version rename/pinning step.
boot=verify(W/'native-only-boot.template.mjs','f768265cba761ab0fcf49d39e4a3727c379a4be20ed2a191e6cbe9b699d495b1')
host=verify(W/'host.template.mjs','e29c25fa38d8ca26c0bdd8158236db6b7de8637a2905d5cd3e9a2b674e3eddf2')
assert b"'--','--r126-native-quality-private'" in boot and b'nativeReadbackOnly:true' in boot and b'ValleyCrownR127NativeOnlyReadback' in boot
gl=verify(W/'webgl-actual-target-witness.js','845f2374afb4bba36f149c5ed4d8c141ec1cbbfb14deea4887a6465999cabb50')
witnesses={k:verify(C/k,cr['output_pins'][k]) for k in ['capture_paid_barracks_once.py','fresh-witness-functions.js','README.md']}
assert not O.exists();O.mkdir();(O/'project').mkdir();(O/'web').mkdir();(O/'optional-command-witness').mkdir()
for k,b in patches.items():(O/'project'/k).write_bytes(b)
for k,b in {'host.template.mjs':host,'native-only-boot.template.mjs':boot,'webgl-actual-target-witness.js':gl}.items():(O/'web'/k).write_bytes(b)
for k,b in witnesses.items():(O/'optional-command-witness'/k).write_bytes(b)
expected=src|{k:H(b) for k,b in patches.items()}
(O/'expected-pre-import-source-files.json').write_bytes(encode(expected))
receipt={'schema':'vc-r131-current-native-quality-command-source-overlay/1','base_actual_R127_receipt_pins':PINS,'base_manifest_source_count':len(src),'base_manifest_import_count':len(imp),'base_all_manifest_bytes_verified':True,'base_all_project_bytes_rehashed':False,'actual_rehashed_guard_files':guard,'terrain_source_receipt_sha256':terrain_pin,'command_source_receipt_sha256':trace_pin,'directional_depth_receipt_sha256':light_pin,'actual_R127_baseline_admission_sha256':baseline_pin,'actual_R127_browser_receipt_sha256':bl['actual_R127_browser_receipt_sha256'],'expected_pre_import_source_manifest_sha256':H((O/'expected-pre-import-source-files.json').read_bytes()),'expected_pre_import_source_count':len(expected),'expected_import_manifest_sha256':PINS['actual-import-files.json'],'changed_source':{k:{'before':src.get(k),'after':H(b)} for k,b in patches.items()},'view_trace_additive_insertions':[{ 'before_line':a, 'inserted':b,'after_line':c} for a,b,c in ops],'view_trace_reverse_exact_directional_view':True,'allowed_new_source_import_sidecar_only':tn+'.uid','retained_exact_R127_web':{'native-only-boot.template.mjs':H(boot),'host.template.mjs':H(host),'webgl-actual-target-witness.js':H(gl)},'optional_command_witness_source_pins':{k:H(v) for k,v in witnesses.items()},'native_input_changed':False,'source_only':True,'actual_import':False,'actual_runtime':False,'actual_export':False,'actual_browser':False,'actual_raster':False,'public':False}
(O/'source-overlay-receipt.json').write_bytes(encode(receipt))
print(H((O/'source-overlay-receipt.json').read_bytes()))
