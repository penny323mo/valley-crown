"""Private debug-only source, records narrow rejected authority metadata, never changes guard or input."""
from pathlib import Path
import hashlib,json,sys,shutil
root,manifest,out=map(Path,sys.argv[1:])
H=lambda b:hashlib.sha256(b).hexdigest()
m=json.loads(manifest.read_bytes());assert H(manifest.read_bytes())=='37cc42e943a7936cdb831d1864f284ac5974ec54b12ef7eda6063401cba725b1' and m['file_count']==844 and m['private'] and not m['public'] and not m['publish']
assert set(x.relative_to(root).as_posix() for x in root.rglob('*') if x.is_file())==set(m['files'])
for n,r in m['files'].items():
 b=(root/n).read_bytes();assert len(b)==r['bytes'] and H(b)==r['sha256']
assert not out.exists();out.mkdir();dest=out/'package';shutil.copytree(root,dest)
p=dest/'vc-launch.js';old=p.read_bytes();s=old.decode()
a='''    receive(encoded){
      try{
        const p=JSON.parse(encoded);assert(p.schema===PROTOCOL,"packet");
        let raw=p.snapshot;'''
b='''    receive(encoded){
      let rejectedWire=null;
      try{
        const p=JSON.parse(encoded);assert(p.schema===PROTOCOL,"packet");
        let raw=p.snapshot;rejectedWire=raw;'''
assert s.count(a)==1;s=s.replace(a,b)
a='''      }catch(e){clearArt();queueMicrotask(()=>onError(e));}
    },'''
b='''      }catch(e){
        const r=rejectedWire,t=r?.terrain,n=r?.native_viewport_recovery,a=r?.terrain_art_current,settle=r?.settlement_authority;
        // Private diagnostic only. No hidden coordinates/actors/resource data.
        const row={error:String(e?.message??e),active:r?.active??null,session:r?.session??null,tick:r?.tick??null,sequence:r?.sequence??null,lineage:r?.lineage??null,seat:r?.seat??null,paused:r?.paused??null,input_allowed:r?.input_allowed??null,terrain:t?{width:t.width,radius:t.radius,hex:t.hex,cell_m:t.cell_m}:null,native_viewport_recovery:n??null,actual_private_count_scope:actualPrivateCountScope(r),logistics_present:!!r&&Object.hasOwn(r,"own_logistics_current"),ash_present:!!r&&Object.hasOwn(r,"ash_settlement_authority"),settlement_schema:settle?.schema??null,settlement_eligible:settle?.eligible??null,terrain_art_schema:a?.schema??null,terrain_art_eligible:a?.eligible??null,terrain_art_count:a?.actual_map_count??null,terrain_art_digest:r?.terrain_art_digest??null,terrain_art_ref:r?.terrain_art_ref??null};
        console.log("VC_PRIVATE_REJECTED_WIRE "+JSON.stringify(row));
        clearArt();queueMicrotask(()=>onError(e));}
    },'''
assert s.count(a)==1;s=s.replace(a,b)
new=s.encode();p.write_bytes(new);m['files']['vc-launch.js']={'bytes':len(new),'sha256':H(new)};m['payload_bytes']+=len(new)-len(old)
m['actual_private_wire_diagnostic_only']=True;m['actual_private_wire_diagnostic_base_manifest']='37cc42e943a7936cdb831d1864f284ac5974ec54b12ef7eda6063401cba725b1';m['actual_private_wire_diagnostic_changed']={'vc-launch.js':{'before':H(old),'after':H(new)}}
(out/'manifest.json').write_bytes((json.dumps(m,sort_keys=True,indent=2)+'\n').encode())
print(H((out/'manifest.json').read_bytes()),H(new),len(new))
