// Current native DonorPolearm authority: not the historical immutable packet lease.
// Explicit private actual source profile only; Idle and Walk actually observed;
// Attack/Run require separate genuine native presentation proof before admission.
const SCHEMA="vc-current-donor-polearm-source-v1";
const ACTUAL_NATIVE="c43f90c68bfa87e2eeecddccc4fc08912b08a33d9ed27c3fdf9537386d33b614";
const SOURCE="bfb7b378f58570a6fc6cbc8c41f45e7937f88dff9e734e25a84f53def3a97468";
const CREDIT="398149b273785e110cbc38ea8afd1e0d83d01c6d4832056fd0b1005c3a7eddd3";
const A=[{file:"mounted-current/rider0.glb",bytes:1492360,sha256:"2af196b0bd7775c2480ba8a768876b9707c07766a9638fa2649224ae64078c7a"},{file:"mounted-current/rider1.glb",bytes:1255272,sha256:"26d9cf1dd0ae3024d9fcf727d8a97cc1df4560c9560ca6ea8b515a2b9577e758"}];
const CLIPS={Idle:3.16666674613953,Walk:.833333313465118};
const eq=(x,y)=>Number.isFinite(x)&&Math.abs(x-y)<1e-5;
const C=(x,m)=>{if(!x)throw Error("HOLD actual current DonorPolearm "+m);};
const sourceFields=["actual_source_path","clip","duration","id","loop_mode","metallic","native_skeleton_bones","root_scale","schema","skin_binds","team","texture_variant","triangles"].sort().join("|");
export function validateCurrentArmourScope(scope){
 C(scope?.actualPrivateNativeCurrentArmourSourceScope===true&&scope.nativeSourceProofSha256===ACTUAL_NATIVE&&scope.public===false,"explicit private native scope");
 return true;
}
function current(s,a){
 const t=s.terrain,[x,z]=a.cell,r=t.radius;
 if(!Number.isSafeInteger(x)||!Number.isSafeInteger(z)||Math.max(Math.abs(x),Math.abs(z))>=r||t.hex||r!==128||t.width!==257)return false;
 const i=(z+r)*t.width+x+r;
 return t.current instanceof Uint8Array&&t.explored instanceof Uint8Array&&t.known instanceof Uint8Array&&t.current[i]>0&&t.explored[i]>0&&[1,2,3].includes(t.known[i]);
}
export function authorizeCurrentArmour(s,a,scope){
 validateCurrentArmourScope(scope);
 C(s?.active&&s.lineage===3&&s.seat===0&&Number.isSafeInteger(s.session)&&s.session>0&&Number.isSafeInteger(s.sequence)&&s.sequence>0&&a?.kind==="armour"&&[0,1].includes(a.team)&&s.actors.find(x=>x.id===a.id)===a&&current(s,a),"exact existing current actor only");
 const n=a.actual_armour_source,v=a.visual;
 C(n&&Object.keys(n).sort().join("|")===sourceFields&&n.schema===SCHEMA&&n.id===a.id&&n.team===a.team&&n.actual_source_path==="res://art/frontier_donor/man-at-arms.glb"&&n.texture_variant===(a.team===0?"warden-atlas":"original-atlas")&&eq(n.root_scale,.78)&&eq(n.metallic,.48)&&n.triangles===6199&&n.skin_binds===17&&n.native_skeleton_bones===17,"real native DonorPolearm source identity");
 C(v&&Object.hasOwn(CLIPS,v.clip)&&n.clip===v.clip&&eq(n.duration,CLIPS[v.clip])&&n.loop_mode===1&&Number.isFinite(v.phase)&&v.phase>=0&&v.phase<=n.duration+1e-5&&typeof v.playing==="boolean"&&v.speed===1&&v.native_farmer===false,"actual admitted native Idle/Walk source pose only");
 if(a.team===1)C(!("hp" in a)&&!("mode" in a)&&!("cargo_amount" in a)&&!("goal" in a)&&!("path" in a),"enemy private authority absent");
 return {native:n,visual:v,asset:A[a.team]};
}
export function currentArmourRoleRows(scope,catalog){
 validateCurrentArmourScope(scope);
 C(catalog?.schema==="vc-r181-live-assembled-catalog-v1"&&catalog.public_admission===false&&catalog.actual_role_export_audited&&!catalog.roles.some(r=>r.key.startsWith("actor:armour:")),"original exact base roles only");
 const credit=catalog.roles[0].source_license_pins.filter(r=>r.source_path==="rebuild/art/frontier_donor/ASSET-CREDITS.txt"&&r.sha256===CREDIT&&r.bytes===7377);
 C(credit.length===1,"exact original licensed CC BY 4.0 credit");
 return A.map((a,team)=>({key:"actor:armour:"+team,category:"actor",...a,source_sha256:SOURCE,source_git_blob:"10edac939d2c9e774ff12bc8bade1dd3d35c1166",source_skin_count:1,source_triangles:6199,source_animations:["Attack","Idle","Run","Walk"],native_root_scale:.78,actual_reusable_audit:true,actual_current_role_native_source_identity:true,actual_current_native_source_receipt_sha256:ACTUAL_NATIVE,actual_current_admitted_clips:["Idle","Walk"],actual_current_armour_only:true,source_license_pins:credit,world_geometry:false,public:false}));
}
export function validateCurrentArmourWire(s,scope){
 for(const a of s?.actors??[]){
  if(!a.actual_armour_source)continue;
  authorizeCurrentArmour(s,a,scope);
 }
 return true;
}
