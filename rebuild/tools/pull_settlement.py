"""Download licensed building meshes, pinned by provider source SHA-256."""
import hashlib,os,subprocess,sys,time
from pathlib import Path
from urllib.error import HTTPError,URLError
from urllib.request import Request,urlopen
BASE=Path(__file__).resolve().parent
DEST=Path(sys.argv[1]) if len(sys.argv)>1 else BASE/"assets"
MAX=12_000_000
SOURCE={
"mint-house.glb":("https://mint.gg/free-3d-models/download/medieval-house.glb","a0e15c3054854a88b0b9877c42524803583d4cb4d51ecc137e821b79bc830547"),
"vinish-thatched-cottage.glb":("https://vinish-models.pages.dev/medieval-village/thatched-cottage.glb","d8ecdc7b88bdd0f3caa7eee6f1c701773ca3f611333f95172e688da66906b5f6"),
"vinish-stable.glb":("https://vinish-models.pages.dev/medieval-village/stable.glb","4539422edfadb091a1394f16952b0a0013b075e7a91a0fe4f70b4e69a2fb7694"),
"vinish-granary.glb":("https://vinish-models.pages.dev/medieval-village/granary.glb","8b1b608c2245e12d8ee603f50abef1712e3356717443a3ae75cf149b24da116f"),
"vinish-tithe-barn.glb":("https://vinish-models.pages.dev/medieval-village/tithe-barn.glb","9ca9d9bcae9351937a7b13a0ea2ed5a0255fdd22712eb1e0a24b1b396f624fcf"),
}
RUNTIME={"mint-house-512.glb":"cottage.glb","vinish-stable.glb":"stable.glb","vinish-tithe-barn.glb":"barracks.glb","vinish-granary.glb":"storehouse.glb","vinish-thatched-cottage.glb":"rider-cottage.glb"}
def get_asset(url):
 req=Request(url,headers={"User-Agent":"Valley-Crown-Asset-Prep/1.0"})
 for attempt in range(3):
  try:
   with urlopen(req,timeout=25) as res:return res.read(MAX)
  except HTTPError as err:
   if err.code not in (502,503,504) or attempt==2:raise
  except URLError as err:
   if not isinstance(err.reason,(TimeoutError,ConnectionResetError)) or attempt==2:raise
  except (TimeoutError,ConnectionResetError):
   if attempt==2:raise
  print(f"Transient asset download failure; retry {attempt+1}/2",file=sys.stderr,flush=True)
  time.sleep(2*(attempt+1))

DEST.mkdir(exist_ok=True,parents=True)
cache=Path(os.environ["VC_BUILDING_CACHE"]) if "VC_BUILDING_CACHE" in os.environ else None
for name,(url,digest) in SOURCE.items():
 if cache:
  raw=(cache/name).read_bytes()
 else:
  raw=get_asset(url)
 if hashlib.sha256(raw).hexdigest()!=digest:raise ValueError("Unexpected bytes for "+name)
 path=DEST/name
 path.write_bytes(raw)
 if name=="mint-house.glb":
  subprocess.run([sys.executable,str(BASE/"resize_glb.py"),str(path),str(DEST/"mint-house-512.glb")],check=True)
  path.unlink()
 print("verified",name,len(raw))
for source_name, target_name in RUNTIME.items():
 (DEST/source_name).replace(DEST/target_name)
