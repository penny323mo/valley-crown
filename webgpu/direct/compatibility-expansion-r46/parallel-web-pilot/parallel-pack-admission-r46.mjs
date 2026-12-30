/** Build-time pins are deliberately absent until isolated stage of an actual
 * target-engine proof and new Web pack. This module cannot admit R39. */
export const EXPECTED_PACK_SHA='__PARALLEL_PACK_SHA__';
export const EXPECTED_MANIFEST_SHA='__PARALLEL_MANIFEST_SHA__';
export const EXPECTED_NATIVE_PROOF_SHA='08c1d5f6c578f40a7a69a2d513fb29f7b527e72cf03fc2eab828c4052b11f3ba';
export const EXPECTED_PROFILE='vc-r46-parallel-fronts-six/1';
export const EXPECTED_GEOMETRY='v45_civic_parallel_fronts_6p_native_geometry_candidate_v1';
export const EXPECTED_MODEL='v45_civic_parallel_fronts_6p_native_model_candidate_v1';
export const OLD_PACK_SHA='64faffd16ea5d4c3ea97d3c3db4e61ce1e70eebca3d251a3f63f0c750421c4e1';
export const SHA=/^[a-f0-9]{64}$/;
export function assertParallelPackAdmission(a){
 if(!SHA.test(EXPECTED_PACK_SHA)||!SHA.test(EXPECTED_MANIFEST_SHA)||EXPECTED_PACK_SHA===OLD_PACK_SHA||!a||a.private!==true||a.public!==false||a.profile!==EXPECTED_PROFILE||a.geometry!==EXPECTED_GEOMETRY||a.model!==EXPECTED_MODEL||a.loadedPckSha256!==EXPECTED_PACK_SHA||a.manifestPckSha256!==EXPECTED_PACK_SHA||a.manifestSha256!==EXPECTED_MANIFEST_SHA||a.priorNativeProofSha256!==EXPECTED_NATIVE_PROOF_SHA||!SHA.test(a.targetNativeProofSha256)||!SHA.test(a.buildReceiptSha256)||!SHA.test(a.packedResourceProofSha256))throw Error('HOLD R46 parallel exact new pack admission');
 return true;
}
