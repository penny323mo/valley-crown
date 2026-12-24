#!/usr/bin/env bash
# DORMANT SOURCE: exact artifact-only public tag, after root explicitly
# approves execution. Does not mutate Main, Pages, branches or old releases.
set -euo pipefail
D="$(cd "$(dirname "$0")" && pwd)"
R="$1";test ! -e "$R";mkdir -p "$R/meta"
test "${GITHUB_REPOSITORY:-}" = penny323mo/valley-crown
test "${GITHUB_REF:-}" = refs/heads/main
test "${GITHUB_EVENT_NAME:-}" = push
test -s "$D/approved.json"
python3 "$D/verify_activation.py" "$D/approved.json" "$R/activation-proof.json"
test -n "${GH_TOKEN:-}"
api(){
 curl -fsS --proto '=https' --max-time 90 -H 'Accept: application/vnd.github+json' -H "Authorization: Bearer $GH_TOKEN" "https://api.github.com/repos/penny323mo/valley-crown/$1" -o "$2"
}
api actions/runs/51689109383 "$R/meta/run.json"
api actions/jobs/159782892240 "$R/meta/job.json"
api actions/artifacts/17809134756 "$R/meta/artifact.json"
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 180 --max-filesize 65000000 -H "Authorization: Bearer $GH_TOKEN" 'https://api.github.com/repos/penny323mo/valley-crown/actions/artifacts/17809134756/zip' -o "$R/outer.zip"
python3 "$D/verify_ci_artifact.py" "$R/meta/run.json" "$R/meta/job.json" "$R/meta/artifact.json" "$R/outer.zip" "$R/extracted" > "$R/input-proof.json"
bash "$D/make_orphan.sh" "$R/extracted/release.zip" "$R/extracted/candidate-audit.json" "$R/orphan" > "$R/local-git-proof.json"
TAG=vc-web-r025-guarded-3073df90
COMMIT=9952e70c6fede884c27dc5905bb3f98135bac194
TREE=701b0ec994e4b9f8d88ebbc01082f99f1b5fac64
test "$(git -C "$R/orphan" rev-parse refs/tags/$TAG)" = "$COMMIT"
test "$(git -C "$R/orphan" rev-parse "$COMMIT^{tree}")" = "$TREE"
remote=https://github.com/penny323mo/valley-crown.git
git -C "$R/orphan" remote add origin "$remote"
# Public remote tag is either absent or exact deterministic same object.
# Never force, delete, move an existing tag, or write Main/any branch.
before="$(git ls-remote --refs "$remote" "refs/tags/$TAG")"
if [ -n "$before" ]; then
 test "$before" = "$(printf '%s\trefs/tags/%s' "$COMMIT" "$TAG")"
 echo 'Exact tag already present; no write'
else
 cat > "$R/askpass" <<'EOF'
#!/bin/sh
case "$1" in *Username*) printf '%s\n' x-access-token;; *Password*) printf '%s\n' "$GH_TOKEN";; *) exit 1;; esac
EOF
 chmod 700 "$R/askpass"
 GIT_TERMINAL_PROMPT=0 GIT_ASKPASS="$R/askpass" git -C "$R/orphan" push origin "refs/tags/$TAG:refs/tags/$TAG"
 rm -f "$R/askpass"
fi
after="$(git ls-remote --refs "$remote" "refs/tags/$TAG")"
test "$after" = "$(printf '%s\trefs/tags/%s' "$COMMIT" "$TAG")"
api "git/ref/tags/$TAG" "$R/tag-readback.json"
python3 - "$R/tag-readback.json" "$COMMIT" <<'PY'
import json,sys
d=json.load(open(sys.argv[1]));assert d['ref']=='refs/tags/vc-web-r025-guarded-3073df90' and d['object']['type']=='commit' and d['object']['sha']==sys.argv[2]
PY
# Anonymous exact raw readback, no Authorization, no credentials, no
# redirect following. CORS must hold for actual Pages Origin.
RAW="https://raw.githubusercontent.com/penny323mo/valley-crown/$COMMIT/release-artifacts/r025-guarded-3073df90/index.pck"
for i in 1 2 3 4 5; do
 if curl -fsS --proto '=https' --max-redirs 0 --max-time 180 --max-filesize 52000000 -D "$R/raw-headers.txt" -H 'Origin: https://penny323mo.github.io' "$RAW" -o "$R/raw.pck"; then break; fi
 sleep 12
done
python3 "$D/readback_raw.py" "$R/raw.pck" "$R/raw-headers.txt" "$R/raw-receipt.json"
echo 'Public raw asset readback only. Browser and Pages staging explicitly pending.'
