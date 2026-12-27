#!/usr/bin/env python3
"""Actual 847b HOLD -> immutable prior armour proof binding only; no package binary retransfer."""
from pathlib import Path
import hashlib,json,sys
H=lambda b:hashlib.sha256(b).hexdigest()
J=lambda x:(json.dumps(x,sort_keys=True,indent=2,ensure_ascii=False)+'\n').encode()
OLD='055bbd666824b14afa93ec560bf26857ebfcd887bf81e2f70db9902d242e843d'
NEW='e1fb6f9e7f50e649a74c162a8a606651f567675f55e38676e5e8ab69443a39a0'
L0='5b66b6dda8472895e31759c9c491d2802767eb2c1f3c1ac35da4c3fbe06cb72e'
L1='7ab755e58f89cc4bf1170c316275a6a7ebe2f65a5f8edd86f155d54d1a015296'
def row(b):return {'bytes':len(b),'sha256':H(b)}
def one(b,a,c):
 assert b.count(a)==1,a
 return b.replace(a,c)
def apply(root):
 p=root/'package';m=root/'manifest.json';raw=m.read_bytes();assert H(raw)==OLD;x=json.loads(raw);assert J(x)==raw and len(x['files'])==847 and x['payload_bytes']==163273444
 for n,r in x['files'].items(): assert row((p/n).read_bytes())==r,n
 a=(p/'assets/current-armour/ACTUAL-NATIVE-AND-DETACHED-PROOF.json').read_bytes();u=(p/'assets/current-mounted-native/ACTUAL-COMPILED-UNION-PROOF.json').read_bytes()
 assert H(a)=='99f93c754148750554b75c16beccc8f150c67c863ceb608ac2b744a1d3c9d7ca' and H(u)=='64dabf2620b84ee640eee2b80434f1299d14c25286a4f271a985d308022964dc'
 assert json.loads(a)['actual_official_pck_sha256']=='2fee788374a64005e16b589211739e09e9aac519665c14294bc29ae3c6df25f8'
 assert json.loads(u)['actual_pck']['sha256']==x['files']['index.pck']['sha256']=='910c24722ce0fb20f65b5bce683b820192e600705584140d829745fae61185d8'
 f=p/'vc-launch.js';b=f.read_bytes();assert H(b)==L0
 n=one(b,b'q.json.actual_official_pck_sha256!==cfg.pck_sha256',b'q.json.actual_official_pck_sha256!=="2fee788374a64005e16b589211739e09e9aac519665c14294bc29ae3c6df25f8"||union.json.actual_native_compiled_armour.sha256!=="8e44e21754afeaa9e0d5389245ef3ad7db11d30a317bec11f808b1831ccc2757"||union.json.actual_native_compiled_armour.independent_sha256!=="992bfe6f20575dbd5158976e77a46fd706d56257ee53bcba9d75f54ba96f125b"')
 assert row(n)=={'bytes':90296,'sha256':L1};assert x['actual_native_union_changes']['vc-launch.js']['candidate']==row(b)
 x['files']['vc-launch.js']=row(n);x['actual_native_union_changes']['vc-launch.js']['candidate']=row(n);x['payload_bytes']+=300
 out=J(x);assert H(out)==NEW and len(out)==165303 and x['payload_bytes']==163273744
 f.write_bytes(n);m.write_bytes(out)
 for k,r in x['files'].items():assert row((p/k).read_bytes())==r,k
 print('Exact 847c proof-binding only',NEW,847,163273744)
if __name__=='__main__':
 assert len(sys.argv)==2
 apply(Path(sys.argv[1]))
