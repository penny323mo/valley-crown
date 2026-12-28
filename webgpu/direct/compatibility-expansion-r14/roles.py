"""R14 actor stage and silhouette refresh from exact R13. No native pose,
rig, actor scale, source asset, topology or draw-budget changes."""
from pathlib import Path
ART='runtime/compatibility-role-atelier-r14.mjs'
MATS='runtime/compatibility-unit-materials-r14.mjs'

def once(s,a,b):
 if s.count(a)!=1: raise ValueError('R14 role anchor mismatch '+a[:120])
 return s.replace(a,b,1)

def transform_scene(s):
 s=once(s,'./compatibility-role-atelier-r13.mjs','./compatibility-role-atelier-r14.mjs')
 s=once(s,'./compatibility-unit-materials-r11.mjs','./compatibility-unit-materials-r14.mjs')
 s=once(s,'actualR13RoleTailoring:dressed.r13Tailoring??null','actualR13RoleTailoring:dressed.r13Tailoring??null,actualR14RoleSilhouette:dressed.r14Silhouette??null')
 return s

def attire(p):
 s=(p/'runtime/compatibility-role-atelier-r13.mjs').read_text()
 s=once(s,'/** Coordinate envelope stays within the previous R4 authored costume\'s\n * dimensional silhouette (worker head top .300m, military mantle y -.282\n * to .281m, width .50m approx). The source pose remains wholly native. */', '''/** R14 wearable envelope: agricultural felt hat brim is explicitly wider
 * (about .42 m diameter, still below native torso width), head top and lower
 * edge unchanged within the previous working cap's height. Military upper
 * mantle remains within the prior shoulders/arm opening. The source pose,
 * skin, actor scale and source equipment stay wholly native. */''')
 s=once(s,'const crown=team===0?0xd3bf97:0xbda47e;','''const crown=team===0?0xd9c5a0:0xc9ad83;
  const felt=team===0?0xa88d61:0x9a7950,reedEdge=team===0?0xe0cc9e:0xcdb084;''')
 s=once(s,'roleFeatures=["warm flax-linen domed cap crown","dyed wool roll","six cut crown panels"];','roleFeatures=["broad period agricultural felt hat with shaped swept brim","caramel bound rolled brim","tall flax-linen rounded crown","faction leather hatband"];')
 s=once(s,'''   ring(.109,.143,.127,p.linen,0,1,.002,.14),
   ring(.128,.155,.138,p.deep,0,1,.003,.25),
   ring(.149,.154,.137,p.field,0,1,.004,.34),
   ring(.166,.148,.131,p.hide,1,.93,.004,.42),
   ring(.201,.144,.128,crown,0,.98,.006,.57),
   ring(.254,.114,.105,crown,0,1,.004,.75),
   ring(.280,.054,.050,crown,0,1,.002,.93)''','''   // Seven contour rows, same old triangles. The first three form a real
   // turned/rolled brim; the fourth returns to the narrow head crown.
   // Keep the brim above the brow and preserve the full original hair cap.
   ring(.126,.143,.127,p.hide,1,.93,.002,.14),
   ring(.128,.198,.177,felt,0,1,.004,.25),
   ring(.148,.203,.181,reedEdge,0,.97,.006,.34),
   ring(.167,.151,.133,p.deep,1,.96,.004,.42),
   ring(.201,.144,.128,crown,0,.98,.006,.57),
   ring(.254,.114,.105,crown,0,1,.004,.75),
   ring(.280,.054,.050,crown,0,1,.002,.93)''')
 # Preserve original cap roll/crown and mesh resource count; use large geometry/
 # pigment zones, not a floating indicator or a finer, invisible decal.
 s=once(s,'roleFeatures=spear?["short faction mantle","contrast rolled steel or hardened leather shoulder plates","woven neck binding"]:["dark field wool long asymmetric half-mantle","warm leather hem and opening edge","faction shoulder band"];','''roleFeatures=spear?["compact shoulder armour yoke","strong faction wool mantle beneath contrasting overlapping metal/leather plates","dark bound shoulder arch"]:["two-tone field wool round-shoulder yoke","asymmetric long cloak with wide natural ochre lining","subdued faction-dyed shoulder band","broad contrasting lower hem"];
  const yoke=spear?(team===0?0x345e67:0x8d4435):(team===0?0x688d91:0x995e46),hem=spear?p.deep:0x9c8150;''')
 s=once(s,'const archerWool=team===0?0x3e5146:0x72523d,archerShadow=team===0?0x293b34:0x493427;','const archerWool=team===0?0x364f59:0x653c35,archerShadow=team===0?0x223a43:0x432e29;')
 s=once(s,'mantle(.207,.224,.175,-.024,p.cloth,.24,.008,.006),\n    mantle(.139,.237,.191,-.035,spear?p.cloth:archerWool,.36,.011,.012),','''mantle(.207,.224,.175,-.024,yoke,.24,.009,.006),
    mantle(.139,.237,.191,-.035,yoke,.36,.012,.012),''')
 s=once(s,'''    mantle(spear?-.052:-.185,spear?.187:.224,spear?.181:.241,-.042,spear?p.cloth:archerWool,.73,.012,.036),
    mantle(spear?-.082:-.219,spear?.180:.218,spear?.182:.240,-.043,spear?p.deep:archerShadow,.85,.012,.037),
    mantle(spear?-.097:-.246,spear?.178:.215,spear?.181:.236,-.044,p.trim,.91,.011,.032,spear?0:1),
    mantle(spear?-.108:-.252,spear?.174:.211,spear?.178:.232,-.044,spear?p.deep:p.hide,.98,.011,.026,spear?0:1)''','''    mantle(spear?-.052:-.141,spear?.187:.228,spear?.181:.242,-.042,spear?p.cloth:archerWool,.70,.016,.032),
    mantle(spear?-.082:-.196,spear?.180:.225,spear?.182:.237,-.043,spear?p.deep:archerShadow,.80,.016,.034),
    mantle(spear?-.097:-.247,spear?.178:.218,spear?.181:.236,-.044,spear?p.trim:hem,.91,.012,.029,spear?0:1),
    mantle(spear?-.108:-.252,spear?.174:.211,spear?.178:.232,-.044,spear?p.deep:hem,.98,.011,.026,spear?0:1)''')
 s=once(s,'const surface=team===0?p.steel:p.hide,edge=team===0?0xbec8b7:p.trim,band=team===0?2:1;','''const surface=team===0?0xb0b9b1:0x936b48,edge=team===0?0xd4d7ca:0xc9a167,band=team===0?2:1;''')
 s=once(s,'name:"VC_R13_FIELD_ATELIER"','name:"VC_R14_FIELD_ATELIER"')
 s=once(s,'extent,r13Tailoring:{','extent,r14Silhouette:{status:"ACTUAL_R14_NATIVE_ROLE_SILHOUETTE",role,team,role_features:roleFeatures,original_brow_clearance_preserved:true,rig_scale_unchanged:true,source_skin_rig_unchanged:true,same_existing_one_draw:true},r13Tailoring:{')
 return s

def surfaces(p):
 s=(p/'runtime/compatibility-unit-materials-r11.mjs').read_text()
 # Body grade still confined to audited garment mask and source hue channels.
 # Pale, warmer linen pops against green terrain without adding neon: a real
 # muted warm/cool body distinction across the full shirt and trouser tiles.
 s=once(s,'''linen_tunic:team===0?[196,182,147]:[191,167,129],
   dyed_trousers:team===0?[84,113,119]:[135,82,61],
   wool_gaiters:team===0?[133,117,88]:[140,111,76]''','''linen_tunic:team===0?[220,206,178]:[214,195,161],
   dyed_trousers:team===0?[67,104,124]:[146,75,53],
   wool_gaiters:team===0?[117,99,76]:[128,100,70]''')
 s=once(s,'const pigment=team===0?[68,147,151]:[180,102,65];','const pigment=team===0?[90,145,155]:[175,88,64];')
 s=once(s,'actualR11PeriodGarments:{status:', '''actualR14BodyContrast:{status:"ACTUAL_R14_AUDITED_ROLE_BODY_CONTRAST",role,team,description:role==="worker"?"pale woven flax shirt, deep cool/warm trousers and brown wool gaiters":role==="bow"?"natural slate-blue or rust-red wool underlayer":"native leather and metal retained",exact_prior_garment_mask_only:true,previous_atlas_dimensions_preserved:true,no_new_actor_or_draw:true},actualR11PeriodGarments:{status:''')
 return s

def overlay(p):
 return {ART:attire(p).encode(),MATS:surfaces(p).encode()}
