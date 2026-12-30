/* Current R263 native own masonry role gate. No broad art/mature/forest/lighting
   predicate substitutes for the direct current receipt. Its own native receipt
   is in the art packet, so the existing exact 1500ms art stamp is mandatory. */
function actualMasonry(q,args){
 const n=q.readback?.native,t=q.title,k=t?.native_detailed_keep,r=k?.r263_original_fort_masonry,now=performance.now(),view=n?.view,own=n?.keeps?.filter(x=>x.id===0&&x.team===0&&x.alive===true)??[];
 const stamp=actualNativeStrictGates(q,{requireArtStamp:true,targetBacking:[1280,720]});
 const dims=x=>x?.diffuse_pixels===2048&&x?.normal_pixels===2048&&x?.arm_pixels===2048;
 const roles=r?.actual_roles??[],struct=k?.native_2k_structural_slots??[],curtain=k?.actual_curtain_masonry??[];
 const same=(x,y)=>JSON.stringify(x)===JSON.stringify(y),liveRoles=roles.length===3&&[['stone_l1',7232],['curtain_wall',400],['curtain_cap',2134]].every(([role,triangles])=>roles.filter(x=>x.role===role&&x.triangles===triangles&&dims(x)&&x.same_original_mesh_pose_layers_shadows===true).length===1);
 // Only a projected center aid, not a measured geometry pixel mask.
 let center=null;
 if(own.length===1&&currentValidNativeCamera(view)&&Array.isArray(own[0].world)&&own[0].world.length===3&&own[0].world.every(Number.isFinite)&&view.keep_aspect===1){
  const rel=own[0].world.map((x,i)=>x-view.position[i]);const dot=(a,b)=>a.reduce((sum,x,i)=>sum+x*b[i],0),scale=720/view.orthographic_size;
  center=[640+scale*dot(rel,view.basis[0]),360-scale*dot(rel,view.basis[1])];
 }
 const material={nativeKeep:k??null,originalMasonry:r??null};
 const gates={freshExactNativeHostAndCurrentArt:stamp.all===true,hostThresholdUnchanged:q.readback?.freshness?.thresholdMs===1500,currentAuthoritativeOwnKeep:own.length===1,actualOwnCastleVisible:k?.actual_visible_detail===true&&k?.own_seat===0,currentOriginalQueryRetained:k?.original_visible_query_body_retained===true&&k?.old_query_triangles===8570,exactOriginalNativeMesh:k?.schema==='vc-r78-native-detailed-keep-bindings/1'&&k?.source_asset_sha256==='111aa8bbca34c97157c9ced3a20016c4b58b5660a9f19c00556c99958df6ad42'&&k?.source_triangles===15600&&k?.actual_mesh_roles?.stone_l1===7232,currentOwnCastleProjectedCenter:center!==null&&center[0]>=128&&center[0]<=1152&&center[1]>=90&&center[1]<=630,masonrySchema:r?.schema==='vc-r263-native-original-fort-masonry-private/1',explicitRequested:r?.actual_requested===true,currentNativeBound:r?.actual_current_bound===true,exactCurrentRoles:liveRoles,exactOriginal2kNormalARM:same(r?.actual_source_aux_sha256,['86fbbf2cbac7dd3975860ed6a7805d6fcaddaa214de5336821e36f67b36bec0f','41b149fc7f1668a4e98d2bcd508c4fff445b64dc6a2681a7e61b5bb6fd9239de']),oldDerived1kAndExistingDiffuse:r?.prior_derived_aux_pixels===1024&&r?.actual_existing_diffuse_reused===true,exactLiveStructural:struct.length===1&&dims(struct[0])&&struct[0].role==='stone_l1'&&struct[0].diffuse_sha256==='de442faf434b186b2008d55dbeaee9c5cb2c46c472e40e58c5e4907854462041',exactLiveCurtain:curtain.length===2&&[['wall',0],['cap',1]].every(([role,slot])=>curtain.filter(x=>x.role===role&&x.slot===slot&&x.mesh_triangles===2534&&dims(x)).length===1),noCurrentBindingError:k?.binding_error===''&&k?.curtain_binding_error===''&&r?.error==='',noNativeSelfRasterClaim:r?.actual_raster===false&&k?.actual_raster_verified===false&&r?.phone_verified===false&&k?.phone_verified===false,exactSameCurrentOpeningCamera:same(view,args.openingCamera),samePriorCameraScaleOrientation:view?.orthographic_size===args.view?.orthographic_size&&same(view?.basis,args.view?.basis)&&view?.keep_aspect===args.view?.keep_aspect,currentPositiveDrawAfterPre:args.afterDrawMs===undefined||Number.isFinite(q.actualBaseNativeFrame?.actualLastDrawMs)&&q.actualBaseNativeFrame.actualLastDrawMs>args.afterDrawMs};
 const ok=Object.values(gates).every(x=>x===true);
 const diagnostic={gates,allRequired:ok,actualNativeTick:n?.tick??null,actualArtTick:t?.actual_art_tick??null,actualArtStamp:stamp,material,actualKeepWorld:own[0]?.world??null,actualProjectedCenterCalculatedNotPixelMeasured:center,actualCamera:view??null,browserMs:now};
 window.__vcR270MasonryDiagnostic=diagnostic;
 if(!ok)return false;q.actualMasonry=diagnostic;return true;
}
/* Exact current Web ordinary MeshInstance pool; no broad art or resource forest gates.
   Current direct native readback and bounds are not rendered pixel evidence. */
function actualR272Pool(q,args){
 const m=q.title?.native_current_meadow_understory,r=m?.r272_safe_understory,p=r?.actual_regular_pool,boxes=p?.actual_current_bounds??[],count=p?.actual_regular_mesh_instances;
 const stamp=actualNativeStrictGates(q,{requireArtStamp:true,targetBacking:[1280,720]});
 const validBox=x=>Array.isArray(x?.logical_box)&&x.logical_box.length===4&&x.logical_box.every(Number.isFinite)&&x.logical_box[2]>0&&x.logical_box[3]>0&&x.logical_box[2]<=60&&x.logical_box[3]<=60&&Array.isArray(x?.camera_depth)&&x.camera_depth.length===2&&x.camera_depth.every(Number.isFinite)&&x.camera_depth[0]>(q.readback?.native?.view?.near??Infinity)+.05&&x.camera_depth[1]<(q.readback?.native?.view?.far??0)&&x.camera_depth[1]>=x.camera_depth[0];
 const gates={freshCurrentNativeArt:stamp.all===true,actualSafeWebPath:r?.schema==='vc-r272-web-safe-regular-understory/1'&&r?.actual_safe_path===true,actualSharedOrdinaryMesh:p?.actual_same_shared_mesh===true,actualNoMultiMesh:p?.actual_multimesh_not_used===true,unusedPoolHidden:p?.actual_unused_pool_hidden===true,boundedPool:r?.configured_regular_cap===24&&r?.configured_max_logical_projection_px===60,actualPositiveCurrentRows:Number.isSafeInteger(count)&&count>0&&count<=24&&count===r?.actual_current_legal_rows&&count===m?.actual_current_cluster_count&&boxes.length===count&&m?.actual_current_cluster_centers?.length===count,actualLegalAuthority:m?.actual_current_only_legal_authority===true,allActualBoundsFinite:boxes.length>0&&boxes.every(validBox),sourceNoNewAssets:r?.no_new_assets===true&&r?.actual_old_source_near_tree_geometry_unchanged===true&&m?.actual_original_source_no_upscale===true&&m?.actual_source_maps_bound===true,noNativeResourceChanges:m?.new_stock_or_navigation_geometry===false,oldGeometryTriangleCap:m?.authored_triangles_per_cluster===384&&m?.max_clusters===24&&m?.max_triangles===9216,noNativeRasterOrPhoneClaim:r?.actual_raster_verified===false&&m?.actual_gpu_raster_verified===false&&m?.phone_verified===false,sourceNoError:m?.error===''};
 const diagnostic={gates,allRequired:Object.values(gates).every(x=>x===true),actualNativeTick:q.readback?.native?.tick??null,actualArtTick:q.title?.actual_art_tick??null,actualArtStamp:stamp,actualCurrentPool:r??null,actualCurrentMeadow:m??null,actualPoolCount:count??null,actualMaximumLogicalProjectedBox:boxes.length?Math.max(...boxes.map(x=>Math.max(x.logical_box[2],x.logical_box[3]))):null,browserMs:performance.now()};
 q.actualR272Pool=diagnostic;window.__vcR274PoolDiagnostic=diagnostic;return diagnostic.allRequired;
}
/* Direct current tower receipt; independent of prior native isolated proof. */
function actualR278Towers(q,args){
 const n=q.readback?.native,k=q.title?.native_detailed_keep,r=k?.r278_authentic_round_shoulders,rows=r?.actual_current_rows??[];
 const stamp=actualNativeStrictGates(q,{requireArtStamp:true,targetBacking:[1280,720]});
 const gates={freshCurrentNativeArt:stamp.all===true,actualOwnKeep:n?.keeps?.filter(x=>x.id===0&&x.team===0&&x.alive===true)?.length===1&&k?.actual_visible_detail===true&&k?.own_seat===0,nativeQueryRetained:k?.original_visible_query_body_retained===true&&k?.old_query_triangles===8570,exactSchema:r?.schema==='vc-r278-authentic-round-shoulders-private/1',exactTwoRows:r?.actual_current_count===2&&r?.actual_total_source_triangles===9544&&rows.length===2,everyActualRow:rows.length===2&&rows.every(x=>x.actual_mesh_triangles===4772&&x.actual_original_source_sha256==='5ceb58cd2ca03b48a00645dd38bcfdf5d8db8050e7b4d86324a6379d956f098e'&&x.actual_current_shared_mesh===true&&JSON.stringify(x.actual_mesh_role_pixels)==='[2048,2048,2048]'&&x.actual_native_query_unchanged===true),noNativeRasterClaim:r?.actual_raster_verified===false,errorFree:r?.error==='',sameCurrentCamera:JSON.stringify(n?.view)===JSON.stringify(args.openingCamera)};
 const diagnostic={gates,allRequired:Object.values(gates).every(x=>x===true),actualTowerReceipt:r??null,actualNativeTick:n?.tick??null,actualArtTick:q.title?.actual_art_tick??null,actualArtStamp:stamp,browserMs:performance.now()};
 q.actualR278Towers=diagnostic;window.__vcR283TowersDiagnostic=diagnostic;return diagnostic.allRequired;
}
function actualCurrentRepairDecision(q,args){
 const n=q.readback?.native,view=n?.view,now=performance.now();
 if(!actualBaseOpening(q,args)||!(n?.input_allowed===true&&n?.paused===false))return false;
 if(args.requireRepair!==true)return true;
 // Same current model and exact same camera as real R271 and R197. One
 // authentic current game frame is admissible after short bounded wait
 // even if optional direct material/pool evidence fails; no claim relaxed.
 if(n.tick<35||!exactWorldCameraAtActualAspect(view,args.view)||JSON.stringify(view)!==JSON.stringify(args.openingCamera))return false;
 if(args.afterDrawMs!==undefined&&!(q.actualBaseNativeFrame.actualLastDrawMs>args.afterDrawMs))return false;
 const masonryOK=actualMasonry(q,args),poolOK=actualR272Pool(q,args),towersOK=actualR278Towers(q,args);
 if(!masonryOK)q.actualMasonry=window.__vcR270MasonryDiagnostic??null;
 const both=masonryOK&&poolOK&&towersOK,deadline=Number.isFinite(args.deadlineBrowserMs)&&now>=args.deadlineBrowserMs;
 q.actualRepairDecision={sourceSpecificReady:both,masonryCurrentQualified:masonryOK,poolCurrentQualified:poolOK,towersCurrentQualified:towersOK,baseGameFrameQualified:true,actualIndependentFreshnessNotRelaxed:true,sourceSpecificClaimOnlyIfBothSamples:true,actualCameraExactlyPrior:true,actualNativeTick:n.tick,actualBrowserMs:now,reason:both?'current_native_towers_masonry_and_safe_pool':deadline?'bounded_current_base_only':'waiting_for_specific_roles'};
 window.__vcR274RepairDiagnostic=q.actualRepairDecision;
 return both||deadline;
}
