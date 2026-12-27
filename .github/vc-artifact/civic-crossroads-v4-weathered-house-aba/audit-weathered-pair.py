from pathlib import Path
import hashlib,json,sys
import struct,zlib

def decode_png(p):
 b=p.read_bytes();assert b[:8]==b'\x89PNG\r\n\x1a\n';i=8;ID=[];W=H=C=0
 while i<len(b):
  n=struct.unpack('>I',b[i:i+4])[0];k=b[i+4:i+8];d=b[i+8:i+8+n];assert zlib.crc32(k+d)&0xffffffff==struct.unpack('>I',b[i+8+n:i+12+n])[0];i+=12+n
  if k==b'IHDR':
   W,H,depth,color,co,fi,inl=struct.unpack('>IIBBBBB',d);assert (W,H)==(844,390) and depth==8 and color in [2,6] and co==fi==inl==0;C=3 if color==2 else 4
  elif k==b'IDAT':ID.append(d)
  elif k==b'IEND':break
 q=zlib.decompress(b''.join(ID));stride=W*C;assert len(q)==H*(stride+1);out=[];prev=bytearray(stride)
 for y in range(H):
  f=q[y*(stride+1)];row=bytearray(q[y*(stride+1)+1:(y+1)*(stride+1)]);assert f<=4
  for x in range(stride):
   a=row[x-C] if x>=C else 0;bb=prev[x];c=prev[x-C] if x>=C else 0
   if f==1:v=a
   elif f==2:v=bb
   elif f==3:v=(a+bb)//2
   elif f==4:
    v0=a+bb-c;pa,pb,pc=abs(v0-a),abs(v0-bb),abs(v0-c);v=a if pa<=pb and pa<=pc else bb if pb<=pc else c
   else:v=0
   row[x]=(row[x]+v)&255
  out.append(bytes(row) if C==3 else b''.join(row[x:x+3] for x in range(0,stride,C)));prev=row
 return out
M,O=map(Path,sys.argv[1:]);J=lambda p:json.loads(p.read_bytes());H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
arms=("A0","B","A1");r={x:J(O/x/"receipt.json") for x in arms};a,b,c=(r[x] for x in arms)
for x,z in r.items():
 assert z["schema"]=="vc-private-native-v4-weathered-house-ABA-webgpu-visual/1" and z["arm"]==x and z["actual_renderer_pass"] and z["actual_native_replay_only"] and not z["live_gameplay"] and not z["playable"] and not z["public"] and not z["actual_native_raw_browser_touch"] and not z["errors"]
 d=z["actual"]["device"];e=z["actual"]["evidence"]
 assert e["actualRiverwoodNativeReplay"] is True and e["actualRiverwoodLive"] is False and e["actual_backend"]=="webgpu" and not e["missing"] and d["actual_gpu_queue_completed"] and not d["device_lost"] and not d["uncaptured_errors"] and not d["webgl2_context_confirmed"]
 assert z["actual_final_health"]["d"]["actual_gpu_queue_completed"] and not z["actual_final_health"]["h"]["lost"] and not z["actual_final_health"]["h"]["uncaptured"]
 for f,p in z["runtime"].items():
  q=M/("replay-"+x)/f;assert H(q)==p["sha256"] and q.stat().st_size==p["bytes"]
 shot=z["screenshots"][0];p=O/x/shot["file"];assert shot["actual_original_png"] and shot["actual_pixels"]["nonblank"] and H(p)==shot["sha256"] and p.stat().st_size==shot["bytes"]
for k in ["packet","audit","tick","sequence","session","view","house_row","local_house_roi","physical_shadow_roi"]:assert a[k]==b[k]==c[k],k
assert a["tick"]==494 and a["sequence"]==20 and a["view"]["orthographic_size"]==12 and a["packet"]["sha256"]=="a68a3bd8c1dfb2ea90b0fbe4c8be63845327f1c7b270360f0a2c3beb2ab35aca"
am,bm,cm=(v["runtime"] for v in (a,b,c));assert am==cm and set(am)==set(bm) and {k for k in am if am[k]!=bm[k]}=={"mature-house-frontage.mjs","mature-house-frontage-geometry.mjs","tevy-pilot.mjs"}
x,y,z=(q["actual"]["evidence"] for q in (a,b,c))
for k in ["terrain","actors","staticRows","currentWoodsArt","currentFogVeil","currentTufts","currentRiverwoodWaterRelief","actualCurrentBarracks"]:assert x[k]==y[k]==z[k],k
assert x["currentTerrainArt"]["status"]==y["currentTerrainArt"]["status"]==z["currentTerrainArt"]["status"]=="PRIVATE_LIVE_CURRENT_PBR_TERRAIN"
hx,hy,hz=(next(h for h in e["tevy"]["rendered"] if h["id"]=="site:0") for e in (x,y,z))
assert hx==hz and hx["triangles"]==2014 and hy["triangles"]==3324 and all(h["actual_full_triangle_sat"] and h["actual_current_occupied_cells"]==9 for h in (hx,hy,hz))
assert hx["actual_asset_sha"]==hy["actual_asset_sha"] and hx["world"]==hy["world"]==a["house_row"]["pose"]["world"] and hx["yaw"]==hy["yaw"]==a["house_row"]["pose"]["yaw"]
assert all([q for q in e["tevy"]["rendered"] if q["id"]!="site:0"]==[q for q in x["tevy"]["rendered"] if q["id"]!="site:0"] for e in (y,z))
assert all(e["currentArchitectureContact"]["noncurrent_changed"]==0 for e in (x,y,z))
assert x["draws"]==y["draws"]==z["draws"] and x["lighting"]["actual_caster_meshes"]==y["lighting"]["actual_caster_meshes"]==z["lighting"]["actual_caster_meshes"]
assert y["lighting"]["actual_caster_triangles"]-x["lighting"]["actual_caster_triangles"]==1310 and x["lighting"]["actual_caster_triangles"]==z["lighting"]["actual_caster_triangles"]
for e in (x,y,z):assert e["lighting"]["within_target_texel"] and e["lighting"]["actual_current_visibility_unchanged"] and e["lighting"]["actual_camera_unchanged"] and e["lighting"]["actual_entities_unchanged"]
assert x["lighting"]["lighting"]==y["lighting"]["lighting"]==z["lighting"]["lighting"]
assert hy["actual_paid_house_mass"]["actual_materials"]==hx["actual_paid_house_mass"]["actual_materials"]
w=hy["actual_paid_house_mass"]["actual_original_weathered_roof"];assert w=={"actualPhysicalCourses":14,"actualOverlappingShingles":132,"actualRafterEnds":14,"actualAttachedRainHood":True,"actualOpenMasonryFlue":True,"actualNoNewMaterialBuckets":True}
l,t,rr,bb=a["local_house_roi"];sl,st,sr,sb=a["physical_shadow_roi"];assert sl<=l<rr<=sr and st<=t<bb<=sb
p=[decode_png(O/k/r[k]["screenshots"][0]["file"]) for k in arms]
full=local=outside=repeat=anyrep=0
for y0,(u,v,w0) in enumerate(zip(*p)):
 assert len(u)==len(v)==len(w0)==844*3
 for x0 in range(844):
  i=x0*3;d=max(abs(u[i+j]-v[i+j]) for j in range(3));rep=max(abs(u[i+j]-w0[i+j]) for j in range(3))
  repeat+=rep>12;anyrep+=rep>0
  if d>12:
   full+=1;local+=t<=y0<bb and l<=x0<rr;outside+=not(st<=y0<sb and sl<=x0<sr)
# Preserve measurable failure before qualification; don't hide frame-wide effects.
out={"schema":"vc-independent-actual-v4-weathered-house-ABA-webgpu-pair/1","actual_private_pair_pass":False,"public":False,"playable":False,"live_gameplay":False,"actual_raw_browser_touch":False,"native_packet":a["packet"],"native_audit":a["audit"],"actual_same_native_camera":a["view"],"actual_same_tick":a["tick"],"actual_same_sequence":a["sequence"],"actual_native_paid_house_current_cells":9,"actual_before_triangles":2014,"actual_after_triangles":3324,"actual_before_draws":x["draws"],"actual_after_draws":y["draws"],"actual_caster_triangle_delta":1310,"actual_weathered_source":hy["actual_paid_house_mass"]["actual_original_weathered_roof"],"actual_house_roi_bounds_ltrb":[l,t,rr,bb],"actual_physical_shadow_roi_bounds_ltrb":[sl,st,sr,sb],"actual_house_roi_pixels_changed_gt12":local,"actual_full_frame_pixels_changed_gt12":full,"actual_outside_physical_shadow_roi_gt12":outside,"actual_A0_A1_repeated_gt12":repeat,"actual_A0_A1_repeated_any_rgb":anyrep,"actual_original_images":{k:r[k]["screenshots"][0] for k in arms},"actual_receipt_sha256":{k:H(O/k/"receipt.json") for k in arms},"root_visual_admission_required":True}
f=O/"independent-actual-pair.json"
f.write_text(json.dumps(out,sort_keys=True,indent=2)+"\n")
assert local>300 and outside==0 and anyrep==0,(local,full,outside,repeat,anyrep)
out["actual_private_pair_pass"]=True;f.write_text(json.dumps(out,sort_keys=True,indent=2)+"\n")
