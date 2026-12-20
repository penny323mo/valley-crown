"""Bundle current clean bytes for local replay only; verify that QA never changes them."""
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import zipfile

def sha(b):
    return hashlib.sha256(b).hexdigest()

def prod(out):
    proof=json.loads((out/"production-smoke-receipt.json").read_bytes())
    head=os.environ["GITHUB_SHA"]
    assert re.fullmatch("[0-9a-f]{40}",head) and proof["sourceCommit"]==head
    assert proof["observer"] is False and proof["legacySaveCanary"]=="unchanged; no database opened"
    root=out/"production"
    files={p.relative_to(root).as_posix():p.read_bytes() for p in root.rglob("*") if p.is_file()}
    assert len(files)==20 and proof["productionFiles"]=={n:{"bytes":len(b),"sha256":sha(b)} for n,b in files.items()}
    assert b'"persistentPaths":[]' in files["index.html"]
    return head,proof,files

def main():
    cmd,out,temp=sys.argv[1:]
    out,temp=Path(out),Path(temp)
    head,smoke,files=prod(out)
    archive=temp/"realm-current-exact-input.zip"
    if cmd=="--verify":
        diagnostic=json.loads((out/"frontier-footprint-proof.json").read_bytes())
        clean=json.loads((out/"realm-current-clean-footprint-receipt.json").read_bytes())
        terminal=json.loads((out/"realm-clean-terminal-receipt.json").read_bytes())
        assert clean["sourceCommit"]==terminal["sourceCommit"]==diagnostic["sourceCommit"]==head
        assert clean["servedSha256"]==terminal["servedSha256"]==smoke["servedSha256"]
        assert terminal["archiveSHA256"]==sha(archive.read_bytes())
        assert clean["idbOpens"]==terminal["idbOpens"]==0 and terminal["viewport"]==clean["viewport"]==[844,390]
        assert diagnostic["debits"]==[70,0,70] and diagnostic["ownedBarracks"]==2
        assert clean["realObservedActions"]==["first built","2.30m refused","2.85m built"]
        result={"sourceCommit":head,"cleanProductionFiles":smoke["productionFiles"],
                "cleanFootprintReceipt":sha((out/"realm-current-clean-footprint-receipt.json").read_bytes()),
                "diagnosticLedgerReceipt":sha((out/"frontier-footprint-proof.json").read_bytes()),
                "cleanTerminalReceipt":sha((out/"realm-clean-terminal-receipt.json").read_bytes())}
        (out/"realm-current-release-evidence.json").write_text(json.dumps(result,indent=2)+"\n")
        return
    with zipfile.ZipFile(archive,"x",compression=zipfile.ZIP_STORED) as z:
        z.write(out/"production-smoke-receipt.json","production-smoke-receipt.json")
        for n,b in sorted(files.items()):z.writestr("production/"+n,b)
    source=Path(cmd).read_text()
    for name,next_value in {"SOURCE":head,"ZIP_SHA":sha(archive.read_bytes())}.items():
        source,count=re.subn(r"(?m)^const "+name+r"='[0-9a-f]+';$","const "+name+"='"+next_value+"';",source)
        assert count==1,"Historical terminal runner preimage changed"
    (temp/"realm-current-terminal.cjs").write_text(source)
if __name__=="__main__":
    main()
