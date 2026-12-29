"""R16 authoritative exact terrain buffers and bounded startup overlap.

No native state, packet throttling, shader simplification, frame synthesis,
geometry shape or draw group changes. Existing R15 profiling remains intact.
"""
from pathlib import Path

def once(s,a,b):
    if s.count(a)!=1: raise ValueError(f'R16 startup anchor count {s.count(a)}: {a[:100]}')
    return s.replace(a,b,1)

def span(s,start,end):
    if s.count(start)!=1 or s.count(end)!=1: raise ValueError(f'R16 startup span anchor: {start[:70]} / {end[:70]}')
    i=s.index(start); j=s.index(end,i)
    return s[i:j]

# Allocate the exact typed arrays once per native mask change. Old geometry
# and authority paths remain available; square specialization cannot broaden
# native map admission. The first count pass replaces six growing JS index
# lists and the second pass writes in precisely original scan/group order.
GEOMETRY=r'''/** Exact drop-in square geometry optimization; native authority stays in actualTerrain().
 * Same cell polygon, winding, y/UV, source sequence and material group ordering.
 * Six-player axial uses the original audited fan without any approximation.
 */
import {buildKnownGeometry as original} from './actual-topology.mjs';
const need=(x,m)=>{if(!x)throw Error("HOLD_ACTUAL_MAP "+m)};
export function buildKnownGeometry(t){
 if(t.hex)return original(t);
 const n=t.width,radius=t.radius,cell=t.cell_m,half=cell/2;
 const counts=new Uint32Array(6);
 let cells=0,cur=0;
 const start=-radius+1,end=radius;
 // No corner objects, closure callbacks, or geometry scratch JS arrays.
 for(let r=start;r<end;r++){
  const base=(r+radius)*n+radius;
  for(let q=start;q<end;q++){
   const i=base+q,k=t.known[i];
   if(!t.explored[i]||k<1||k>3||!Number.isInteger(k))continue;
   const visible=!!t.current[i];counts[k-1+(visible?0:3)]++;
   cells++;if(visible)cur++;
  }
 }
 need(cells===t.knownCells&&cur===t.currentCells,"physical known/current mesh count differs");
 const position=new Float32Array(cells*12),normal=new Float32Array(cells*12),uv=new Float32Array(cells*8),vcCell=new Float32Array(cells*8),index=new Uint32Array(cells*6);
 const write=new Uint32Array(6),groups=[];
 let offset=0;
 for(let k=0;k<6;k++){
  write[k]=offset;const count=counts[k]*6;
  if(count)groups.push({start:offset,count,materialIndex:k});
  offset+=count;
 }
 let v=0;
 for(let r=start;r<end;r++){
  const base=(r+radius)*n+radius;
  // physicalCenter() for square uses cell*(q+0), cell*r.
  const z=cell*r,z0=z-half,z1=z+half;
  for(let q=start;q<end;q++){
   const i=base+q,k=t.known[i];
   if(!t.explored[i]||k<1||k>3||!Number.isInteger(k))continue;
   const x=cell*(q+0),x0=x-half,x1=x+half,y=k===2?-.04:0;
   const a=v;
   for(let j=0;j<4;j++,v++){
    const px=j<2?x0:x1,pz=j===0||j===3?z0:z1;
    const p=3*v,u=2*v;
    position[p]=px;position[p+1]=y;position[p+2]=pz;
    normal[p+1]=1;uv[u]=px*.32;uv[u+1]=pz*.32;
    vcCell[u]=q;vcCell[u+1]=r;
   }
   const g=k-1+(t.current[i]?0:3),w=write[g];
   index[w]=a;index[w+1]=a+1;index[w+2]=a+2;
   index[w+3]=a;index[w+4]=a+2;index[w+5]=a+3;
   write[g]+=6;
  }
 }
 need(v===cells*4&&offset===index.length&&groups.every(g=>write[g.materialIndex]===g.start+g.count),"typed native mesh count differs");
 return {position,normal,uv,vcCell,index,groups,knownCells:cells,currentCells:cur,triangles:cells*2,unknownGeometry:false,hex:t.hex};
}
'''

def ground(s):
    s=once(s,'import {MAPS,actualTerrain,buildKnownGeometry,cellIndex,strictInterior,decode} from "./actual-topology.mjs";',
           'import {MAPS,actualTerrain,cellIndex,strictInterior,decode} from "./actual-topology.mjs";\nimport {buildKnownGeometry} from "./compatibility-native-ground-buffers-r16.mjs";')
    return s

def transform_scene(s):
    s=once(s,'./compatibility-native-ground-r7.mjs','./compatibility-native-ground-r16.mjs')
    # Preserve R15 role parser ordering and same art acceptance. Independent
    # base textures fetch/verify/decode in parallel, instead of waiting until
    # every role has been parsed and adapted. No extra work or dependencies.
    s=once(s,'const roleStart=performance.now(),roleParallelWidth=3;',
        'const initializeR16Templates=async()=>{\n const roleStart=performance.now(),roleParallelWidth=3;')
    s=once(s,'for(let i=0;i<Math.min(roleParallelWidth,roleRows.length);i++)scheduleRole(roleRows[i],i);',
        'try{for(let i=0;i<Math.min(roleParallelWidth,roleRows.length);i++)scheduleRole(roleRows[i],i);')
    s=once(s,'sharedBytes.clear();\n onStartupStage({stage:"pinned_role_static_templates"',
        '}finally{await Promise.all(pendingParses.values());sharedBytes.clear();}\n onStartupStage({stage:"pinned_role_static_templates"')
    base=span(s,' const [meadow,earth]=await timed("pinned_ground_base_textures_parallel",','\n // Real source photographs')
    # All three independent results (role parser and two image decodes) settle
    # before rejection. Dispose successful base textures on failure; no hidden
    # unfinished task racing a native recovery.
    s=once(s,base,'')
    start=' const ash=privateActualAshSource?'
    s=once(s,start,''' };
 const r16RoleBaseStart=performance.now();
 const r16RoleBase=await Promise.allSettled([initializeR16Templates(),timed("pinned_ground_base_textures_parallel",()=>settledTextures(assetBase,catalog.textures))]);
 const r16RoleBaseFailure=r16RoleBase.find(x=>x.status==="rejected");
 onStartupStage({stage:"r16_roles_and_base_textures_overlap",duration_ms:Math.round(performance.now()-r16RoleBaseStart),source_factories_settled:true,parallel_width:2,ok:!r16RoleBaseFailure});
 if(r16RoleBaseFailure){if(r16RoleBase[1].status==="fulfilled")r16RoleBase[1].value.forEach(t=>t.dispose());throw r16RoleBaseFailure.reason;}
 const [meadow,earth]=r16RoleBase[1].value;
'''+start)
    # helper lives in same scope as pinned texture loader.
    anchor='/** Real live scene reconstructed from current-only native snapshot contracts.'
    # The scene comment text varies by iteration; use exact exported function.
    s=once(s,'export async function createDynamicBattle(','''async function settledTextures(base,textures){
 const results=await Promise.allSettled([bitmapTexture(base,textures.meadow),bitmapTexture(base,textures.earth)]);
 const bad=results.find(x=>x.status==="rejected");if(bad){for(const x of results)if(x.status==="fulfilled")x.value.dispose();throw bad.reason;}
 return results.map(x=>x.value);
}
export async function createDynamicBattle(''')
    # PBR terrain factory uses only exact terrain assets, no settlement
    # material context or scene mutation; launch alongside settlement. The
    # barracks still follows settlement because it consumes its material owner.
    natural=span(s,' const candidateNaturalCurrentMeadow=','\n if(candidateRidgeToe)')
    # extract exact declaration lines including their prior validations
    parts=natural.splitlines()
    if len(parts)!=3 or not parts[2].startswith(' const newTerrain='): raise ValueError('R16 terrain factory shape')
    guard='\n'.join(parts[:2]); expr=parts[2][len(' const newTerrain='):-1]
    s=once(s,natural,'')
    pilot=span(s,' const pilot=artProfile!==','\n if(typeof candidateMatureGarrison')
    if not pilot.endswith(';'):raise ValueError('R16 settlement factory shape')
    pexpr=pilot[len(' const pilot='):-1]
    s=once(s,pilot,guard+'''
 const [pilot,newTerrain]=await r13Pair("r16_settlement_and_terrain_overlap",()=>'''+pexpr.replace('await timed(','timed(')+''',()=>'''+expr.replace('await timed(','timed(')+''');''')
    # Keep rendering stats and artifact receipts from exact R15; add factual
    # accepted-buffer path indicator to existing terrain receipt.
    s=once(s,'return {...proof,actualR12CurrentShoreline:shore,',
            'return {...proof,actualR16NativeGroundBuffers:{squareTypedExact:!s.terrain.hex,twoPass:true,oldAxialFallback:true,sourceAuthorityAndGroupsUnchanged:true},actualR12CurrentShoreline:shore,')
    return s

def overlay(p):
    p=Path(p)
    return {
        'runtime/compatibility-native-ground-buffers-r16.mjs':GEOMETRY.encode(),
        'runtime/compatibility-native-ground-r16.mjs':ground((p/'runtime/compatibility-native-ground-r7.mjs').read_text()).encode(),
    }
