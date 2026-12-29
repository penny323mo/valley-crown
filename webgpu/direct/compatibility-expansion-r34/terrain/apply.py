"""R34 native-current canopy spread and coherent sward; additive only."""
from pathlib import Path
import hashlib
HERE=Path(__file__).parent
WOOD='compatibility-r24-woodland-cached.mjs'
NEW_WOOD='compatibility-r34-woodland-cached.mjs'
ECO='compatibility-ecological-verges-r33.mjs'
NEW_ECO='compatibility-ecological-verges-r34.mjs'
FLOOR='compatibility-forest-floor-r24.mjs'
NEW_FLOOR='compatibility-forest-floor-r34.mjs'
TERRAIN='compatibility-expansion-r33-terrain.mjs'
NEW_TERRAIN='compatibility-expansion-r34-forest-terrain.mjs'
PINS={FLOOR:'9d27d03905525366170a942f468091e93676866eafde497df15b7d6232557973',TERRAIN:'e1d7c4f32f4e273d466c14672db97cf090b5ee3a080ce2129fd582abbecf1adf',WOOD:'c276dd7865f384024f13f221dd02648f14e4283270bec17213fa0cd5ea3192e2',ECO:'e3557f5a74a553debe89d151c5bab42c401be5d7306a4690fef7633d54e7c5c9'}
def one(s,a,b):
    if s.count(a)!=1: raise ValueError(f'R34 source anchor: {s.count(a)} {a[:80]}')
    return s.replace(a,b,1)
def exact(src,n):
    b=(Path(src)/'runtime'/n).read_bytes()
    if hashlib.sha256(b).hexdigest()!=PINS[n]:raise ValueError('R34 exact source pin '+n)
    return b.decode()
def transform_scene(s):
    return one(one(one(s,'./'+WOOD,'./'+NEW_WOOD),'./'+ECO,'./'+NEW_ECO),'./'+TERRAIN,'./'+NEW_TERRAIN)
def wood(s):
    s=one(s,"import * as T from 'three/webgpu';","import * as T from 'three/webgpu';\nimport {refineR34MatureCrown} from './grove-crown-r34.mjs';")
    # Same original directional and ambient terms and exact original source maps.
    # Warm outer foliage, greener mids, cool moss/brown interior, not plastic.
    s=one(s,'const canopyTint=mix(vec3(.48,.72,.47),vec3(...p.tint),top.mul(.86).add(drift.mul(.14)));','const canopyTint=mix(vec3(.46,.67,.43),vec3(...p.tint).mul(vec3(1.12,1.11,.78)),top.mul(.82).add(drift.mul(.18)));')
    s=one(s,'const leafLight=scatter.mul(float(.42).add(top.mul(.48))).mul(float(.72).add(shade.mul(.28)));','const leafLight=scatter.mul(float(.40).add(top.mul(.52))).mul(float(.65).add(shade.mul(.35)));')
    s=one(s,'maximum_scatter:(p.ambient+p.directional)*1.13,','maximum_scatter:(p.ambient+p.directional)*Math.max(...p.tint)*1.12,actualR34WarmCrownCoolInterior:true,')
    anchor='''    return out;
   }}return null;
 }'''
    s=one(s,anchor,'''    // Sculpt coherent wider mature crown, reusing exact per-piece fit.
    // Wider template is purely decorative; five native finite timber trees,
    // source triangles, root ground height and shadow bindings unchanged.
    for(let i=0;i<out.length;i++){
     const u=out[i],before=u.M.clone(),otherRoots=out.filter((_,j)=>j!==i).map(t=>[t.M.elements[12],t.M.elements[14]]);
     const fits=M=>maskFits(new T.Box3(new T.Vector3(...u.o.p[4][0]),new T.Vector3(...u.o.p[4][1])).applyMatrix4(M),mask,m)&&u.o.pieces.every(piece=>maskFits(piece.box.clone().applyMatrix4(new T.Matrix4().multiplyMatrices(M,piece.matrix)),mask,m));
     const p=refineR34MatureCrown({matrix:u.M,kind:u.kind,center:[row.world[0],row.world[2]],otherRoots,fits});
     ck(fits(p.matrix)&&p.matrix.elements[5]===before.elements[5]&&p.matrix.elements[13]===before.elements[13], 'R34 exact full-source current tree fit and root ground');
     u.M=p.matrix;u.actualR34CrownWidth=p.width;u.actualR34RootShift=[p.dx,p.dz];u.actualR34OriginalCrownMatrix=before.toArray();
    }
    return out;
   }}return null;
 }''')
    s=one(s,"...(t.actualR22VisualRootOffset?{actualR22WithinMaskRootOffset:t.actualR22VisualRootOffset,actualR24FitCheckedRootYaw:t.actualR24RootYaw}:{} )","...(t.actualR22VisualRootOffset?{actualR22WithinMaskRootOffset:t.actualR22VisualRootOffset,actualR24FitCheckedRootYaw:t.actualR24RootYaw}:{} ),...(t.actualR34CrownWidth?{actualR34CrownWidth:t.actualR34CrownWidth,actualR34RootShift:t.actualR34RootShift,actualR34OriginalCrownMatrix:t.actualR34OriginalCrownMatrix}:{} )")
    s=one(s,'actualR24FitCheckedRootAndYawVariation:true','actualR24FitCheckedRootAndYawVariation:true,actualR34MatureCrownFullCurrentMask:true,actualR34NativeStockAndOriginalGeometryUnchanged:true')
    return s
def ecology(s):
    s=one(s,"import {buildVergeBank} from './compatibility-verge-bank-r33.mjs';","import {buildVergeBank} from './compatibility-verge-bank-r33.mjs';\nimport {buildR34Sward,r34SwardChance} from './sward-bank-r34.mjs';")
    s=one(s,'function geom(){return foliageGeometry(false);}','function geom(){return buildR34Sward();}')
    s=one(s,'''const chance=.018+.085*wet+.88*Math.pow(coverage,2.05);
 const dryness=fallow*.77+(1-wet)*.23+(.5-patch)*.11;
 return {patch,chance,family:dryness>.74?'dry-seedhead':'living-green'};''','''const {chance,family}=r34SwardChance(patch,wet,fallow);
 return {patch,chance,family};''')
    # Broad low herbaceous carpet — prevent small seeds glinting every cell.
    s=one(s,'scale=.76+rnd(h^0xff1234aa)*.62+c.patch*.16','scale=.82+rnd(h^0xff1234aa)*.33+c.patch*.15')
    s=one(s,'actualR19FourSeedPaniclesAnd17Blades:true','actualR19FourSeedPaniclesAnd17Blades:false,actualR34LowCoherentSward:{actualLivingBlades:21,actualLivingTriangles:g.index.count/3,actualInterlockingThreeBladeFans:true,actualSharperDriftDensity:true,actualCurrentCellFitChecked:true,actualNoSeedHeadsInLivingGrass:true,actualNoNewDrawOrEntity:true}')
    return s
def floor(s):
    # Validate original R24 matrix exactly as before, then verify R34 extra
    # width/root offset algebra and source support independently before using
    # the final actual matrix in the canopy/litter computation.
    s=one(s,'function crown(a,row){','export function crown(a,row){')
    s=one(s,''' const [lo,hi]=p.bounds,sy=a.height/(hi[1]-lo[1]),sx=Math.hypot(M[0],M[2]),sz=Math.hypot(M[8],M[10]),mature=Number.isFinite(a.actualVerticalMorphology);''',''' const [lo,hi]=p.bounds,sy=a.height/(hi[1]-lo[1]),sx=Math.hypot(M[0],M[2]),sz=Math.hypot(M[8],M[10]),mature=Number.isFinite(a.actualVerticalMorphology);
 const Q=a.actualR34OriginalCrownMatrix??M,qsx=Math.hypot(Q[0],Q[2]),qsz=Math.hypot(Q[8],Q[10]);
 ck(Q.length===16&&Q.every(Number.isFinite),'exact original R34 matrix');
 if(a.actualR34OriginalCrownMatrix){
  const w=a.actualR34CrownWidth,delta=a.actualR34RootShift;
  ck(Number.isFinite(w)&&w>=1&&w<=1.400001&&delta?.length===2&&delta.every(Number.isFinite)&&Math.hypot(...delta)<=.290001,'bounded R34 visual crown width/root offset');
  ck([0,2,8,10].every(i=>Math.abs(M[i]-Q[i]*w)<1e-6)&&Math.abs(M[12]-Q[12]-delta[0])<1e-6&&Math.abs(M[14]-Q[14]-delta[1])<1e-6&&[1,3,4,5,6,7,9,11,13,15].every(i=>Math.abs(M[i]-Q[i])<1e-6),'exact R34 crown transform');
  const box=new T.Box3(new T.Vector3(...lo),new T.Vector3(...hi)).applyMatrix4(new T.Matrix4().fromArray(M));
  const mask=new Set(row.cells.map(c=>k(...c))),e=1e-5;
  for(let z=Math.ceil(box.min.z/m-.5-e);z<=Math.floor(box.max.z/m+.5+e);z++)for(let x=Math.ceil(box.min.x/m-.5-e);x<=Math.floor(box.max.x/m+.5+e);x++)ck(mask.has(k(x,z)),'R34 final canopy wholly inside actual source mask');
 }''')
    s=one(s,'Math.abs(sx-base*w)<1e-6&&Math.abs(sz-base*w)<1e-6','Math.abs(qsx-base*w)<1e-6&&Math.abs(qsz-base*w)<1e-6')
    s=one(s,'M[12]===q[12]&&M[14]===q[14]&&[0,2,8,10].every(i=>Math.abs(q[i]*w-M[i])<1e-6)','Q[12]===q[12]&&Q[14]===q[14]&&[0,2,8,10].every(i=>Math.abs(q[i]*w-Q[i])<1e-6)')
    return s
def overlay(src):
    return {'runtime/'+NEW_WOOD:wood(exact(src,WOOD)).encode(),'runtime/'+NEW_ECO:ecology(exact(src,ECO)).encode(),
            'runtime/'+NEW_FLOOR:floor(exact(src,FLOOR)).encode(),
            'runtime/'+NEW_TERRAIN:one(exact(src,TERRAIN),'./'+FLOOR,'./'+NEW_FLOOR).encode(),
            'runtime/grove-crown-r34.mjs':(HERE/'grove-crown-r34.mjs').read_bytes(),
            'runtime/sward-bank-r34.mjs':(HERE/'sward-bank-r34.mjs').read_bytes()}
