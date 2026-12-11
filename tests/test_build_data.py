"""Tests for the pure helpers in scripts/build_data.py (no network)."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import build_data as b  # noqa: E402


class Helpers(unittest.TestCase):
    def test_lang_split_drops_tiny_and_sorts(self):
        out = b.lang_split({"Python": 900, "Shell": 2, "Rust": 98})
        self.assertEqual([l["name"] for l in out], ["Python", "Rust"])
        self.assertEqual(out[0]["pct"], 90.0)

    def test_pipeline_found_from_arrow_line(self):
        md = "intro\n\nanalyze → write_docs → run → publish\n"
        self.assertEqual(b.find_pipeline(md), ["analyze", "write_docs", "run", "publish"])

    def test_pipeline_ignores_short_chains(self):
        self.assertEqual(b.find_pipeline("a → b"), [])

    def test_deps_from_requirements_and_package_json(self):
        deps = b.deps_from_manifests({
            "requirements.txt": "torch>=2.0\nopencv-python==4.9  # cv\n-e .\n",
            "package.json": '{"dependencies": {"react": "^18"}}',
        })
        self.assertEqual(deps, ["torch", "opencv-python", "react"])

    def test_pretty_names(self):
        self.assertEqual(b.pretty("cuda-signal-processing"), "Cuda Signal Processing")
        self.assertEqual(b.pretty("StealthLedger-v1"), "StealthLedger")


class TruthGuard(unittest.TestCase):
    def test_keeps_supported_numbers_only(self):
        info = {"metrics": [{"label": "acc", "value": "91.2%"}, {"label": "fake", "value": "99.9%"}],
                "specs": [{"label": "files", "value": "5,000,000 samples", "source": "readme"}]}
        out = b.drop_unsupported_numbers(info, "accuracy 91.2% on 5000000 samples")
        self.assertEqual([m["value"] for m in out["metrics"]], ["91.2%"])
        self.assertEqual(len(out["specs"]), 1)

    def test_text_without_numbers_is_kept(self):
        out = b.drop_unsupported_numbers({"metrics": [], "specs": [{"label": "Runs on", "value": "CPU only"}]}, "")
        self.assertEqual(len(out["specs"]), 1)


class Aether(unittest.TestCase):
    def test_missing_stages(self):
        md = "\n".join(f"## {h}" for h in b.AETHER_HEADINGS[:14])
        self.assertEqual(b.missing_stages(md), [b.AETHER_HEADINGS[14]])

    def test_mapper_doc_has_all_15_stages(self):
        det = {"readme": "# X\n\nAn overview paragraph that is long enough to count as an introduction here.\n\n## Limitations\nNone yet.",
               "paths": ["src/a.py"], "commit_count": 3, "languages": {"Python": 10}, "manifests": {}}
        md = b.mapper_doc({"name": "x"}, det, "t", [], [], b.lang_split(det["languages"]), [])
        self.assertEqual(b.missing_stages(md), [])


class Prompts(unittest.TestCase):
    def test_split_prompt_separates_card_and_doc(self):
        text = (Path(__file__).resolve().parent.parent / "scripts" / "prompts" / "project_spec.md").read_text()
        spec, doc = b.split_prompt(text)
        self.assertIn("Hard rules on truth", spec)
        self.assertNotIn("## 07 · Diagram", spec)
        self.assertIn("## 07 · Diagram", doc)
        self.assertNotIn('"aether_markdown"', spec)

class GitHubRetry(unittest.TestCase):
    def _fake(self, outcomes):
        import io
        import urllib.error
        from unittest import mock

        calls = []

        class Resp(io.BytesIO):
            headers = {}

            def __enter__(self):
                return self

            def __exit__(self, *a):
                return False

        def urlopen(req, timeout=None):
            calls.append(req.full_url)
            o = outcomes.pop(0)
            if isinstance(o, int):
                raise urllib.error.HTTPError(req.full_url, o, "err", {}, None)
            return Resp(o)

        return calls, mock.patch.object(b.urllib.request, "urlopen", urlopen)

    def setUp(self):
        from unittest import mock
        self.sleep = mock.patch.object(b.time, "sleep", lambda s: None)
        self.sleep.start()

    def tearDown(self):
        self.sleep.stop()

    def test_retries_502_then_succeeds(self):
        calls, p = self._fake([502, 503, b'{"ok": 1}'])
        with p:
            data, _ = b.GitHub("x")._req("/thing")
        self.assertEqual(data, {"ok": 1})
        self.assertEqual(len(calls), 3)

    def test_gives_up_after_retries(self):
        import urllib.error
        calls, p = self._fake([502] * 4)
        with p, self.assertRaises(urllib.error.HTTPError):
            b.GitHub("x")._req("/thing")
        self.assertEqual(len(calls), 4)

    def test_404_is_not_retried(self):
        calls, p = self._fake([404])
        with p:
            self.assertEqual(b.GitHub("x")._req("/thing"), (None, {}))
        self.assertEqual(len(calls), 1)

    def test_403_is_not_retried(self):
        import urllib.error
        calls, p = self._fake([403])
        with p, self.assertRaises(urllib.error.HTTPError):
            b.GitHub("x")._req("/thing")
        self.assertEqual(len(calls), 1)


if __name__ == "__main__":
    unittest.main()

