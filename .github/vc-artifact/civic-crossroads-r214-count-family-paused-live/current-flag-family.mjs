// Explicit source-factory art family, authority remains exact native flag row.
// Team is not inferred from a donor seat, and no owner or geometry is hidden.
export const shapes=['central','outer'],teams=[-1,0,1];
const C={'-1':'#d3bd87','0':'#71a8bb','1':'#ca7266'};
export const familyKey=(shape,team)=>shapes.includes(shape)&&teams.includes(team)?'flag:'+shape+':team:'+(team===-1?'neutral':team):null;
export function actualFlagFamilyCatalog(rows){
 if(!Array.isArray(rows))throw Error('HOLD actual source flag family absent');
 const family=rows.filter(r=>typeof r.key==='string'&&/^flag:(central|outer):team:/.test(r.key));
 if(family.length!==6||new Set(family.map(r=>r.key)).size!==6)throw Error('HOLD exact six source flag factory prototypes required');
 for(const shape of shapes)for(const team of teams){
  const key=familyKey(shape,team),r=family.find(x=>x.key===key);
  if(!r||r.category!=='static'||r.actual_reusable_audit!==true||r.actual_flag_source_factory_audit!==true||r.world_geometry!==false||r.flag_shape!==shape||r.flag_owner_team!==team||r.flag_tint_hex!==C[team]||r.triangles!==(shape==='central'?748:174)||!Number.isSafeInteger(r.bytes)||r.bytes<=0||!/^[0-9a-f]{64}$/.test(r.sha256??'')||!r.source_license_pins?.some(x=>x.sha256==='bf98686dfbfecc850610823c9a91368f162b7b64725f4ca8e7ae129efb279ca2'))throw Error('HOLD actual source flag factory '+key);
 }
 return new Map(family.map(r=>[r.key,r]));
}
export function actualCurrentFlagPresentation(a,mapCount,admitted){
 // Count-aware controller authoritative row: native bridge explicitly emits
 // owner_team from sim.players[owner].team; cross-check exact contiguous count
 // assignment (only 2/4/6), but never substitute inferred data on missing.
 if(![2,4,6].includes(mapCount)||!a||!Number.isSafeInteger(a.id)||a.id<0||!shapes.includes(a.marker_shape)||a.marker_shape!==(a.id===0?'central':'outer')||!Number.isSafeInteger(a.owner)||a.owner< -1||a.owner>=mapCount||!teams.includes(a.owner_team)||a.owner_team!==(a.owner===-1?-1:(2*a.owner<mapCount?0:1)))return null;
 if(!Array.isArray(a.cell)||a.cell.length!==2||!a.cell.every(Number.isSafeInteger)||!Array.isArray(a.world)||a.world.length!==3||!a.world.every(Number.isFinite)||!Number.isFinite(a.yaw))return null;
 const key=familyKey(a.marker_shape,a.owner_team),r=admitted.get(key);
 if(!r)return null;
 return {key,actual_owner:a.owner,actual_owner_team:a.owner_team,actual_marker_shape:a.marker_shape,actual_source_asset_sha256:r.sha256,actual_source_tint_hex:r.flag_tint_hex,actual_source_triangles:r.triangles};
}
