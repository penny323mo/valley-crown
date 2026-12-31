from pathlib import Path
import json,hashlib,difflib,subprocess
root=Path.cwd();out=root/'vc-r356-six-house-construction-stages-prep';base=root/'vc-r354-integrated-private-source/project'
sha=lambda x:hashlib.sha256(x.read_bytes()).hexdigest()
import_receipt=root/'vc-r354-integrated-private-source/actual-import-receipt.json'
art='frontier_realm_construction_art.gd';view='frontier_r46_parallel_fronts_view.gd'
f=(base/art);s=f.read_text();assert 'R356Occupancy' not in s
(out/art).write_text(s+(out/'construction-addition.gd.txt').read_text())
f=(base/view);s=f.read_text()
needle='\tr316_worker.tick(self)\n\nfunc _r328_publish_current_aim():'
assert s.count(needle)==1
s=s.replace(needle,'\tr316_worker.tick(self)\n\t_r356_tick()\n'+(out/'view-addition.gd.txt').read_text()+'\nfunc _r328_publish_current_aim():')
needle='\t\tresult["r350_native_home_ore"]=r350_six_ore_receipt()'
assert s.count(needle)==1
s=s.replace(needle,needle+'\n\t\tresult["r356_native_paid_house_progress"]=r356_construction_receipt()')
(out/view).write_text(s)
pins={};patch=''
for name in [art,view]:
    a=base/name;b=out/name
    pins[name]={'before':sha(a),'after':sha(b),'bytes':b.stat().st_size}
    patch+=''.join(difflib.unified_diff(a.read_text().splitlines(True),b.read_text().splitlines(True),fromfile='a/'+name,tofile='b/'+name))
p=out/'r356-construction-stages.patch';p.write_text(patch)
for reverse in [False,True]:
    cp=subprocess.run(['patch','--dry-run','--batch','--fuzz=0','-p1','-i',str(p)]+(['-R'] if reverse else []),cwd=out if reverse else base,capture_output=True,text=True)
    assert cp.returncode==0,cp.stdout+cp.stderr
print(pins)
