# Real paid touch harness (not browser executed)
Run once against a disposable exact package on cloud, and preserve the output:
```sh
python /tmp/vc-agent-touch-build/paid_touch_test.py /tmp/vc-compat-castle-r2/package /tmp/vc-paid-barracks-evidence --kind barracks
```
Use `--entry <candidate-html> --kind housing` to test a new paid-house arm,
or `--resource` to route one resource tap (native actor snapshot does not expose
target identity, so this proves native input routing only, not gathering the
specified target; the default ground tap additionally observes displacement).
Selects an actual worker from currently displayed/native matching pose and
unobstructed canvas coordinates, navigates visible native commands, checks
legal read-only barracks preview with bounded candidate search, confirms via
second same-cell trusted tap, verifies native new site exact wood bank debit
and completion. It errs conservatively if auto gather changes bank; it does
not synthesize state, bypass input restrictions, assume payment or retry a
failed build. Browser tests intentionally not executed. Python compiled.
