from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools import subset
from fontTools.pens.recordingPen import RecordingPen
import hashlib,json,re,string
D=Path(__file__).resolve().parent;P=D.parent/'vc-r314-integrated-private-source/project';O=D/'project/ui/fonts'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
# All current title, card, records and router text; transition status
# assignments from the admitted 2/4/6 native views separately.
files=['frontier_r67_native_immersive_title.gd','frontier_r118_spacing_records_title.gd','frontier_r122_cinematic_direct_title.gd','frontier_r158_native_title_modes.gd','frontier_r121_native_match_router.gd']
strings={}
for name in files:
 t=(P/name).read_text()
 # Chinese/punctuation strings; exclude comments, code operators and JS.
 rows=[]
 for l in t.splitlines():
  if l.lstrip().startswith('#'):continue
  for s in re.findall(r'"([^"\n]*)"',l):
   if any(ord(c)>127 for c in s):rows.append(s)
 strings[name]=sorted(set(rows))
for name in ['frontier_r51_spacing_view.gd','frontier_r46_parallel_fronts_view.gd','frontier_r62_duel_art_view.gd']:
 rows=[]
 for l in (P/name).read_text().splitlines():
  if 'lab_status.text' in l:
   rows.extend(s for s in re.findall(r'"([^"\n]*)"',l) if any(ord(c)>127 for c in s))
 strings[name]=sorted(set(rows))
required=set(string.printable.strip())|{c for rows in strings.values() for s in rows for c in s}
required.discard('\n');required.discard('\t')
# Actual screenshot uses missing characters from this complete title scope.
assert set('均衡編腦紀錄非')<=required
def one(role,original,old,name):
 src=Path('/usr/share/fonts/opentype/noto')/original; f=TTFont(src,fontNumber=4);base=TTFont(P/'ui/fonts'/old);bc=base.getBestCmap();fc=f.getBestCmap()
 missing=sorted(ord(c) for c in required if ord(c) not in bc);assert missing and all(cp in fc for cp in missing)
 outline={};gs=f.getGlyphSet()
 for cp in missing:
  pen=RecordingPen();gs[fc[cp]].draw(pen);outline[cp]=(pen.value,gs[fc[cp]].width)
 opts=subset.Options();opts.name_IDs=['*'];opts.name_legacy=True;opts.name_languages=['*'];opts.recalc_timestamp=False
 worker=subset.Subsetter(options=opts);worker.populate(unicodes=missing);worker.subset(f)
 fam='Valley Crown Title '+role+' HK Fallback';post='ValleyCrownTitle'+role+'HKFallback-Regular'
 for row in f['name'].names:
  replacement={1:fam,2:'Regular',3:post,4:fam,6:post,16:fam,17:'Regular',18:fam,21:fam,22:'Regular'}.get(row.nameID)
  if replacement is not None:row.string=replacement.encode(row.getEncoding(),errors='strict')
 # OFL reserved names also removed from CFF embedded font identity.
 if 'CFF ' in f:
  cff=f['CFF '].cff;cff.fontNames=[post]
  top=cff.topDictIndex[0];top.FullName=fam;top.FamilyName=fam
 dest=O/name;f.save(dest);q=TTFont(dest);qc=q.getBestCmap();assert set(qc)==set(missing)
 assert all(ord(c) in bc or ord(c) in qc for c in required)
 gs=q.getGlyphSet()
 for cp in missing:
  pen=RecordingPen();gs[qc[cp]].draw(pen);assert (pen.value,gs[qc[cp]].width)==outline[cp],hex(cp)
 return {'file':str(dest.relative_to(D/'project')),'bytes':dest.stat().st_size,'sha256':sha(dest),'original_installed_collection':str(src),'original_sha256':sha(src),'original_face_index':4,'original_name':TTFont(src,fontNumber=4)['name'].getDebugName(1),'original_version':q['name'].getDebugName(5),'base_file':f'ui/fonts/{old}','base_sha256':sha(P/'ui/fonts'/old),'base_glyph_count':len(bc),'real_missing_glyphs':''.join(chr(x) for x in missing),'missing_glyph_count':len(missing),'all_required_covered':True,'exact_original_outline_and_advance_per_glyph_verified':True,'renamed_family':q['name'].getDebugName(1),'license':'SIL OFL 1.1'}
rows=[one('Body','NotoSansCJK-Regular.ttc','field_hk.otf','r316_title_body_hk_fallback.otf'),one('Display','NotoSerifCJK-Regular.ttc','field_display_hk.otf','r316_title_display_hk_fallback.otf')]
credit=O/'R316-TITLE-HK-FONT-CREDITS.md'
credit.write_text('# Valley Crown title HK glyph completion\n\nTitle-only fallback derivatives of the already installed Noto Sans CJK HK Regular 2.004 and Noto Serif CJK HK Regular 2.003 (collection face index 4). Original contributors retain copyright; both are under SIL Open Font License 1.1; the existing complete copyright and license notice in NOTO-LICENSE.txt accompanies these files. The derivative font family and CFF embedded names are renamed Valley Crown Title Body HK Fallback and Valley Crown Title Display HK Fallback. Only missing characters required by the present title, native route, and local record copy are included; original field fonts remain unchanged. No new drawing or approximation of glyphs.\n')
res={'actual_required_title_strings':strings,'required_codepoints':''.join(sorted(required)),'required_codepoint_count':len(required),'fonts':rows,'existing_license_file':'ui/fonts/NOTO-LICENSE.txt','existing_license_sha256':sha(P/'ui/fonts/NOTO-LICENSE.txt'),'credits_path':str(credit.relative_to(D/'project')),'credits_sha256':sha(credit)}
(D/'font-coverage.json').write_text(json.dumps(res,ensure_ascii=False,sort_keys=True,indent=2)+'\n')
print([(r['file'],r['bytes'],r['real_missing_glyphs']) for r in rows])
