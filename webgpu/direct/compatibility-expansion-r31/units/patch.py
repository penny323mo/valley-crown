from pathlib import Path
HERE=Path(__file__).parent
def overlay(src:Path):
 return {'runtime/compatibility-role-livery-r31.mjs':(HERE/'compatibility-role-livery-r31.mjs').read_bytes()}
def transform_scene(s:str)->str:
 old='./compatibility-role-atelier-r26.mjs'
 assert s.count(old)==1
 s=s.replace(old,'./compatibility-role-livery-r31.mjs')
 old='actualR26WovenMantle:dressed.r26Tailor??null,atelier:'
 assert s.count(old)==1
 return s.replace(old,'actualR26WovenMantle:dressed.r26Tailor??null,actualR31MilitaryLivery:dressed.r31Livery??null,atelier:')
