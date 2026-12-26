from pathlib import Path
import hashlib,sys,json,shutil
P,F,W,B,M,O=map(Path,sys.argv[1:7])
H=lambda b:hashlib.sha256(b).hexdigest()
def row(b):return {'bytes':len(b),'sha256':H(b)}
def one(s,a,b):
 assert s.count(a)==1,(a,s.count(a))
 return s.replace(a,b,1)
def read(p,h):
 b=p.read_bytes();assert H(b)==h,(p,H(b),h);return b
co=read(P/'combined-count-overlay-receipt.json','4aae8ee35f4964e56a4beb599594325a9196efce518ece426e3377b930a9180e')
ui=read(P/'combined-compact-ui-receipt.json','43ff3244e10306667a58af9ab8859f2334b638dd394980834ea181bd315ab512')
c,u=json.loads(co),json.loads(ui)
m=json.loads(read(M,'aaec578a6686e8f315be0d592ec5f08e241364216651fe92e817ca31f1ab9796'))
assert len(c['added'])==18 and len(u['added'])==3 and not c['changed'] and not u['changed']
assert u['actual_existing_count_overlay_sha256']==H(co)
assert c['added']['runtime/tevy-pilot-count.mjs']['sha256']=='9b5a18c091fb4a7ff23cf5f73819e72e4072ae1824113d580d24acafac0aab0b'
for n,h in {'main-keep-detail.mjs':'85625c154f939405187fadb990f95263f824d0461f11a1362467556daa8b3fe9','mature-fortress-geometry.mjs':'e0416970d845334baaf6460fe302634f5d78999ac58de278b61509953c2f8355','keep-court-architecture.mjs':'cab880ddf95140cebccc499b006b75e9cb3df1746796a519b7b5f2073bc65a17','actual-footprint-fit.mjs':'fbfe938423ea927408632fbcb9ab83e534f054766ea6f9882f7b7d4ea7874eb3','actual-topology.mjs':'6f1795f981d4b130f51a9c8605facb99c050403f7646ca92fc5f8d1ce626543a'}.items():
 assert m['files']['runtime/'+n]['sha256']==h
cf={k:(P/'count-delta'/k).read_bytes() for k in c['added']}
uf={k:(P/'ui-delta'/k).read_bytes() for k in u['added']}
assert all(row(v)==c['added'][k] for k,v in cf.items()) and all(row(v)==u['added'][k] for k,v in uf.items())
src={
'count-original-warden-v2-court.mjs':(W,'96e0417fb5bccdf2ae0c2e133503a211759c81034d4d1df73b8b53124b1b8bdc'),
'original-warden-great-hall.mjs':(W,'bdf3035770694781a7b34c4af32ebd7f1f343ab708d88147306dfb4477171b73'),
'original-warden-great-hall-geometry.mjs':(W,'6bbff8ce26470be61ceda835d301b45e389c323340e9be673123b34125aacdb0'),
'count6-axial-gate-hall-runtime.mjs':(W,'f29160b89ca4c6672094498eb3ce281fd8fe0c62559ce304a761e03881d45f8e'),
'count6-axial-gate-hall-geometry.mjs':(W,'a804de4adc22018c659a4e1f27e60b4f1aec9f8ee557a8800d071cfc1be33eac'),
'tevy-pilot-count-warden-ward-batch.mjs':(B,'a827195f02fe83f986da16db482da35affc9472f3e352fd2bff63dfca398388f'),
'exact-court-static-batch.mjs':(B,'842633e075bcd1e5e4806082f3735e70124aaec28795628c35fbf7df70d76712'),
}
added={'runtime/'+n:read(p/n,h) for n,(p,h) in src.items()}
host=read(P/'ui-delta/runtime/hosted-integrate-count-console-v2.mjs','728c4eda9a27efec92687bcdcf778ecb36eb8e3e41bf867e5e41f053f79e796d').decode()
host=one(host,'import {createTevySettlementPilot as createSettlement} from "./tevy-pilot-count.mjs";','import {createTevySettlementPilot as createSettlement} from "./tevy-pilot-count.mjs";\nimport {createTevySettlementPilot as createCountWardenSettlement} from "./tevy-pilot-count-warden-ward-batch.mjs";')
host=one(host,'candidateConnectedRoad=false})','candidateConnectedRoad=false,candidateCountWarden=false})')
host=one(host,' if(typeof candidateMatureCountCanopy',' if(typeof candidateCountWarden!=="boolean"||candidateCountWarden&&(![2,6].includes(mapCount)||expectedBackend!=="webgpu"||!terrainAssetBase||!barracksBase))throw Error("HOLD explicit exact count Warden live scope");\n if(typeof candidateMatureCountCanopy')
host=one(host,'countAwarePilots:{createSettlement,createWoods:','countAwarePilots:{createSettlement:candidateCountWarden?(o=>createCountWardenSettlement({...o,candidateCountWarden:true,candidateCountWardenBatch:mapCount===2,terrainAssetBase,barracksBase})):createSettlement,createWoods:')
added['runtime/hosted-integrate-count-console-warden-v2.mjs']=host.encode()
assert not (set(added)&(set(cf)|set(uf)|set(m['files'])))
old_ui_hash=H(ui)
u.update({'schema':'vc-r727-private-combined-count-fixed-console-warden-live/1','actual_prior_fixed_ui_receipt_sha256':old_ui_hash,'actual_candidate_warden_default_off':True,'actual_prior_signed_warden_frozen_scope_only':True,'actual_live_warden_pending':True,'actual_original_18_plus_3_source_bytes_unchanged':True,'added':{k:row(v) for k,v in {**uf,**added}.items()}})
newui=(json.dumps(u,sort_keys=True,indent=2)+'\n').encode()
driver=read(F,'89ced00db40099ec4955e9182c1080ba00802b269694cb7253c9839e45335470').decode()
driver=one(driver,'43ff3244e10306667a58af9ab8859f2334b638dd394980834ea181bd315ab512',H(newui))
driver=one(driver,'vc-r727-private-count-combined-canopy-road-fixed-console-live/1','vc-r727-private-count-combined-warden-canopy-road-fixed-console-live/1')
driver=one(driver,'/runtime/hosted-integrate-count-console-v2.mjs','/runtime/hosted-integrate-count-console-warden-v2.mjs')
driver=one(driver,'candidateConnectedRoad:true,drawLease','candidateConnectedRoad:true,candidateCountWarden:true,drawLease')
driver=one(driver,'roadAuthority:s.terrain_art_current,woodRows','settlement:s.settlement_authority,keeps:s.keeps,roadAuthority:s.terrain_art_current,woodRows')
driver=one(driver,'e.draws>175','!(e.draws>0&&e.draws<=(count===2?196:175))')
driver=one(driver,'  const x=e.currentWoodsArt;', '''  const own=e.tevy?.rendered?.find(r=>r.id==="keep:0"),src=a.settlement?.rows?.find(r=>r.key==="keep:0"),nk=a.keeps?.find(r=>r.id===0&&r.team===0&&r.alive),wa=own?.actual_count_specific_original_warden,b=own?.actual_count2_exact_ward_batch;
  if(!own||!src||!nk||!wa||a.settlement.schema!=="vc-r183-settlement-authority/1"||!a.settlement.eligible||src.team!==0||!src.complete||src.id!==0||src.cells.length!==(count===2?81:60)||own.actual_current_occupied_cells!==src.cells.length||!own.actual_full_triangle_sat||own.triangles!==(count===2?8292:5036)||JSON.stringify(own.world)!==JSON.stringify(src.pose.world)||JSON.stringify(own.world)!==JSON.stringify(nk.world)||Math.abs(own.yaw-src.pose.yaw)>1e-6||Math.abs(own.yaw-nk.yaw)>1e-6||e.tevy.held.length||e.tevy.rendered.some(r=>r.id!=="keep:0"&&(r.actual_count_specific_original_warden||r.actual_count2_exact_ward_batch)))return false;
  if(!e.lighting?.within_target_texel||e.lighting.shadow_world_units_per_texel>.04||!e.lighting.actual_current_visibility_unchanged||!e.lighting.actual_camera_unchanged||!e.lighting.actual_entities_unchanged)return false;
  const occ=Buffer.from(a.terrain.current_b64,"base64");
  if(src.cells.some(([x,z])=>occ[(z+a.terrain.radius)*a.terrain.width+x+a.terrain.radius]!==255))return false;
  if(count===2){if(!wa.actual_original_warden_hall||wa.actual_original_warden_hall.actual_original_authored_triangles!==3626||wa.actual_original_warden_hall.actual_supported_roof_planes!==13||!wa.actual_original_warden_hall.actual_exact_outer_gate_and_annexes_retained||wa.selectable_entities_added!==0||!b||b.sourceTriangles!==2054||b.actualAfterTriangles!==2054||b.sourceMeshes!==14||b.actualAfterMeshes!==9||b.groups.length!==1||b.groups[0].material!=="wood_l2"||b.groups[0].sourceMeshes!==6||b.actualBatchSourceTriangles!==92||b.actualQuantizedSourceVerticesDecoded!==168||!b.actualSourceMaterialIdentity||!b.actualRawUVColorNormalizationPreserved||!b.actualOriginalIndexedWinding||!b.actualTransformedAttributeBytesEqual||b.actualRootLocalMaxPositionError>2e-6||b.actualRootLocalMaxNormalError>2e-6)return false;}
  else if(b||!wa.actualOriginalAxialGateHall||wa.actualPhysicalNativeCells!==60||wa.actualCentralTriangles!==3626||wa.actualOuterTriangles!==1408||wa.actualPavingTriangles!==2||wa.actualOpenGateClearWidth!==1.42||wa.actualOriginalGateCurtainSegments!==8||wa.actualOriginalBastions!==7||!wa.actualNoFakeNativeAuthority||!wa.actualNoModelCollisionFogCameraMutation)return false;
  const x=e.currentWoodsArt;''')
driver=one(driver,'rec.complete=true;rec.actual_combined_count_art_live_pending=false;', 'rec.complete=true;rec.actual_count_warden_live_authority_pass=true;rec.actual_count_warden_draw_cap=count===2?196:175;rec.actual_combined_count_art_live_pending=false;')
driver=driver.encode()
print(json.dumps({'host':row(host.encode()),'ui_receipt':row(newui),'driver':row(driver),'new_sources':{k:row(v) for k,v in added.items()}},sort_keys=True,indent=2))
if str(O)!='-':
 assert not O.exists();O.mkdir(parents=True)
 for tag,files in [('ui-delta',{**uf,**added}),('count-delta',cf)]:
  for k,v in files.items():
   q=O/tag/k;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(v)
 (O/'combined-count-overlay-receipt.json').write_bytes(co)
 (O/'combined-compact-ui-receipt.json').write_bytes(newui)
 (O/'run-warden-combined-context.cjs').write_bytes(driver)
