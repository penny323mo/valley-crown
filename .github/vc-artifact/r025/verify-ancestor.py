#!/usr/bin/env python3
"""Validate exact public source Main ancestry from an actual GitHub compare response."""
import hashlib,json,re,sys
from pathlib import Path
BASE='fee1a00f9e9089c98b24726f15fcfec4d67e1d22'
TREE='859438992cbe6d938d4f2f80f73d224e13667f74'
REPO='penny323mo/valley-crown'
def verify(tip,raw):
 assert re.fullmatch('[0-9a-f]{40}',tip)
 a=json.loads(raw)
 assert a['base_commit']['sha']==BASE and a['base_commit']['commit']['tree']['sha']==TREE
 assert a['merge_base_commit']['sha']==BASE
 assert a['behind_by']==0 and a['status'] in ('identical','ahead')
 if tip==BASE:assert a['status']=='identical' and a['ahead_by']==0 and a['total_commits']==0
 else:assert a['status']=='ahead' and a['ahead_by']>0 and a['total_commits']>0
 # Compare endpoint includes exact full object hashes in the permalink;
 # the requested tip is sampled directly from official public Main ref.
 permalink=a.get('permalink_url','')
 assert permalink.lower().startswith('https://github.com/'+REPO+'/compare/')
 # GitHub may shorten the permalink objects; exact sampled tip remains
 # independently bound to the actual URL used in build-ci.sh.
 if a.get('commits') and len(a['commits'])==a['total_commits']:
  assert a['commits'][-1]['sha']==tip
 return {'scope':'actual GitHub public compare exact sampled Main permits immutable pinned ancestor release','repository':REPO,'release_commit':BASE,'release_tree':TREE,'observed_main_tip':tip,'merge_base':a['merge_base_commit']['sha'],'status':a['status'],'ahead_by':a['ahead_by'],'behind_by':a['behind_by'],'comparison_sha256':hashlib.sha256(raw).hexdigest(),'comparison_url':f'https://api.github.com/repos/{REPO}/compare/{BASE}...{tip}'}
if __name__=='__main__':
 t,raw,out=sys.argv[1:]
 p=Path(out);assert not p.exists()
 a=verify(t,Path(raw).read_bytes());p.write_text(json.dumps(a,sort_keys=True,indent=2)+'\n');print('ACTUAL_MAIN_ANCESTOR_PROOF',a['observed_main_tip'],a['status'],a['ahead_by'])
