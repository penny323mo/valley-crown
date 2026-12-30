from pathlib import Path
import hashlib,sys,json
root=Path(sys.argv[1]);out=Path(__file__).resolve().parent
def sha(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
pins={'proof_r76_paid_military_research.gd':'bb8353dbe75bd3fa9b2a578647551d7e14c439560907196f86fd0005ecac4ebb','frontier_team_match.gd':'18b060960b238c6b30c3be3dbd8e2f663dbf620b7ecdfb97ff8148fb99a12874','frontier_r49_timber_native_traffic_candidate.gd':'5aacb7eb49b4c88c3bd7bebbbb5756077e69ecdf18eda968d533d50c706faa50','frontier_r50_timber_reserved_contacts_candidate.gd':'7544981dbd067a9b39ee2c18a3f76d7a82ff0f2c074abc20c189e369d92c6754'}
for f,h in pins.items():assert sha(root/f)==h,(f,'input mismatch')
s=(root/'proof_r76_paid_military_research.gd').read_text()
a=s.index('func build_paid(');b=s.index('# R81 distinct',a)
s=s[:a]+(out/'build-diagnostic.gd.part').read_text()+s[b:]
(out/'proof_r76_paid_military_research.gd').write_text(s)
receipt={'inputs':pins,'output':sha(out/'proof_r76_paid_military_research.gd'),'original_hold_log_sha':'a8e7f08a767f36788ca49ab16e4a45d73efafe34677abcee752500ac1de75c52','scope':'fixture-only observational diagnostics; no added game commands, tick budget, candidate choices, model changes, or runtime rerun'}
(out/'source-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
