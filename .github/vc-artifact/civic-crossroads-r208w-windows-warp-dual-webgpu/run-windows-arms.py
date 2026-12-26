"""Run actual native WARP capability probe and bounded browser arms on hosted Windows."""
from pathlib import Path
import hashlib,json,os,subprocess,sys
assert len(sys.argv)==5 and os.name=='nt' and os.environ['GITHUB_ACTIONS']=='true'
S,O,chrome,pt=map(Path,sys.argv[1:]);A=O/'actual';H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
p=json.loads((S/'npm-integrity-pins.json').read_text());q=json.loads((pt/'package-lock.json').read_text())
for k,v in p.items():
 a=q['packages']['node_modules/'+k];assert a['version']==v['version']and a['integrity']==v['integrity']
assert H(chrome)==os.environ['VC_ACTUAL_CHROME_SHA256']
# Read-only native API capability test, no Godot or graphics optional feature
# installation. Failure is preserved and browser evidence still independently tested.
build=O/'native-build';build.mkdir();native=A/'native-warp.txt'
try:
 vswhere=Path(os.environ['ProgramFiles(x86)'])/'Microsoft Visual Studio'/'Installer'/'vswhere.exe'
 vs=subprocess.check_output([str(vswhere),'-latest','-products','*','-requires','Microsoft.VisualStudio.Component.VC.Tools.x86.x64','-property','installationPath'],timeout=20,text=True).strip()
 assert vs
 vcvars=Path(vs)/'VC'/'Auxiliary'/'Build'/'vcvars64.bat';assert vcvars.is_file()
 exe=build/'native-warp.exe';cmd=f'call "{vcvars}" >nul && cl.exe /nologo /EHsc /Fe:"{exe}" "{S/"native-warp-probe.cpp"}"'
 with (A/'native-warp-compile.log').open('wb')as log:
  cp=subprocess.run(['cmd.exe','/d','/s','/c',cmd],cwd=build,stdout=log,stderr=subprocess.STDOUT,timeout=90);assert cp.returncode==0 and exe.is_file()
 with native.open('wb')as log:
  cp=subprocess.run([str(exe)],cwd=build,stdout=log,stderr=subprocess.STDOUT,timeout=25)
 (A/'native-warp.exit').write_text(str(cp.returncode)+'\n')
except Exception as e:
 native.write_text('Actual native WARP probe unavailable: '+str(e)+'\n');(A/'native-warp.exit').write_text('125\n')
# Actual OS driver DLL identity for repeatability, not proof hardware exists.
dll={}
for f in ['d3d10warp.dll','d3d12.dll','d3d11.dll','dxgi.dll']:
 x=Path(os.environ['WINDIR'])/'System32'/f;dll[f]={'present':x.is_file(),'sha256':H(x)if x.is_file()else None}
(A/'native-graphics-dlls.json').write_text(json.dumps(dll,indent=2)+'\n')
arms=['win-headed-default-d3d12','win-headed-d3d11-warp-d3d12','win-headless-d3d11-warp-d3d12','win-headed-d3d11-warp-dawn-d3d11']
runs=[]
for arm in arms:
 with (A/(arm+'.log')).open('wb')as f:
  proc=subprocess.Popen(['node',str(S/'probe-dual-backend.cjs'),str(chrome),str(pt/'node_modules'/'three'),str(A/arm),arm,str(native)],stdout=f,stderr=subprocess.STDOUT)
  try:rc=proc.wait(timeout=100)
  except subprocess.TimeoutExpired:
   subprocess.run(['taskkill.exe','/PID',str(proc.pid),'/T','/F'],stdout=f,stderr=subprocess.STDOUT,timeout=20);rc=124
 (A/(arm+'.exit')).write_text(str(rc)+'\n')
 f=A/arm/'receipt.json'
 if f.is_file():
  r=json.loads(f.read_text());assert r['arm']==arm and not r['public']and not r['gameplay']and not r['physical_hardware_claim']and r['actual_native_warp_probe_sha256']==H(native)
  for im in r['screenshots']:assert H(A/arm/im['file'])==im['sha256']
  runs.append({'arm':arm,'exit':rc,'receipt_sha256':H(f),'actual_dual_compositor_pass':r.get('actual_dual_compositor_pass',False),'actual_three_webgpu_compositor_pass':r.get('actual_three_webgpu_compositor_pass',False),'actual_same_tab_backend_admission':rc==0 and r.get('actual_same_tab_backend_admission',False)})
 else:runs.append({'arm':arm,'exit':rc,'receipt_missing':True,'actual_same_tab_backend_admission':False})
q={'schema':'vc-r208w-actual-windows-dual-backend-diagnostic-summary-v1','actual_stock_chrome_proof_sha256':H(A/'stock-signed-chrome.json'),'actual_native_warp_probe_sha256':H(native),'actual_native_warp_exit':int((A/'native-warp.exit').read_text()),'public':False,'gameplay':False,'physical_hardware_claim':False,'physical_iphone_verified':False,'arms':runs,'actual_same_tab_admitted_arms':[x['arm']for x in runs if x['actual_same_tab_backend_admission']]}
(A/'summary.json').write_text(json.dumps(q,indent=2,sort_keys=True)+'\n');print(json.dumps(q,indent=2));assert q['actual_same_tab_admitted_arms'],'No actual Windows same-tab compositor admission; preserve all real failures'
