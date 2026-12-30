from pathlib import Path
d=Path(__file__).parent
s=(d.parent/'vc-r105-native-civic-gameplay-web/capture_once.py').read_text().replace('R105','R108').replace('r105','r108')
s=s.replace("vc-r101-native-lush-overlapping-woodland/1","vc-r107-native-official-2k-lush-woodland/1")
a=s.index(' need(civic[\'schema\']')
b=s.index(' need(h[\'native_ground_actual_bound\']',a)
s=s[:a]+''' need(civic['schema']=='vc-r102-private-native-civic-preview/1' and not civic['actual_view_active'] and not civic['normal_match_replacement_allowed'] and not civic['release_qualified'] and not civic['actual_material_rows'],'visually rejected hall-and-tower experiment is inactive')
 need(g['actual_visible_detail'] and g['original_visible_query_body_retained'] and g['source_triangles']==15600 and g['old_query_triangles']==8570 and len(g['native_2k_structural_slots'])==1 and g['native_2k_structural_slots'][0]['diffuse_pixels']==2048,'actual current mature castle and native query')
 walls=g['actual_curtain_masonry'];need(len(walls)==2 and {x['slot'] for x in walls}=={0,1} and all(x['mesh_triangles']==2534 and [x['diffuse_pixels'],x['normal_pixels'],x['arm_pixels']]==[2048,1024,1024] and abs(x['world_uv_scale']-.68)<.0001 and all(abs(v-u)<.0001 for v,u in zip(x['tint'],[.78,.81,.80] if x['slot']==0 else [.91,.92,.88])) for x in walls),'actual two current darker HD original curtain slots')
 need(len(arch['current_onscreen_castle_roles'])==3 and lead['actual_bound'] and lead['actual_diffuse_normal_arm_dims']==[2048,256,256],'actual current original keep roles and genuine lead roof')
 paving=t['native_original_cobblestone'];need(paving['actual_bound'] and paving['same_material_shader_and_legal_masks'] and len(paving['actual_rows'])==3,'actual current 2K cobblestone and legal native masks')
 pins={'diff':'cb290db525b86cb9ce398fc42b5547ee79943b68fa2e35c9cf2c4ad3abd3f3bc','normal':'f4a33714608a5ebf0895084a3821d64619f3e565f8840716177cd5be9655f50b','arm':'933b01765a5eb4851ce00eec7d657e005a89a0e5d45ab562cac999f36b16875a'}
 need(all(paving['actual_rows'][k]['actual_pixels']==[2048,2048] and paving['actual_rows'][k]['source_sha256']==v for k,v in pins.items()),'actual three exact 2K cobblestone sources')
'''+s[b:]
s=s.replace("e['actual_leaf_source_dimensions']=={'spruce':1024,'beech':512}","e['actual_leaf_source_dimensions']=={'spruce':2048,'beech':2048} and e['actual_hd_bark_mip_textures_bound'] and e['actual_bark_source_dimensions']=={'spruce':[512,2048],'beech':[1024,2048]}")
s=s.replace("g['source_color_grade_alpha_preserved'] for g in groves","g['source_color_grade_alpha_preserved'] and g['actual_2k_surface_texture_groups']=={'leaf_groups':{'beech':2,'spruce':1},'bark_groups':{'beech':1,'spruce':2},'actual_all_bound':True} for g in groves")
s=s.replace("x['actual_ground_source_pixels']==[2048,2048] for x in rows","x['actual_ground_source_pixels']==[2048,2048] and x['actual_existing_gate_stone_pixels']==2048 for x in rows")
s=s.replace("'native_detailed_keep_inactive':g,'native_architecture_hd_inactive':arch,'native_lead_roof_inactive':lead","'native_detailed_keep':g,'native_architecture_hd':arch,'native_lead_roof':lead,'native_original_cobblestone':paving")
s=s.replace("viewport={'width':960,'height':540}","viewport={'width':1280,'height':720}")
s=s.replace("physical['rect']==[0,0,960,540] and [physical['width'],physical['height']]==[960,540]","physical['rect']==[0,0,1280,720] and [physical['width'],physical['height']]==[1280,720]")
s=s.replace('actual native backing and CSS both 960x540','actual native backing and CSS both 1280x720').replace("image.size==(960,540)","image.size==(1280,720)").replace('actual native compositor 960x540','actual native compositor 1280x720').replace("'raster':[960,540]","'raster':[1280,720]")
s=s.replace("actual-r108-native-civic-gameplay-battle.png","actual-r108-native-hd-materials-battle-1280x720.png")
a=s.index('&&n.native_private_civic?.actual_view_active')
b=s.index('}",timeout=90000',a)
s=s[:a]+"""&&n.native_private_civic?.actual_view_active===false&&n.native_private_civic?.normal_match_replacement_allowed===false&&n.native_detailed_keep?.actual_visible_detail&&n.native_detailed_keep?.actual_curtain_masonry?.length===2&&n.native_architecture_hd?.current_onscreen_castle_roles?.length===3&&n.native_lead_roof?.actual_bound&&n.native_original_cobblestone?.actual_bound&&n.native_original_cobblestone?.actual_rows?.diff?.actual_pixels?.[0]===2048&&n.native_environment?.actual_active_grove_count===2&&n.native_environment?.actual_hd_bark_mip_textures_bound&&n.native_environment?.actual_leaf_source_dimensions?.beech===2048&&n.native_environment?.actual_leaf_source_dimensions?.spruce===2048&&n.tick>=40&&n.native_environment?.ground_material_profile==='vc-r95-original-photo-relief-2k/1'&&n.native_environment?.normal_source_pixels?.[0]===2048&&n.native_environment?.normal_source_pixels?.[1]===2048"""+s[b:]
# Preserve differing logical viewport if same 16:9 projection, not claim equal resolution.
s=s.replace("def identity(n):",'''def camera(n):
 v=n['view'];r=v['logical_rect'];return ({k:x for k,x in v.items() if k!='logical_rect'},r[2]/r[3])
def identity(n):''')
a=s.index('   # Exact R100 genuine opening')
b=s.index('   result[\'followup_command\']',a)
s=s[:a]+'''   # Prior R105 actual rejected opening preserved, never treat as a quality pass.
   old_path=D.parent/'vc-r105-native-only-browser-proof/receipt.json'
   need(sha(old_path)=='d22676aed25af9ff304b0662289cd4845be1fd2ce4716e87f6505f8d9ff9ac65','exact R105 actual comparison receipt')
   old=json.loads(old_path.read_text());oldq=old['screenshot_pre_q'];oldn=old['screenshot_post_q']['readback']['native'];oldpre=oldq['readback']['native']
   old_img=old_path.parent/old['screenshot']['path']
   need(sha(old_img)==old['screenshot']['sha256'] and old['screenshot']['qualified'] and old['native_opening_pass'],'actual old R105 raster verified; art direction HOLD remains')
   same_camera=camera(oldpre)==camera(oldn)==camera(n0)==camera(cap_native)
   result['r105_comparison']={'old_screenshot':str(old_img),'old_sha256':sha(old_img),'old_visual_quality_hold':'actual R105 low hall/tower silhouette rejected','same_camera_projection_and_aspect':same_camera,'same_css_and_backing':False,'old_raster':old['screenshot']['raster'],'new_raster':result['screenshot']['raster'],'old_tick_bracket':[oldpre['tick'],oldn['tick']],'new_tick_bracket':[n0['tick'],cap_native['tick']],'old_sequence_bracket':[oldpre['sequence'],oldn['sequence']],'new_sequence_bracket':[n0['sequence'],cap_native['sequence']],'exact_image_tick_not_observed':True,'same_simulation_tick_not_claimed':True,'actual_screenshots_not_mockups':True}
   if result['screenshot']['qualified'] and same_camera:
    old_box=(315,100,680,435);new_box=(420,133,907,580)
    before=a.out/'01-before-r105-actual-960-crop.png';after=a.out/'02-after-r108-actual-1280-crop.png';down=a.out/'03-after-r108-downsampled-only-960-comparison.png'
    with Image.open(old_img) as im0,Image.open(img) as im1:
     need(im0.size==(960,540) and im1.size==(1280,720),'real different source raster dimensions for corresponding region')
     im0.crop(old_box).save(before);im1.crop(new_box).save(after)
     im1.resize((960,540),Image.Resampling.LANCZOS).crop(old_box).save(down)
    result['actual_comparison_crops']={'old_native_crop_box':list(old_box),'new_native_corresponding_crop_box':list(new_box),'before_sha256':sha(before),'after_sha256':sha(after),'normalized_new_only_sha256':sha(down),'before_path':before.name,'after_path':after.name,'normalized_new_only_path':down.name,'native_crops_not_resized':True,'new_only_downsampled_for_comparison':True,'old_never_upscaled':True,'no_enhancement':True,'same_camera_projection_and_aspect':True,'source_tick_brackets':[result['r105_comparison']['old_tick_bracket'],result['r105_comparison']['new_tick_bracket']],'exact_image_tick_not_observed':True}
   persist()
'''+s[b:]
(d/'capture_once.py').write_text(s)
