import json,struct,pathlib,hashlib,numpy as np,math
P=pathlib.Path('/workspace/scratch/539b1a9434de/vc-r143-four-chainmail-ridge-private-source/project/art/native-r96-forest')
species={}
for role,name in [('beech','tevy-european-beech-lod2-standard.glb'),('spruce','tevy-norway-spruce-lod1-standard.glb')]:
 b=(P/name).read_bytes(); n=struct.unpack_from('<I',b,12)[0]; d=json.loads(b[20:20+n]); base=20+n+8
 chunks=[]; bound=[]
 for node in d['nodes']:
  for q in d['meshes'][node['mesh']]['primitives']:
   a=d['accessors'][q['attributes']['POSITION']]; v=d['bufferViews'][a['bufferView']]
   assert a['componentType']==5126 and a['type']=='VEC3' and v.get('byteStride',12)==12
   pos=np.frombuffer(b,dtype='<f4',count=a['count']*3,offset=base+v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,3)
   pos=pos*np.array(node['scale'])+np.array(node['translation']); chunks.append(pos)
   bound.append((np.array(a['min'])*node['scale']+node['translation'],np.array(a['max'])*node['scale']+node['translation']))
 arr=np.concatenate(chunks); mn=np.min([x[0] for x in bound],axis=0);mx=np.max([x[1] for x in bound],axis=0)
 assert np.allclose(arr.min(axis=0),mn,atol=1e-6) and np.allclose(arr.max(axis=0),mx,atol=1e-6)
 species[role]={'sha':hashlib.sha256(b).hexdigest(),'arr':arr,'min':mn,'max':mx}
# Same exact native placement operations, source GLB accessor vertices, no engine/raster.
def measure(roots,heights,widths):
 out=[]
 for key in range(4):
  trees=[]
  for k,role in enumerate(['beech']*4+['spruce']):
   sp=species[role]; center=(sp['min']+sp['max'])/2;center[1]=sp['min'][1]
   p=(sp['arr']-center)*3.3*heights[k]/(sp['max'][1]-sp['min'][1]);p[:,[0,2]]*=widths[k]
   a=key*1.17+k*2.39996;c,s=math.cos(a),math.sin(a); x=p[:,0].copy();z=p[:,2].copy();p[:,0]=c*x+s*z;p[:,2]=-s*x+c*z
   x,z=roots[k];a=key*.61;c,s=math.cos(a),math.sin(a);p[:,0]+=c*x-s*z;p[:,2]+=s*x+c*z
   trees.append(p)
  points=np.concatenate(trees);out.append({'key':key,'min':points.min(axis=0).tolist(),'max':points.max(axis=0).tolist(),'tree_widths':[float(np.ptp(p[:,0])) for p in trees]})
 return out
baseline=measure([[-.54,-.50],[.50,-.51],[.51,.52],[-.49,.53],[.00,-.06]],[.92,.80,.86,.73,1.0],[1.06,1.13,1.06,1.15,.99])
# Irregular oak/beech crowns, large asymmetric near-crown + smaller saplings, retain narrow fir.
candidate=measure([[-.30,-.32],[.46,-.42],[.38,.39],[-.45,.47],[.08,-.05]],[.99,.66,.87,.72,1.0],[1.25,1.18,1.20,1.18,.99])
out={'kind':'offline exact source GLB vertex bounds, not Godot or raster','height':3.3,'source':{k:{'sha':v['sha'],'vertex_count':len(v['arr']),'min':v['min'].tolist(),'max':v['max'].tolist()} for k,v in species.items()},'baseline':baseline,'candidate':candidate}
print(json.dumps(out,indent=2))
