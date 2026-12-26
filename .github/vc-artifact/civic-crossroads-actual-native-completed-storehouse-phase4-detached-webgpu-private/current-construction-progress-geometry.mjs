// Original authored medieval work-in-progress framing, not a native mesh equivalent.
// Every horizontal member uses actual paid foundation mask + real material families.
// Geometry is discrete phase only; no wall clock, no collider, no resource/actor creation.
import {authorizedMask,triangleSupported} from './actual-footprint-fit.mjs';
const fail=m=>{throw Error('HOLD current construction progression '+m)};
const ck=(v,m)=>{if(!v)fail(m)};
const add=(a,b)=>a.map((x,i)=>x+b[i]),sub=(a,b)=>a.map((x,i)=>x-b[i]),mul=(a,k)=>a.map(x=>x*k),dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0),cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],norm=a=>{const n=Math.hypot(...a);ck(n>1e-9,'degenerate authored member');return mul(a,1/n);};
const PLANS=Object.freeze({
 housing:{body:[-1.02,1.02,-.86,.86],eave:2.36,ridge:3.14,axis:'z',bays:2,upper:1.24,source:'actual Warden HOUSE_FRONTAGE wall/roof/eave/upper floor/ridge'},
 barracks:{body:[-1.08,1.08,-1.95,.22],eave:2.48,ridge:3.48,axis:'z',bays:3,court:true,source:'actual Warden GARRISON_FRONTAGE hall/court/gate dimensions'},
 stable:{body:[-1.30,1.30,-.84,.66],eave:1.26,ridge:1.65,axis:'x',bays:3,stalls:true,source:'actual LicensedProductionHall stable local donor 5beea3d1 height<=1.679m; authored shelter frame'},
 market:{body:[-.86,.86,-.68,.16],eave:.884,ridge:1.414,axis:'x',bays:3,arcade:true,source:'actual frontier_market.gd a97630aa original post/eave/ridge/front canopy geometry context'},
 storehouse:{body:[-1.24,1.24,-1.24,1.24],eave:1.55,ridge:2.08,axis:'x',bays:2,loading:true,source:'actual 25-cell LicensedPaidStorehouse granary footprint cap2.90m bccb24e8; authored temporary granary framing, final height not qualified'}
});
export const CONSTRUCTION_PROGRESS_LAYOUTS=PLANS;
const family=()=>({pos:[],norm:[],uv:[],indices:[],members:0});
function face(buf,verts,uv){const p=verts[0],n=norm(cross(sub(verts[1],p),sub(verts[2],p))),i=buf.pos.length/3;for(let a=0;a<verts.length;a++){buf.pos.push(...verts[a]);buf.norm.push(...n);buf.uv.push(...uv[a]);}for(let a=1;a<verts.length-1;a++)buf.indices.push(i,i+a,i+a+1);}
function beam(buf,a,b,width,depth){
 const axis=norm(sub(b,a)),ref=Math.abs(axis[1])>.88?[1,0,0]:[0,1,0],u=norm(cross(axis,ref)),v=norm(cross(axis,u)),w=width/2,h=depth/2,c=Math.min(w,h)*.19,L=Math.hypot(...sub(b,a));
 const ring=[[-w+c,-h],[w-c,-h],[w,-h+c],[w,h-c],[w-c,h],[-w+c,h],[-w,h-c],[-w,-h+c]];
 const loc=(p,r)=>add(p,add(mul(u,r[0]),mul(v,r[1]))),A=ring.map(r=>loc(a,r)),B=ring.map(r=>loc(b,r));
 for(let i=0;i<ring.length;i++){const j=(i+1)%ring.length,d=Math.hypot(ring[j][0]-ring[i][0],ring[j][1]-ring[i][1]);face(buf,[A[i],A[j],B[j],B[i]],[[0,0],[d*2,0],[d*2,L*2],[0,L*2]]);}
 const uv=ring.map(r=>[(r[0]+w)*2,(r[1]+h)*2]);face(buf,A.slice().reverse(),uv.slice().reverse());face(buf,B,uv);buf.members++;
}
function row(buf,a,b,width=.083,depth=width){beam(buf,a,b,width,depth);}
function horizontal(buf,corners,y,width=.11,gapFront=false){for(let i=0;i<4;i++){const a=corners[i],b=corners[(i+1)%4];if(gapFront&&i===2){const mid=(a[0]+b[0])/2;row(buf,[a[0],y,a[1]],[mid+.38,y,a[1]],width);row(buf,[mid-.38,y,a[1]],[b[0],y,b[1]],width);}else row(buf,[a[0],y,a[1]],[b[0],y,b[1]],width);}}
function outline(rect){const [x0,x1,z0,z1]=rect;return[[x0,z0],[x1,z0],[x1,z1],[x0,z1]];}
function masonry(buf,rect){const C=outline(rect);for(let i=0;i<4;i++){const a=C[i],b=C[(i+1)%4],length=Math.hypot(b[0]-a[0],b[1]-a[1]),n=Math.ceil(length/.38);for(let k=0;k<n;k++){const lo=(k+.04)/n,hi=(k+.96)/n;const q=t=>[a[0]+(b[0]-a[0])*t,.16,a[1]+(b[1]-a[1])*t];if(i===2&&Math.abs((lo+hi)/2-.5)<.17)continue;row(buf,q(lo),q(hi),.18,.18);}}}
function positions(lo,hi,n){return Array.from({length:n+1},(_,i)=>lo+(hi-lo)*i/n);}
function frame(wood,plan,phase){
 const [x0,x1,z0,z1]=plan.body,C=outline(plan.body),low=Math.min(1.12,plan.eave*.78);
 // External lower scaffolding and diagonal braces: temporary, not final building mass.
 for(const [x,z]of C)row(wood,[x,.085,z],[x,low,z],.105);
 horizontal(wood,C,low*.73,.09);
 for(let i=0;i<4;i++){const a=C[i],b=C[(i+1)%4];if(i===2)continue;row(wood,[a[0],.23,a[1]],[b[0],low*.69,b[1]],.075);}
 if(phase<2)return;
 // Actual role-specific frame: full-height structural uprights, sill, lintels, bays.
 for(const [x,z] of C)row(wood,[x,low,z],[x,plan.eave,z],.12);
 horizontal(wood,C,plan.eave,.13);horizontal(wood,C,.34,.115,true);
 const onX=plan.axis==='x',along=positions(onX?x0:z0,onX?x1:z1,plan.bays);
 for(const p of along.slice(1,-1)){for(const side of onX?[z0,z1]:[x0,x1]){const a=onX?[p,.27,side]:[side,.27,p],b=a.slice();b[1]=plan.eave;row(wood,a,b,.099);}}
 if(plan.upper){horizontal(wood,C,plan.upper,.145);for(let i=0;i<3;i++){const z=z0+(z1-z0)*(i+1)/4;row(wood,[x0,plan.upper,z],[x1,plan.upper,z],.10);}}
 else if(plan.stalls){for(const x of [-.44,.44]){row(wood,[x,.27,z0],[x,.78,z0],.105);row(wood,[x,.78,z0],[x,.78,z1],.09);}}
 else if(plan.arcade){for(const x of [-.75,0,.75]){row(wood,[x,.09,.63],[x,.85,.63],.105);row(wood,[x,.85,.63],[x,.884,.16],.09);}row(wood,[-.75,.85,.63],[.75,.85,.63],.115);}
 else if(plan.loading){for(const x of [-.82,0,.82]){row(wood,[x,.10,z1],[x,.36,z1],.12);row(wood,[x,.36,.72],[x,.36,z1],.105);}row(wood,[-1.05,.36,z1],[1.05,.36,z1],.115);}
 if(plan.court){for(const x of [-1.05,1.05]){row(wood,[x,.09,1.84],[x,1.12,1.84],.14);row(wood,[x,.90,.22],[x,.90,1.84],.12);}const pts=Array.from({length:9},(_,i)=>{const a=Math.PI*(8-i)/8;return[.42*Math.cos(a),1.12+.42*Math.sin(a),1.78];});for(let i=1;i<pts.length;i++)row(wood,pts[i-1],pts[i],.08);for(const x of [-.42,.42])row(wood,[x,.20,1.78],[x,1.12,1.78],.10);}
 if(phase<3)return;
 // Actual earned late roof timber. Pitched trusses/rafters and partial temporary
 // sheathing only; full final roof/body appears only when native site.done.
 const across=onX?(z0+z1)/2:(x0+x1)/2;
 const trussPos=positions(onX?x0:z0,onX?x1:z1,plan.bays+1);
 const point=(p,side,y)=>onX?[p,y,side]:[side,y,p];
 for(const p of trussPos){const low0=point(p,onX?z0:x0,plan.eave),low1=point(p,onX?z1:x1,plan.eave),top=point(p,across,plan.ridge);row(wood,low0,top,.105);row(wood,low1,top,.105);row(wood,low0,low1,.09);row(wood,point(p,across,plan.eave),top,.083);}
 const lo=trussPos[0],hi=trussPos.at(-1);row(wood,point(lo,across,plan.ridge),point(hi,across,plan.ridge),.13);
 for(const side of onX?[z0,z1]:[x0,x1]){const m=(side+across)/2,y=(plan.eave+plan.ridge)/2;row(wood,point(lo,m,y),point(hi,m,y),.075);}
 // Four narrow boarded roof sheathing runs over first bay only, with
 // intervening visible gaps. Source boards, no fake finished tile roof.
 const side=onX?z0:x0,bay=trussPos[1]-lo;
 for(let i=0;i<4;i++){const f=(i+1)/5,sideAt=side+(across-side)*f,y=plan.eave+(plan.ridge-plan.eave)*f+.045;row(wood,point(lo+.018,sideAt,y),point(lo+bay-.018,sideAt,y),.085,.048);}
}
export function buildProgressGeometry(kind,phase){
 ck(Object.hasOwn(PLANS,kind)&&Number.isSafeInteger(phase)&&phase>=0&&phase<=3,'declared kind/phase');
 if(phase===0)return [];
 const wood=family(),stone=family(),plan=PLANS[kind];masonry(stone,plan.body);frame(wood,plan,phase);
 return [['boards',wood],['ashlar',stone]].map(([name,b])=>{const n=b.indices.length/3;ck(b.members>0&&n>0&&n<=2800&&b.pos.length===b.norm.length&&b.pos.length/3*2===b.uv.length&&b.indices.every(i=>i>=0&&i<b.pos.length/3),'bounded authored geometry');return{family:name,sourceMaterial:name,members:b.members,triangles:n,pos:Float32Array.from(b.pos),norm:Float32Array.from(b.norm),uv:Float32Array.from(b.uv),indices:Uint32Array.from(b.indices)};});
}
export function validateProgressGeometry(s,a,baseProof,batches){
 const p=a?.construction_art_pose?.construction_progress,kind=a?.kind;
 ck(p?.schema==='vc-current-native-construction-progress/1'&&p.basis==='actual_paid_work_milestone'&&p.phase_count===4&&Number.isSafeInteger(p.phase)&&p.phase>=0&&p.phase<=3&&Object.keys(p).length===4&&Object.hasOwn(PLANS,kind)&&a.done===false&&baseProof?.prototype?.kind===kind,'native current graphical milestone only');
 ck(Array.isArray(batches)&&batches.length===(p.phase===0?0:2),'exact local progress geometry phase');
 const mask=authorizedMask(s.terrain,a.footprint),origin=baseProof.origin;
 for(const b of batches){const q=b.pos,ix=b.indices;for(let i=0;i<ix.length;i+=3){const tri=[ix[i],ix[i+1],ix[i+2]].map(k=>[q[k*3]+origin[0],q[k*3+2]+origin[2]]);ck(triangleSupported(s.terrain,mask,tri),'new authored timber/masonry outside genuine full current mask');}}
 return {phase:p.phase,kind,new_authored_progress_art:true,native_model_equivalence:false,actual_native_milestone:p.phase,actual_source_material_families:batches.map(x=>x.family),actual_new_authored_triangles:batches.reduce((x,y)=>x+y.triangles,0),actual_new_authored_members:batches.reduce((x,y)=>x+y.members,0),actual_new_mesh_count:batches.length,actual_current_occupied_cells:mask.size,layout_reference:PLANS[kind].source,actual_full_current_triangle_support:true,no_model_change:true,actual_final_roof_only_on_native_done:true};
}
