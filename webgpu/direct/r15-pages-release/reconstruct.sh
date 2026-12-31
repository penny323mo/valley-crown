#!/usr/bin/env bash
# Reconstruct the exact R15 source candidate from pinned, existing GitHub artifacts.
# No native build, no browser replay, no deployment, no live user data.
set -euo pipefail
export PYTHONUTF8=1 PYTHONDONTWRITEBYTECODE=1
if [[ $# -ne 1 ]]; then echo "Usage: reconstruct.sh <new output directory>" >&2; exit 2; fi
OUT="$(realpath -m "$1")"
ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT"
[[ ! -e "$OUT" ]]
[[ "${GITHUB_REPOSITORY:-penny323mo/valley-crown}" == penny323mo/valley-crown ]]
mkdir -p "$(dirname "$OUT")"
WORK="$(mktemp -d "$(dirname "$OUT")/.vc-r15-restore.XXXXXXXX")"
ARTIFACT_WORK="$WORK"
cleanup() {
  if [[ "$ARTIFACT_WORK" != "$WORK" ]]; then
    rm -rf -- "$ARTIFACT_WORK"
  fi
  rm -rf -- "$WORK"
}
trap cleanup EXIT
# Optional independent scratch partition for fresh public downloads, never a
# cache. The exact archive checks and all extraction/manifest gates remain.
if [[ -n "${VC_R15_DOWNLOAD_ROOT:-}" ]]; then
  [[ -z "${VC_RELEASE_ARTIFACT_CACHE:-}" ]] || { echo "Separate download root requires uncached recovery" >&2; exit 2; }
  DOWNLOAD_ROOT="$(realpath -e "$VC_R15_DOWNLOAD_ROOT")"
  [[ -d "$DOWNLOAD_ROOT" ]]
  [[ $(stat -c %d "$DOWNLOAD_ROOT") != "$(stat -c %d "$WORK")" ]] || { echo "Separate download root must be on another filesystem" >&2; exit 2; }
  ARTIFACT_WORK="$(mktemp -d "$DOWNLOAD_ROOT/.vc-r15-download.XXXXXXXX")"
fi
check() { printf '%s  %s\n' "$1" "$2" | sha256sum -c --strict -; }
artifact() {
  local id="$1" name="$2" digest="$3" bytecount="$4"
  if [[ -n "${VC_RELEASE_ARTIFACT_CACHE:-}" ]]; then
    local cached="$VC_RELEASE_ARTIFACT_CACHE/$name"
    [[ -f "$cached" && ! -L "$cached" ]]
    [[ $(stat -c %s "$cached") == "$bytecount" ]]
    check "$digest" "$cached"
    # The restore only reads these immutable inputs and later unlinks the
    # scratch filename. A same-filesystem hardlink avoids a second 161MB ZIP.
    if [[ $(stat -c %d "$cached") == "$(stat -c %d "$WORK")" ]]; then
      ln -- "$cached" "$ARTIFACT_WORK/$name"
    else
      cp -- "$cached" "$ARTIFACT_WORK/$name"
    fi
  else
    # Immutable R15 recovery input, never GitHub latest or Actions expiry.
    curl -q --proto '=https' --proto-redir '=https' --fail --location --silent --show-error --max-time 300 \
      "https://github.com/penny323mo/valley-crown/releases/download/r15-artifacts-backup-2026-12-31/$name" \
      -o "$ARTIFACT_WORK/$name"
  fi
  [[ $(stat -c %s "$ARTIFACT_WORK/$name") == "$bytecount" ]]
  check "$digest" "$ARTIFACT_WORK/$name"
}
D=.github/vc-artifact/civic-crossroads-current-842-coherent-fast-paid-cold-private
N=.github/vc-artifact/civic-crossroads-current-847b-mounted-live-paid-mixed-private
R=.github/vc-artifact/civic-crossroads-current-847c-mounted-live-armour-proof-binding-private
S=.github/vc-artifact/civic-crossroads-current-847d-cache-on-mixed-paid-physical-cold-private
A=.github/vc-artifact/civic-crossroads-current-862-coherent-native-art-live-opening-private
artifact 17947429281 833.zip fa46cf1ed4af404f81db07104ee834440adb80410317a67ecfd4a5d0b2f066c6 161076490
python3 "$D/package-closure.py" restore "$ARTIFACT_WORK/833.zip" fa46cf1ed4af404f81db07104ee834440adb80410317a67ecfd4a5d0b2f066c6 161076490 1ca1eaf1fb804a5b43a1b8ffbf6d22f10716a0a2dd83af1622bf3811644a1c72 "$WORK/immutable"
rm "$ARTIFACT_WORK/833.zip" "$WORK/immutable/package.zip"
python3 "$D/overlay-transport.py" apply "$WORK/immutable/package" "$WORK/immutable/manifest.json" "$D" 237c72211d60209133cae846778c663e6bc1bcb556fb466878bfd9e8377f35a3 "$ROOT" "$WORK/coherent-842"
check b0e1a3f7e03548c8e6601094220b850c490cd0ae2b20a2943f8ec02f0735bd2d "$WORK/coherent-842/manifest.json"
rm -rf -- "$WORK/immutable"
artifact 17948842696 17948842696.zip 7627084e45c3d061b6596558c2853cdbe268e3e6a2f0a489caf98a099c15eb2f 67497681
python3 "$N/overlay-transport.py" apply "$WORK/coherent-842/package" "$WORK/coherent-842/manifest.json" "$N" e8efe0a321287a855f2fdbcef341d2fe8f88c684935855a5f4eaeaac5c5fb18e "$ARTIFACT_WORK/17948842696.zip" "$WORK/coherent-847b"
check 055bbd666824b14afa93ec560bf26857ebfcd887bf81e2f70db9902d242e843d "$WORK/coherent-847b/manifest.json"
rm -rf -- "$WORK/coherent-842" "$ARTIFACT_WORK/17948842696.zip"
python3 "$R/apply-proof-binding.py" "$WORK/coherent-847b"
check e1fb6f9e7f50e649a74c162a8a606651f567675f55e38676e5e8ab69443a39a0 "$WORK/coherent-847b/manifest.json"
python3 "$S/bind-exact-847c-cache-qualified-forward.py" "$WORK/coherent-847b" "$S/independent-actual-signed-cache-pair-R2-pass.json" "$WORK/coherent-cache-overlay"
cp "$WORK/coherent-cache-overlay/vc-launch.js" "$WORK/coherent-847b/package/vc-launch.js"
cp "$WORK/coherent-cache-overlay/vc-static-config.js" "$WORK/coherent-847b/package/vc-static-config.js"
cp "$WORK/coherent-cache-overlay/manifest.json" "$WORK/coherent-847b/manifest.json"
check 8bf4bef094f5edae6df154e721d6c6d39fe5e42a0f016f10c95bc3ba7e933c04 "$WORK/coherent-847b/manifest.json"
artifact 17952400313 17952400313.zip 7133b161b6076cd256c2812a2ada7af489e47ac1fe762720d8d69e376a79c6c3 67500797
artifact 17952057098 17952057098.zip eddf8d4d2eb4cd2f01c8a2528cb2716072402a6721b6532b3a8ae186e1e873e0 3378762
python3 "$A/materialize-862.py" "$WORK/coherent-847b" "$A" "$ARTIFACT_WORK/17952400313.zip" "$ARTIFACT_WORK/17952057098.zip"
check 2bc77687f26f678eef14dbf8657cc977610c0e93b0a8741dd95bcc9c2beaa844 "$WORK/coherent-847b/manifest.json"
rm "$ARTIFACT_WORK/17952400313.zip" "$ARTIFACT_WORK/17952057098.zip"
DIRECT=webgpu/direct
CAND="$WORK/coherent-847b"
python3 "$DIRECT/title-command-table/apply.py" "$CAND"
check 03b505cfc7055b7475d0757342237b27c3be1cac6da2a3c762b8700e24d0914a "$CAND/manifest.json"
# The original icons were superseded at their repository paths. Restore only
# the exact pinned old blobs for the historical R1→R2 manifest chain. R3+
# independently applies the CURRENT tracked icon assets as originally tested.
# Exact historic icons are ordinary tracked recovery inputs, separate
# from current app icons. This needs no history fetch or GitHub login.
blob() {
  local sha="$1" target="$2" source="$3"
  [[ -f "$source" && ! -L "$source" ]]
  [[ $(git hash-object "$source") == "$sha" ]]
  cp -- "$source" "$target"
  [[ $(git hash-object "$target") == "$sha" ]]
}
blob f35a678e671dcfb25b0dd6620deba9e37457933e "$WORK/icon-128.png" "$DIRECT/r15-pages-release/historical-icon-128.png"
blob c84ed763af5a805e49618d18be6de2217c893cf3 "$WORK/icon-180.png" "$DIRECT/r15-pages-release/historical-icon-180.png"
check 8098d4907c15762c3fc7b3ca118e98a26d993b4331ad8a9084298c2cb6703bc7 "$WORK/icon-128.png"
check e0cc34e0ce54402c89d1bcae9d603eda9f15022402129e7871eda1e7fb05ab28 "$WORK/icon-180.png"
python3 - "$CAND" "$WORK" <<'PY'
import sys, json, hashlib
from pathlib import Path
r,w=map(Path,sys.argv[1:])
p=r/'package'
m=json.loads((r/'manifest.json').read_bytes())
files={'index.icon.png':'icon-128.png','index.apple-touch-icon.png':'icon-180.png'}
for dest,src in files.items():
    b=(w/src).read_bytes()
    q=p/dest
    temp=q.with_suffix('.candidate')
    temp.write_bytes(b)
    temp.replace(q)
    m['files'][dest]={'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
m['payload_bytes']=sum(v['bytes'] for v in m['files'].values())
m['source_candidate']='VC-cloud-direct-command-table-and-icon-v1'
m['candidate_provenance']={'base_manifest_sha256':'03b505cfc7055b7475d0757342237b27c3be1cac6da2a3c762b8700e24d0914a','changed_files':sorted(files),'no_native_change':True,'no_battlefield_render_claim':True}
m.update(private=True,public=False,publish=False)
(r/'manifest.json').write_text(json.dumps(m,sort_keys=True,separators=(',',':'))+'\n')
PY
check e1aa51ec58a1a82c4934b8ba8b46db786c417f1e69ed8b2d4a4c81b82602987e "$CAND/manifest.json"
for stage in authored-pbr compatibility compatibility-castle compatibility-expansion; do
  python3 "$DIRECT/$stage/apply.py" "$CAND" >/dev/null
done
for stage in $(seq 2 15);do
  python3 "$DIRECT/compatibility-expansion-r$stage/apply.py" "$CAND" >/dev/null
done
check 5502b220969d11926d607afc4ca0e46620d29bb6ea8a4825c59b10e795f74aaf "$CAND/manifest.json"
python3 - "$CAND" <<'PY'
from pathlib import Path
import hashlib,json,sys
root=Path(sys.argv[1]); pkg=root/'package'; rows=json.loads((root/'manifest.json').read_bytes())['files']
assert len(rows)==1133 and sum(r['bytes'] for r in rows.values())==169942583
assert not any(p.is_symlink() for p in pkg.rglob('*'))
assert set(rows)=={p.relative_to(pkg).as_posix() for p in pkg.rglob('*') if p.is_file()}
for name,row in rows.items():
    b=(pkg/name).read_bytes()
    assert {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}==row,name
print('Exact R15 candidate: 1133 files, 169942583 bytes, manifest and every payload byte verified.')
PY
mv -- "$CAND" "$OUT"
