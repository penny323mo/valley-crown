// Candidate-only adapter. No implicit installation, storage access or migrations.
// Scope proof is compiled empty until a separately reviewed native and Web gate.
export const PROFILE = "vc-r48-parallel-save-six/1";
export const SOURCE = "f9c4ccabcd20c5571d875214eed13d8da89b03e0d1bc7abab790aee4e62b8392";
export const QUALIFICATION_SHA256 = "";
export const KEY = "valley-crown.realm.session.parallel-fronts-6p-private.v1";
const LOCK = "vc-r48-exclusive-parallel-slot-v1";
const MAX = 8 * 1024 * 1024;
const HEX = /^[0-9a-f]{64}$/;
const encoder = new TextEncoder();
const bytes = s => encoder.encode(s).byteLength;
const fail = error => ({ok:false,error});

// Dependency injection only for a detached unit fixture. Production supplies
// actual secure-context Web Locks, Storage and Web Crypto after the gate.
// Exclusive lock serializes cooperating copies of this unique route.
// No fallback to uncoordinated read-modify-write, and no removeItem/clear.
export function makeSlotEngine({storage,locks,digest}) {
  const readExact = async () => {
    const value = storage.getItem(KEY);
    if (value === null) return {ok:true,empty:true,sha:"",stored:""};
    if (typeof value !== "string" || !value || bytes(value) > MAX) return fail("slot_invalid_or_oversize");
    const sha = await digest(value);
    if (!HEX.test(sha)) return fail("slot_digest_unavailable");
    return {ok:true,empty:false,sha,stored:value};
  };
  return async (mode,expected,stored) => {
    if (!["read","commit"].includes(mode)) return fail("operation_denied");
    if (mode === "read" && (expected !== "" || stored !== "")) return fail("read_arguments");
    if (mode === "commit" && ((expected !== "" && !HEX.test(expected)) ||
        typeof stored !== "string" || !stored || bytes(stored)>MAX)) return fail("commit_arguments");
    let written=false;
    try {
      return await locks.request(LOCK,{mode:"exclusive",ifAvailable:true},async lock => {
        if (!lock) return fail("exclusive_lock_unavailable");
        const prior = await readExact();
        if (!prior.ok || mode === "read") return prior;
        if (prior.sha !== expected) return fail("slot_changed");
        const intended = await digest(stored);
        if (!HEX.test(intended)) return fail("slot_digest_unavailable");
        // Compare exact bytes again after asynchronous crypto, just before the
        // single atomic setItem. Same-origin non-cooperating scripts are not
        // trusted; they remain outside the Web Locks transaction guarantee.
        if (storage.getItem(KEY) !== (prior.empty ? null : prior.stored)) return fail("slot_changed");
        storage.setItem(KEY, stored); // browser atomic replacement or exception
        written=true;
        const after = storage.getItem(KEY);
        if (after !== stored) return fail("commit_outcome_unknown");
        return {ok:true,sha:intended,overwrote:!prior.empty};
      });
    } catch (_) {
      return fail(written ? "commit_outcome_unknown" : "slot_access_or_quota_denied");
    }
  };
}

export function installParallelSaveBridge(global,route) {
  if (route !== PROFILE || !HEX.test(QUALIFICATION_SHA256) ||
      !global.isSecureContext || !global.navigator?.locks?.request ||
      !global.crypto?.subtle?.digest || global.ValleyCrownParallelSaveR48) return false;
  let storage;
  try { storage=global.localStorage; } catch (_) { return false; }
  if (!storage) return false;
  const digest=async s=>Array.from(new Uint8Array(await global.crypto.subtle.digest("SHA-256",encoder.encode(s))), b=>b.toString(16).padStart(2,"0")).join("");
  const engine=makeSlotEngine({storage,locks:global.navigator.locks,digest});
  // JSON is returned through the Godot callable's argument, never evaluated.
  Object.defineProperty(global,"ValleyCrownParallelSaveR48",{configurable:false,writable:false,value:Object.freeze({
    profile:PROFILE,source:SOURCE,qualification:QUALIFICATION_SHA256,
    request(mode,expected,stored,callback) {
      if (typeof callback !== "function") return false;
      engine(mode,expected,stored).then(r=>callback(JSON.stringify(r)),()=>callback(JSON.stringify(fail("bridge_failed"))));
      return true;
    }
  })});
  return true;
}
