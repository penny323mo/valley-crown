#!/usr/bin/env python3
"""Create additive exact occupied-cell SAT fast path for R33 opening models.

Usage: python apply.py PACKAGE_ROOT [R33_SCENE_NAME]
R33_SCENE_NAME absent => create modules only; integrator can invoke
patch_scene separately. Original paths are not altered.
"""
import pathlib,sys

def one(s,a,b):
    assert s.count(a)==1, (s.count(a),a[:100])
    return s.replace(a,b,1)

def overlay(src):
    rt=pathlib.Path(src)/'runtime'
    out={}
    source=(rt/'actual-footprint-fit.mjs').read_text()
    a=source.index('function candidateCells(')
    b=source.index('export function triangleSupported(',a)
    source=source[:a]+"""// Reject the same unsupported/out-of-map cells as before. Already-owned
// cells cannot violate the test, irrespective of triangle/polygon overlap;
// avoid constructing their physical polygons and projection arrays entirely.
// The expanded off-map mathematical polygon is evaluated exactly as before.
function unsupportedOverlap(t,mask,vertices,inclusive){
 let minQ=Infinity,minR=Infinity,maxQ=-Infinity,maxR=-Infinity;
 for(const [x,z] of vertices){
   const [q,r]=fractionalCell(t,x,z);
   minQ=Math.min(minQ,q);maxQ=Math.max(maxQ,q);
   minR=Math.min(minR,r);maxR=Math.max(maxR,r);
 }
 const q0=Math.floor(minQ)-1,q1=Math.ceil(maxQ)+1,r0=Math.floor(minR)-1,r1=Math.ceil(maxR)+1;
 if((q1-q0+1)*(r1-r0+1)>4096)throw Error('unbounded actual geometric support');
 for(let r=r0;r<=r1;r++)for(let q=q0;q<=q1;q++){
   const inside=domain(t,q,r);
   if(inside&&mask.has(q+','+r))continue;
   const T=inside?t:{...t,radius:Math.max(t.radius,Math.abs(q)+1,Math.abs(r)+1,Math.abs(q+r)+1)};
   if(overlap(vertices,cellPolygon(T,q,r),inclusive))return true;
 }
 return false;
}
"""+source[b:]
    source=one(source,""" for(const [q,r,T=t] of candidateCells(t,vertices)){
  if(overlap(vertices,cellPolygon(T,q,r),degenerate)&&(!domain(t,q,r)||!mask.has(key([q,r]))))return false;
 }
 return true;""",""" return !unsupportedOverlap(t,mask,vertices,degenerate);""")
    source=one(source,""" for(const [q,r,T=t] of candidateCells(t,poly))if(overlap(poly,cellPolygon(T,q,r),true)&&(!domain(t,q,r)||!mask.has(key([q,r]))))return false;
 return true;""",""" return !unsupportedOverlap(t,mask,poly,true);""")
    # Original overlap, uniqueCell and authority unchanged. Avoid candidate array
    # allocations; no inference about polygon coverage or permission.
    out["runtime/actual-footprint-fit-r33.mjs"]=source.encode()
    town=(rt/'compatibility-r31-town-pilot.mjs').read_text()
    town=one(town,"""   for(let z=loZ;z<=hiZ;z++)for(let x=loX;x<=hiX;x++)if(overlapTriangleSquare(...pts,x*m,z*m,h)&&!mask.has(key(x,z)))throw Error("actual prefab triangle support outside paid footprint "+row.key);""","""   // A paid current cell cannot violate the support test. Preserve the
   // exact original overlap function for every uncovered candidate cell.
   for(let z=loZ;z<=hiZ;z++)for(let x=loX;x<=hiX;x++)if(!mask.has(key(x,z))&&overlapTriangleSquare(...pts,x*m,z*m,h))throw Error("actual prefab triangle support outside paid footprint "+row.key);""")
    out["runtime/compatibility-r33-sat-town-pilot.mjs"]=town.encode()
    mineral=(rt/'compatibility-r32-mineral-atlas.mjs').read_text()
    mineral=one(mineral,"'./actual-footprint-fit.mjs'","'./actual-footprint-fit-r33.mjs'")
    out["runtime/compatibility-r33-sat-mineral-atlas.mjs"]=mineral.encode()
    resource=(rt/'compatibility-r32-resource-pilot.mjs').read_text()
    resource=one(resource,"'./actual-footprint-fit.mjs'","'./actual-footprint-fit-r33.mjs'")
    resource=one(resource,"'./compatibility-r32-mineral-atlas.mjs'","'./compatibility-r33-sat-mineral-atlas.mjs'")
    out["runtime/compatibility-r33-sat-resource-pilot.mjs"]=resource.encode()
    return out

def transform_scene(s):
    s=one(s,"'./compatibility-r32-resource-pilot.mjs'","'./compatibility-r33-sat-resource-pilot.mjs'")
    return one(s,'"./compatibility-r31-town-pilot.mjs"','"./compatibility-r33-sat-town-pilot.mjs"')

if __name__ == '__main__':
    root=pathlib.Path(sys.argv[1])
    for p,data in overlay(root).items(): (root/p).write_bytes(data)
    if len(sys.argv)>2:
        scene=root/'runtime'/sys.argv[2]
        scene.write_text(transform_scene(scene.read_text()))
