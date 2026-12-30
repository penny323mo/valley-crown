from pathlib import Path
import hashlib,json,difflib,subprocess,math,re
D=Path(__file__).resolve().parent;W=D.parent;B=W/'vc-r284-integrated-private-source';P=B/'project'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,x):p.write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
assert sha(B/'actual-import-receipt.json')=='cb2953d6898bc795345234fade44e390999319f7be6b00de986743de52a07099'
assert sha(B/'actual-source-files.json')=='8cc2ab91d64e888a8f73592d3f4770bb6e20ec6eb452652a3821019a8c284ee6'
k='frontier_r78_native_detailed_keep.gd'; orig=P/k; before=sha(orig)
assert before=='0f9a80c37089c6f2646e050a2c121b89d91e3cd3db6efe59fedda3ce522c72c7'
t=orig.read_text()
def sub(a,b):
 global t
 assert t.count(a)==1,a;t=t.replace(a,b)
sub('var r278_safe:=false\n','var r278_safe:=false\nconst R286_FLAG="--r286-round-shoulder-coping-private"\nvar r286_crown_mesh:ArrayMesh\n')
sub('func reset():\n','func reset():\n\tr286_crown_mesh=null\n')
sub('func _r278_tick(v)->bool:\n',(D/'crown_block.gd.txt').read_text()+'\nfunc _r278_tick(v)->bool:\n')
sub('\t\tmats.append(m)\n\tsource.free()\n\tr278_source_mesh=mesh;', '''\t\tmats.append(m)
\tsource.free()
\t# Distinct private crown build; original R278 remains exact if absent or
\t# if the crown mesh cannot be proven wholly inside the native donor AABB.
\tif R286_FLAG in OS.get_cmdline_user_args():
\t\tvar stone:=mats[0].duplicate() as StandardMaterial3D
\t\tstone.albedo_color=Color(.91,.93,.87)
\t\tstone.uv1_scale=Vector3.ONE*.8
\t\tstone.normal_scale=.20
\t\tr286_crown_mesh=_r286_build_crown(mesh,stone)
\t\tif r286_crown_mesh!=null:
\t\t\tmats[0].albedo_color=stone.albedo_color
\t\t\tmats[1].albedo_color=stone.albedo_color
\t\t\tmats[1].normal_scale=stone.normal_scale
\t\t\tmats[1].uv1_scale=stone.uv1_scale
\tr278_source_mesh=mesh;''')
sub('\t\tr278_holder.add_child(part);r278_parts.append(part)\n','''\t\tr278_holder.add_child(part);r278_parts.append(part)
\t\tif r286_crown_mesh!=null:
\t\t\tvar crown:=MeshInstance3D.new()
\t\t\tcrown.name="R286DressedStoneCrown";crown.mesh=r286_crown_mesh
\t\t\tcrown.layers=original_layers;crown.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
\t\t\tpart.add_child(crown)
''')
sub('"r278_authentic_round_shoulders":_r278_receipt(v),"actual_raster_verified"','"r278_authentic_round_shoulders":_r278_receipt(v),"r286_dressed_stone_crown":_r286_crown_readback(v),"actual_raster_verified"')
p=D/k;p.write_text(t);patch=D/(k+'.patch')
patch.write_text(''.join(difflib.unified_diff(orig.read_text().splitlines(keepends=True),t.splitlines(keepends=True),fromfile='a/'+k,tofile='b/'+k)))
assert subprocess.check_output(['patch','--silent','-o','-','-i',str(patch),str(orig)])==p.read_bytes()
assert subprocess.check_output(['patch','--silent','-R','-o','-','-i',str(patch),str(p)])==orig.read_bytes()
# Independent finite local geometry envelope & projected cardinal bounds audit,
# calculated from same exact dimensions as the source. All pieces and corners
# remain within the original donor envelope, so original guard is a superset.
lo=[-7.919637680053711,4.76837158203125e-7,-7.918553352355957]; hi=[7.918807029724121,13.498151779174805,7.919891357421875]
vertices=[]
for n,inner,outer,half,y0,y1,bev in [(8,4.58,5.34,10.5,12.98,13.36,.11),(16,1.72,4.42,10.65,11.485,11.71,.06)]:
 for i in range(n):
  a=math.tau*i/n
  for radius,h,y in [(inner,half,y0),(outer,half,y0),(inner,half,y1-bev),(outer,half,y1-bev),(inner+bev,half-math.degrees(bev/outer),y1),(outer-bev,half-math.degrees(bev/outer),y1)]:
   for sign in [-1,1]:
    q=a+sign*math.radians(h);vertices.append([radius*math.cos(q),y,radius*math.sin(q)])
assert len(vertices)==288 and all(all(lo[i]<v[i]<hi[i] for i in range(3))for v in vertices)
size=[1.26,1.72,1.26];base=[(lo[0]+hi[0])/2,lo[1],(lo[2]+hi[2])/2]
fits=[]
for s in [-1,1]:
 for yaw in [0,90,180,270]:
  c=math.cos(math.radians(yaw));si=math.sin(math.radians(yaw));maxp=0;maxr=0
  for v in vertices:
   x,y,z=[(v[i]-base[i])*size[i]/(hi[i]-lo[i]) for i in range(3)];x+=s*1.83;y+=.035;z+=.60
   wx=c*x+si*z;wz=-si*x+c*z;maxp=max(maxp,abs(wx),abs(wz));maxr=max(maxr,abs(wx)+y/math.sqrt(2),abs(wz)+y/math.sqrt(2))
  assert maxr<3.825;fits.append({'side':s,'yaw':yaw,'max_physical':maxp,'max_projected_conservative':maxr})
q=W/'vc-r283-native-round-tower-browser-proof'; rr=q/'manual-visual-tower-review.json'
assert sha(rr)=='d13e105cd2818fc27072f248a88ce6ca57faa3c402697ed02aa14bb1a89f1a2c'
dump(D/'source-receipt.json',{'schema':'vc-r286-round-shoulder-dressed-crown-source/1','actual_source_runtime':False,'actual_import':False,'actual_raster':False,'public':False,'base_actual_import_receipt_sha256':sha(B/'actual-import-receipt.json'),'base_actual_source_files_sha256':sha(B/'actual-source-files.json'),'prior_actual_r285_tower_crop_sha256':sha(q/'actual-after-r283-round-tower-castle-original-pixels.png'),'prior_actual_browser_receipt_sha256':sha(q/'receipt.json'),'prior_manual_review_sha256':sha(rr),'source_change':{'path':k,'before':before,'after':sha(p),'patch':sha(patch),'exact_forward_inverse':True},'explicit_private_flag':'--r286-round-shoulder-coping-private','requires_existing_r278_r263_and_r126_flags':True,'default_unchanged':True,'geometry_per_tower':{'authored_source_triangles_unchanged':4772,'new_8_coping_stones_and_16_deck_pavers':480,'total_new_pair_triangles':960,'single_shared_one_surface_crown_mesh':True,'new_bounds_inside_existing_donor_AABB':True,'source_cpu_envelope_vertices':len(vertices),'proofs':fits},'original_2k_pbr_materials_reused':True,'stone_material_field_continuous_world_triplanar':True,'new_assets':0,'new_source_sidecars':0,'new_imports':0,'new_raw_bytes':0,'scope':'Source-only 8 physically beveled merlon capstones, 16 individual radial dressed stone deck pavers, shared existing 2K wall/normal/ARM material field; genuine original source tower geometry, collision, native footprint/ray and guard unchanged. Rear curtain geometry remains unchanged. Source geometry proof not evidence of visible change; actual silhouette, seams, shading, raster, actor hide branch and mobile performance require actual runtime.'})
print('R286_SOURCE_ONLY',sha(D/'source-receipt.json'),sha(p),sha(patch))
