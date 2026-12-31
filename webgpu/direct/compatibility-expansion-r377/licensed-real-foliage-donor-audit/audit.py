#!/usr/bin/env python3
"""Read exact bounded metadata and existing temporary byte witnesses, with no new network."""
from pathlib import Path
import json,hashlib,struct,zlib
D=Path(__file__).resolve().parent
TMP=Path('/tmp/vc-r377-foliage-donor-audit-raw')
def h(b):return hashlib.sha256(b).hexdigest()
def sha(p):return h(p.read_bytes())
def j(n):return json.loads((D/n).read_text())
def write(n,x):(D/n).write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
def must(x,m):
 if not x:raise RuntimeError(m)
phinfo=j('polyhaven-info.json');phfiles=j('polyhaven-files.json');pg=D/'polyhaven-2k-descriptor.gltf';g=json.loads(pg.read_text())
spec=phfiles['gltf']['2k']['gltf']
must(pg.stat().st_size==spec['size'] and hashlib.md5(pg.read_bytes()).hexdigest()==spec['md5'],'Poly Haven descriptor exact MD5')
counts=[{'material':g['materials'][p['material']]['name'],'triangles':g['accessors'][p['indices']]['count']//3,'vertices':g['accessors'][p['attributes']['POSITION']]['count']} for m in g['meshes'] for p in m['primitives']]
maps={k:phfiles[k]['2k']['png' if k=='leaves_alpha' else 'jpg'] for k in ['leaves_diff','leaves_nor_gl','leaves_rough','leaves_alpha']}
binary=next(x for k,x in spec['include'].items() if k.endswith('.bin'))
ph={'model_page':'https://polyhaven.com/a/tree_small_02','api_info':'https://api.polyhaven.com/info/tree_small_02','api_files':'https://api.polyhaven.com/files/tree_small_02','license_url':'https://polyhaven.com/license','license':'CC0','author':'Rico Cilliers','api_source_triangles':phinfo['polycount'],'official_tags':phinfo['tags'],'official_height_m':4.649933725595474,'advertised_lods':phinfo['lods'],'actual_descriptor_bytes':pg.stat().st_size,'actual_descriptor_sha256':sha(pg),'reported_descriptor_md5':spec['md5'],'actual_descriptor_md5_matches':True,'descriptor_mesh_nodes':g['nodes'],'descriptor_triangles_by_material':counts,'export_lod0_triangles':sum(q['triangles'] for q in counts),'actual_mesh_buffer_downloaded':False,'official_required_mesh_buffer_bytes':binary['size'],'official_required_mesh_buffer_md5':binary['md5'],'official_2k_gltf_full_dependency_bytes':spec['size']+sum(x['size'] for x in spec['include'].values()),'official_leaf_map_separate_files':maps,'official_matched_2k_leaf_set_min_bytes':sum(x['size'] for x in maps.values()),'other_lods_geometry_not_verified':True,'decision':'REJECT_DIRECT_GAME_DONOR','reasons':['actual direct downloadable descriptor contains only LOD0 >2M indexed triangles; 95MB shared geometry exceeds capped acquisition','LOD label on product and .blend cannot establish game-ready reduced mesh; no reduced direct glTF verified','4.65m small Burkea / wild syringa species and shape unlike mature temperate oak','direct glTF leaf material alphaMode BLEND but listed color base image is JPEG; missing separately bound opacity requires authored correction, not assumed intact alpha']}
official=j('lolipop-official-model.json')
must(official['uid']=='a5e4e64f9f1d4089bdcc6170a9333393' and official['user']['username']=='lolipop_1707' and official['license']['url']=='http://creativecommons.org/licenses/by/4.0/' and official['isDownloadable'],'exact official original model license identity')
mrows=j('forest-model-list.json');texrows=j('forest-oak-texture-list.json');headers=j('oak-texture-headers.json')
for header in headers:
 b=bytes.fromhex(header['actual_IHDR_hex'])
 must(len(b)==33 and b[:8]==b'\x89PNG\r\n\x1a\n' and b[12:16]==b'IHDR' and zlib.crc32(b[12:29])==int.from_bytes(b[29:33],'big'),'exact valid PNG header CRC')
 must(list(struct.unpack('>II',b[16:24]))==header['actual_dimensions'],'exact PNG dimensions')
 must(header['actual_http_partial_206'] and header['actual_read_bytes']==33 and not header['full_file_downloaded_or_verified'],'strict header evidence only')
geometry=[]
for p in sorted(TMP.glob('*.glb')):
 b=p.read_bytes()
 must(b[:4]==b'glTF' and struct.unpack_from('<I',b,8)[0]==len(b),'exact GLB container')
 length,typ=struct.unpack_from('<II',b,12);must(typ==0x4e4f534a,'JSON chunk')
 glb=json.loads(b[20:20+length])
 r=next(x for x in mrows if x['name']==p.name)
 blob=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
 must(blob==r['sha'] and r['size']==len(b),'actual complete matching Git blob and byte size')
 prims=[]
 for mesh in glb['meshes']:
  for q in mesh['primitives']:
   pos=glb['accessors'][q['attributes']['POSITION']];uv=glb['accessors'][q['attributes']['TEXCOORD_0']];norm=glb['accessors'][q['attributes']['NORMAL']];idx=glb['accessors'][q['indices']]
   must(q.get('mode',4)==4 and idx['count']%3==0 and pos['count']==uv['count']==norm['count'],'actual consistent indexed mesh/UV/normal counts')
   prims.append({'material':glb['materials'][q['material']]['name'],'triangles':idx['count']//3,'vertices':pos['count'],'bounds_min':pos['min'],'bounds_max':pos['max'],'attributes':sorted(q['attributes']),'uv_accessors':uv,'normal_accessor':norm,'actual_vertex_color_present':'COLOR_0' in q['attributes']})
 lo=[min(q['bounds_min'][i] for q in prims) for i in range(3)];hi=[max(q['bounds_max'][i] for q in prims) for i in range(3)]
 bindings=[]
 for mat in glb['materials']:
  pbr=mat['pbrMetallicRoughness'];images=glb['images'];textures=glb['textures']
  lookup=lambda i:images[textures[i]['source']]['uri']
  bindings.append({'material':mat['name'],'actual_alpha_mode':mat.get('alphaMode','OPAQUE'),'actual_double_sided':mat.get('doubleSided',False),'actual_color':lookup(pbr['baseColorTexture']['index']),'actual_normal':lookup(mat['normalTexture']['index']),'actual_met_rough':lookup(pbr['metallicRoughnessTexture']['index']),'actual_occlusion':lookup(mat['occlusionTexture']['index']),'actual_same_uv':all(x.get('texCoord',0)==0 for x in [pbr['baseColorTexture'],pbr['metallicRoughnessTexture'],mat['normalTexture'],mat['occlusionTexture']])})
 geometry.append({'name':p.name,'actual_geometry_split_source_url':r['download_url'],'actual_git_blob_sha1':blob,'actual_complete_bytes':len(b),'actual_complete_sha256':h(b),'actual_triangles':sum(x['triangles'] for x in prims),'actual_uv_normal_accessors':prims,'actual_bounds_min':lo,'actual_bounds_max':hi,'actual_dimensions_m':[hi[i]-lo[i] for i in range(3)],'actual_material_bindings':bindings,'actual_asset_metadata':glb['asset'],'actual_raw_file_local_only_not_in_audit_dir':True})
must(len(geometry)==5,'five distinct bounded geometry probes')
foliage=sum(x['repository_reported_full_bytes'] for x in headers if x['name'].startswith('cluster-'))
bark=sum(x['repository_reported_full_bytes'] for x in headers if x['name'].startswith('bark-'))
oak={'model_page':official['viewerUrl'],'model_api':'https://api.sketchfab.com/v3/models/'+official['uid'],'author':official['user']['displayName'],'author_profile':official['user']['profileUrl'],'original_pack_license_url':official['license']['url'],'original_pack_license':'CC-BY-4.0','original_pack_is_downloadable':official['isDownloadable'],'original_pack_all_triangles':official['faceCount'],'original_author_branch_resolution':[4096,4096],'original_author_bark_resolution':[1024,2048],'original_author_triangle_estimates':{'big':'~10K','medium':'~6K','large':'~19-24K'},'original_author_vertex_colors_described':True,'original_author_media_route': 'https://drive.google.com/drive/folders/1h5BSaebMFbxedcDKRuokD_fvVOyvq2MO?usp=sharing','split_candidate_repository':'https://github.com/danemadsen/realistic_forest','split_repository_models_listing':'https://api.github.com/repos/danemadsen/realistic_forest/contents/assets/models','split_repository_maps_listing':'https://api.github.com/repos/danemadsen/realistic_forest/contents/assets/textures/oak','split_geometry_raw_bytes':sum(x['actual_complete_bytes'] for x in geometry),'split_texture_header_bytes':sum(x['actual_read_bytes'] for x in headers),'split_foliage_full_png_metadata_bytes':foliage,'split_bark_full_png_metadata_bytes':bark,'full_pngs_not_downloaded':True,'full_pngs_not_source_hash_verified':True,'original_author_pack_bytes_not_downloaded':True,'independent_attribution_reference':'https://tangled.org/mert.tngl.sh/m2d-engine/blob/master/THIRD_PARTY_NOTICES.md','decision':'BEST_CANDIDATE_CONDITIONAL_HOLD_NOT_AN_IMPORTED_ASSET','reasons':['actual split geometry meets target big 11016 near, medium 5122 near, lower 3193/1071','actual split PNG headers confirm author-declared sizes and matching embedded material URI set: split-repo 4K foliage color with alpha channel, normal and ORM; bark 1024×2048','no complete texture payload or alpha distribution/roughness values verified, and no independent full-source-byte equivalence between original author and split repo; original pack citation required plus exact derivation attribution and any changes','original source vertex colors described but inspected split GLBs lack COLOR_0; do not silently claim original wind/AO channels preserved; obtain complete original export or explicitly approve static visual adaptation with proof','material uses BLEND; mobile deployment would need validated cutout/alpha-preserving mips and real near/mid same-camera captures before promotion','actual full candidate map bytes >8MB cap; separate licensed acquisition or author-proven compact source is required, no partial-texture substitution'],'planned_next_gate':'Obtain original author shared summer maps and selected Big1/Medium1 LOD0 and LOD2 from licensed source; verify exact SHA, decoded 4096×4096 color+alpha/normal/ORM and 1024×2048 bark sets. Make bounded, verified 2K derivatives only from actual 4K original if needed (never upscale), preserve authored matched UV/tangent and normals; keep attribution; cap two near big mature oak and other medium or existing lower LOD within native woodland geometry and current full visibility. No new game resources, ownership, positions, stock rules, blockers, or premature fake replacement.'}
write('geometry-probe.json',geometry)
files=['polyhaven-info.json','polyhaven-files.json','polyhaven-2k-descriptor.gltf','lolipop-official-model.json','forest-model-list.json','forest-texture-list.json','forest-oak-texture-list.json','oak-texture-headers.json','geometry-probe.json','audit.py']
rec={'schema':'vc-r377-foliage-donor-audit/1','source_only':True,'actual_metadata_and_bounded_geometry_inspection':True,'actual_total_geometry_download_bytes':oak['split_geometry_raw_bytes'],'actual_total_texture_header_bytes':oak['split_texture_header_bytes'],'actual_complete_texture_download_bytes':0,'no_binary_model_written_to_project':True,'no_raw_upload':True,'actual_game_renderer_changed':False,'actual_import':False,'actual_browser':False,'actual_screenshot':False,'public':False,'polyhaven':ph,'lolipop_oak':oak,'retained_metadata_files':{n:{'bytes':(D/n).stat().st_size,'sha256':sha(D/n)} for n in files}}
write('receipt.json',rec)
print(json.dumps({'receipt_sha256':sha(D/'receipt.json'),'polyhaven_actual_lod0_triangles':ph['export_lod0_triangles'],'official_mesh_buffer_bytes':binary['size'],'actual_geometry_bytes':oak['split_geometry_raw_bytes'],'actual_geometry_triangles':{x['name']:x['actual_triangles'] for x in geometry},'map_foliage_bytes':foliage,'map_bark_bytes':bark,'headers':[(x['name'],x['actual_dimensions'],x['actual_has_alpha_channel']) for x in headers]},indent=2))
