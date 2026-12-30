import hashlib,json,pathlib
P=pathlib.Path('/workspace/scratch/539b1a9434de')
S=P/'vc-r119-four-fixed-worker-manual-save-private-source/project'
W=P/'vc-r119-paid-market-web'
O=pathlib.Path(__file__).parent
sha=lambda x:hashlib.sha256(x).hexdigest()
entries={}
def load(root,name):
 b=(root/name).read_bytes();entries[name]={'before':sha(b),'bytes_before':len(b)};return b.decode()
def one(s,a,b):
 assert s.count(a)==1,(a,s.count(a));return s.replace(a,b)
def out(name,s):
 b=s.encode();p=O/name;assert not p.exists();p.write_bytes(b);entries[name].update(after=sha(b),bytes_after=len(b))
# Keep all model/current-fog, camera, input and paid/current-source stock authority.
name='frontier_r53_spacing_artist_bridge.gd'
s=load(S,name)
s=one(s,'const R53_ART="vc-r53-current-spacing-art/1"','const R53_ART="vc-r53-current-spacing-art/1"\n# Explicit no-renderer native-only host profile, never an art admission.\nconst NATIVE_READBACK_ONLY_PROFILE="vc-r120-native-only-passive-observer/1"\nfunc _native_readback_only()->bool:return false')
s=one(s,'\tvar terrain_ready:bool=g.r53_refresh_actual_landscape()\n\tvar terrain:Dictionary=R53Terrain.snapshot(g,4,true) if terrain_ready else {"schema":R53Terrain.SCHEMA,"eligible":false,"reason":"exact RegionalTerrain/forecourt CPU source unavailable"}',
'''\t# Refresh the actual native landscape even when no optional crop is sent.
\tvar terrain_ready:bool=g.r53_refresh_actual_landscape()
\tif _native_readback_only():
\t\t# Optional Three consumes these two payloads; native-only does not.
\t\t# Never report a renderer-ready crop, or infer native ground absent.
\t\tpacket["terrain_art_current"]={"schema":R53Terrain.SCHEMA,"eligible":false,"reason":"explicit_native_only_observer_no_optional_renderer_crop"}
\t\tpacket["settlement_authority"]={"schema":"vc-r183-settlement-authority/1","eligible":false}
\t\tpacket["stock_art_current"]=R53Wood.capture(g,packet.stocks,4)
\t\tpacket["nonwood_stock_art_current"]=R53Stock.capture(g,packet.stocks)
\t\tpacket["r53_render_authority"]={"schema":R53_ART,"base_scope":SpacingScope.PROFILE,"model":SpacingScope.MODEL_ID,"geometry":SpacingScope.GEOMETRY_ID,"source_view_script":SpacingScope.VIEW_PATH,"actual_terrain_eligible":false,"native_canvas_required":true,"native_draw_lease":false,"native_simulation_mutation":false,"public":false,"native_readback_only":NATIVE_READBACK_ONLY_PROFILE,"actual_native_landscape_refreshed":terrain_ready}
\t\treturn packet
\tvar terrain:Dictionary=R53Terrain.snapshot(g,4,true) if terrain_ready else {"schema":R53Terrain.SCHEMA,"eligible":false,"reason":"exact RegionalTerrain/forecourt CPU source unavailable"}''')
out(name,s)
name='frontier_r83_startup_transition_bridge.gd'
s=load(S,name)
s=one(s,'var pending_startup_after_pulse:int=0','var pending_startup_after_pulse:int=0\nvar passive_native_readback:bool=false\n\nfunc _native_readback_only()->bool:return passive_native_readback')
s=one(s,'func dispatch(raw:String)->Dictionary:\n\t_watchdog()','func dispatch(raw:String)->Dictionary:\n\t_watchdog()\n\t# Passive native-only observer is incapable of JS command or lease dispatch.\n\t# The original physical Godot input path is unchanged.\n\tif passive_native_readback:return _transition_reply(false,"native_only_observer_readonly",0)')
s=one(s,'func _on_request(args:Array):\n\tif busy','func _on_request(args:Array):\n\tif passive_native_readback:return\n\tif busy')
s=one(s,'\trequest_callback=JavaScriptBridge.create_callback(_on_request);host.attach(request_callback)','\t# Missing/unknown property keeps the original complete renderer protocol.\n\tpassive_native_readback=str(host.nativeReadbackOnly)==NATIVE_READBACK_ONLY_PROFILE\n\trequest_callback=JavaScriptBridge.create_callback(_on_request);host.attach(request_callback)')
out(name,s)
name='host.template.mjs'
s=load(W,name)
s=one(s,"export const STARTUP='vc-r83-pulse-ack-frozen-visible-scene/1';","export const STARTUP='vc-r83-pulse-ack-frozen-visible-scene/1';\nexport const NATIVE_READBACK_ONLY='vc-r120-native-only-passive-observer/1';")
s=one(s,'export function decodeSpacingFrame(p){','export function decodeSpacingFrame(p,{nativeReadbackOnly=false}={}){')
s=one(s,"  const art=artTerrain(p,current);artStocks(p,visible);artSettlement(p,visible,current);","""  // A deliberately reduced packet is valid ONLY on the agreed passive
  // observer. Existing full-renderer host never admits this packet.
  if(nativeReadbackOnly){
   const a=p.r53_render_authority,t=p.terrain_art_current,b=p.settlement_authority;
   ck(a.native_readback_only===NATIVE_READBACK_ONLY&&typeof a.actual_native_landscape_refreshed==='boolean'&&a.actual_terrain_eligible===false&&exact(t,['schema','eligible','reason'])&&t.schema==='vc-current-terrain-art/1'&&t.eligible===false&&t.reason==='explicit_native_only_observer_no_optional_renderer_crop'&&exact(b,['schema','eligible'])&&b.schema==='vc-r183-settlement-authority/1'&&b.eligible===false&&p.presentation_lease.state==='native'&&!p.presentation_lease.actual_viewport_disable_3d&&p.startup_transition.state==='native'&&!p.startup_transition.actual_native_process_disabled&&p.startup_transition.native_3d_enabled,'explicit passive native-only readback');
  }else ck(!Object.hasOwn(p.r53_render_authority,'native_readback_only'),'full renderer requires full source contract');
  const art=artTerrain(p,current);artStocks(p,visible);artSettlement(p,visible,current);""")
s=one(s,'{onSnapshot=()=>{},onReply=()=>{},onHold=()=>{}}={})','{onSnapshot=()=>{},onReply=()=>{},onHold=()=>{},nativeReadbackOnly=false}={})')
s=one(s,'const d=decodeSpacingFrame(packet.snapshot);','const d=decodeSpacingFrame(packet.snapshot,{nativeReadbackOnly});')
s=one(s,'if(d.artReady)admittedFrames.add(f);','if(d.artReady&&!nativeReadbackOnly)admittedFrames.add(f);')
s=one(s,' function sendRequest(q,wait=false){\n  if(!cb',' Object.defineProperty(host,"nativeReadbackOnly",{value:nativeReadbackOnly?NATIVE_READBACK_ONLY:null,writable:false,configurable:false});\n function sendRequest(q,wait=false){\n  if(nativeReadbackOnly)throw Error("passive native-only observer cannot dispatch");\n  if(!cb')
s=one(s,' target[HOST]=host;admittedHosts.add(host);return {ok:true,host,client};',' target[HOST]=host;admittedHosts.add(host);const exposed=nativeReadbackOnly?Object.freeze({get snapshot(){return latest;},get receivedAt(){return lastPacketWall;},isFresh(maxMs=1500){return !!latest&&performance.now()-lastPacketWall<=maxMs;}}):client;return {ok:true,host,client:exposed};')
out(name,s)
name='native-only-boot.template.mjs'
s=load(W,name)
s=one(s,'{onSnapshot:s=>{latest=s;},onHold:r=>{reason=String(r);}}','{nativeReadbackOnly:true,onSnapshot:s=>{latest=s;},onHold:r=>{reason=String(r);}}')
out(name,s)
(O/'source-receipt.json').write_text(json.dumps({'schema':'vc-r120-native-only-passive-observer-source/1','source_only':True,'actual_runtime':False,'actual_browser':False,'no_model_or_visual_source_change':True,'physical_input_unchanged':True,'freshness_threshold_unchanged':1500,'exact_base_source_receipt':sha((S.parent/'source-receipt.json').read_bytes()),'entries':entries},indent=2,sort_keys=True)+'\n')
