#!/usr/bin/env python3
"""Read-only static source/last actual PCK analysis. No fake future actual receipts."""
from freeze_after_actual_import import *
import shutil
from PIL import Image
sys.path.insert(0,'/tmp/vc-r55-prep/native-four-integration')
from inspect_spacing_pck import Pack
q,s,old,bf,bi,new,nf,delta=static();p=Pack(OLD_PACK);a=read(OLD_EXPORT,OLD_EXPORT_SHA)['audit']
gdc=sorted(k for k in p.entries if k.endswith('.gdc'));shaders=sorted(k for k in p.entries if k.endswith('.gdshader'))
need(len(gdc)==752 and len(shaders)==45 and len(a['raw_native_hd_sources'])==151 and len(a['packed_imports'])==405,'exact R366 actual packed counts')
h=lambda v:hashlib.sha256(v).hexdigest()
packed_hash={k:h(p.read(k)) for k in sorted(p.entries)}
need(all(packed_hash[k]==old[k] for k in shaders) and all(packed_hash[k]==v==old[k] for k,v in a['raw_native_hd_sources'].items()) and all(packed_hash[k]==v==bi[k] for k,v in a['packed_imports'].items()),'complete original raw/compiled/imported pack comparator')
need(packed_hash['.godot/uid_cache.bin']==bf['.godot/uid_cache.bin'],'exact packed 1201 UID raw bytes')
scripts={k:{'before_source_sha256':v['before'],'future_source_sha256':v['after'],'prior_gdc':p.remap(k),'prior_gdc_sha256':packed_hash[p.remap(k)],'actual_future_GDSC_verified':False} for k,v in delta.items() if k.endswith('.gd')}
shader='frontier_r142_six_ground.gdshader';need(not any(k.endswith('.gdshader') for k in delta) and packed_hash[shader]==old[shader]==new[shader] and 'const SHADER_SHA="'+new[shader]+'"' in (BASE/'project/frontier_r142_six_materials.gd').read_text(),'exact retained shader owner and unchanged shader bytes')
# Historical prior R361->R366 non-source scene changes inspected bytewise.
historic=Pack(Path('/tmp/vc-r361-native-export-artifacts/output/frontier-r359-native-playable-private.pck'))
scene_offsets={}
for k in p.entries.keys()&historic.entries.keys():
 if not k.endswith('.scn') or packed_hash[k]==h(historic.read(k)):continue
 x,y=historic.read(k),p.read(k);off=[i for i,(u,v) in enumerate(zip(x,y)) if u!=v]
 need(len(x)==len(y) and off==list(range(off[0],off[0]+4)),'actual observed scene 4-byte field only')
 scene_offsets[k]={'length':len(x),'offset':off[0],'actual_prior_bytes':x[off[0]:off[0]+4].hex(),'actual_current_bytes':y[off[0]:off[0]+4].hex()}
allowed={'.godot/exported/133200997/export-0de862f8063d83513ef3b67f919bf3b5-frontier_r46_parallel_fronts_view.scn':(717,541),'.godot/exported/133200997/export-d1fc1255a90bb8c6da5f646fec466a89-frontier_r62_duel_art_view.scn':(707,531)};need(all(k in allowed and (v['length'],v['offset'])==allowed[k] for k,v in scene_offsets.items()),'only known actual scene serializer fields')
# Conservative next workspace/export sizes computed by exact source ledgers (metadata may change at import -> recalculate).
import re
def immutable(k):return k.startswith('art/') and Path(k).suffix.lower() in {'.bin','.jpg','.jpeg','.png','.webp','.glb','.gltf','.bmp','.tga','.exr','.hdr','.dds','.ktx','.ktx2','.ogg','.wav','.mp3','.ttf','.otf'}
copied=sum((BASE/'project'/k).stat().st_size for k in bf if not immutable(k))
delta_lengths=sum((W/v['from']).stat().st_size-(BASE/'project'/k).stat().st_size for k,v in q['changed_source'].items())
z=Path('/tmp/vc-r39-work/native/data/godot/export_templates/4.6.3.stable/web_nothreads_release.zip')
workspace_need=copied+delta_lengths+z.stat().st_size+128*1024**2
tmp_need=sum(v['bytes'] for v in read(OLD_EXPORT)['files'].values())+4*1024**2+128*1024**2
print(json.dumps({'schema':'vc-r379-conditional-split-export-source-only-audit/1','actual_R366_prior_pack_sha256':OLD_PACK_SHA,'actual_R366_prior_export_sha256':OLD_EXPORT_SHA,'actual_R379_conditional_overlay_sha256':R,'actual_source_import_seal_sha256':SE,'actual_prior_runtime_entry_count':len(p.entries),'actual_prior_runtime_path_hashes':packed_hash,'actual_prior_raw_count':151,'actual_prior_compiled_count':752,'actual_prior_packed_import_count':405,'actual_prior_shader_count':45,'expected_future_compiled_paths_changed':scripts,'expected_future_raw_shader_delta':{},'expected_remaining_compiled_count':744,'expected_remaining_shader_count':45,'expected_source_import_full_count':[2667,810,3569],'exact_observed_historical_scene_metadata_fields':scene_offsets,'workspace_future_guard_estimate':workspace_need,'tmp_future_guard_estimate':tmp_need,'workspace_free_at_source_audit':shutil.disk_usage(W).free,'tmp_free_at_source_audit':shutil.disk_usage('/tmp').free,'actual_export':False,'actual_import':False,'actual_runtime':False,'actual_browser':False,'public':False},indent=2,sort_keys=True))
