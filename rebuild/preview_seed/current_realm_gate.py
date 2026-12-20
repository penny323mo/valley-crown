"""Accept only complete fresh three-way Realm proof before ordinary curation."""
import io
import stat
import zipfile

from preview import LIMIT_UNPACK, LIMIT_ZIP, FILES, RECEIPT, CRITICAL, require, sha, json_unique

EVIDENCE = "realm-current-release-evidence.json"
CLEAN = "realm-current-clean-footprint-receipt.json"
LEDGER = "frontier-footprint-proof.json"
TERMINAL = "realm-clean-terminal-receipt.json"
ACTION = ["first built", "2.30m refused", "2.85m built"]

def verify_current_realm(raw, head, digest):
    require(0 < len(raw) <= LIMIT_ZIP and sha(raw) == digest, "Realm raw candidate mismatch")
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        index = {i.filename: i for i in z.infolist()}
        require(len(index) == len(z.infolist()) and sum(i.file_size for i in index.values()) <= LIMIT_UNPACK,
                "Realm raw candidate has duplicates or excessive expansion")
        def exact_member(name, bound):
            i = index.get(name)
            require(i is not None and not i.is_dir() and 0 < i.file_size <= bound and i.orig_filename == name
                    and stat.S_IFMT(i.external_attr >> 16) in (0, stat.S_IFREG) and not i.flag_bits & 1,
                    "Missing or invalid Realm evidence: "+name)
            return z.read(i)
        data = {n: exact_member(n, 64_000) for n in (RECEIPT,EVIDENCE,CLEAN,LEDGER,TERMINAL)}
        smoke,evidence,clean,ledger,terminal = [json_unique(data[n]) for n in data]
        inventory = smoke["productionFiles"]
        require(all(x.get("sourceCommit") == head for x in (smoke,evidence,clean,ledger,terminal))
                and smoke["observer"] is False and smoke["legacySaveCanary"] == "unchanged; no database opened"
                and set(inventory) == FILES and evidence["cleanProductionFiles"] == inventory,
                "Realm clean/diagnostic/terminal identity or inventory differs")
        for key,n in (("cleanFootprintReceipt",CLEAN),("diagnosticLedgerReceipt",LEDGER),("cleanTerminalReceipt",TERMINAL)):
            require(evidence[key] == sha(data[n]), "Realm current proof hash differs")
        served={n:inventory[n]["sha256"] for n in CRITICAL}
        require(clean["servedSha256"] == terminal["servedSha256"] == smoke["servedSha256"] == served
                and clean["viewport"] == terminal["viewport"] == [844,390] and clean["idbOpens"] == terminal["idbOpens"] == 0,
                "Realm observer-free served build does not match footprint and terminal")
        require(clean["realObservedActions"] == ACTION and ledger["debits"] == [70,0,70] and ledger["ownedBarracks"] == 2,
                "Realm did not demonstrate the real placement/refusal/build sequence")
        funded=clean.get("readiness", {})
        delta=funded.get("matchedCleanGlyphDelta")
        require(type(funded.get("diagnosticMinimumWood")) is int and funded["diagnosticMinimumWood"]>=70
                and type(delta) in (int,float) and 0<=delta<.09,
                "Realm did not verify naturally funded visible wood before the second build")
        result=terminal["canvas"]["result"]
        reset=terminal["canvas"]["rematch"]
        require(terminal["terminal"].startswith("natural canvas result;")
                and terminal["restart"] == "real tap on first result button, same opening visible without reload"
                and result["top"]>240 and result["bottom"]>240 and all(result[n]>.88 for n in ("body","leftButton","rightButton"))
                and reset["openingSceneDiff"]<.24 and reset["openingDockDiff"]<.26
                and reset["resetBankDiff"]<.035 and reset["resetMapDiff"]<.25,
                "Realm did not show a natural terminal and clean reset")
        for name,key in (("first-built","first"),("near-refused","refusal"),("wider-built","wider")):
            frame=exact_member("realm-clean-footprint-"+name+".png", 2_000_000)
            require(frame[:24]==b"\x89PNG\r\n\x1a\n\x00\x00\x00\x0dIHDR\x00\x00\x03\x4c\x00\x00\x01\x86"
                    and sha(frame)==clean["frames"][key], "Realm proof frame altered")
        for name in ("result","rematch","rematch-repeat"):
            frame=exact_member("realm-clean-terminal-"+name+".png", 2_000_000)
            require(frame[:24]==b"\x89PNG\r\n\x1a\n\x00\x00\x00\x0dIHDR\x00\x00\x03\x4c\x00\x00\x01\x86",
                    "Realm terminal frame dimensions or type differ")
