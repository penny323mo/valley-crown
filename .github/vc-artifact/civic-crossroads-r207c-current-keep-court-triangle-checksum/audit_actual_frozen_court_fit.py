"""Read-only exact source envelope and genuine current square keep packet.
This is conservative bounds proof, not actual Three runtime/SAT/screenshots."""
import json,hashlib,base64,math,sys
from pathlib import Path
P=Path(sys.argv[1]);A=Path(sys.argv[2]);O=Path(sys.argv[3]);H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();S=json.loads(P.read_bytes());D=json.loads(A.read_bytes());assert H(A)=='21a6741031fc66226c1fb1c44f703bd1a77d11d88a1866c6543a43579975def2';assert S['active'] and S['lineage']==3 and S['seat']==0 and not S['terrain']['hex'] and not S['sites']; t=S['terrain'];assert t['cell_m']==.85 and t['width']==257 and t['radius']==128;cur,exp,known=[base64.b64decode(t[k]) for k in ('current_b64','explored_b64','known_terrain_b64')]
by={x['file']:x for x in D['actual_rows']};spec={'keep':('castle-keep',1,(5.2,4),1.12,0,-.78,15600),'ward':('timber-frame-house',2,(2.2,1.8),.94,-2.02,2.68,2054),'service':('bakers-awning-stall',2,(2.7,2),.76,2.04,2.67,1160)};parts={}
for k,(name,lod,envelope,s,x,z,tris) in spec.items():
 r=by[f'{name}-lod{lod}.glb'];ref=by[f'{name}-lod1.glb']['actual_decoded_world_bounds'];lo,hi=r['actual_decoded_world_bounds'];a,b=ref;uniform=min(envelope[0]/(b[0]-a[0]),envelope[1]/(b[2]-a[2]));shift=[(a[0]+b[0])/2,a[1],(a[2]+b[2])/2];off=[x,0,z];bounds=[[s*uniform*(v[i]-shift[i])+off[i] for i in range(3)]for v in (lo,hi)];assert r['actual_decoded_triangles']==tris and r['embedded_cc0_notice'];parts[k]={'bounds':bounds,'source_sha256':r['sha256'],'source_triangles':tris,'source_bytes':r['bytes']}
parts['paving']={'bounds':[[-5.75/2,.011,2.03-2.77/2],[5.75/2,.011,2.03+2.77/2]],'authored_triangles':2};p=parts; clearance=p['service']['bounds'][0][0]-p['ward']['bounds'][1][0];assert clearance>=1.75
for a,b in [('keep','ward'),('keep','service'),('ward','service')]:
 la,ha=p[a]['bounds'];lb,hb=p[b]['bounds'];assert any(ha[i]<lb[i] or hb[i]<la[i] for i in [0,1,2]),(a,b)
result=[]
for row in S['settlement_authority']['rows']:
 assert row['kind']=='town_center' and row['complete'] and row['team']==0 and len(row['cells'])==81; mask=set(map(tuple,row['cells'])); cx,cz=row['cell'];assert mask=={(x,z) for x in range(cx-4,cx+5) for z in range(cz-4,cz+5)};assert all(cur[(z+128)*257+x+128] and exp[(z+128)*257+x+128] and known[(z+128)*257+x+128]==1 for x,z in mask)
 wx,wy,wz=row['pose']['world'];y=row['pose']['yaw'];c,s=math.cos(y),math.sin(y);assert abs(wy)<1e-6 and abs(wx-cx*.85)<.0001 and abs(wz-cz*.85)<.0001
 margins=[]
 for v in p.values():
  lo,hi=v['bounds']
  for x in [lo[0],hi[0]]:
   for z in [lo[2],hi[2]]:
    X=wx+x*c+z*s;Z=wz-x*s+z*c; margin=min(X-(cx-4.5)*.85,(cx+4.5)*.85-X,Z-(cz-4.5)*.85,(cz+4.5)*.85-Z);assert margin>.10; margins.append(margin)
 result.append({'id':row['key'],'actual_world':row['pose']['world'],'actual_yaw':y,'current_cells':81,'source_AABB_corners_tested':16,'min_authorized_edge_m':min(margins)})
 proof={'scope':'conservative CPU source AABB bound on genuine current R201 square opening packet, not runtime/SAT/pick/visual acceptance','packet_sha256':H(P),'actual_source_decoder_sha256':H(A),'actual_current_rows':result,'parts':parts,'central_clearance_m':clearance,'total_triangles':sum(x.get('source_triangles',x.get('authored_triangles',0)) for x in parts.values()),'baseline_triangles':15600,'source_triangle_delta_ratio':sum(x.get('source_triangles',x.get('authored_triangles',0)) for x in parts.values())/15600-1,'model_entities_added':0,'actual_fully_paid_sites_in_packet':0,'public':False}
O.write_text(json.dumps(proof,indent=2,sort_keys=True)+'\n');print(H(O),json.dumps(proof))
