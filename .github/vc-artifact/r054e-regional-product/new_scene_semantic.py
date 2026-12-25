"""Strict single-node new SCN proof by actual prior donor binary template.
No scene creation, no PCK rewrite; source must be exact one-node TSCN.
"""
import hashlib,re,struct
from pathlib import Path
from scene_fields import expand,canonical
H=lambda b:hashlib.sha256(b).hexdigest()
row=lambda b:{'bytes':len(b),'sha256':H(b)}
def packed_string(s):
 b=s.encode()+b'\0';return struct.pack('<I',len(b))+b
def expected_scene_text(root,script):
 return ('[gd_scene load_steps=2 format=3]\n\n[ext_resource type="Script" path="'+script+'" id="1"]\n\n[node name="'+root+'" type="Node3D"]\nscript = ExtResource("1")\n').encode()
def prove_new_scene(old_scene,new_scene,old_uid,new_uid,old_name,old_script,new_name,new_script,new_source):
 assert new_source==expected_scene_text(new_name,new_script),new_name
 old_full,_=expand(old_scene);new_full,storage=expand(new_scene)
 old,of=canonical(old_full);actual,nf=canonical(new_full)
 assert of['node_count']==nf['node_count']==1
 marker1=packed_string(old_script)+struct.pack('<Q',old_uid[old_script])
 marker2=packed_string(new_script)+struct.pack('<Q',new_uid[new_script])
 assert old.count(marker1)==1 and actual.count(marker2)==1
 expected=old.replace(marker1,marker2,1)
 assert old.count(packed_string(old_name))==1 and actual.count(packed_string(new_name))==1
 expected=expected.replace(packed_string(old_name),packed_string(new_name),1)
 # Exporter-generated local name: exactly one label, no other references.
 old_label=re.findall(rb'local://PackedScene_[a-z0-9]{5}\x00',expected)
 new_label=re.findall(rb'local://PackedScene_[a-z0-9]{5}\x00',actual)
 assert len(old_label)==len(new_label)==1 and expected.count(old_label[0])==actual.count(new_label[0])==1
 expected=expected.replace(old_label[0],new_label[0],1)
 at=expected.index(new_label[0])+len(new_label[0]);old_at=old.index(old_label[0])+len(old_label[0])
 off,=struct.unpack_from('<Q',old,old_at);assert off==old_at+8
 new_off,=struct.unpack_from('<Q',actual,at);assert new_off==at+8
 expected=expected[:at]+struct.pack('<Q',new_off)+expected[at+8:]
 assert expected==actual,{'expected':row(expected),'actual':row(actual),'actual_bytes':len(actual)}
 return actual,nf,{'old_simple_scene':row(old_full),'new_raw':row(new_scene),'new_expanded':row(new_full),'canonical':row(actual),'actual_field':nf,'storage':storage,'old_root':old_name,'new_root':new_name,'old_script':old_script,'new_script':new_script,'new_script_uid':new_uid[new_script],'source':row(new_source),'single_node_exact_script_uid_name_type':True,'only_expected_literal_offset_relocations':True}
