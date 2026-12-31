#!/usr/bin/env python3
"""Exact localized source-only six-player daylight rig; no engine or raster generation."""
from pathlib import Path
import hashlib,json,difflib,subprocess,tempfile,re
from PIL import Image
import numpy as np
W=Path(__file__).resolve().parent.parent;D=Path(__file__).resolve().parent
k='frontier_r46_parallel_fronts_view.gd';B=W/'vc-r361-integrated-private-source/project'/k
C=W/'vc-r366-integrated-product-prep/candidate'/k
R=W/'vc-r366-integrated-product-prep/source-receipt.json'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def h(b):return hashlib.sha256(b).hexdigest()
def need(v,m): 
 if not v:raise RuntimeError('HOLD '+m)
q=json.loads(R.read_text());need(sha(R)=='4da2b9c940bd21477bcd1f69e2d81bfe77f4cf64915878d9c8d3a5a69fcd96ed' and sha(B)==q['changed_source'][k]['before'] and sha(C)==q['changed_source'][k]['after'],'exact R361 actual and R366 sealed source path')
bi=W/'vc-r361-integrated-private-source/actual-import-receipt.json';need(sha(bi)=='176d2a89efaf241de08099160de4e939018b50b2fdc0f218b9555d23c5d6e9d1','exact actual R361 prior import')
orig=B.read_bytes();base=C.read_bytes()
start=b'# R130 private native light rig. Change only the existing physical\n';end=b'\n\nvar title_new:Button'
def span(raw):
 need(raw.count(start)==1 and raw.count(end)==1,'exact unique lighting span');return raw.index(start),raw.index(end,raw.index(start))
a,b=span(base);a0,b0=span(orig);held=base[a:b];need(held==orig[a0:b0],'R366 retains exact R361 original six lighting helper')
s=held.decode()
def rep(a,b):
 global s
 need(s.count(a)==1,'exact unique source lighting anchor '+a[:80]);s=s.replace(a,b)
rep('# No light, caster, contact geometry, postprocess or terrain shader added.','# No light, caster, contact geometry, postprocess or terrain shader added.\n# R368: daylight key from the visible-side shoulder, sky fill and gentler\n# shadow opacity. Read the fixed native camera basis once; no camera/fog writes.')
rep('const R142_LIGHTING_PROFILE="vc-r142-six-native-directional-depth/1"','''const R142_LIGHTING_PROFILE="vc-r142-six-native-directional-depth/1"
const R368_AMBIENT_COLOR=Color("#c5c9c7")
const R368_AMBIENT_ENERGY:=.67
const R368_KEY_COLOR=Color("#fff0de")
const R368_KEY_ENERGY:=1.04
const R368_KEY_ELEVATION:=50.
const R368_KEY_SHOULDER:=32.
const R368_SHADOW_OPACITY:=.84
const R368_SHADOW_BLUR:=1.35
var r368_light_rotation:Vector3=Vector3.ZERO''')
rep('r142_light_light_reason="not_attempted"','r142_light_light_reason="not_attempted";r368_light_rotation=Vector3.ZERO')
rep('''\t# Camera looking 45 degrees down; near opening ground depth 43–62 m.
\t# The old sun projects behind the castle. Same single real light now
\t# comes across the visible scene for legible lateral cast shadows.
\tr142_light_light_prior=_r142_light_sample_lighting(sun,holder)
\tvar old_mask:int=sun.light_cull_mask
\tenv.ambient_light_color=Color("#b8c1c6")
\tenv.ambient_light_energy=.49
\tsun.rotation_degrees=Vector3(-47.,40.,0.)
\tsun.light_color=Color("#ffe5c9")
\tsun.light_energy=1.15''','''\t# Actual R361 native shadow projected almost exactly sideways across the
\t# screen. Move the key to 32 degrees off the fixed viewing shoulder, so
\t# the near wall gets diffuse daylight while the side relief remains.
\tvar camera_back:Vector3=camera.global_transform.basis.z
\tvar flat_back:=Vector2(camera_back.x,camera_back.z)
\tif camera.projection!=Camera3D.PROJECTION_ORTHOGONAL or not camera_back.is_finite() or flat_back.length_squared()<.001:
\t\tr142_light_light_reason="exact_native_camera_heading_unavailable";return
\tvar camera_yaw:float=rad_to_deg(atan2(flat_back.x,flat_back.y))
\tr368_light_rotation=Vector3(-R368_KEY_ELEVATION,wrapf(camera_yaw+R368_KEY_SHOULDER,-180.,180.),0.)
\tr142_light_light_prior=_r142_light_sample_lighting(sun,holder)
\tvar old_mask:int=sun.light_cull_mask
\tenv.ambient_light_color=R368_AMBIENT_COLOR
\tenv.ambient_light_energy=R368_AMBIENT_ENERGY
\tsun.rotation_degrees=r368_light_rotation
\tsun.light_color=R368_KEY_COLOR
\tsun.light_energy=R368_KEY_ENERGY''')
rep('''\t# Modest bias reduction for contact. Never increase a pre-existing
\t# lower bias, and keep the original shadow opacity and filtering.
\tsun.shadow_bias=minf(sun.shadow_bias,.07)
\tsun.shadow_normal_bias=minf(sun.shadow_normal_bias,1.25)''','''\t# Keep the same native two-cascade shadow footprint and stable bias.
\t# Opacity and softness apply only to the existing light, not visibility.
\tsun.shadow_bias=minf(sun.shadow_bias,.07)
\tsun.shadow_normal_bias=minf(sun.shadow_normal_bias,1.25)
\tsun.shadow_opacity=R368_SHADOW_OPACITY
\tsun.shadow_blur=R368_SHADOW_BLUR''')
rep('r142_light_sun.rotation_degrees.is_equal_approx(Vector3(-47.,40.,0.)) and r142_light_sun.light_color.is_equal_approx(Color("#ffe5c9")) and is_equal_approx(r142_light_sun.light_energy,1.15) and r142_light_environment.environment.ambient_light_color.is_equal_approx(Color("#b8c1c6")) and is_equal_approx(r142_light_environment.environment.ambient_light_energy,.49)','r142_light_sun.rotation_degrees.is_equal_approx(r368_light_rotation) and r142_light_sun.light_color.is_equal_approx(R368_KEY_COLOR) and is_equal_approx(r142_light_sun.light_energy,R368_KEY_ENERGY) and r142_light_environment.environment.ambient_light_source==Environment.AMBIENT_SOURCE_COLOR and r142_light_environment.environment.ambient_light_color.is_equal_approx(R368_AMBIENT_COLOR) and is_equal_approx(r142_light_environment.environment.ambient_light_energy,R368_AMBIENT_ENERGY) and is_equal_approx(r142_light_sun.shadow_opacity,R368_SHADOW_OPACITY) and is_equal_approx(r142_light_sun.shadow_blur,R368_SHADOW_BLUR)')
rep('"schema":R142_LIGHTING_PROFILE,"actual_current_light_properties_bound":active','"schema":R142_LIGHTING_PROFILE,"daylight_revision":"R368","configured_key_offset_from_fixed_native_camera_deg":R368_KEY_SHOULDER,"configured_key_elevation_deg":R368_KEY_ELEVATION,"configured_target_rotation":[r368_light_rotation.x,r368_light_rotation.y,r368_light_rotation.z],"actual_current_light_properties_bound":active')
candidate=base[:a]+s.encode()+base[b:]
need(candidate!=base and candidate[:a]==base[:a] and candidate[a+len(s.encode()):]==base[b:],'exact isolated span only')
# Guard authority and fog by byte identity outside exact helper; assert unchanged body/geometry and placement.
need(all(x in candidate for x in (b'_r142_light_apply_lighting()',b'r366_horse',b'frontier_r142_six_materials.gd')),'exact existing mount/next art integration retained')
# Verify original ownership gate and every gameplay/visibility API outside helper remains.
before=held.decode();after=s
gate=re.search(r'\tif env==null .*?\n\t\tr142_light_light_reason="exact_original_native_light_held";return',before,re.S).group()
need(gate in after,'strict original environment/source proof retained')
need(not re.search(r'sun\.(?:shadow_enabled|light_cull_mask)\s*=(?!=)',after) and 'env.background' not in after and 'camera.position=' not in after and 'camera.look_at' not in after and 'sight_now' not in after and 'fog_enabled' not in after,'no new visibility/camera/background/caster authority')
need(not any(line.startswith(' ') for line in after.splitlines() if line.strip()),'tabs consistent with source')
p=D/k;p.write_bytes(candidate)
def makepatch(a,b,p):
 p.write_bytes(b''.join(difflib.diff_bytes(difflib.unified_diff,a.splitlines(keepends=True),b.splitlines(keepends=True),fromfile=('a/'+k).encode(),tofile=('b/'+k).encode())))
 with tempfile.TemporaryDirectory() as td:
  tmp=Path(td)/k;tmp.write_bytes(a)
  for rev,expected in [(False,b),(True,a)]:
   x=subprocess.run(['patch','--batch','--fuzz=0','-p1','-R' if rev else '--forward','-i',str(p)],cwd=td,capture_output=True);need(x.returncode==0 and tmp.read_bytes()==expected and b'offset' not in x.stdout and b'fuzz' not in x.stdout,'exact reversible patch')
makepatch(base,candidate,D/'source.patch')
# Independently read the actual original-pixel comparison, not a fabricated rendering.
raw=W/'vc-r361-actual-house-keep-product-comparison/keep-R361-after-original.png';full=W/'vc-r361-six-paid-house-stages-browser-proof/actual-next-six-opening-1280x720.png';proof=W/'vc-r361-six-paid-house-stages-browser-proof/receipt.json';j=json.loads(proof.read_text())
L=j['receipts']['actual_current_house_builder_progress']['n']['r142_native_lighting'];need(L['actual_current_light_properties_bound'] and L['actual_live_light']['shadow_opacity']==1 and abs(L['actual_live_light']['ambient_energy']-.49)<1e-6,'actual prior live six lighting binding')
img=np.asarray(Image.open(raw).convert('RGB'));regions={'near_facade_dark':[51,104,89,143],'lit_outer_wall':[152,113,178,146],'actual_cast_shadow':[10,96,35,132],'near_open_grass':[188,158,219,181]}
samples={}
for n,(x0,y0,x1,y1) in regions.items():
 Y=img[y0:y1,x0:x1].astype(float)@np.array([.2126,.7152,.0722]);samples[n]={'original_crop_rect':[x0,y0,x1,y1],'median_luma8bit':float(np.median(Y)),'p10_p90_luma8bit':[float(x) for x in np.percentile(Y,[10,90])]}
r={'schema':'vc-r368-six-daylight-art-source-only/1','exact_R361_actual_import_sha256':sha(bi),'exact_R366_overlay_sha256':sha(R),'actual_R361_raw_keep_crop_sha256':sha(raw),'actual_R361_full_opening_sha256':sha(full),'actual_R361_browser_receipt_sha256':sha(proof),'actual_R361_crop_native_pixels':[int(img.shape[1]),int(img.shape[0])],'actual_R361_original_pixel_sample_diagnostics_not_material_measurement':samples,'actual_R361_live_lighting':L['actual_live_light'],'actual_R361_ground_shadow_projection_px_per_world_height':L['actual_ground_shadow_projection_per_world_height_logical_px'],'target_parameters':{'ambient_color':'#c5c9c7','ambient_energy':.67,'key_color':'#fff0de','key_energy':1.04,'key_elevation_deg':50,'key_fixed_camera_shoulder_deg':32,'shadow_opacity':.84,'shadow_blur_request':1.35,'shadow_softness_web_effect_unverified':True,'shadow_splits':2,'shadow_split_1':.36,'shadow_max_distance_retained':100},'changed_source':{k:{'before':sha(C),'after':sha(p),'bytes':p.stat().st_size,'from':str(p.relative_to(W)),'patch':str((D/'source.patch').relative_to(W)),'patch_sha256':sha(D/'source.patch'),'exact_forward_inverse':True}},'exact_R361_R366_prior_lighting_helper_sha256':h(held),'exact_changed_helper_sha256':h(s.encode()),'source_before_span':[a,b],'same_source_bytes_outside_surgical_span':True,'exact_original_scope_gate_retained':True,'new_light_count':0,'changed_native_fog_or_visibility':False,'changed_native_camera':False,'changed_shadow_caster_geometry':False,'changed_resources_or_gameplay':False,'fog_or_offmap_background_not_modified':True,'actual_raster':False,'actual_import':False,'actual_runtime':False,'source_only':True,'public':False}
(D/'source-receipt.json').write_text(json.dumps(r,indent=2,sort_keys=True)+'\n');print('R368 SOURCE_ONLY',sha(D/'source-receipt.json'),sha(p))
