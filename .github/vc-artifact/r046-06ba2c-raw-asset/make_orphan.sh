#!/usr/bin/env bash
# Local deterministic asset-only commit, no remote mutation whatsoever.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
release="$1";audit="$2";work="$3"
test ! -e "$work"
python3 "$here/prepare_asset.py" "$release" "$audit" "$work"
git init --quiet --object-format=sha1 "$work"
git -C "$work" config core.autocrlf false
git -C "$work" config core.filemode false
git -C "$work" add --all
tree="$(git -C "$work" write-tree)"
export GIT_AUTHOR_NAME='Valley Crown release automation' GIT_COMMITTER_NAME='Valley Crown release automation'
export GIT_AUTHOR_EMAIL='release@users.noreply.github.com' GIT_COMMITTER_EMAIL='release@users.noreply.github.com'
export GIT_AUTHOR_DATE='2026-12-24T00:00:00+00:00' GIT_COMMITTER_DATE='2026-12-24T00:00:00+00:00'
commit="$(printf '%s\n' 'Valley Crown R046 reviewed web pack 06ba2cbddc0184fb (artifact only)' | git -C "$work" commit-tree "$tree")"
git -C "$work" update-ref refs/tags/vc-web-06ba2cbddc0184fb "$commit"
python3 - "$work" "$tree" "$commit" <<'PY'
import json,subprocess,sys
from pathlib import Path
w,t,c=sys.argv[1:]
run=lambda *x:subprocess.check_output(['git','-C',w,*x],text=True).strip()
assert run('show','-s','--format=%P',c)==''
assert len(run('ls-tree','-r',c).splitlines())==38
print(json.dumps({'tree':t,'commit':c,'tag':'vc-web-06ba2cbddc0184fb','parents':[],'entries':38,'raw_url':f'https://raw.githubusercontent.com/penny323mo/valley-crown/{c}/release-artifacts/vc-06ba2cbddc0184fb/index.pck','scope':'local deterministic orphan, not public or pushed'},indent=2))
PY
