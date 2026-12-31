#!/usr/bin/env python3
"""Deterministic strict 3-way composition for distinct edits on one base file."""
import difflib
def require(v,why):
 if not v:raise ValueError('HOLD '+why)
def edits(a,b):
 a=a.decode('utf-8').splitlines(True);b=b.decode('utf-8').splitlines(True)
 return [(i,j,tuple(b[k:l])) for op,i,j,k,l in difflib.SequenceMatcher(None,a,b,autojunk=False).get_opcodes() if op!='equal']
def apply(a,rows):
 a=a.decode('utf-8').splitlines(True)
 out=[];pos=0
 for i,j,v in sorted(rows):
  require(pos<=i<=j<=len(a),'overlapping edit sequence')
  out.extend(a[pos:i]);out.extend(v);pos=j
 out.extend(a[pos:]);return ''.join(out).encode('utf-8')
def conflict(a,b):
 i,j,_=a;k,l,_=b
 # Adjacent replacement ranges are valid; insertions touching a range are
 # conservative HOLD unless identical to ensure exact intended anchors.
 if i==j:return k<=i<=l
 if k==l:return i<=k<=j
 return max(i,k)<min(j,l)
def merge(base,left,right,allowed_boundaries=()):
 a=edits(base,left);b=edits(base,right)
 require(apply(base,a)==left and apply(base,b)==right,'exact separate lane reproduction')
 for x in a:
  for y in b:
   pair=(x[:2],y[:2])
   explicit=pair in allowed_boundaries and ((x[0]==x[1] and x[0] in y[:2]) or (y[0]==y[1] and y[0] in x[:2])) and not x[:2]==y[:2]
   require(x==y or not conflict(x,y) or explicit,'non-disjoint original-base line spans: '+str(pair))
 rows=sorted(set(a)|set(b))
 merged=apply(base,rows)
 # Preserve each exact original edit, not a fuzzy patch or guessed rebase.
 require(set(a)<=set(rows) and set(b)<=set(rows),'lane edits lost')
 require(apply(base,[x for x in rows if x in a])==left and apply(base,[x for x in rows if x in b])==right,'exact lane inverse projections')
 return merged,{'original_base_lines':len(base.decode('utf-8').splitlines(True)),'prior_changed_spans':[[x[0],x[1]] for x in a],'next_changed_spans':[[x[0],x[1]] for x in b],'all_disjoint_or_identical_except_explicit_adjacent_insert':True,'allowed_boundary_spans':[[list(a),list(b)] for a,b in allowed_boundaries],'exact_separate_reproduction':True}
