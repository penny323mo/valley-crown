"""One fixed, reviewed Realm source and paired independent terminal evidence."""
import io
import json
import re
import stat
import struct
import zipfile

SOURCE = "e4ed75e8ada48df3ea857d5143f76cb11951d5a4"
PRODUCTION_RUN = 50654740113
PRODUCTION_ID = 17378141271
PRODUCTION_SHA = "1af36879e543ab4411b55c6a65e6307308cd5955082864cee7bb6ff3862b1e74"
SMOKE_SHA = "89d2eb5f1d43c7d4bb78b9f8e0dff3ad525eb6984dcb335f32e262b62e6c7dea"
TERMINAL_RUN = 50662635421
TERMINAL_HEAD = "f329aa66ac346c5f3668292355eb923ede31326c"
TERMINAL_ID = 17380893354
TERMINAL_SHA = "d1759277c8c77e369d42f0a3b92c3a817dd4d87de584c392b91e7a3c57f6a0a8"
TERMINAL_MEMBERS = {
    "realm-clean-terminal-receipt.json": "656223499b3762e7d48a126c17bcce35a904e252628019aa6b5ea05c94253658",
    "realm-clean-terminal-result.png": "9c6471feaf29ec23e08f493a51d3cba70a44eac32338eac469d148c8e72edb05",
    "realm-clean-terminal-rematch.png": "8a451b2da055d7387540acab5d885c00bef92c8143fc30aff101b6a0972c5af2",
}
PROOF_PREFIX = "proof/realm-frozen/"
CRITICAL_NAMES = {"index.html", "index.js", "index.pck", "index.wasm"}

def terminal_pin():
    return {"workflow_run_id": TERMINAL_RUN, "runner_commit": TERMINAL_HEAD,
            "artifact_id": TERMINAL_ID, "artifact_sha256": TERMINAL_SHA,
            "members_sha256": dict(TERMINAL_MEMBERS)}

def verify_identity(pin, require):
    require(pin["source_commit"] == SOURCE and pin["workflow_run_id"] == PRODUCTION_RUN
            and pin["source_artifact_id"] == PRODUCTION_ID and pin["source_artifact_sha256"] == PRODUCTION_SHA
            and pin["smoke_sha256"] == SMOKE_SHA and pin["terminal_evidence"] == terminal_pin(),
            "Unknown frozen Realm source or terminal provenance")

def verify_terminal(read, p, require, sha, parse):
    members = {}
    for name, expected in TERMINAL_MEMBERS.items():
        data = read(PROOF_PREFIX + name)
        require(0 < len(data) <= (64_000 if name.endswith(".json") else 2_000_000)
                and sha(data) == expected, "Frozen Realm terminal proof altered: " + name)
        if name.endswith(".png"):
            require(data[:16] == b"\x89PNG\r\n\x1a\n\x00\x00\x00\x0dIHDR"
                    and struct.unpack(">II", data[16:24]) == (844, 390), "Wrong terminal screenshot dimensions")
        members[name] = data
    r = parse(members["realm-clean-terminal-receipt.json"])
    require(r["sourceCommit"] == SOURCE and r["archiveSHA256"] == PRODUCTION_SHA
            and r["servedSha256"] == {n:p["files_sha256"][n] for n in CRITICAL_NAMES}
            and r["viewport"] == [844,390] and r["idbOpens"] == 0,
            "Terminal test is not of these exact clean Realm bytes")
    require(r["scope"] == "unchanged clean 2-player Realm ZIP bytes, SwiftShader, no test observer, no iPhone/public claim"
            and r["terminal"].startswith("natural canvas result;")
            and r["restart"] == "real tap on first result button, same opening visible without reload",
            "Frozen Realm browser terminal/rematch did not pass")
    result, rematch = r["canvas"]["result"], r["canvas"]["rematch"]
    require(result == {"top":352,"bottom":352,"body":1,"leftButton":1,"rightButton":1}
            and rematch["openingSceneDiff"] <= .02 and rematch["openingDockDiff"] == 0
            and rematch["resetBankDiff"] == 0 and rematch["resetMapDiff"] <= .02,
            "Frozen Realm result/reset canvas validation failed")

def curate(raw, terminal, preview):
    """Return exact deterministic ZIP + pin without downloading or publishing anything."""
    require, sha = preview.require, preview.sha
    require(len(raw) <= preview.LIMIT_ZIP and sha(raw) == PRODUCTION_SHA
            and len(terminal) <= 12_000_000 and sha(terminal) == TERMINAL_SHA,
            "Upstream raw artifact byte/hash mismatch")
    production_names = {"production/" + n for n in preview.FILES}
    def members(z, desired, limit):
        rows = z.infolist()
        require(len(rows) == len({r.filename for r in rows}) and sum(r.file_size for r in rows) <= limit,
                "Unsafe or duplicate source artifact")
        require({r.filename for r in rows} >= desired, "Selected upstream member missing")
        for r in rows:
            if r.filename not in desired:
                continue
            require(not r.is_dir() and stat.S_IFMT(r.external_attr >> 16) in (0,stat.S_IFREG)
                    and r.orig_filename == r.filename and not (r.flag_bits & 1),
                    "Unsafe selected upstream member")
        return {name:z.read(name) for name in desired}
    with zipfile.ZipFile(io.BytesIO(raw)) as zip_raw, zipfile.ZipFile(io.BytesIO(terminal)) as zip_term:
        chosen = members(zip_raw, production_names | {preview.RECEIPT}, preview.LIMIT_UNPACK)
        proof = members(zip_term, set(TERMINAL_MEMBERS), 18_000_000)
        chosen.update({PROOF_PREFIX + n:data for n,data in proof.items()})
    pin = {"kind":"realm-frozen", "source_commit":SOURCE, "workflow_run_id":PRODUCTION_RUN,
           "source_artifact_id":PRODUCTION_ID, "source_artifact_sha256":PRODUCTION_SHA,
           "archive_url":preview.release_url(SOURCE), "archive_sha256":"",
           "smoke_sha256":SMOKE_SHA, "files_sha256":{n:sha(chosen["production/"+n]) for n in sorted(preview.FILES)},
           "terminal_evidence":terminal_pin()}
    smoke = preview.verify_smoke(chosen[preview.RECEIPT],pin)
    preview.verify_index(chosen["production/index.html"])
    verify_terminal(chosen.__getitem__, pin, preview.require, preview.sha, preview.json_unique)
    require(all(len(chosen["production/"+n]) == smoke["productionFiles"][n]["bytes"] for n in preview.FILES),
            "Exact clean Realm upstream sizes mismatch")
    buf = io.BytesIO()
    # STORE has no zlib-version dependence and fits the existing cap.
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_STORED) as out:
        for n in sorted(chosen):
            item = zipfile.ZipInfo(n, date_time=(1980,1,1,0,0,0))
            item.create_system = 3
            item.external_attr = (stat.S_IFREG | 0o644) << 16
            out.writestr(item,chosen[n])
    data = buf.getvalue()
    require(len(data) <= preview.LIMIT_ZIP, "Curated frozen Realm archive exceeds publisher cap")
    pin["archive_sha256"] = sha(data)
    return data,pin
