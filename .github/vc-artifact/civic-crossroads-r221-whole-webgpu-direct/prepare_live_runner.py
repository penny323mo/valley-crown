"""Exact source-only 4P live whole-art port. Never mutate base or launch."""
from pathlib import Path
import sys,hashlib,json,re
src,dst=map(Path,sys.argv[1:3]);expected=sys.argv[3]
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert H(src)==expected and not dst.exists()
s=src.read_text()
def once(a,b):
 global s
 assert s.count(a)==1,(s.count(a),a[:130])
 s=s.replace(a,b)
# Explicit actual qualified native bridge/config must exist before execution.
once('const sourceList=[','''// R218c requires a new actual official candidate PCK, never a frozen or original R204 packet.
const nativeWholeArt=J(path.join(D,"actual-native-whole-art-admission.json"));
assert(nativeWholeArt.schema==="vc-r218c-actual-native-whole-art-admission-v1"&&nativeWholeArt.actual_native_nonwood_wire_verified===true&&nativeWholeArt.actual_native_nonwood_optout_parity===true&&nativeWholeArt.actual_namespace_wire_verified===true&&nativeWholeArt.pck_sha256===official.pckSha256&&nativeWholeArt.actual_official_independent_audit_sha===H(read(path.join(D,"independent-actual-audit.json")))&&nativeWholeArt.native_nonwood_wire_audit_sha256==="97b630845b94a614e196ab9980f815f8a7553ab64cbaa936187446857f3b8219"&&/^[a-f0-9]{64}$/.test(nativeWholeArt.native_nonwood_wire_audit_sha256)&&!nativeWholeArt.public);
assert(asset.nonwood_apple_actual_source_verified?.source_asset_sha256==="d842a75ff1923e8558f028f36ff1bd48fe9209df06e5932aa30ec946e61ae100");
const sourceList=[''')
once('"complete-barracks-loader.mjs","current-barracks-pilot.mjs"','"complete-barracks-loader.mjs","current-barracks-pilot.mjs","keep-court-architecture.mjs","paid-settlement-architectural-mass.mjs","current-nonwood-stock-pilot.mjs","actual-topology.mjs","actual-footprint-fit.mjs"')
once('installBridge(window,{artDelta:true,','installBridge(window,{artDelta:true,nonwoodArt:true,')
once('host.art_profile="r188-current-stock";','host.art_profile="r190-current-map-art";host.nonwood_stock_art="r211b-current-nonwood-v1";Object.defineProperty(window,"ValleyCrownNewEngineSaveNamespace",{value:"vc-three-v1",writable:false,configurable:false});Object.defineProperty(host,"save_namespace",{value:"vc-three-v1",writable:false,configurable:false});')
once('woodlandAssetBase:base+"woodland/",onEvidence:', 'woodlandAssetBase:base+"woodland/",candidateKeepCourt:true,candidatePaidMass:true,candidateNonwood:true,nonwoodAssetBase:base+"nonwood/",onEvidence:')
old='x.id==="keep:0"&&x.triangles===15600&&x.actual_asset_sha==="8dea85a015a2d60c05709357174504b59c858fb79fa4050301771591a77b9f2f"&&x.actual_full_triangle_sat===true&&x.candidate_keep_envelope?.changed===true&&x.actual_geometry_scale?.every(n=>Math.abs(n-1.24)<.00001)'
new='x.id==="keep:0"&&x.triangles===18816&&x.actual_asset_sha==="8dea85a015a2d60c05709357174504b59c858fb79fa4050301771591a77b9f2f"&&x.actual_full_triangle_sat===true&&x.actual_current_occupied_cells===81&&x.actual_keep_court?.actual_parts===3&&x.actual_keep_court.selectable_entities_added===0&&x.actual_keep_court.keep_authority_unchanged===true'
once(old,new)
once('stock_art_current:s.stock_art_current,flags:', 'stock_art_current:s.stock_art_current,nonwood_stock_art_current:s.nonwood_stock_art_current,settlement_authority:s.settlement_authority,flags:')
once('receipt.actual_combined_opening_verified=true;save();','''const nw=initial.render.currentNonwoodArt,na=initial.nonwood_stock_art_current?.rows??[],nx=new Map(na.map(r=>[r.id,r]));
 ck(initial.render.actualExplicitWebGPUKeepCourtCandidate&&initial.render.actualExplicitWebGPUPaidMassCandidate&&nw?.actual_backend==="webgpu"&&nw.actual_no_backend_fallback===true&&nw.status==="PRIVATE_CURRENT_NONWOOD_ART"&&nw.held.length===0&&initial.render.actualNonwoodBaselineFallbackIds.length===0&&nw.rendered.some(r=>r.kind===0)&&nw.rendered.some(r=>r.kind===2)&&nw.rendered.every(r=>{const a=nx.get(r.stock),b=actual.get(r.stock);return a&&b&&a.kind===r.kind&&a.left===r.actual_left&&b.left===r.actual_left&&a.cells.length===r.actual_current_mask_cells&&r.actual_full_triangle_sat===true&&r.triangles===(r.kind===0?3950:2040);}),"actual live WebGPU full-current food/iron source masks and full triangle SAT; no baseline fallback");
 receipt.actual_combined_opening_verified=true;receipt.actual_live_whole_art_opening={native_authority_schema:initial.nonwood_stock_art_current.schema,actual_stock_ids:nw.rendered.map(r=>r.id),actual_same_packet_sequence:initial.sequence,actual_same_packet_tick:initial.tick,actual_webgpu:true,court_triangles:18816,paid_mass_profile_enabled:true,public:false};save();''')
once('  // Genuine cold browser restart of same isolated profile, unchanged save.','''  // Verify actual paid site in the real current displayed packet, never a captured
  // benchmark housing/barracks packet pasted into live gameplay.
  await page.waitForFunction(()=>{const g=window.__R185.game,d=g.displayedSnapshot,e=g.evidence;return d?.active&&e?.actual_backend==="webgpu"&&e.sequence===d.sequence&&e.actualCurrentBarracks?.rendered?.some(x=>x.actual_paid_barracks_mass?.actual_paid_sat===true&&d.sites.some(s=>"site:"+s.id===x.id&&s.done&&s.kind==="barracks"&&s.owner===d.seat));},null,{timeout:30000});
  const paidVisual=await state();const actualPaidRows=paidVisual.render.actualCurrentBarracks.rendered.filter(x=>paidVisual.sites.some(s=>"site:"+s.id===x.id&&s.done&&s.kind==="barracks"&&s.owner===0));ck(actualPaidRows.length>0&&actualPaidRows.every(x=>x.actual_full_triangle_sat===true&&x.triangles===4856&&x.actual_paid_barracks_mass?.actual_same_xz_projection&&x.actual_paid_barracks_mass?.actual_source_materials_unchanged),"actual own fully completed paid barracks full WebGPU mass source and no footprint change");
  receipt.actual_live_paid_art={tick:paidVisual.tick,session:paidVisual.session,sequence:paidVisual.sequence,barracks:actualPaidRows,housing:paidVisual.render.tevy.rendered.filter(x=>x.kind==="housing"&&x.actual_paid_house_mass&&paidVisual.sites.some(s=>"site:"+s.id===x.id&&s.done&&s.owner===0)),native_paid_sites:paidVisual.sites.filter(s=>s.done&&s.owner===0),public:false};save();
  await capture("actual-live-paid-whole-art","actual current paid WebGPU built village, source native current packet");
  // Genuine cold browser restart of same isolated profile, unchanged save.''')
dst.write_text(s)
print(json.dumps({'exact_runner_preimage_sha256':expected,'candidate_sha256':H(dst),'private_source_only':True,'public':False}))
