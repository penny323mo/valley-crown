"""Generate tiny, renamed OFL font subsets from packaged Noto CJK fonts."""
from argparse import ArgumentParser
import hashlib
from pathlib import Path
from fontTools import subset
from fontTools.ttLib import TTCollection, TTFont

root = Path(__file__).resolve().parents[1]
parser = ArgumentParser()
parser.add_argument("--noto-dir", type=Path, default=Path("/usr/share/fonts/opentype/noto"))
args = parser.parse_args()
# Include the standalone team scene and its minimap: native system-font fallback
# can hide a missing glyph which appears as a boxed codepoint in Web exports.
text_sources = ("realm.gd", "frontier_locale.gd", "frontier_team_view.gd",
                "frontier_team_minimap.gd")
strings = "".join((root / p).read_text(encoding="utf-8") for p in text_sources)
wanted = set(range(32, 127)) | {ord(c) for c in strings if ord(c) > 127}
target = root / "ui/fonts"
target.mkdir(exist_ok=True, parents=True)
for file, original, family, name in [
    ("NotoSansCJK-Regular.ttc", "Noto Sans CJK HK", "Valley Crown Field HK", "field_hk.otf"),
    ("NotoSerifCJK-Bold.ttc", "Noto Serif CJK HK", "Valley Crown Display HK", "field_display_hk.otf"),
]:
    source = args.noto_dir / file
    fonts = TTCollection(source)
    f = next(f for f in fonts.fonts if f["name"].getDebugName(1) == original)
    assert wanted <= f.getBestCmap().keys(), f"Missing glyphs from {original}"
    opt = subset.Options()
    opt.name_IDs = ["*"]
    sub = subset.Subsetter(options=opt)
    sub.populate(unicodes=wanted)
    sub.subset(f)
    post = family.replace(" ", "") + "-Regular"
    for record in list(f["name"].names):
        replacements = {1: family, 2:"Regular", 3:post, 4:family, 6:post, 16:family, 17:"Regular"}
        if record.nameID in replacements:
            f["name"].setName(replacements[record.nameID],record.nameID,record.platformID,record.platEncID,record.langID)
    if "CFF " in f:
        cff=f["CFF "].cff
        cff.fontNames[0]=post
        top=cff.topDictIndex[0]
        top.FamilyName=family
        top.FullName=family
    f.recalcTimestamp = False
    f.save(target / name)
    with TTFont(target / name) as output:
        assert wanted <= output.getBestCmap().keys(), f"Missing from emitted {name}"
    print(name, (target / name).stat().st_size, hashlib.sha256(source.read_bytes()).hexdigest())
