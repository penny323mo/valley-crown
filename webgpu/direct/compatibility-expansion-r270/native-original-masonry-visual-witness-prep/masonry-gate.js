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
