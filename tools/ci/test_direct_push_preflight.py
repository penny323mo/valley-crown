import pathlib
import subprocess
import unittest

from direct_push_preflight import assess, path_matches

ROOT = pathlib.Path(__file__).resolve().parents[2]
BASE = subprocess.check_output(["git", "-C", str(ROOT), "rev-parse", "HEAD"], text=True).strip()


class DirectPushPreflightTest(unittest.TestCase):
    def test_literal_glob(self):
        self.assertTrue(path_matches("game/a/b.gd", "game/**"))
        self.assertFalse(path_matches("game-other/a.gd", "game/**"))
        self.assertTrue(path_matches("rebuild/frontier_team_view.gd", "rebuild/frontier_team*"))
        self.assertFalse(path_matches("rebuild/frontier_team/a.gd", "rebuild/frontier_team*"))
        self.assertTrue(path_matches("rebuild/web_qa/old-team.cjs", "rebuild/web_qa/*team*"))
        with self.assertRaises(ValueError):
            path_matches("a", "**/a")

    def test_safe_direct_paths(self):
        r = assess(ROOT, BASE, ["tools/ci/direct_push_preflight.py", "tools/ci/test_direct_push_preflight.py", "docs/DIRECT_CLOUD_DEVELOPMENT.md"])
        self.assertTrue(r["pass"], r)
        self.assertEqual(r["matches"], [])

    def test_activation_and_workflow_edit_rejected(self):
        r = assess(ROOT, BASE, [".github/vc-artifact/civic-crossroads-current-862-coherent-native-art-live-opening-private/approved.json", ".github/workflows/pages.yml"])
        self.assertFalse(r["pass"])
        self.assertTrue(any("activation marker" in s for s in r["reasons"]))
        self.assertTrue(any("workflow edits" in s for s in r["reasons"]))
        self.assertTrue(any("862-coherent-native" in x["workflow"] for x in r["matches"]))

    def test_source_check_is_opt_in(self):
        normal = assess(ROOT, BASE, ["game/not-a-production-file.gd"])
        self.assertFalse(normal["pass"])
        approved = assess(ROOT, BASE, ["game/not-a-production-file.gd"], allow_cheap=True)
        # Any other current workflow matching this path must still be blocked.
        self.assertTrue(any(x["classification"] == "cheap-source-only" for x in approved["matches"]))
        self.assertEqual(approved["pass"], all(x["classification"] == "cheap-source-only" for x in approved["matches"]))


if __name__ == "__main__":
    unittest.main()
