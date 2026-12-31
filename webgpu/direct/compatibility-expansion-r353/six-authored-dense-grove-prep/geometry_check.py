#!/usr/bin/env python3
"""Offline exact original source convex envelope + stock-cell geometry, no raster."""
from pathlib import Path
import sys,math,json,itertools,hashlib
sys.dont_write_bytecode=True
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parent/'vc-r348-six-mature-beech-proportion-prep'))
import geometry_check as g
old=3.75808954238892
prior_ratios=[.985,.89,.82]
prior_roots=[(-.41,-.25),(.43,-.25),(.02,.50)]
dense_ratios=[.985,.89,.82,.73,.70]
dense_roots=[(0,-.12),(-.60,-.34),(.59,-.36),(.61,.57),(-.56,.61)]
def poly_for(ratios,roots,key):
    polygons=[];trunk_points=[]
    trunk=g.parts[2]['bounds'];tx=(trunk[0][0]+trunk[1][0])/2-g.center[0];tz=(trunk[0][2]+trunk[1][2])/2-g.center[2]
    for k,(h,r) in enumerate(zip(ratios,roots)):
        yaw=key*1.17+k*2.39996;root2=g.rot(r,key*.61);scale=old*h/(g.hi[1]-g.lo[1])
        def point(p):return tuple(x*scale+y for x,y in zip(g.rot(p,yaw,True),root2))
        polygons.append([point(p) for p in g.poly])
        trunk_points.append(point((tx,tz)))
    return polygons,trunk_points
def sub(a,b):return a[0]-b[0],a[1]-b[1]
def cross(a,b):return a[0]*b[1]-a[1]*b[0]
def clip(poly,other):
    for a,b in zip(other,other[1:]+other[:1]):
        if not poly:return []
        d=sub(b,a); output=[]
        def side(p):return cross(d,sub(p,a))
        for p,q in zip(poly,poly[1:]+poly[:1]):
            sp,sq=side(p),side(q)
            if sp>=0:output.append(p)
            if (sp>=0)!=(sq>=0):
                t=sp/(sp-sq);output.append((p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t))
        poly=output
    return poly
def union_area(polys):
    s=0.
    for k in range(1,len(polys)+1):
        for order in itertools.combinations(polys,k):
            p=order[0]
            for q in order[1:]:
                p=clip(p,q)
                if not p:break
            if len(p)>=3:s+=(1 if k%2 else -1)*g.area(p)
    return s
rs=[]
mask_area=19*3*math.sqrt(3)/2*(.85/math.sqrt(3))**2
for key in range(4):
    prior,trunks=poly_for(prior_ratios,prior_roots,key)
    dense,dense_trunks=poly_for(dense_ratios,dense_roots,key)
    fit=g.test([old*x for x in dense_ratios],dense_roots,key)
    pa,da=union_area(prior),union_area(dense)
    spacing=min(math.dist(x,y) for i,x in enumerate(dense_trunks) for y in dense_trunks[i+1:])
    assert fit['valid'] and fit['minimum_separation_m']>.04 and da>pa and spacing>.45
    rs.append({'key':key,'prior_convex_mesh_envelope_union_m2':pa,'candidate_convex_mesh_envelope_union_m2':da,'relative_growth_pct':100*(da/pa-1),'candidate_mask_area_pct':100*da/mask_area,'minimum_outside_cell_separating_axis_m':fit['minimum_separation_m'],'minimum_transformed_trunk_bounds_center_spacing_m':spacing,'fit_each_tree':fit['all_tree_hull_separation_m']})
out={'schema':'vc-r353-original-mesh-grove-geometric-analysis/1','actual_original_glb_sha256':g.sha(g.SOURCE),'actual_source_mesh_parts':g.parts,'actual_reference_old_grove_height_m':old,'radius2_native_cell_count':19,'native_cell_width_m':.85,'stock_cell_union_area_m2':mask_area,'source_mature_prior_tree_heights_m':[old*x for x in prior_ratios],'source_candidate_tree_heights_m':[old*x for x in dense_ratios],'candidate_roots_m':dense_roots,'prior_trees':3,'candidate_trees':5,'prior_triangles_each_grove':17124,'candidate_triangles_each_grove':28540,'two_grove_cap_total_triangles':57080,'max_additional_triangles_two_groves':22832,'fit_rows':rs,'limitation':'Convex hull source mesh envelopes, not true opaque coverage, shadows or raster. Runtime refits actual imported hull per tree against actual native current stock mask. No asset or native authority change.'}
(root/'geometry-result.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(rs,indent=2))
