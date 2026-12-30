/** Exact licensed Tevy source thatch geometry adapted as a roof, not an
 * extra building or unit. Existing nine-cell native house envelope, six
 * material buckets, visibility/terrain rules and full-triangle SAT remain.
 */
const DONOR='af65b1e616111561edc80ac7ec96bc38c48e0fddc0535020fef2692fca3d156d';
const EPS=1e-7, ck=(b,m)=>{if(!b)throw Error('HOLD R45 exact house thatch '+m)};
const TARGET={xmin:-1.235,xmax:1.235,zmin:-1.218,zmax:.878,ymin:2.275,ymax:3.86};
const keepTri=i=>i===0||i===1||i===290||i===291||(i>=700&&i<898);
const pushTri=(out,p,n,u,c)=>{for(let j=0;j<3;j++){const i=out.positions.length/3;out.positions.push(...p[j]);out.normals.push(...n[j]);out.uv.push(...u[j]);out.colors.push(...c[j]);out.indices.push(i);}out.triangles++;};
const finite=a=>a.every(Number.isFinite);
export function houseRoofUsesThatch(id){
 return Number.isSafeInteger(id)&&id>=0&&id%3!==2;
}
export function createR45ThatchRoof(T,template,data){
 ck(template?.actual_source_sha===DONOR&&template.actual_source_triangles===10946,'source identity');
 const node=template.wrapper?.getObjectByName('body_thatch'),src=node?.geometry,mat=node?.material;
 ck(node?.isMesh&&mat?.isMeshStandardMaterial&&mat.name==='thatch_l1'&&mat.vertexColors===true&&!mat.transparent&&!mat.alphaTest&&mat.map&&mat.normalMap&&mat.roughnessMap&&mat.metalnessMap,'opaque exact textured thatch material');
 const pos=src?.getAttribute('position'),nor=src?.getAttribute('normal'),uv=src?.getAttribute('uv'),col=src?.getAttribute('color'),idx=src?.index;
 ck(pos?.count===848&&nor?.count===848&&uv?.count===848&&col?.count===848&&idx?.count===824*3&&pos.itemSize===3&&nor.itemSize===3&&uv.itemSize===2&&col.itemSize===3,'source attribute geometry shape');
 const old=data?.rows?.shingle,r37=data?.actualR37DwellingWorkshop,r38=data?.actualR38DwellingFrontage,r18=data?.actualR18GuildHouse;
 ck(data?.triangles===6986&&old?.triangles===1114&&old.indices.length===1114*3&&r37?.actualAttachedCrossDormers===2&&r38?.actualRoundedRidgeCaps===9&&r18?.actualPhysicalShingles===168,'prior exact R38 roof geometry');
 // Existing first 700 triangles are two principal tiled planes and ridge
 // blocks; the tail 216 is R38 ridge caps. Retain the four structural planes
 // as a closed eave-underlay, all 98 porch and 100 dormer roof triangles.
 const expected=[[[0,3.64,-1.215],[-1.22,2.275,-1.215]],[[0,3.64,-1.215],[1.22,2.275,.875]],[[-.6,1.48,.64],[-.6,1.24,1.235]],[[.43,3.33,.25],[1.115,3.345,.25]]];
 for(const [i,k] of [0,290,700,798].entries())for(let j=0;j<2;j++)ck(expected[i][j].every((v,z)=>Math.abs(v-old.positions[old.indices[k*3+j]*3+z])<EPS),'old indexed roof anchor '+k);
 const row={positions:[],normals:[],uv:[],indices:[],colors:[],triangles:0};
 for(let i=0;i<1114;i++)if(keepTri(i)){
  const at=old.indices.slice(i*3,i*3+3);
  pushTri(row,at.map(j=>old.positions.slice(j*3,j*3+3)),at.map(j=>old.normals.slice(j*3,j*3+3)),at.map(j=>old.uv.slice(j*2,j*2+2)),at.map(j=>old.colors.slice(j*3,j*3+3)));
 }
 ck(row.triangles===202,'retained canopy, dormer, structural underlay');
 template.wrapper.updateMatrixWorld(true);
 const box=new T.Box3().setFromObject(node,true),x0=box.min.x,x1=box.max.x,y0=box.min.y,y1=box.max.y,z0=box.min.z,z1=box.max.z,center=box.getCenter(new T.Vector3());
 ck([x0,x1,y0,y1,z0,z1].every(Number.isFinite)&&Math.abs(x0+1.00761055246)<1e-5&&Math.abs(x1-.65539886239)<1e-5&&Math.abs(y0-.76231647588)<1e-5&&Math.abs(y1-1.61485812299)<1e-5&&Math.abs(z0+.64018006470)<1e-5&&Math.abs(z1-.60051722695)<1e-5,'exact loaded donor bounds');
 // Rotate 90 degrees using positive-determinant affine fit; principal ridge
 // runs along native house Z. Scale source in height/width/length to fit roof,
 // preserving true thatch surface geometry, UVs, normalized normals/colors.
 const X=(TARGET.xmax-TARGET.xmin)/(z1-z0),Y=(TARGET.ymax-TARGET.ymin)/(y1-y0),Z=(TARGET.zmax-TARGET.zmin)/(x1-x0);
 const a=new T.Matrix4().set(0,0,X,-center.z*X,0,Y,0,TARGET.ymin-y0*Y,-Z,0,0,(TARGET.zmin+TARGET.zmax)/2+center.x*Z,0,0,0,1);
 const matrix=a.multiply(node.matrixWorld),normal=new T.Matrix3().getNormalMatrix(matrix);
 ck(matrix.determinant()>0,'source winding preserved');
 const p=new T.Vector3(),n=new T.Vector3(),sourceAt=row.triangles;let degenerates=0;
 for(let i=0;i<idx.count;i+=3){
  const ids=[idx.getX(i),idx.getX(i+1),idx.getX(i+2)],P=[],N=[],U=[],C=[];
  for(const j of ids){
   p.fromBufferAttribute(pos,j).applyMatrix4(matrix);n.fromBufferAttribute(nor,j).applyNormalMatrix(normal);
   const v=p.toArray(),vn=n.toArray(),u=[uv.getX(j),uv.getY(j)],c=[col.getX(j),col.getY(j),col.getZ(j)];
   ck(finite(v)&&finite(vn)&&finite(u)&&finite(c)&&c.every(x=>x>=0&&x<=1)&&Math.abs(v[0])<1.245&&Math.abs(v[2])<1.245&&v[1]>=2.274&&v[1]<=3.861&&Math.abs(n.length()-1)<1e-4,'fully inside legacy nine cell envelope');
   P.push(v);N.push(vn);U.push(u);C.push(c);
  }
  const area=new T.Vector3().fromArray(P[1]).sub(new T.Vector3().fromArray(P[0])).cross(new T.Vector3().fromArray(P[2]).sub(new T.Vector3().fromArray(P[0]))).length();
  if(area<1e-10)degenerates++;
  pushTri(row,P,N,U,C);
 }
 ck(row.triangles===1026,'exact new roof triangle count');
 const result={...data,rows:{...data.rows,shingle:row},triangles:data.triangles-old.triangles+row.triangles};
 ck(result.triangles===6898,'net triangle reduction');
 const report={schema:'vc-r45-actual-source-thatch-house/1',actualLicensedGeometrySourceSHA:DONOR,actualSourceMesh:'body_thatch',actualSourcePbrMaterial:'thatch_l1',actualSourceVertexCount:848,actualSourceRoofTriangles:824,actualSourceTrianglesOffset:sourceAt,actualSourceFittedDegenerateTriangles:degenerates,actualRemovedPrincipalSlateTriangles:696,actualRemovedRoundedCapTriangles:216,actualRetainedUnderlayPorchDormerTriangles:202,actualRemovedRoofTriangles:912,actualAddedRoofTriangles:824,actualNetTriangleDelta:-88,actualWholeHouseTriangles:6898,actualSourceUvColorsRetained:true,actualSourceNormalsInverseTranspose:true,actualNoAdditionalMaterialDraws:0,actualNoNewTextureFetches:0,actualOriginalDoorWallsChimneyDormersRetained:true,actualNativeNineCellsUnchanged:true,actualFittedPhysicalEnvelope:TARGET,actualNoSelectionCollisionResourceMutations:true,visualAdmission:false};
 result.actualR45RoofSource=report;
 return {data:result,material:mat,report};
}
