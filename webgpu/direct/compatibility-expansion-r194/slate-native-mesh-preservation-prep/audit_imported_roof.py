import pathlib,hashlib,struct,json,math,zstandard,numpy as np
P=pathlib.Path('/workspace/scratch/539b1a9434de/vc-r189-integrated-portal-forestry-private-source/project')
O=pathlib.Path(__file__).parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
S=P/'.godot/imported/tevy-castle-keep-lod1-standard.glb-8443dbc6ab78a33c3fb3f0f47560f1e0.scn'
b=S.read_bytes();assert b[:4]==b'RSCC'
mode,bs,total=struct.unpack_from('<III',b,4);assert mode==2
n=math.ceil(total/bs);sizes=struct.unpack_from('<'+'I'*n,b,16);off=16+n*4;chunks=[]
for size in sizes:chunks.append(zstandard.ZstdDecompressor().decompress(b[off:off+size],max_output_size=bs));off+=size
d=b''.join(chunks);assert len(d)==total and b[off:]==b'RSCC'
# Match exact imported named ArrayMesh and one complete self-contained surface.
start=d.index(b'tevy-castle-keep-lod1-standard_body_lead\x00')
end=d.index(b'lead_l1\x00',start)
def value(name,typ,fmt):
 i=d.index(name.encode()+b'\x00',start,end)+len(name)+1
 assert struct.unpack_from('<I',d,i)[0]==typ
 return struct.unpack_from(fmt,d,i+4)
def payload(name):
 i=d.index(name.encode()+b'\x00',start,end)+len(name)+1
 typ,n=struct.unpack_from('<II',d,i);assert typ==31
 return d[i+8:i+8+n]
fmt=value('format',40,'<Q')[0];vc=value('vertex_count',3,'<I')[0];ic=value('index_count',3,'<I')[0]
assert vc==94 and ic==282 and fmt==0x82000101f
verts=payload('vertex_data');attr=payload('attribute_data');idx=payload('index_data')
assert len(verts)==vc*12 and len(attr)==vc*8 and len(idx)==ic*2
box=np.array(value('aabb',15,'<6f'));uvs=np.array(value('uv_scale',50,'<4f'))
v=np.frombuffer(verts[:vc*8],dtype='<u2').reshape(vc,4);normal_axis=np.frombuffer(verts[vc*8:],dtype='<u2').reshape(vc,2)
attr8=np.frombuffer(attr,dtype='u1').reshape(vc,8);color=attr8[:,:4];uv=np.frombuffer(attr,dtype='<u2').reshape(vc,4)[:,2:4]
pos=v[:,:3].astype(float)/65535*box[3:]+box[:3];uv=(uv.astype(float)/65535-.5)*uvs[:2]
idx=np.frombuffer(idx,dtype='<u2').reshape(-1,3)
assert idx.max()<vc
points=pos[idx];cross=np.cross(points[:,1]-points[:,0],points[:,2]-points[:,0]);area=np.linalg.norm(cross,axis=1)/2
normal=cross/np.maximum(2*area,1e-14)[:,None];pitch=np.degrees(np.arccos(np.clip(abs(normal[:,1]),0,1)))
uvt=uv[idx];uv_area=abs(np.cross(uvt[:,1]-uvt[:,0],uvt[:,2]-uvt[:,0])).sum()/2
# Decode actual Godot imported packed axis-angle normals and quantify
# inevitable second oct16 UNORM quantization for default rebuilt mesh.
def oct_dec(x):
 x=np.asarray(x)*2-1;z=1-np.abs(x).sum(1);p=np.column_stack([x,z]);t=np.maximum(-z,0);p[:,:2]+=np.where(p[:,:2]>=0,-t[:,None],t[:,None]);return p/np.linalg.norm(p,axis=1)[:,None]
def oct_enc(n):
 q=n/np.abs(n).sum(1)[:,None];a=q[:,:2].copy();m=q[:,2]<0;a[m]=(1-np.abs(a[m,::-1]))*np.where(a[m]>=0,1,-1);return (a+1)/2
axis=oct_dec(normal_axis/65535.)
angle=np.abs(v[:,3].astype(float)/65535*2-1)*np.pi
c=np.cos(angle);s=np.sin(angle);z=np.array([0.,0.,1.])
# Godot Basis row2 of Rodrigues rotation matrix.
nn=(z*c[:,None]+axis*axis[:,2,None]*(1-c[:,None])-np.cross(axis,z)*s[:,None])
nn2=oct_dec(np.floor(np.clip(oct_enc(nn)*65535,0,65535))/65535)
maxnorm=np.max(np.abs(nn2-nn),axis=1)
# Godot Color packed byte roundtrip potentially relevant but exact imported
# 8-bit values reconstructed can be tested with IEEE float32->double product.
col_round=np.floor(np.float32(color)/np.float32(255)*255.).astype(int)
e={'schema':'vc-r194-actual-imported-roof-packed-array-evidence/1','actual_imported_scene_sha256':sha(S),'rscc_zstd_block_count':n,'decoded_bytes':len(d),'actual_mesh_resource_name':'tevy-castle-keep-lod1-standard_body_lead','actual_format_hex':hex(fmt),'actual_vertex_count':vc,'actual_index_count':ic,'actual_source_triangles':ic//3,'actual_vertex_data_bytes':len(verts),'actual_attribute_data_bytes':len(attr),'actual_source_position_aabb':box.tolist(),'actual_imported_near_degenerate_triangles':int(sum(area<1e-8)),'actual_imported_pitch_area_fraction_20_40':float(area[(pitch>=20)&(pitch<40)].sum()/area.sum()),'actual_imported_uv_repeat_per_native_m_at_r139_fit':float(np.sqrt(uv_area/area.sum())/(6.175000190734863*.112970984769351)),'actual_prior_r139_native_uv_repeat':4.1134486998878,'actual_imported_uv_raw_area':float(uv_area),'actual_imported_position_raw_area':float(area.sum()),'offline_model_of_uncompressed_repack_normal_component_error_max':float(maxnorm.max()),'offline_normals_above_1e5':int(sum(maxnorm>1e-5)),'offline_model_color_byte_mismatches':int(np.count_nonzero(col_round!=color)),'official_codec_source':'https://raw.githubusercontent.com/godotengine/godot/4.6.3-stable/servers/rendering/rendering_server.cpp','actual_previous_roof_failure_receipt_sha256':sha(P.parent.parent/'vc-r188-native-mature-opening-browser-proof/receipt.json'),'limits':'actual exact imported source bytes decoded offline, not Godot runtime; R188 generic failure cannot identify exact first guard without runtime trace. Quantization model shows old strict vector roundtrip is not generally valid even when geometry unchanged; no need to rebuild mesh for projected slate shading.'}
(O/'actual-imported-roof-evidence.json').write_text(json.dumps(e,indent=2,sort_keys=True)+'\n')
print(json.dumps(e,indent=2))
