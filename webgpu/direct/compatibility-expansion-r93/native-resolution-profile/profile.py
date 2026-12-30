import argparse, hashlib, pathlib
SOURCE={"four":"ce91a45a402f4efd007c9c52d4344e4f10530063df312beb478acf23c5c8cb87","duel":"a34c60d8207c60a8a0cf4817320b86420f56c2c4fea763fe9f318ff364fb266f"}
def digest(b):return hashlib.sha256(b).hexdigest()
def profile(data,route):
 assert digest(data)==SOURCE[route],"exact baseline required"
 src=data.decode()
 anchor='textures/vram_compression/import_etc2_astc=true\n'
 assert src.count(anchor)==1
 return src.replace(anchor,anchor+'\n; R93 optional native fidelity candidate: 2x MSAA + 8x anisotropy.\nanti_aliasing/quality/msaa_3d=1\ntextures/default_filters/anisotropic_filtering_level=3\n').encode()
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('route',choices=SOURCE);p.add_argument('source',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);a=p.parse_args()
 assert a.source.resolve()!=a.output.resolve() and not a.output.exists(),"new standalone output only"
 b=profile(a.source.read_bytes(),a.route);a.output.write_bytes(b);print(digest(b))
