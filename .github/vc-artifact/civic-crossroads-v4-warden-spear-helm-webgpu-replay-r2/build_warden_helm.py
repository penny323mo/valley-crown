#!/usr/bin/env python3
"""Original presentation-only Warden spear kettle helm + coif. Exact source is licensed existing rig and shield. No new donor, role, hitbox, animation or native behavior."""
import argparse, hashlib, io, json, math, pathlib, struct
from PIL import Image
import numpy as np
H=lambda x:hashlib.sha256(x).hexdigest()
SOURCE='10dcae42c6db954836e04a70c06eaee579ff099d918fb42ed0cfa629f2eeb293'
def build(raw):
 assert H(raw)==SOURCE and raw[:4]==b'glTF'
 n,typ=struct.unpack_from('<II',raw,12);assert typ==0x4e4f534a
 g=json.loads(raw[20:20+n]);oldg=json.loads(raw[20:20+n])
 ln,bt=struct.unpack_from('<II',raw,20+n);assert bt==0x004e4942 and 28+n+ln==len(raw)
 B=bytearray(raw[28+n:]);oldbin=bytes(B)
 assert g['nodes'][30]['name']=='_MeshInstance3D_7' and g['nodes'][30]['mesh']==1 and g['nodes'][10]['name']=='Head' and g['nodes'][10]['children']==[30]
 assert g['nodes'][29]['skin']==0 and len(g['skins'][0]['joints'])==25 and {a['name'] for a in g['animations']}=={'idle','walk','attack','death','hit'}
 q=g['meshes'][1]['primitives'][0];assert q['material']==2 and g['accessors'][q['attributes']['POSITION']]['count']==260 and g['accessors'][q['indices']]['count']==948
 def old_array(ai):
  a=g['accessors'][ai];v=g['bufferViews'][a['bufferView']];k={'SCALAR':1,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']];t={5126:'<f4',5123:'<u2',5121:'u1',5125:'<u4'}[a['componentType']]
  return np.frombuffer(oldbin,dtype=t,count=a['count']*k,offset=v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,k)
 assert H(old_array(q['attributes']['POSITION']).tobytes())=='5379f5727a5bda87a1ccd6546aaf5de30229d4d6ef23fac6f6517c5abe388965'
 P=[]; C=[]; I=[]
 # Each ring is continuous, solidly wound, original head-local axes +Z toward face.
 def ring(y,rx,rz,cz,col,count=24,start=0,end=2*math.pi,closed=True,pleat=0):
  out=[]
  for j in range(count+(not closed)):
   a=start+(end-start)*j/count; swell=1+pleat*math.cos(a*8)
   out.append(len(P));P.append([rx*swell*math.cos(a),y+.003*math.cos(a),cz+rz*swell*math.sin(a)])
   t=.94+.06*math.cos(a*3);C.append([col[0]*t,col[1]*t,col[2]*t,1.])
  return out
 def join(a,b,closed=True,reverse=False):
  for j in range(len(a) if closed else len(a)-1):
   k=(j+1)%len(a);tri=[a[j],b[j],b[k],a[j],b[k],a[k]]
   if reverse:tri=[tri[0],tri[2],tri[1],tri[3],tri[5],tri[4]]
   I.extend(tri)
 # Rolled lip and solid sloping broad brim, separate cap profile; dark lower rim contrasts with forged crown.
 R=[ring(.123,.117,.131,.012,(.17,.183,.181)),ring(.115,.145,.161,.015,(.20,.219,.215)),ring(.121,.153,.169,.015,(.37,.389,.380)),ring(.130,.153,.169,.015,(.30,.327,.318)),ring(.141,.114,.128,.010,(.42,.444,.424)),ring(.163,.109,.122,.006,(.34,.368,.358)),ring(.208,.089,.099,.002,(.31,.339,.331)),ring(.248,.048,.055,.003,(.35,.374,.363)),ring(.261,.012,.012,.005,(.38,.406,.393))]
 for a,b in zip(R,R[1:]):join(a,b)
 tip=len(P);P.append([0,.267,.005]);C.append([.36,.39,.375,1])
 for j in range(24):I.extend([R[-1][j],tip,R[-1][(j+1)%24]])
 # Rear/side mail coif only; face forward +Z remains untouched. Broad ridges avoid tiny chain-link speckle.
 start=math.pi*.88;end=math.pi*2.12
 S=[ring(.131,.110,.119,.003,(.24,.259,.25),16,start,end,False,.012),ring(.117,.108,.119,.001,(.27,.288,.277),16,start,end,False,.022),ring(.085,.109,.118,-.003,(.22,.236,.229),16,start,end,False,.025),ring(.051,.108,.110,-.006,(.25,.267,.256),16,start,end,False,.025),ring(.018,.103,.101,-.010,(.20,.215,.209),16,start,end,False,.02),ring(.012,.099,.096,-.010,(.16,.174,.169),16,start,end,False)]
 for a,b in zip(S,S[1:]):join(a,b,False,True)
 # Thin lower coif fold and inward return, no new attachment or head/torso skin.
 U=ring(.019,.094,.091,-.010,(.16,.174,.169),16,start,end,False)
 join(S[-1],U,False,True)
 pos=np.array(P,dtype='<f4');col=np.array(C,dtype='<f4');idx=np.array(I,dtype='<u2');norm=np.zeros_like(pos)
 for t in idx.reshape(-1,3):
  v=np.cross(pos[t[1]]-pos[t[0]],pos[t[2]]-pos[t[0]]);assert np.linalg.norm(v)>1e-8
  norm[t]+=v
 lens=np.linalg.norm(norm,axis=1);assert (lens>0).all();norm=(norm/lens[:,None]).astype('<f4')
 # Confirm crown outside actual head silhouette; sample every source head-dominant vertex above brim.
 base=g['meshes'][0]['primitives'][0]['attributes'];v=old_array(base['POSITION']);j=old_array(base['JOINTS_0']);w=old_array(base['WEIGHTS_0']);h=g['skins'][0]['joints'].index(10);m=old_array(g['skins'][0]['inverseBindMatrices'])[h].reshape(4,4).T;sel=np.sum(np.where(j==h,w,0),axis=1)>.5
 head=(m@np.c_[v[sel],np.ones(sel.sum())].T).T[:,:3]
 # Node actual helmet local rotation is retained. Map rig-head source points to helmet coordinates.
 x,y,z,wq=g['nodes'][30]['rotation'];Rot=np.array([[1-2*(y*y+z*z),2*(x*y-z*wq),2*(x*z+y*wq)],[2*(x*y+z*wq),1-2*(x*x+z*z),2*(y*z-x*wq)],[2*(x*z-y*wq),2*(y*z+x*wq),1-2*(x*x+y*y)]])
 head=head@Rot
 profile=np.array([[.141,.114,.128,.010],[.163,.109,.122,.006],[.208,.089,.099,.002],[.248,.048,.055,.003],[.261,.012,.012,.005]])
 hh=head[(head[:,1]>=.142)&(head[:,1]<=.261)];r=[np.interp(hh[:,1],profile[:,0],profile[:,k])for k in (1,2,3)]
 ell=(hh[:,0]/r[0])**2+((hh[:,2]-r[2])/r[1])**2
 assert ell.max()<.96,ell.max()
 def accessor(arr,kind,ct,target):
  while len(B)%4:B.append(0)
  off=len(B);bb=arr.tobytes();B.extend(bb);vi=len(g['bufferViews']);g['bufferViews'].append({'buffer':0,'byteOffset':off,'byteLength':len(bb),'target':target})
  a={'bufferView':vi,'componentType':ct,'count':len(arr),'type':kind}
  if kind=='VEC3' and arr is pos:a.update(min=arr.min(0).tolist(),max=arr.max(0).tolist())
  ai=len(g['accessors']);g['accessors'].append(a);return ai
 # Exact original helmet material remains same family: only explicitly selected render parameters.
 mat=g['materials'][2];assert mat['pbrMetallicRoughness']['metallicFactor']<.3
 mat['pbrMetallicRoughness']['metallicFactor']=.34;mat['pbrMetallicRoughness']['roughnessFactor']=.76;mat['doubleSided']=True
 q['attributes']={'POSITION':accessor(pos,'VEC3',5126,34962),'NORMAL':accessor(norm,'VEC3',5126,34962),'COLOR_0':accessor(col,'VEC4',5126,34962)}
 q['indices']=accessor(idx,'SCALAR',5123,34963)
 # Existing exact shield face, original crest pixels and layout retained. Compress only near-white paint highlight; dark team pigment untouched.
 sm=g['materials'][5];assert sm['name']=='Shield_C' and sm['pbrMetallicRoughness']['baseColorTexture']['index']==1
 im=g['images'][1];bv=g['bufferViews'][im['bufferView']];src=oldbin[bv.get('byteOffset',0):bv.get('byteOffset',0)+bv['byteLength']]
 assert H(src)=='e85bf31b35ccd21c96fb8952838566dade21b2f5c663a8d682cd31e4db76df5a'
 pix=np.array(Image.open(io.BytesIO(src)).convert('RGBA'));rgb=pix[:,:,:3].astype(np.float64);l=(rgb@np.array([.2126,.7152,.0722]))/255;neutral=(rgb.max(2)-rgb.min(2))<38;weight=np.clip((l-.70)/.25,0,1)*neutral
 newpix=pix.copy();newpix[:,:,:3]=np.rint(rgb*(1-.13*weight[:,:,None])).astype('uint8')
 assert np.array_equal(newpix[weight==0],pix[weight==0]) and np.array_equal(newpix[:,:,3],pix[:,:,3])
 zbuf=io.BytesIO();Image.fromarray(newpix).save(zbuf,format='PNG',optimize=False,compress_level=9);png=zbuf.getvalue()
 while len(B)%4:B.append(0)
 off=len(B);B.extend(png);im['bufferView']=len(g['bufferViews']);g['bufferViews'].append({'buffer':0,'byteOffset':off,'byteLength':len(png)});im['mimeType']='image/png'
 sm['pbrMetallicRoughness']['roughnessFactor']=.91
 assert all(g[k]==oldg[k] for k in ['nodes','skins','animations','scenes','textures','samplers'])
 assert all(g['meshes'][i]==oldg['meshes'][i] for i in range(len(g['meshes'])) if i!=1)
 assert all(g['materials'][i]==oldg['materials'][i] for i in range(len(g['materials'])) if i not in (2,5))
 assert all(g['images'][i]==oldg['images'][i] for i in range(len(g['images'])) if i!=1)
 assert B[:len(oldbin)]==oldbin
 while len(B)%4:B.append(0)
 g['buffers'][0]['byteLength']=len(B);out=json.dumps(g,separators=(',',':'),ensure_ascii=False).encode();out+=b' '*(-len(out)%4)
 final=struct.pack('<4sII',b'glTF',2,28+len(out)+len(B))+struct.pack('<II',len(out),0x4e4f534a)+out+struct.pack('<II',len(B),0x004e4942)+B
 receipt={'schema':'vc-private-original-warden-kettle-helm-source-v1','actual_role':'actor:spear:0','original_license_retained':True,'source_sha256':SOURCE,'source_geometry_original':True,'candidate_sha256':H(final),'candidate_bytes':len(final),'old_helmet_triangles':316,'new_helmet_triangles':len(idx)//3,'new_helmet_vertices':len(pos),'head_dominant_source_vertices':int(sel.sum()),'tested_crown_head_vertices':len(hh),'max_head_crown_ellipse':float(ell.max()),'new_helmet_bounds':[pos.min(0).tolist(),pos.max(0).tolist()],'old_shield_rgba_sha256':H(pix.tobytes()),'new_shield_rgba_sha256':H(newpix.tobytes()),'shield_changed_pixels':int(np.any(newpix!=pix,axis=2).sum()),'source_nodes_skins_clips_meshes_other_than_helmet_exact':True,'old_buffer_bytes_exact':True,'draw_delta':0,'actual_webgpu_visual_admission':False,'public':False}
 return final,receipt
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('source',type=pathlib.Path);p.add_argument('--output',type=pathlib.Path);a=p.parse_args();raw,receipt=build(a.source.read_bytes());print(json.dumps(receipt,sort_keys=True,indent=2))
 if a.output:a.output.write_bytes(raw)
