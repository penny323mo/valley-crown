from pathlib import Path
import json,hashlib,struct,sys,math
out,donors=map(Path,sys.argv[1:]);h=lambda b:hashlib.sha256(b).hexdigest();j=lambda p:json.loads(p.read_bytes())
root=j(out/'receipt.json');assert root['schema']=='vc-r213-actual-authored-flag-factory/1' and not root['failures'] and root['asset_only'] and not root['actual_world_geometry'] and not root['actual_simulation'] and not root['public'] and len(root['rows'])==6

def parse(b):
 magic,ver,size=struct.unpack_from('<4sII',b,0);assert magic==b'glTF' and ver==2 and size==len(b)
 n,t=struct.unpack_from('<II',b,12);assert t==0x4e4f534a;g=json.loads(b[20:20+n]);pos=20+n;n,t=struct.unpack_from('<II',b,pos);assert t==0x004e4942 and pos+8+n==len(b);data=b[pos+8:]
 assert len(g['meshes'])==2 and len(g['nodes'])==3 and len(g['materials'])==2 and not g.get('images') and not g.get('textures') and not g.get('animations') and not g.get('skins')
 assert g['nodes'][0].get('children')==[1,2] and g['nodes'][1].get('mesh')==0 and g['nodes'][2].get('mesh')==1
 for node in g['nodes']:assert not any(k in node for k in ('matrix','rotation','translation','scale'))
 geom=[];total=0
 for mesh in g['meshes']:
  assert len(mesh['primitives'])==1;prim=mesh['primitives'][0];assert prim['mode']==4 and set(prim['attributes'])=={'POSITION','NORMAL','COLOR_0','TANGENT'}
  row={}
  for name,idx in list(prim['attributes'].items())+[('INDICES',prim['indices'])]:
   a=g['accessors'][idx];v=g['bufferViews'][a['bufferView']];assert a.get('byteOffset',0)==0 and not a.get('normalized',False) and not a.get('sparse');o=v.get('byteOffset',0);raw=data[o:o+v['byteLength']];assert len(raw)==v['byteLength'];row[name]={'type':a['type'],'count':a['count'],'component':a['componentType'],'sha256':h(raw)}
   if name=='INDICES':
    assert a['count']%3==0;fmt={5121:'B',5123:'H',5125:'I'}[a['componentType']];ix=struct.unpack('<'+str(a['count'])+fmt,raw);assert max(ix)<g['accessors'][prim['attributes']['POSITION']]['count'];total+=a['count']//3
  geom.append(row)
 return {'geometry':geom,'triangles':total,'materials':g['materials']}
old={}
for shape,file,sha in [('central','flag-central-owner-2.glb','72fdb421d9569a0d99bc8b608c8c6ede3997016c40d84a1be71bf14056b85b78'),('outer','flag-outer-owner-1.glb','81b1c35edcbd4fafc8268d3758f6fe76abb490e8ebdc0ec93299db7c487e0ebf')]:
 b=(donors/file).read_bytes();assert h(b)==sha;old[shape]=parse(b)
assert old['central']['triangles']==748 and old['outer']['triangles']==174
red=old['central']['materials'][1];blue=old['outer']['materials'][1];stone=old['outer']['materials'][0];assert stone==old['central']['materials'][0]
hexes={-1:'#d3bd87',0:'#71a8bb',1:'#ca7266'};rows=[]
for row in root['rows']:
 shape,team=row['flag_shape'],row['flag_owner_team'];assert shape in old and team in hexes and row['flag_tint_hex']==hexes[team] and row['key']==f"flag:{shape}:team:{'neutral' if team<0 else team}" and row['category']=='static' and not row['world_geometry']
 b=(out/row['file']).read_bytes();assert len(b)==row['bytes'] and h(b)==row['sha256'];g=parse(b)
 assert g['geometry']==old[shape]['geometry'] and g['triangles']==old[shape]['triangles']==row['triangles'],row['key']
 assert g['materials'][0]==stone and g['materials'][1]['doubleSided'] and g['materials'][1]['pbrMetallicRoughness']['metallicFactor']==0 and g['materials'][1]['pbrMetallicRoughness']['roughnessFactor']==1
 if team==0:assert g['materials'][1]==blue
 elif team==1:assert g['materials'][1]==red
 else:
  def lin(x):return x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4
  expect=[lin(int(hexes[team][i:i+2],16)/255) for i in (1,3,5)]+[1]
  assert all(abs(a-b)<2e-6 for a,b in zip(g['materials'][1]['pbrMetallicRoughness']['baseColorFactor'],expect))
 assert all(abs(a-b)<2e-6 for a,b in zip(g['materials'][1]['pbrMetallicRoughness']['baseColorFactor'],row['source_materials'][1]['albedo_linear']))
 row=dict(row,actual_reusable_audit=True,actual_flag_source_factory_audit=True,actual_existing_same_shape_all_accessor_bytes_exact=True,actual_source_team_material_exact=True,actual_local_reusable_geometry_audited=True,actual_world_geometry=False,public_admission=False)
 rows.append(row)
assert len({r['key'] for r in rows})==6
(out/'independent-factory-audit.json').write_text(json.dumps({'schema':'vc-r213-independent-six-authored-flag-prototypes/1','actual_reusable_audit':True,'actual_flag_source_factory_audit':True,'source_native_receipt_sha256':h((out/'receipt.json').read_bytes()),'actual_prior_observed_donor_geometry_exact':True,'actual_prior_team_material_exact':True,'actual_neutral_source_palette_exact':True,'actual_source_factory_only':True,'world_geometry':False,'public_admission':False,'rows':rows},indent=2,sort_keys=True)+'\n')
