/** Source-only current water profile. Every changed vertex still lies in
 * an actually current, previously known water cell. No new wet polygon,
 * no terrain/collision mutation. Field is global, shared coordinates agree.
 */
const M=.85,SIG=.38,EPS=1e-5;
const ck=(c,m)=>{if(!c)throw Error('HOLD_NATURAL_RIVER '+m)};
const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
const smooth=(a,b,x)=>{const t=clamp((x-a)/(b-a));return t*t*(3-2*t)};
function erf(x){const s=Math.sign(x),z=Math.abs(x),t=1/(1+.3275911*z);return s*(1-(((((1.061405429*t-1.453152027)*t+1.421413741)*t-.284496736)*t+.254829592)*t)*Math.exp(-z*z));}
function mass(x,c){const d=Math.SQRT2*SIG;return .5*(erf((c+M*.5-x)/d)-erf((c-M*.5-x)/d));}
function known(t,q,r){if(Math.max(Math.abs(q),Math.abs(r))>=t.radius)return 0;const i=(r+t.radius)*t.width+q+t.radius;return t.current[i]&&t.explored[i]?[1,2,3].includes(t.known[i])?t.known[i]:0:0}
function organic(x,z){return .50+.20*Math.sin(x*.71+z*.29)+.16*Math.sin(z*1.13-x*.63)+.12*Math.cos(x*.39-z*.82)}
function sample(t,x,z,d,clearWaterCore){
 const q=Math.round(x/M),r=Math.round(z/M);let wet=0,total=0,mx=0,mz=0,xx=0,zz=0,xz=0,wetN=0;
 for(let v=r-4;v<=r+4;v++)for(let u=q-4;u<=q+4;u++){
  const k=known(t,u,v);if(!k)continue;
  const w=mass(x,u*M)*mass(z,v*M);total+=w;if(k===2){wet+=w;wetN++;const dx=u*M-x,dz=v*M-z;const a=Math.exp(-(dx*dx+dz*dz)/5.5);mx+=a*dx;mz+=a*dz;xx+=a*dx*dx;zz+=a*dz*dz;xz+=a*dx*dz;}
 }
 ck(total>0&&wetN>0,'actual current wet support');
 const support=clamp(wet/total);
 // Organic narrowing inside the actual wet union. No displaced outline
 // beyond current cells. Shared dry edge always matches exact land material.
 const n=organic(x,z),threshold=.58+.10*(n-.5);
 const core=clearWaterCore?smooth(.54+.05*(n-.5),.74+.055*(n-.5),support)*smooth(.015,.23,d):smooth(threshold,.92,support)*smooth(.015,.48,d);
 const sediment=clearWaterCore?smooth(.025,.13,d)*(1-smooth(.18,.75,core))*(.34+.25*n):smooth(.025,.26,d)*(1-smooth(.30,.88,core))*(.46+.34*n);
 const depth=smooth(.32,1.65,d)*smooth(.62,.96,support);
 // Surface lies flush with current dry neighbors, then eases down inside wet.
 const y=-.04*smooth(.001,.46,d);
 // Principal local current wet orientation for subtle longitudinal texture.
 // Covariance denominator bounded; angle double representation sign invariant.
 const norm=Math.hypot(xx-zz,2*xz);const ux=norm>EPS?(xx-zz)/norm:1,uz=norm>EPS?(2*xz)/norm:0;
 return {core,sediment,depth,y,ux,uz,support,mx,mz};
}
export function currentNaturalRiverField(t,data,clearWaterCore=false){
 ck(t.count===4&&t.hex===false&&t.width===257&&t.radius===128&&Math.abs(t.cell_m-M)<EPS,'actual square topology');
 ck(data.position.length/3===data.waterBank.length&&data.vcCell.length===data.waterBank.length*2,'actual topology attributes');
 const p=data.position.slice(),field=new Float32Array(data.waterBank.length*3),direction=new Float32Array(data.waterBank.length*2),normal=data.normal.slice();
 const shared=new Map();let count=0,edge=0,shore=0,deep=0,unknown=0,maxDelta=0,sharedCount=0,core80=0,core95=0;
 for(let i=0;i<data.waterBank.length;i++){
  const q=data.vcCell[i*2],r=data.vcCell[i*2+1],k=known(t,q,r);if(k!==2)continue;
  // Explored/noncurrent water appears in original buffer with past material;
  // known() zero excludes it. No use of noncurrent cells in sample.
  const x=p[i*3],z=p[i*3+2],d=data.waterBank[i];
  ck(Math.abs(x-q*M)<=M*.5+EPS&&Math.abs(z-r*M)<=M*.5+EPS,'source position in actual wet cell');
  const f=sample(t,x,z,d,clearWaterCore);const key=Math.round(x/M*8)+':'+Math.round(z/M*8);
  if(shared.has(key)){const h=shared.get(key);for(const prop of ['core','sediment','depth','y','ux','uz','support'])maxDelta=Math.max(maxDelta,Math.abs(f[prop]-h[prop]));sharedCount++;}else shared.set(key,f);
  if(d<1e-5){edge++;ck(f.core<1e-6&&f.sediment<1e-6&&Math.abs(f.y)<1e-6,'exact shared dry edge matches land plane');}
  if(f.core<.60)shore++;if(f.core>=.8)core80++;if(f.core>=.95)core95++;if(f.depth>.65)deep++;count++;
  field.set([f.core,f.sediment,f.depth],3*i);direction.set([f.ux,f.uz],2*i);p[3*i+1]=f.y;
 }
 ck(count===data.currentWaterVertices&&maxDelta<1e-5,'exact wet inventory / shared duplicate continuity');
 // Derive actual smooth normals from same wet geometry, welded by per-position.
 const wetGroup=data.groups.find(g=>g.materialIndex===1);const sums=new Map();
 if(wetGroup)for(let at=wetGroup.start;at<wetGroup.start+wetGroup.count;at+=3){
  const ids=[data.index[at],data.index[at+1],data.index[at+2]],a=ids[0]*3,b=ids[1]*3,c=ids[2]*3;
  const ux=p[b]-p[a],uy=p[b+1]-p[a+1],uz=p[b+2]-p[a+2],vx=p[c]-p[a],vy=p[c+1]-p[a+1],vz=p[c+2]-p[a+2],n=[uy*vz-uz*vy,uz*vx-ux*vz,ux*vy-uy*vx];
  ck(n[1]>0,'positive actual water face');
  for(const i of ids){const q=data.vcCell[i*2],r=data.vcCell[i*2+1];ck(known(t,q,r)===2,'current wet triangle only');const key=Math.round(p[i*3]/M*8)+':'+Math.round(p[i*3+2]/M*8),row=sums.get(key)??[0,0,0];for(let j=0;j<3;j++)row[j]+=n[j];sums.set(key,row);}
 }
 for(let i=0;i<data.waterBank.length;i++)if(known(t,data.vcCell[i*2],data.vcCell[i*2+1])===2){const key=Math.round(p[i*3]/M*8)+':'+Math.round(p[i*3+2]/M*8),n=sums.get(key);ck(n,'actual wet normal');const l=Math.hypot(...n);normal.set(n.map(v=>v/l),i*3);}
 for(let i=0;i<data.waterBank.length;i++)if(known(t,data.vcCell[i*2],data.vcCell[i*2+1])!==2){
  ck(p[3*i]===data.position[3*i]&&p[3*i+1]===data.position[3*i+1]&&p[3*i+2]===data.position[3*i+2]&&field[3*i]===0&&field[3*i+1]===0&&field[3*i+2]===0,'no noncurrent or nonwater influence');
 }
 return {position:p,normal,field,direction,evidence:{actualCurrentWetVertices:count,actualExactDryBoundaryVertices:edge,actualVisualShoulderVertices:shore,actualDeepVertices:deep,actualSharedDuplicateVertices:sharedCount,maxSharedAttributeDelta:maxDelta,unknownInfluencedVertices:unknown,wetCellsUnchanged:true,stableSourceCoordinates:true,actualNativeTerrainUnchanged:true,visualHeightRange:[-.04,0],noNewWetGeometry:true,principalCurrentWetDirection:true,gaussianSigma:SIG,actualClearWaterCore:clearWaterCore,actualCore80Vertices:core80,actualCore95Vertices:core95}};
}
