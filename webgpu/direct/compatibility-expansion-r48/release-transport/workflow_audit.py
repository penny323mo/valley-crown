#!/usr/bin/env python3
"""Read-only event audit of exact checked out Main, no GitHub action performed."""
import argparse,json,subprocess
from pathlib import Path
import yaml
p=argparse.ArgumentParser();p.add_argument('repo',type=Path);p.add_argument('out',type=Path);a=p.parse_args()
head=subprocess.check_output(['git','-C',str(a.repo),'rev-parse','HEAD'],text=True).strip()
names=subprocess.check_output(['git','-C',str(a.repo),'ls-tree','-r','--name-only','HEAD','.github/workflows'],text=True).splitlines()
events={};errors=[]
for n in names:
 try:
  d=yaml.load((a.repo/n).read_text(),Loader=yaml.BaseLoader)
  t=d['on'];es=[t] if isinstance(t,str) else t if isinstance(t,list) else list(t)
  for e in es:events.setdefault(e,[]).append(n)
 except Exception as ex:errors.append({'path':n,'error':str(ex)})
out={'scope':'local source static review only, no workflow or external event','main':head,'files':len(names),'event_counts':{e:len(v) for e,v in events.items()},'release_or_create_workflows':{e:events.get(e,[]) for e in ('release','create')},'tag_push_workflows':[], 'errors':errors}
# A tag creation can also emit push. Review each push trigger's tag filter
# rather than assume branch push only. Null/all-events forms fail closed.
for n in events.get('push',[]):
 d=yaml.load((a.repo/n).read_text(),Loader=yaml.BaseLoader);t=d['on']
 rule=t.get('push') if isinstance(t,dict) else None
 if not isinstance(rule,dict) or not ({'branches','branches-ignore'}&set(rule)) or {'tags','tags-ignore'}&set(rule):
  out['tag_push_workflows'].append(n)
a.out.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k!='tag_push_workflows'}));print('tag push candidates',len(out['tag_push_workflows']))
