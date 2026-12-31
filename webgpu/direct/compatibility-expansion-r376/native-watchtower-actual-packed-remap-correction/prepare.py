#!/usr/bin/env python3
"""Distinct source-only packed remap pin correction verified against actual R366 PCK."""
from pathlib import Path
import hashlib,json,sys,difflib,subprocess,tempfile
D=Path(__file__).resolve().parent;W=D.parent;P=W/'vc-r366-integrated-private-source/project';A=W/'vc-r375-architecture-prep';F='frontier_r345_six_paid_barracks_masonry.gd'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def h(b):return hashlib.sha256(b).hexdigest()
def req(v,m):
 if not v:raise ValueError('HOLD '+m)
rec=A/'source-receipt.json';req(sha(rec)=='779469641d5f79efaa2516483f8223da10589ad3e0c9af9ad08c3f43c4af5d2b','exact previous source-only tower recipe');old=json.loads(rec.read_text());before=(P/F).read_text();source=(A/F).read_text();req(sha(P/F)==old['changed_source'][F]['before'] and sha(A/F)==old['changed_source'][F]['after'],'exact source lineage')
r=W/'vc-r366-split-native-only-export/export-receipt.json';req(sha(r)=='f500b24ae6b48ff8c5c88dce395a50918a2948313973db5eef8bfb077f85c7a2','actual official export receipt');er=json.loads(r.read_text());pack=Path('/tmp/vc-r366-native-export-artifacts/output/frontier-r366-native-playable-private.pck');req(er['actual_export'] and sha(pack)==er['pack_sha256']=='0660afd54c50a7a99081821f1bd5669b63834af573fc61b9f9c23364d0851cc9','actual exact exported pack')
sys.path.insert(0,'/tmp/vc-r55-prep/native-four-integration');from inspect_spacing_pck import Pack
p=Pack(pack);remap='art/settlement/realm-lookout.glb.import';scn='.godot/imported/realm-lookout.glb-284a4075250fe657a8323d6d3c63cd57.scn';a,b=p.read(remap),p.read(scn);req(len(a)==174 and h(a)=='12ede61c1d9774e531f78861d8884539eb4a7df64320735fc2085f52027169bd' and b'uid="uid://cpqb4ia45ixl"' in a and ('path="res://'+scn+'"').encode() in a and h(b)==er['audit']['packed_imports'][scn]=='add1ad134eed46672ac68601f87fd6fed75a51233b2bfc53fac5856877f8298c','actual packed remap/resource pins')
oldpin='"res://'+remap+'":"d0630958dd222647e7540d6e33d53b0a10db7457061831f8fc22fa1c14a12fc9"';newpin='"res://'+remap+'":"'+h(a)+'"';req(source.count(oldpin)==1,'one prior unpacked mistaken web pin');candidate=source.replace(oldpin,newpin,1);req(candidate.replace(newpin,oldpin,1)==source,'only web remap exact pin correction')
q=D/F;req(not q.exists(),'fresh correction only');q.write_text(candidate)
patch=D/'r376.patch';patch.write_text(''.join(difflib.unified_diff(before.splitlines(keepends=True),candidate.splitlines(keepends=True),fromfile='a/'+F,tofile='b/'+F)))
with tempfile.TemporaryDirectory(dir=D) as tmp:
 t=Path(tmp)/F;t.write_text(before)
 for args,data in [(['--forward'],candidate),(['-R'],before)]:
  x=subprocess.run(['patch','--batch','--fuzz=0','-p1',*args,'-i',str(patch)],cwd=tmp,text=True,capture_output=True);req(x.returncode==0 and 'offset' not in x.stdout and 'fuzz' not in x.stdout and t.read_text()==data,'direct reversible correction')
old['schema']='vc-r376-six-native-watchtower-2k-actual-packed-remap-source-correction/1';old['prior_source_only_receipt_sha256']=sha(rec);old['actual_r366_export_pin_evidence']={'receipt_sha256':sha(r),'pack_sha256':sha(pack),'source_native_editor_import_sha256':old['licensed_donor']['pins'][remap],'actual_packed_remap_path':remap,'actual_packed_remap_sha256':h(a),'actual_packed_remap_bytes':len(a),'actual_packed_scene_path':scn,'actual_packed_scene_sha256':h(b),'actual_packed_scene_bytes':len(b),'only_pin_changed_vs_prior_source_candidate':True};old['changed_source'][F].update({'after':sha(q),'path':str(q.relative_to(W)),'patch_sha256':sha(patch)});(D/'source-receipt.json').write_text(json.dumps(old,indent=2,sort_keys=True)+'\n');print('R376 CORRECTED SOURCE ONLY',sha(D/'source-receipt.json'),sha(q),sha(patch))
