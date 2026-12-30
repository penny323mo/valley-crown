import pathlib,zipfile,hashlib,json,io,argparse
from PIL import Image
import numpy as np
p=pathlib.Path(__file__).parent;parser=argparse.ArgumentParser();parser.add_argument('--out',type=pathlib.Path);parser.add_argument('--receipt',type=pathlib.Path);args=parser.parse_args()
zpath=p/'WoodSiding012_2K-JPG.zip';sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(zpath.read_bytes())=='225b16078c8f0682b15d720abf7164463115da3ad7f7bbf67fcf02bd31c94cef'
z=zipfile.ZipFile(zpath);assert z.testzip() is None
base='WoodSiding012_2K-JPG_'; hashes={'Color':'393a45ea5048dfa3812482c6f65004713485ae7fc8f78dd1afffacb492402bf1','NormalGL':'0649be06406cd8c9b9bce048a3456569a510681afbca2b19dca1122f9aa0d01d','AmbientOcclusion':'0542944905e335fbf9205a153a21e20d19b35b332c185d58de268816a9e7e8e3','Roughness':'b19b1dea2e4295dcb133110c276bbe4455a42be12e0cbda05efb99a9bd8c286e','Displacement':'43518d16c856a31395b137131c56032e3f42288164c8d23174cb804fc23888b6','NormalDX':'f846fdecf9d8cc2c649de20ef2719693a0cad24a1599da3128da355dfe9c2503'}
src={};data={};imgs={}
for role,h in hashes.items():
 name=base+role+'.jpg';b=z.read(name);assert sha(b)==h
 im=Image.open(io.BytesIO(b));im.load();assert im.size==(2048,2048);data[role]=b;imgs[role]=im
 src[role]={'file':name,'sha256':h,'bytes':len(b),'dims':list(im.size),'mode':im.mode,'crc32':f'{z.getinfo(name).CRC:08x}'}
ao,rough=imgs['AmbientOcclusion'],imgs['Roughness'];assert ao.mode==rough.mode=='L'
metal=Image.new('L',(2048,2048),0);arm=Image.merge('RGB',(ao,rough,metal));buf=io.BytesIO();arm.save(buf,format='PNG',compress_level=9);armbytes=buf.getvalue()
actual=np.asarray(Image.open(io.BytesIO(armbytes)));assert np.array_equal(actual[:,:,0],np.asarray(ao)) and np.array_equal(actual[:,:,1],np.asarray(rough)) and not actual[:,:,2].any()
files={'shingle_diff':(base+'Color.jpg.bin',data['Color']),'shingle_normal':(base+'NormalGL.jpg.bin',data['NormalGL']),'shingle_arm':(base+'ARM_2K.png.bin',armbytes)}
pins={k:{'file':f,'bytes':len(b),'sha':sha(b),'size':2048} for k,(f,b) in files.items()}
if args.out:
 args.out.mkdir(parents=True,exist_ok=True)
 for f,b in files.values():
  dst=args.out/f
  if dst.exists():assert sha(dst.read_bytes())==sha(b)
  else:dst.write_bytes(b)
r={'schema':'vc-r106-ambientcg-wood012-complete-original-pbr/1','source_page':'https://ambientcg.com/view?id=WoodSiding012','official_archive':'https://ambientcg.com/get?file=WoodSiding012_2K-JPG.zip','archive_sha256':sha(zpath.read_bytes()),'archive_bytes':zpath.stat().st_size,'source_license':'CC0-1.0','source_license_url':'https://docs.ambientcg.com/license/','source_technique':'official authored procedural PBR per publisher page; API methods conflict, do not label scan','source_tile_metres':[1.4,1.4],'archive_member_crc_pass':True,'original_maps':src,'source_vendor_godot_material_sha256':sha(z.read('WoodSiding012_2K-JPG.tres')),'source_vendor_godot_material_bindings':['Color','NormalGL','AmbientOcclusion','Roughness','Displacement'],'output_pins':pins,'arm_channels':{'R':'actual decoded source AmbientOcclusion, pixel-for-pixel','G':'actual decoded source Roughness, pixel-for-pixel','B':'0, nonmetal wood'},'output_arm_lossless_pixel_match':True,'no_upscaling_or_fake_normal':True,'displacement_not_used_for_mobile_visual_private_candidate':True,'output_bytes':sum(x['bytes'] for x in pins.values()),'actual_native':False,'actual_raster':False,'public':False}
if args.receipt:args.receipt.write_text(json.dumps(r,indent=2)+'\n')
print(json.dumps(r,indent=2))
