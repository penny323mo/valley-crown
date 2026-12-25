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
python3 - "$D/asset-pins.json" "$D/publish_once.sh" <<'PY_CHECK'
import json,sys
p=json.load(open(sys.argv[1]));s=open(sys.argv[2]).read();a=p['attestation'];o=p['expected_orphan']
for needle in [f"api actions/runs/{a['run_id']} ",f"api actions/jobs/{a['job_id']} ",f"api actions/artifacts/{a['artifact_id']} ",f"actions/artifacts/{a['artifact_id']}/zip",f"TAG={p['tag']}\n",f"COMMIT={o['commit']}\n",f"TREE={o['tree']}\n",f"--max-filesize {p['pack']['bytes']} -D"]:assert needle in s,needle
PY_CHECK
api(){
 curl -fsS --proto '=https' --max-time 90 -H 'Accept: application/vnd.github+json' -H "Authorization: Bearer $GH_TOKEN" "https://api.github.com/repos/penny323mo/valley-crown/$1" -o "$2"
}
api actions/runs/51774998282 "$R/meta/run.json"
api actions/jobs/160060991971 "$R/meta/job.json"
api actions/artifacts/17843234758 "$R/meta/artifact.json"
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 180 --max-filesize 65000000 -H "Authorization: Bearer $GH_TOKEN" 'https://api.github.com/repos/penny323mo/valley-crown/actions/artifacts/17843234758/zip' -o "$R/outer.zip"
python3 "$D/verify_ci_artifact.py" "$R/meta/run.json" "$R/meta/job.json" "$R/meta/artifact.json" "$R/outer.zip" "$R/extracted" > "$R/input-proof.json"
bash "$D/make_orphan.sh" "$R/extracted/reference.zip" "$R/extracted/reference-audit.json" "$R/orphan" > "$R/local-git-proof.json"
TAG=vc-web-03e9928decb2e0e1
COMMIT=43f3cfe87bc0a8f62481f2fe9a9bc95ebfc794a2
TREE=ad9ddd60c6f9ed4580d9cb0e89729fb309d8a218
test "$(git -C "$R/orphan" rev-parse refs/tags/$TAG)" = "$COMMIT"
test "$(git -C "$R/orphan" rev-parse "$COMMIT^{tree}")" = "$TREE"
remote=https://github.com/penny323mo/valley-crown.git
git -C "$R/orphan" remote add origin "$remote"
# Public remote tag is either absent or exact deterministic same object.
# Never force, delete, move an existing tag, or write Main/any branch.
# Earlier actual 17-digit tag remains immutable; corrective publish adds only canonical16.
legacy="$(git ls-remote --refs "$remote" refs/tags/vc-web-e6cb02e06f5be5241)"
test "$legacy" = "$(printf '%s\trefs/tags/%s' '0625d18f0b9ee132ae56ce679995714ef2ee2160' 'vc-web-e6cb02e06f5be5241')"
prior16="$(git ls-remote --refs "$remote" refs/tags/vc-web-e6cb02e06f5be524)"
test "$prior16" = "$(printf '%s\trefs/tags/%s' '156280efa656a14faa9d856833e81768d81f1107' 'vc-web-e6cb02e06f5be524')"
prior_r057="$(git ls-remote --refs "$remote" refs/tags/vc-web-22ea9467440375ce)"
test "$prior_r057" = "$(printf '%s\trefs/tags/%s' '00fcd79e774fd61ad0e0a8f971f3d50de12c9f14' 'vc-web-22ea9467440375ce')"
prior_royal="$(git ls-remote --refs "$remote" refs/tags/vc-web-7df63e9bfcd7ca07)"
test "$prior_royal" = "$(printf '%s\trefs/tags/%s' '02fbc619a898c4090e93466b5820e28828d87549' 'vc-web-7df63e9bfcd7ca07')"
prior_combined="$(git ls-remote --refs "$remote" refs/tags/vc-web-2bd680f953e9c11b)"
test "$prior_combined" = "$(printf '%s\trefs/tags/%s' '777737dbfe0d3fdee4d755c9bc8eb17971691824' 'vc-web-2bd680f953e9c11b')"
prior_adaptive="$(git ls-remote --refs "$remote" refs/tags/vc-web-1cba01359ceb5dbe)"
test "$prior_adaptive" = "$(printf '%s\trefs/tags/%s' '2b11ece6a01691fb608603838252a5cf93bb345e' 'vc-web-1cba01359ceb5dbe')"
prior_r080="$(git ls-remote --refs "$remote" refs/tags/vc-web-2e70d3cd98c16fd6)"
test "$prior_r080" = "$(printf '%s\trefs/tags/%s' '7788fcd361feae223a7f7494c65dff0301f0ab0c' 'vc-web-2e70d3cd98c16fd6')"
prior_marches="$(git ls-remote --refs "$remote" refs/tags/vc-web-0371332a4510c689)"
test "$prior_marches" = "$(printf '%s\trefs/tags/%s' '76f8da7a7d07e2e5faac51f524a91f4e58566fd9' 'vc-web-0371332a4510c689')"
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
test "$(git ls-remote --refs "$remote" refs/tags/vc-web-e6cb02e06f5be5241)" = "$legacy"
test "$(git ls-remote --refs "$remote" refs/tags/vc-web-e6cb02e06f5be524)" = "$prior16"
test "$(git ls-remote --refs "$remote" refs/tags/vc-web-22ea9467440375ce)" = "$prior_r057"
test "$(git ls-remote --refs "$remote" refs/tags/vc-web-7df63e9bfcd7ca07)" = "$prior_royal"
test "$(git ls-remote --refs "$remote" refs/tags/vc-web-2bd680f953e9c11b)" = "$prior_combined"
test "$(git ls-remote --refs "$remote" refs/tags/vc-web-1cba01359ceb5dbe)" = "$prior_adaptive"
test "$(git ls-remote --refs "$remote" refs/tags/vc-web-2e70d3cd98c16fd6)" = "$prior_r080"
test "$(git ls-remote --refs "$remote" refs/tags/vc-web-0371332a4510c689)" = "$prior_marches"
after="$(git ls-remote --refs "$remote" "refs/tags/$TAG")"
test "$after" = "$(printf '%s\trefs/tags/%s' "$COMMIT" "$TAG")"
api "git/ref/tags/$TAG" "$R/tag-readback.json"
python3 - "$R/tag-readback.json" "$COMMIT" <<'PY'
import json,sys
d=json.load(open(sys.argv[1]));assert d['ref']=='refs/tags/vc-web-03e9928decb2e0e1' and d['object']['type']=='commit' and d['object']['sha']==sys.argv[2]
PY
# Anonymous exact raw readback, no Authorization, no credentials, no
# redirect following. CORS must hold for actual Pages Origin.
RAW="https://raw.githubusercontent.com/penny323mo/valley-crown/$COMMIT/release-artifacts/vc-03e9928decb2e0e1/index.pck"
for i in 1 2 3 4 5; do
 if curl -fsS --proto '=https' --max-redirs 0 --max-time 180 --max-filesize 55382964 -D "$R/raw-headers.txt" -H 'Origin: https://penny323mo.github.io' "$RAW" -o "$R/raw.pck"; then break; fi
 sleep 12
done
python3 "$D/readback_raw.py" "$R/raw.pck" "$R/raw-headers.txt" "$R/raw-receipt.json"
echo 'Public raw asset readback only. Browser and Pages staging explicitly pending.'
