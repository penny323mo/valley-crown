"""Fail-closed source and staged native boot identity for exact known candidate profiles.
No JavaScript execution or host access. Unknown active PCKs need an explicit audited adapter.
"""
import hashlib,json,re
from html.parser import HTMLParser
from pathlib import PurePosixPath

LEGACY_SHA="0616db4e0882823b6ba0ee48b5330f28af03edc60d1f8c1f2cf00d5dfdc5c344"
WASM_SHA="26b61ce95247012ab3dca3ff51e96d1cdbff44ee91a8c20a83e150afca83f1b6"
RECOVERY_SHA="3f245f13a5e0fa7530b8b5924828d136c39cde83421ad3d51607852c3395c14c"
DEPLOYMENT_SHA="76da90a818d737acc245372431afaefec2603c7ebba2c14532daf239c594effe"
RECOVERY_FILE="recovery-r30-3f245f13a5e0fa75.pck"
DEPLOYMENT_FILE="deployment-r32-76da90a818d737ac.pck"
RECOVERY_PROOF="current-native-recovery-r30/QUALIFICATION.json"
DEPLOYMENT_PROOF="current-native-deployment-r32/QUALIFICATION.json"
RECOVERY_PROOF_SHA="789ea72dbcb166a04e3e407803f312b11f80b0c1df82d77c8c83204bf66b4f16"
DEPLOYMENT_PROOF_SHA="aab7200b4db3d9bbb1273f3a7067c632ded8ca6fddeebac4456268a833671f7f"
LEGACY_BYTES=57980276
RECOVERY_BYTES=57983476
DEPLOYMENT_BYTES=57983572
WASM_BYTES=37700666
CONFIG_PREFIX="(()=>{const q="
CONFIG_SUFFIX=';for(const p of Object.values(q.assets))Object.freeze(p);Object.freeze(q.assets);Object.defineProperty(window,"ValleyCrownStaticConfig",{value:Object.freeze(q),writable:false,configurable:false});})();'

def require(q,m):
    if not q: raise ValueError(m)

def strict_json(s,what):
    def pairs(seq):
        d={}
        for k,v in seq:
            require(k not in d,"duplicate JSON key in "+what+": "+k)
            d[k]=v
        return d
    try: return json.loads(s,object_pairs_hook=pairs)
    except (TypeError,ValueError) as e: raise ValueError("invalid "+what+" JSON: "+str(e)) from e

def digest(path):
    # Stream large packs; never duplicate them in memory unnecessarily.
    h=hashlib.sha256(); n=0
    with path.open("rb") as f:
        while chunk:=f.read(1024*1024):
            h.update(chunk); n+=len(chunk)
    return {"bytes":n,"sha256":h.hexdigest()}

def expected(sha,n):
    return {"bytes":n,"sha256":sha}

def plain_rel(value):
    return (isinstance(value,str) and value and not value.startswith("/")
            and all(c not in value for c in ("\\","?","#",":","%"))
            and ".." not in PurePosixPath(value).parts)

class EntryScripts(HTMLParser):
    def __init__(self,entry):
        super().__init__(convert_charrefs=True); self.external=[]; self.inline=[]; self._current=None
        self.feed(entry); self.close()
        require(self._current is None,"incomplete entry script")
    def handle_starttag(self,tag,attrs):
        if tag!="script": return
        require(self._current is None,"nested entry script")
        m=dict(attrs); require(len(m)==len(attrs),"duplicate script attribute")
        self._current=[]
        if "src" in m:
            require(isinstance(m["src"],str),"script source missing")
            self.external.append(m["src"])
            self._current=False
    def handle_endtag(self,tag):
        if tag=="script":
            require(self._current is not None,"unmatched entry script")
            if self._current is not False: self.inline.append("".join(self._current))
            self._current=None
    def handle_data(self,data):
        if isinstance(self._current,list): self._current.append(data)

def parse_entry(entry,release):
    parts=EntryScripts(entry)
    config_paths=[v for v in parts.external if re.fullmatch(r"vc-static-config(?:-r[1-9][0-9]*)?\.js",v)]
    require(len(config_paths)==1,"exact static config script required")
    config=config_paths[0]
    require(config in ("vc-static-config.js",f"vc-static-config-{release}.js"),"wrong release static config")
    require(int(release[1:])<30 or config==f"vc-static-config-{release}.js","missing versioned active static config")
    host=f"vc-compatibility-{release}-host.js"; launch=f"vc-compat-expansion-{release}-launch.js"
    require(all(parts.external.count(p)==1 for p in (host,launch,"index.js"))
            and parts.external.index(config)<parts.external.index(host)<parts.external.index(launch)<parts.external.index("index.js"),
            "wrong exact Engine/config script chain")
    # The checked candidate always has one inline Engine constructor and startGame call.
    inline="\n".join(parts.inline)
    declarations=re.findall(r"\bconst\s+GODOT_CONFIG\s*=\s*(\{[^\n]*\});",inline)
    require(len(declarations)==1 and inline.count("new Engine(GODOT_CONFIG)")==1,"exact Engine config required")
    godot=strict_json(declarations[0],"Engine config")
    require(isinstance(godot,dict),"wrong Engine config object")
    require(godot.get("executable")=="index" and godot.get("persistentPaths")==[],"unrecognized Engine configuration")
    calls=list(re.finditer(r"\bengine\.startGame\s*\(\s*\{",inline))
    require(len(calls)==1,"exact Engine startGame call required")
    # Current exports put the literal mainPack first or absent for the legacy index.pck.
    # Any other occurrence, duplicate, computed value or unrecognized call shape fails closed.
    tail=inline[calls[0].end():]
    occurrences=re.findall(r"\bmainPack\b",inline)
    if occurrences:
        literal=re.match(r'\s*mainPack\s*:\s*"([a-z0-9.-]+\.pck)"\s*,',tail)
        require(len(occurrences)==1 and literal is not None,"nonliteral or duplicate Engine mainPack")
        active=literal.group(1)
    else:
        require(re.match(r"\s*'onProgress'\s*:\s*function",tail) is not None,"unknown default mainPack call")
        active="index.pck"
    require(plain_rel(active) and "/" not in active,"unsafe named Engine pack")
    require(isinstance(godot.get("fileSizes"),dict),"missing Engine fileSizes")
    return config,active,godot["fileSizes"]

def strict_config(path):
    s=path.read_text(encoding="utf-8").strip()
    require(s.startswith(CONFIG_PREFIX) and s.endswith(CONFIG_SUFFIX),"unexpected immutable static config envelope")
    q=strict_json(s[len(CONFIG_PREFIX):-len(CONFIG_SUFFIX)],"static config")
    require(isinstance(q,dict) and q.get("schema")=="vc-static-current-timber-private-candidate/1"
            and q.get("backend")=="webgpu" and q.get("namespace")=="vc-three-v1"
            and q.get("public") is False and isinstance(q.get("assets"),dict),"wrong candidate static config scope")
    return q

def verify_native(package, files, entry, release):
    """Read and attest the actual boot pack + selected config. files are exact candidate manifest rows.
    Called before stage and again after fresh-entry markup, verifies named staged file bytes.
    """
    config_name,active,engine_sizes=parse_entry(entry,release)
    def pin(name,wanted=None):
        require(plain_rel(name) and name in files,"missing manifest native/resource pin: "+name)
        rec=files[name]
        require(isinstance(rec,dict) and set(rec)=={"bytes","sha256"},"invalid manifest pin: "+name)
        require(wanted is None or wanted==rec,"unexpected manifest pin: "+name)
        path=package/name
        require(path.is_file() and not path.is_symlink(),"missing named file: "+name)
        require(digest(path)==rec,"named file bytes mismatch: "+name)
        return dict(rec)

    config_record=pin(config_name)
    cfg=strict_config(package/config_name)
    legacy=pin("index.pck",expected(LEGACY_SHA,LEGACY_BYTES))
    wasm=pin("index.wasm",expected(WASM_SHA,WASM_BYTES))
    known_release=int(release[1:])
    expected_path=("index.pck" if known_release<30 else RECOVERY_FILE if known_release<32 else DEPLOYMENT_FILE)
    require(active==expected_path,"active Engine mainPack does not match qualified release profile")
    pack_rec=expected(LEGACY_SHA,LEGACY_BYTES) if active=="index.pck" else expected(RECOVERY_SHA,RECOVERY_BYTES) if active==RECOVERY_FILE else expected(DEPLOYMENT_SHA,DEPLOYMENT_BYTES)
    pack=pin(active,pack_rec)
    require(engine_sizes=={active:pack["bytes"],"index.wasm":wasm["bytes"]},"Engine fileSizes does not name exact active pack and WASM")
    require(cfg.get("pck_sha256")==pack["sha256"],"static config active PCK SHA mismatch")
    if active=="index.pck":
        require(cfg.get("actual_native_recovery_pck_file") is None and cfg.get("actual_native_deployment_pack_proof_sha256") is None,
                "legacy pack must not claim active recovery/deployment profile")
    else:
        require(cfg.get("actual_native_recovery_pck_file")==active and cfg.get("prior_pck_sha256")==LEGACY_SHA
                and cfg.get("private_actual_native_recovery_resume_opt_in") is True,
                "static config named active PCK or legacy lineage mismatch")

    # Manifest byte closure was verified by stage; check every static asset pin agrees
    # and that the file exists in both source and staged trees. Critical proof bytes
    # re-read independently below; the stage loop also hashes all copied asset bytes.
    for name,rec in cfg["assets"].items():
        require(plain_rel(name) and files.get("assets/"+name)==rec
                and (package/"assets"/name).is_file(),"static config asset pin mismatch: "+name)

    proofs={}
    def exact_proof(path,sha,field,schema,status,pack_rec,prior_rec,changed,unchanged):
        rec=pin("assets/"+path)
        require(rec==cfg["assets"].get(path) and rec["sha256"]==sha and cfg.get(field)==sha,"exact proof pin mismatch: "+path)
        q=strict_json((package/"assets"/path).read_text(encoding="utf-8"),"native proof")
        require(q.get("schema")==schema and q.get("status")==status and q.get("pack")==pack_rec
                and q.get("previous")==prior_rec and q.get("public") is False
                and q.get("web_browser_verified") is False and q.get("entry_count")==1761
                and q.get("source_rows")==1768 and q.get("unchanged_payloads")==unchanged
                and q.get("changed")==changed and q.get("uid_raw_exact") is True
                and q.get("all_notice_raw_exact") is True and q.get("all_generated_scene_raw_exact") is True,
                "exact native proof lineage mismatch: "+path)
        proofs[path]=rec
        return q
    if active!="index.pck":
        recovery_rec=pin(RECOVERY_FILE,expected(RECOVERY_SHA,RECOVERY_BYTES))
        exact_proof(RECOVERY_PROOF,RECOVERY_PROOF_SHA,"actual_native_recovery_pack_proof_sha256",
                    "vc-r30-local-qualified-native-recovery-pack/1","PASS_EXACT_CURRENT_PCK_TWO_GDC_ONLY_PRIVATE_RESEARCH",
                    recovery_rec,legacy,["frontier_v15_civic_crossroads_product_landscape_view.gdc","frontier_v21_crossroads_webgpu_bridge.gdc"],1759)
        if active==DEPLOYMENT_FILE:
            require(cfg.get("r30_recovery_pck_sha256")==RECOVERY_SHA,"static recovery lineage mismatch")
            q=exact_proof(DEPLOYMENT_PROOF,DEPLOYMENT_PROOF_SHA,"actual_native_deployment_pack_proof_sha256",
                          "vc-r32-local-qualified-native-occupancy-pack/1","PASS_ONE_GDC_ONLY_PRIVATE_RESEARCH",
                          pack,recovery_rec,["frontier_team_match.gdc"],1760)
            require(q.get("previous_pack_sha_exact") is True and q.get("source_changed")==1,
                    "exact R32 occupancy proof delta mismatch")
    return {"active":{"path":active,**pack},
            "legacy":{"path":"index.pck",**legacy},
            "wasm":{"path":"index.wasm",**wasm},
            "static_config":{"path":config_name,**config_record},
            "qualified_proofs":proofs,
            "static_asset_pin_count":len(cfg["assets"])}
