import pathlib,hashlib,json
P=pathlib.Path('/tmp/vc-r120-prep/native-only-readback-budget')
O=pathlib.Path(__file__).parent
H=lambda x:hashlib.sha256(x).hexdigest()
rows={}
def edit(n,a,b):
 p=P/n;s=p.read_bytes();t=s.decode();assert t.count(a)==1
 r=t.replace(a,b).encode();assert not (O/n).exists();(O/n).write_bytes(r);rows[n]={'before':H(s),'after':H(r)}
edit('frontier_r53_spacing_artist_bridge.gd','''\tvar actual_current:PackedByteArray=g.sight_now.duplicate()
\tvar model_visible:Dictionary=g.sim._repair_visible_cells(g.seat)
\tfor i:int in actual_current.size():
\t\tif actual_current[i]>0 and not model_visible.has(g.sim.map.decode(i)):actual_current[i]=0''','''\tvar actual_current:PackedByteArray=g.sight_now.duplicate()
\tvar model_visible:Dictionary=g.sim._repair_visible_cells(g.seat)
\tif _native_readback_only():
\t\t# Equivalent intersection, but enumerate actual model-visible keys
\t\t# instead of every map cell. Copy ONLY actual native view bytes.
\t\t# Range check x/y first: map.index() accepts out-of-map coordinates
\t\t# and without this check could alias an unrelated in-map row.
\t\tvar view_current:PackedByteArray=g.sight_now
\t\tactual_current.fill(0)
\t\tvar radius:int=g.sim.map.radius
\t\tfor key:Variant in model_visible:
\t\t\tif not key is Vector2i:continue
\t\t\tvar c:Vector2i=key
\t\t\tif c.x< -radius or c.x>radius or c.y< -radius or c.y>radius:continue
\t\t\tvar i:int=g.sim.map.index(c)
\t\t\tif i>=0 and i<view_current.size() and g.sim.map.decode(i)==c:actual_current[i]=view_current[i]
\telse:
\t\tfor i:int in actual_current.size():
\t\t\tif actual_current[i]>0 and not model_visible.has(g.sim.map.decode(i)):actual_current[i]=0''')
# Preserve original general decoder's exact byte-count contract. Avoid one
# callback + string character allocation for every byte.
edit('host.template.mjs',""" const bytes=Uint8Array.from(atob(x),c=>c.charCodeAt(0));ck(bytes.length===size,'actual byte count');
 return bytes;""",""" const decoded=atob(x);ck(decoded.length===size,'actual byte count');
 const bytes=new Uint8Array(size);for(let i=0;i<size;i++)bytes[i]=decoded.charCodeAt(i);
 return bytes;""")
(O/'source-receipt.json').write_text(json.dumps({'schema':'vc-r120-passive-fog-budget-source/1','source_only':True,'original_full_native_fog_authority_retained':True,'exact_map_index_formula':'(y+radius)*width+x+radius','actual_current_source_byte_preserved':True,'old_normal_route_full_map_intersection_retained':True,'entries':rows},indent=2,sort_keys=True)+'\n')
