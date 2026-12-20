#!/usr/bin/env bash
# Usage: run-isolated.sh <native|web|headless> <staged rebuild> <Godot binary> <out dir>
# Uses the caller's verified Godot version, import and Web templates.
set -euo pipefail
kind="$1"
src="$(realpath "$2")"
engine="$(realpath "$3")"
out="$(realpath -m "$4")"
sourcedir="$(cd "$(dirname "$0")" && pwd)"
stage="$(mktemp -d)"
server=""
cleanup(){ if [[ -n "$server" ]]; then kill "$server" 2>/dev/null || true; fi; rm -rf "$stage"; }
trap cleanup EXIT
mkdir -p "$stage/proj/msaa_probe" "$out"
cp -a "$src/." "$stage/proj/"
grep -q '^run/main_scene="res://realm.tscn"$' "$stage/proj/project.godot"
grep -q '^renderer/rendering_method="gl_compatibility"$' "$stage/proj/project.godot"
test -z "$(grep '^anti_aliasing/quality/msaa_3d' "$stage/proj/project.godot")"
cp "$sourcedir/probe.gd" "$sourcedir/probe.tscn" "$stage/proj/msaa_probe/"
sed -i 's#^run/main_scene=.*#run/main_scene="res://msaa_probe/probe.tscn"#' "$stage/proj/project.godot"
export VC_MSAA_OUT="$out"
: "${VC_MSAA_SOURCE:=8b2e07a43baf3fdefbfb15bb63b06b5a0a109d93}"
export VC_MSAA_SOURCE
"$engine" --headless --path "$stage/proj" --editor --import --quit >"$out/import.log" 2>&1
case "$kind" in
 native)
  export LIBGL_ALWAYS_SOFTWARE=1
  timeout 240s xvfb-run -a -s "-screen 0 844x390x24" "$engine" --fullscreen --resolution 844x390     --audio-driver Dummy --path "$stage/proj" | tee "$out/runtime.log"
  python3 "$sourcedir/metrics.py" "$out" | tee "$out/metrics.log"
  ;;
 web)
  mkdir -p "$stage/served"
  cp "$stage/proj/web_qa/export_presets.cfg" "$stage/proj/"
  "$engine" --headless --path "$stage/proj" --export-release Web "$stage/served/index.html" >"$out/export.log" 2>&1
  python3 "$stage/proj/web_qa/isolate-preview.py" "$stage/served/index.html"
  test -s "$stage/served/index.pck"
  python3 -m http.server 8191 --bind 127.0.0.1 --directory "$stage/served" >"$out/http.log" 2>&1 &
  server=$!
  for _ in {1..30}; do curl -fsS http://127.0.0.1:8191/ >/dev/null && break; sleep .2; done
  node "$sourcedir/browser.cjs" http://127.0.0.1:8191/ "$out"
  python3 "$sourcedir/metrics.py" "$out" | tee "$out/metrics.log"
  ;;
 headless)
  "$engine" --headless --path "$stage/proj" | tee "$out/runtime.log"
  ;;
 *) exit 2;;
esac
