"""R27 military silhouette refinement over exact R26 renderer sources.
New profile modules share existing scene attachment, draw count and native rigs.
No authority, role position, actor life/fog, original body skin or native clips changed.
"""
from pathlib import Path

def once(s,a,b):
 if s.count(a)!=1: raise ValueError(f"R27 role exact anchor count {s.count(a)} {a[:96]}")
 return s.replace(a,b,1)

def transform_helm(s):
 # Peaked spangenhelm profiles: broad, thick protective skirt around brow
 # (not closed mask); pronounced crown with a continuous ridgeline.
 s=once(s,'[[.104,.103,.113,0],[.116,.111,.118,-.001],[.133,.111,.115,-.006],[.159,.105,.109,-.010],[.188,.092,.099,-.014],[.217,.072,.082,-.017],[.242,.050,.059,-.019],[.260,.025,.031,-.020],[.272,.009,.012,-.020]]',
  '[[.104,.104,.114,0],[.116,.124,.123,-.001],[.133,.120,.118,-.006],[.159,.110,.111,-.010],[.185,.095,.102,-.014],[.216,.075,.085,-.017],[.248,.050,.059,-.019],[.272,.020,.032,-.020],[.284,.008,.011,-.020]]')
 s=once(s,'[[.103,.111,.119,-.015],[.122,.114,.120,-.016],[.144,.111,.115,-.017],[.169,.103,.110,-.020],[.193,.089,.094,-.022],[.214,.066,.076,-.024],[.234,.042,.049,-.026],[.251,.014,.020,-.027]]',
  '[[.103,.111,.119,-.015],[.122,.126,.123,-.016],[.144,.120,.117,-.017],[.169,.111,.110,-.020],[.190,.103,.101,-.022],[.218,.081,.083,-.024],[.240,.055,.058,-.026],[.258,.014,.020,-.027]]')
 s=once(s,'team===0?.279:.257','team===0?.290:.264')
 s=once(s,'team===0?.116:.120,team===0?.123:.121','team===0?.131:.134,team===0?.129:.129')
 s=once(s,'team===0?.119:.121,team===0?.125:.123','team===0?.138:.137,team===0?.134:.132')
 s=once(s,'team===0?.111:.116,team===0?.116:.120','team===0?.124:.127,team===0?.122:.124')
 s=once(s,'team===0?.009:.006,raise=team===0?.0035:.0025','team===0?.012:.009,raise=team===0?.0065:.0045')
 # Set rivets at the new edge rather than hanging inside it.
 s=once(s,'rx=team===0?.119:.121,rz=team===0?.125:.123','rx=team===0?.138:.137,rz=team===0?.134:.132')
 s=once(s,'radius=team===0?.0043:.0036','radius=team===0?.0055:.0047')
 # Warm red family's helmet has a broad leather edge and clearer upper
 # panel field. Steel family keeps a bright crown and a dark face opening.
 s=once(s,'plate:0xc4c9c5,edge:0xb5a582,rib:0xe5ded0,shadow:0x696f69,rivet:0xd4c6aa','plate:0xb9c6c7,edge:0x9e9278,rib:0xf3e7cf,shadow:0x535e62,rivet:0xe5d4a7')
 s=once(s,'plate:0xaa7750,edge:0x6c4933,rib:0xcca177,shadow:0x593d2a,rivet:0xe4c39b','plate:0xa3774c,edge:0x69412f,rib:0xd6ac7d,shadow:0x4d3127,rivet:0xe9c69a')
 s=once(s,'original_equipment_node_transform:true,existing_r8_pbr_channels_preserved:true,','actualR27MilitaryHelmProfile:{style:team===0?"ridge forged steel helmet and broad rolled brow rim":"high-panel leather helm and broad bound rim",original_equipment_node_transform:true,crown_height_metres:team===0?.290:.264,outer_rolled_brow_half_width_metres:team===0?.138:.137,source_armor_maps_preserved:true,same_primitive_draws:true},original_equipment_node_transform:true,existing_r8_pbr_channels_preserved:true,')
 return s

def transform_coif(s):
 # Slender tapered cowl crown oriented rearward, unlike broad steel helmet.
 # Increase profile at overhead camera; unchanged open face lower rows keep
 # cheeks and source clips clear. Rich contrasting rolled side hems.
 s=once(s,'cloth:0x698d91,binding:0xb4bda2,lining:0x435e65,deep:0x344d54','cloth:0x5a7d91,binding:0xe3ce9d,lining:0x344c60,deep:0x283f4a')
 s=once(s,'cloth:0x9d6148,binding:0xc7a56f,lining:0x6b4135,deep:0x482f2a','cloth:0x874f3f,binding:0xe1bb87,lining:0x563b33,deep:0x422f29')
 s=once(s,'row(.173,.155,.181,-.043,52,p.cloth,.62,.008,.019),\n  row(.214,.136,.159,-.029,26,p.cloth,.82,.005,.010),\n  row(.248,.108,.133,-.066,0,p.cloth,.96,.004),\n  row(.280,.077,.101,-.071,0,p.cloth,1.14,.003),\n  row(.295,.028,.044,-.061,0,p.cloth,1.28,.002)',
  'row(.173,.151,.184,-.043,52,p.binding,.62,.008,.019),\n  row(.216,.126,.156,-.038,26,p.cloth,.82,.005,.010),\n  row(.253,.091,.124,-.080,0,p.cloth,.96,.004),\n  row(.286,.058,.094,-.104,0,p.cloth,1.14,.003),\n  row(.321,.022,.042,-.129,0,p.cloth,1.28,.002)')
 s=once(s,'v(0,.302,-.061,p.cloth,1,1,1.35)','v(0,.329,-.146,p.cloth,1,1,1.35)')
 s=once(s,'const s=sign*(.011+.002*Math.cos(j)),q=.009;','const s=sign*(.015+.002*Math.cos(j)),q=.009;')
 s=once(s,'welt.push(v(x+s*.42,y+.006,z+.017,p.binding,.98,.30,j*.20));','welt.push(v(x+s*.42,y+.008,z+.018,p.binding,.98,.30,j*.20));')
 s=once(s,'design:"earth-dyed hood, rounded folded crown, three-quarter open face, contrasting rolled wool binding",',
  'design:"earth-dyed hood, tapered rear-pointed crown, three-quarter open face, broad contrasting rolled wool binding",actualR27ArcherProfile:{pointed_rear_wool_hood:true,crown_height_metres:.329,rear_tip_z_metres:-.146,open_face_lower_rows_preserved:true,broad_ochre_lining:true,existing_one_draw:true},')
 return s

def transform_atelier(s):
 # Archer profile: strong contrasting tapered center/back drape and
 # two broad sewn lower courses. Keep the existing geometry and joint
 # attachment envelope. Steel lamellar plates are light, warm rim.
 s=once(s,'const archerWool=team===0?0x628e97:0xb07558,archerShadow=team===0?0x3e676d:0x85513c;',
  'const archerWool=team===0?0x567f92:0x9c624d,archerShadow=team===0?0x2f5268:0x663b30;')
 s=once(s,'const t=i/segments,foldStripe=Math.abs(t-.5)<.075,outerStripe=Math.abs(Math.abs(t-.5)-.23)<.052;',
  'const t=i/segments,foldStripe=Math.abs(t-.5)<.12,outerStripe=Math.abs(Math.abs(t-.5)-.28)<.075;')
 s=once(s,'const col=tailor?(spear?(panel?p.deep:c):(foldStripe?p.trim:outerStripe?archerShadow:panel?archerShadow:c)):c;',
  'const col=tailor?(spear?(panel?p.deep:c):(foldStripe?(team===0?0xd5c39d:0xd8b186):outerStripe?archerShadow:panel?archerShadow:c)):c;')
 s=once(s,'const surface=team===0?0xc5ccc2:0x9d7146,edge=team===0?0xe5e2d2:0xe0b978,band=team===0?2:1;',
  'const surface=team===0?0xc6d1d0:0xa17853,edge=team===0?0xf1e3c6:0xe1b67b,band=team===0?2:1;')
 s=once(s,'extent,r26Tailor:{','extent,r27Tailor:{status:"ACTUAL_R27_DISTINCT_MILITARY_WARDROBE",role,team,wide_ochre_archer_back_stripe:role==="bow",high_contrast_infantry_plate_edge:role==="spear",existing_cloak_geometry_envelope:true,added_draws:0,worker_unchanged:role==="worker"},r26Tailor:{')
 return s

def transform_scene(s):
 s=once(s,'"./compatibility-infantry-helms-r18.mjs"','"./compatibility-infantry-helms-r27.mjs"')
 s=once(s,'"./compatibility-archer-coif-r16.mjs"','"./compatibility-archer-coif-r27.mjs"')
 s=once(s,'"./compatibility-role-atelier-r26.mjs"','"./compatibility-role-atelier-r27.mjs"')
 s=once(s,'actualR26WovenMantle:dressed.r26Tailor??null,atelier:',
  'actualR26WovenMantle:dressed.r26Tailor??null,actualR27MilitaryWardrobe:dressed.r27Tailor??null,atelier:')
 # The 256x256 original shield atlas gets a broad painted charge at RTS
 # scale, contrasting pale ivory quarter-fields and rich faction pigment.
 # Sun, metal fillets, wood grain, relief and bevel unchanged.
 s=once(s,'let color=palette.map((k,c)=>clamp(k*(1+stain*.15+grain*.075+grain2*.035+grainFine*.065)-seam*13,0,255));',
  '''const alternating=(px*py)<0,field=smooth(.003,.018,Math.min(Math.abs(px),Math.abs(py)))*smooth(.39,.33,r)*(alternating?1:0);
  const fadedIvory=team===0?[172,158,116]:[181,137,96];
  let color=palette.map((k,c)=>clamp(mix(k,fadedIvory[c],field*.81)*(1+stain*.15+grain*.075+grain2*.035+grainFine*.065)-seam*13,0,255));''')
 s=once(s,'source_sun_emblem_preserved:true,actualR16ShieldLargeCrest:true,',
  'source_sun_emblem_preserved:true,actualR27ShieldQuarterField:true,actualR27ShieldShapeAndMapsUnchangedExceptPaint:true,actualR16ShieldLargeCrest:true,')
 return s

def overlay(p):
 d=Path(p)/"runtime"
 return {
 "runtime/compatibility-infantry-helms-r27.mjs":transform_helm((d/"compatibility-infantry-helms-r18.mjs").read_text()).encode(),
 "runtime/compatibility-archer-coif-r27.mjs":transform_coif((d/"compatibility-archer-coif-r16.mjs").read_text()).encode(),
 "runtime/compatibility-role-atelier-r27.mjs":transform_atelier((d/"compatibility-role-atelier-r26.mjs").read_text()).encode(),
 }
