import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from gate import verdict
from capture import collect, profile, timing
from report import InvalidTrace, percentile, report


def control():
    return [json.loads(line) for line in Path(__file__).with_name("control.jsonl").read_text().splitlines()]


class TraceTests(unittest.TestCase):
    def test_pairing(self):
        self.assertEqual(percentile(list(range(30, 0, -1))), 29)
        values = report(control())
        self.assertEqual(values["attached_median_ns"], 280_000_000)
        self.assertEqual(values["added_p95_ns"], 80_000_000)
        self.assertEqual(values["increase_p95_percent"], 40)
        self.assertTrue(values["within_budget"])

    def test_published_gates(self):
        for scale in ("small", "growth"):
            for command, bare, delta in (("check", 200_000_000, 110_000_000),
                                         ("build", 1_000_000_000, 110_000_000),
                                         ("test", 3_000_000_000, 1),
                                         ("reload", 3_000_000_000, 1)):
                with self.subTest(scale=scale, command=command):
                    trace = f"{scale}-{command}.jsonl"
                    rows = control()
                    for row in rows:
                        row.update(workload=scale, command=command, executed=1, cached=0,
                                   passed=1, skipped=0, refused=0, elapsed_ns=bare)
                    self.assertTrue(verdict(rows, trace)["within_budget"])
                    for row in rows:
                        if row["lane"] == "attached":
                            row["elapsed_ns"] += delta
                    failure = verdict(rows, trace)
                    self.assertFalse(failure["within_budget"])
                    self.assertEqual(failure["trace"], trace)
                    self.assertEqual(failure["added_p95_ns"], delta)

    def test_limits(self):
        rows = control()
        rows[1]["elapsed_ns"] = 300_000_001
        self.assertFalse(report(rows)["within_budget"])
        for row in rows:
            row["command"] = "build"
        rows[1]["elapsed_ns"] = 220_000_000
        self.assertTrue(report(rows)["within_budget"])
        rows[1]["elapsed_ns"] += 1
        self.assertFalse(report(rows)["within_budget"])
        rows[1]["elapsed_ns"] = 190_000_000
        rows[2]["elapsed_ns"] = 270_000_000
        self.assertEqual(report(rows)["increase_p95_percent"], -5)
        for row in rows:
            row["command"] = "reload"
        rows[1]["elapsed_ns"] = 3_000_000_001
        self.assertFalse(report(rows)["within_budget"])

    def test_invalid(self):
        for field, value, code in [
            ("elapsed_ns", 0, "GB749"), ("elapsed_ns", -1, "GB748"),
            ("profile", True, "GB746"), ("phase", "cold", "GB746"),
            ("lane", "attached", "GB745"), ("revision", "X", "GB751"),
            ("compiler", "other", "GB744"), ("exit", 1, "GB747"),
            ("flags", ["unexpected-output-rewrite"], "GB747")
        ]:
            with self.subTest(field=field), self.assertRaisesRegex(InvalidTrace, code):
                rows = control()
                rows[0][field] = value
                report(rows)
        with self.assertRaisesRegex(InvalidTrace, "GB741"):
            report(control()[:2])

    def test_target_policy(self):
        for target in ("linux", "macos", "windows", "ios", "android", "web"):
            rows = control()
            for row in rows:
                row["target"] = target
            if target in ("ios", "android", "web"):
                with self.assertRaisesRegex(InvalidTrace, "GB743"):
                    report(rows)
            else:
                self.assertTrue(report(rows)["within_budget"])

    def test_observe_output_and_cache(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "result"
            path.write_text("old")
            options = dict(cwd=tmp, env=dict(os.environ))
            row = timing("build", [sys.executable, "-c", "open('result','w').write('new')"],
                         output=path, expect_unchanged=True, **options)
            self.assertIn("unexpected-output-rewrite", row["flags"])
            self.assertNotEqual(row["before"]["sha256"], row["after"]["sha256"])
            row = timing("test", [sys.executable, "-c",
                         "print('skipped=1 refused=0 passed=1 executed=0 cached=1')"], **options)
            self.assertIn("cached-verdict", row["flags"])
            self.assertIn("skipped-or-refused", row["flags"])
            with self.assertRaisesRegex(InvalidTrace, "GB746"):
                timing("check", ["blood", "check", "--self-profile-json"], **options)

    def test_timeout_is_visible(self):
        with patch("capture.subprocess.run", side_effect=subprocess.TimeoutExpired(["blood"], 180)):
            row = timing("check", ["blood", "check"], cwd=".", env={})
            self.assertIsNone(row["exit"])
            self.assertEqual(row["flags"], ["timed-out"])

    def test_profile_separation(self):
        with patch("capture.subprocess.run") as run:
            run.return_value.stderr = '{"profile":1,"stages":[{"stage":"link","exclusive_ns":2}]}'
            row = profile(["blood", "build"], cwd=".", env={}, expect_link=False)
            self.assertNotIn("elapsed_ns", row)
            self.assertEqual(row["flags"], ["unexpected-link-stage"])

    def test_cached_or_skipped_is_not_a_pass(self):
        rows = control()
        for row in rows:
            row.update(command="test", executed=1, cached=0, passed=1, skipped=0, refused=0)
        self.assertTrue(report(rows)["within_budget"])
        for key in ("skipped", "cached", "refused"):
            with self.subTest(key=key), self.assertRaisesRegex(InvalidTrace, "GB750"):
                report([{**rows[0], key: 1}, *rows[1:]])

    def test_serial_layout(self):
        stream = io.StringIO()

        def prepare(lane, revision):
            return dict(command="check", argv=[sys.executable, "-c", "pass"],
                        cwd=".", env=dict(os.environ))

        collect(stream, "macos", "synthetic", "control", ["B", "A"], prepare)
        rows = [json.loads(line) for line in stream.getvalue().splitlines()]
        self.assertEqual([r["lane"] for r in rows], ["bare", "attached", "attached", "bare"])
        self.assertEqual(report(rows)["pairs"], 2)


if __name__ == "__main__":
    unittest.main()
