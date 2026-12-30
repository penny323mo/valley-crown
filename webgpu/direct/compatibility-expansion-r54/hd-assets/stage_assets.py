"""Append only exact immutable source assets. No public deployment. Allows separate tiers to control memory."""
from pathlib import Path
from shutil import copyfile
import argparse,json,hashlib
root=Path(__file__).parent
p=argparse.ArgumentParser();p.add_argument('destination',type=Path);p.add_argument('--wall',choices=['balanced','full','none'],default='balanced');p.add_argument('--ground',choices=['balanced','full','none'],default='balanced');a=p.parse_args()
assert a.destination.is_dir() and (a.destination/'assets').is_dir(), 'must be explicit independent candidate root; do not point at frozen stage'
x=json.loads((root/'hd-source-manifest-r54.json').read_text());profiles=[f'{k}:{getattr(a,k)}' for k in ['wall','ground'] if getattr(a,k)!='none'];assert profiles
entries={row['file']:row for profile in profiles for row in x['profiles'][profile]['pins']}
for rel,row in entries.items():
 src=root/row['local_file'];dst=a.destination/'assets'/rel;raw=src.read_bytes();assert len(raw)==row['bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256'];dst.parent.mkdir(exist_ok=True,parents=True)
 if dst.exists():assert dst.read_bytes()==raw,f'destination immutable mismatch {rel}'
 else:copyfile(src,dst)
 assert hashlib.sha256(dst.read_bytes()).hexdigest()==row['sha256']
# Credits and exact source pedigree in same transferred closure, not all unused map copies.
credits={'schema':x['schema'],'scope':x['scope'],'selected_profiles':profiles,'selected_rows':list(entries.values()),'source_transfer_bytes':sum(r['bytes'] for r in entries.values())}
for row in credits['selected_rows']:row.pop('local_file',None)
credit=a.destination/'assets'/'hd-material-r54'/'SOURCE-CREDITS.json';raw=(json.dumps(credits,ensure_ascii=False,indent=2)+'\n').encode()
if credit.exists():assert credit.read_bytes()==raw
else:credit.write_bytes(raw)
print(json.dumps({'profiles':profiles,'new_assets':len(entries),'bytes':credits['source_transfer_bytes'],'credits_sha256':hashlib.sha256(raw).hexdigest()},indent=2))
