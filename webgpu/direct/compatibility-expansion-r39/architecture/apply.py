"""R39 house gallery original source: import safe additive transform."""
from pathlib import Path
D=Path(__file__).parent
old_town='compatibility-r38-settlement-town-pilot.mjs'
new_town='compatibility-r39-settlement-town-pilot.mjs'
extra='compatibility-r39-great-hall-gallery.mjs'
def once(s,a,b):
    if s.count(a)!=1:raise ValueError(f'R39 architecture exact anchor {a[:100]!r} count={s.count(a)}')
    return s.replace(a,b,1)
def transform_scene(s):
    return once(s,'./'+old_town,'./'+new_town)
def overlay(src):
    src=Path(src)/'runtime'
    town=(src/old_town).read_text()
    town=once(town,"import {createR36CraftedMasonry}",f"import {{createR39HallGallery}} from './{extra}';\nimport {{createR36CraftedMasonry}}")
    town=once(town,"r36Masonry=createR36CraftedMasonry();","r36Masonry=createR36CraftedMasonry(),r39Gallery=createR39HallGallery();")
    town=once(town,"composed.evidence.actualR36CraftedMasonry=r36Masonry.augment(composed.node,composed.evidence);","composed.evidence.actualR36CraftedMasonry=r36Masonry.augment(composed.node,composed.evidence);\n       const r39=r39Gallery.augment(composed.node,composed.evidence);\n       composed.qualified_total_triangles+=r39.actualAddedTriangles;\n       composed.evidence={...composed.evidence,actualR39HallGallery:r39,actualR39QualifiedTotalTriangles:composed.qualified_total_triangles};")
    town=once(town,"o.court.actualR34QualifiedTotalTriangles??","o.court.actualR39QualifiedTotalTriangles??o.court.actualR34QualifiedTotalTriangles??")
    town=once(town,"r36Masonry.dispose();","r39Gallery.dispose();r36Masonry.dispose();")
    return {'runtime/'+new_town:town.encode(),'runtime/'+extra:(D/extra).read_bytes()}
