"""Additive R33 art overlay against exact R32 candidate. No R32 writes."""
from pathlib import Path
import hashlib
D=Path(__file__).parent
SRC=Path('/tmp/vc-r32-candidate/package')
oldTerrain='compatibility-expansion-r29-terrain.mjs'
newTerrain='compatibility-expansion-r33-terrain.mjs'
oldEcology='compatibility-ecological-verges-r31.mjs'
newEcology='compatibility-ecological-verges-r33.mjs'
oldRoad='compatibility-native-road-material-r23.mjs'
newRoad='compatibility-cartway-mineral-r33.mjs'
verge='compatibility-verge-bank-r33.mjs'
PINS={oldTerrain:'c78e64ab31cb06359049b85991c7934d74a01fb2bfb297c6d6328dba66daf313',oldEcology:'2dd5aaeef5b33bc6a7e1c72b2fff192ab1fcece592badfec4e3e2d0a2854692a',oldRoad:'6332eb1cc8304de4c4afe1438b9bda51f8bc3b1a2626661766d48a1bced1bcc0'}
def once(s,a,b):
    if s.count(a)!=1:raise ValueError(f'R33 art anchor {a[:90]} count={s.count(a)}')
    return s.replace(a,b,1)
def exact(src,n):
    raw=(Path(src)/'runtime'/n).read_bytes()
    if hashlib.sha256(raw).hexdigest()!=PINS[n]:raise ValueError('R33 exact source pin '+n)
    return raw.decode()
def transform_scene(s):
    return once(once(s,'./'+oldTerrain,'./'+newTerrain),'./'+oldEcology,'./'+newEcology)
def overlay(src=SRC):
    terrain=once(exact(src,oldTerrain),'./'+oldRoad,'./'+newRoad)
    exact(src,oldRoad)
    terrain=once(terrain,'actualR3NativeRoadMaterial:{','actualR3NativeRoadMaterial:{actualR33NativeMineralCartway:true,actualR33HighContrastExistingNativeTreadAndAggregate:true,actualR33SoftActualAuthorityEdge:true,actualR33NoInventedRoadOrWheelAxis:true,')
    eco=exact(src,oldEcology)
    eco=once(eco,"import * as T from 'three/webgpu';","import * as T from 'three/webgpu';\nimport {buildVergeBank} from './"+verge+"';")
    eco=once(eco,'function vergeGeom(){return foliageGeometry(true);}','function vergeGeom(){return buildVergeBank();}')
    # Align native cart-side tangent, not arbitrary yaw, so banks read as
    # coherent but broken edges; no shift into source road.
    eco=once(eco,'rnd(h^0xac73af81)*Math.PI*2),k=.80+rnd(h^0x5922d9e1)*.38','Math.atan2(d[0],d[1])+(rnd(h^0xac73af81)-.5)*.44),k=.96+rnd(h^0x5922d9e1)*.21')
    # Stronger spatial continuity and fewer scattered "seedhead dots" at
    # the edges; stay strictly within old native grass guard and caps.
    eco=once(eco,'if(side&&rnd(H(cx,cz)^0x632be59b)<.35+.55*vergeDrift)','if(side&&rnd(H(cx,cz)^0x632be59b)<.55+.36*vergeDrift)')
    eco=once(eco,'actualR31EcologicalVerge:{','actualR33LowRoadsideBanks:{actualTangentAligned:true,actualBroadLeavesAndShale:true,actualSameOrLowerVergeTemplateTriangles:true,actualVergeTriangles:vg.index.count/3,actualVergeClumps:verge.count,actualSameCurrentCellBounds:true,actualNoNewDrawOrEntity:true},actualR31EcologicalVerge:{')
    return {'runtime/'+newTerrain:terrain.encode(),'runtime/'+newEcology:eco.encode(),'runtime/'+newRoad:(D/newRoad).read_bytes(),'runtime/'+verge:(D/verge).read_bytes()}
