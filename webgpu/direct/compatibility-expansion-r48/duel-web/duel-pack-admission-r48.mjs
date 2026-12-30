/** Unfrozen source never starts a native game. Future stage replaces all exact
 * tokens only after target-native proof/export and independent PCK inspection. */
import {PROFILE,GEOMETRY,MODEL,SAVE_MODE} from './duel-authority-r48.mjs';
export const PACK_SHA='__DUEL_PACK_SHA__', MANIFEST_SHA='__DUEL_MANIFEST_SHA__', TARGET_SHA='__DUEL_TARGET_SHA__', EXPORT_SHA='__DUEL_EXPORT_SHA__', PACKED_SHA='__DUEL_PACKED_SHA__';
export const SHA=/^[a-f0-9]{64}$/, STEM='frontier-duel-r48', MAIN_SCENE='res://frontier_r47_duel_view.tscn', MANIFEST='duel-pilot-manifest-r48.json';
const OLD=new Set(['0616db4e0882823b6ba0ee48b5330f28af03edc60d1f8c1f2cf00d5dfdc5c344','76da90a818d737acc245372431afaefec2603c7ebba2c14532daf239c594effe','64faffd16ea5d4c3ea97d3c3db4e61ce1e70eebca3d251a3f63f0c750421c4e1','76e859804318be7ca2d238333530ef6ed36901759fd87147e75d6c2ac5bbc35b']);
export function assertDuelManifest(m){
 if(![PACK_SHA,MANIFEST_SHA,TARGET_SHA,EXPORT_SHA,PACKED_SHA].every(x=>SHA.test(x))||OLD.has(PACK_SHA)||m?.schema!=='vc-r48-private-duel-native-canvas/1'||m.private!==true||m.public!==false||m.browserQualified!==false||m.profile!==PROFILE||m.geometry!==GEOMETRY||m.model!==MODEL||m.saveMode!==SAVE_MODE||m.canvasMode!=='native_only'||m.terrainPbrAdmitted!==false||m.mainScene!==MAIN_SCENE||m.executable!==STEM||m.pack?.sha256!==PACK_SHA||m.pack.path!==STEM+'-'+PACK_SHA+'.pck'||!Number.isSafeInteger(m.pack.bytes)||m.pack.bytes<=0||m.targetNativeProofSha256!==TARGET_SHA||m.exportReceiptSha256!==EXPORT_SHA||m.packedResourceProofSha256!==PACKED_SHA)throw Error('HOLD_R48_DUEL exact native-canvas manifest');
 return true;
}
export function assertDuelBootAdmission(a){
 if(!a||a.manifestSha256!==MANIFEST_SHA||a.loadedPackSha256!==PACK_SHA)throw Error('HOLD_R48_DUEL verified bytes absent');
 return assertDuelManifest(a.manifest);
}
