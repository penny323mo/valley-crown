# Cloud-direct development after the December 26–27 CI incident

Default operating mode: develop and verify in a cloud checkout, then push one
coherent, locally verified change to Main. No local owner computer, trial
deployment, marker activation, or per-experiment Action is needed. Preserve
existing historical workflows, branches, deployment records and production
configuration. No force push.

Before writing Main:
1. Read the live Main SHA; fetch that exact SHA and inspect the actual diff.
2. Run local unit/engine/browser tests appropriate to the changed game or tool.
3. Run `python tools/ci/direct_push_preflight.py --base <full-main-sha> --paths <every changed path>`
   (PyYAML required). It enumerates push-path matches from the exact base.
   Refuse any unknown workflow, workflow edit, activation marker or triggered
   expensive job. The optional `--allow-cheap-source-check` admits only the
   exact pinned source-consistency workflow, and is not a game runtime test.
4. Push the reviewed set once; read the new Main SHA back and inspect Actions
   for unexpected runs. Do not dispatch, rerun, or create more marker workflows.
   On a failed check, stop the same error rather than queue another variant.
5. Report the commit, actual validation, and deployment status honestly.

The guard is intentionally not a remote security boundary. An old workflow can
still be manually rerun against its original revision by someone with Actions
permissions. This document does not authorize production deploys or config
changes. If a rare expensive CI run is later separately authorized, enforce
admission at its expensive job entry, atomic slot reservation, one retry only
for a corrected cause, and a distinct pipeline from publishing. Never treat
concurrency alone as a rate cap.
