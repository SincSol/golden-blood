import contextlib
import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import timing


class Submissions(unittest.TestCase):
    def setUp(self):
        self.row = dict(connect_ns=1, opened_ns=2, visible_ns=3, activating_ns=4, active_ns=5,
                        first_ns=70_000_000, frame_ns=[16_000_000] * 12,
                        dispatch_ns=[1000] * 12, callback_ns=[30_000] * 12)

    def test_reject_bad_turns(self):
        timing.validate(self.row)
        for change in (dict(first_ns=0), dict(frame_ns=[1]), dict(dispatch_ns=[]),
                       dict(dispatch_ns=[17_000_000] * 12), dict(callback_ns=[999] * 12),
                       dict(callback_ns=[])):
            with self.assertRaises(ValueError):
                timing.validate(dict(self.row, **change))

    def test_connect_through_foreground(self):
        row = dict(self.row, connect_ns=10, opened_ns=15, visible_ns=20, activating_ns=25, active_ns=30)
        timing.startup(row)
        for change in (dict(connect_ns=None), dict(opened_ns=21), dict(activating_ns=31), dict(visible_ns=9), dict(active_ns=70_000_001)):
            with self.assertRaises(ValueError):
                timing.startup(dict(row, **change))

    def test_nested_clocks_still_reject_startup_and_pacing(self):
        path = Path(__file__).resolve().parents[2] / "results/ios/scoped.json"
        record = timing.json.loads(path.read_text())
        summary = timing.compare(record["pairs"])
        self.assertEqual(record["summary"], summary)
        self.assertEqual((summary["added_ns"], summary["added_late"]), (1_140_639_708, 11))
        for field in ("added_ns", "added_late"):
            with self.assertRaises(RuntimeError):
                timing.check(dict(summary, **{field: 0}))

    def test_measure_each_launch_before_selecting_p95(self):
        pairs = [dict(bare=self.row, attached=dict(self.row, activating_ns=100-i, active_ns=101))
                 for i in range(20)]
        report = timing.stage_report(pairs)
        self.assertEqual(report["bare"], dict(owner=1, observe=1))
        self.assertEqual(report["attached"], dict(owner=1, observe=19))
        with self.assertRaises(ValueError):
            timing.stage_report(pairs[1:])

    def test_snapshot_excesses_are_independent(self):
        path = Path(__file__).resolve().parents[2] / "results/ios/snapshot.json"
        record = timing.json.loads(path.read_text())
        result = timing.compare(record["pairs"])
        self.assertEqual(record["summary"], result)
        self.assertEqual(result["dispatch_p95_ns"], 1209)
        bad = dict(added_ns=224_879_666, added_late=1, added_callback_ns=14_251)
        for key, value in bad.items():
            self.assertEqual(result[key], value)
            with self.assertRaises(RuntimeError):
                timing.check(dict(result, **{k: 0 for k in bad if k != key}))

    def test_inner_and_outer_limits_are_independent(self):
        pair = dict(bare=self.row, attached=dict(self.row, dispatch_ns=[10_000] * 12,
                                                callback_ns=[40_000] * 12))
        timing.check(timing.compare([pair] * 20))
        for change in (dict(dispatch_ns=[10_001] * 12), dict(callback_ns=[40_001] * 12)):
            result = timing.compare([dict(pair, attached=dict(pair["attached"], **change))] * 20)
            with self.assertRaises(RuntimeError):
                timing.check(result)

    def test_discard_warmup_then_alternate(self):
        lanes = []

        def sample(device, lane, path):
            lanes.append(lane)
            if len(lanes) <= 2:
                return None
            return self.row

        with patch.object(timing, "sim", return_value="sandbox"), patch.object(timing, "sample", sample), \
                contextlib.redirect_stdout(io.StringIO()):
            timing.measure("test", {"bare": "a", "attached": "b"})
        self.assertEqual(lanes, ["attached", "bare"] + ["bare", "attached", "attached", "bare"] * 10)

    def test_uncached_dispatch_failure(self):
        path = Path(__file__).resolve().parents[2] / "results/ios/uncached.json"
        record = timing.json.loads(path.read_text())
        for pair in record["pairs"]:
            for lane in ("bare", "attached"):
                # These older rows only have the end-to-end clock.
                row = pair[lane]
                self.assertEqual(len(row["frame_ns"]), 12)
                self.assertEqual(len(row["dispatch_ns"]), 12)
                self.assertTrue(all(0 < n <= t for n, t in zip(row["dispatch_ns"], row["frame_ns"])))
        summary = timing.desktop_pair.compare(record["pairs"])
        self.assertEqual(record["summary"], summary)
        self.assertEqual(summary["dispatch_p95_ns"], 63_250)
        self.assertEqual(summary["added_late"], 2)
        for field in ("dispatch_p95_ns", "added_late"):
            with self.assertRaises(RuntimeError):
                timing.desktop_pair.check(dict(summary, **{field: 0}))

    def test_cached_callback_failure(self):
        path = Path(__file__).resolve().parents[2] / "results/ios/cached.json"
        record = timing.json.loads(path.read_text())
        summary = timing.desktop_pair.compare(record["pairs"])
        self.assertEqual(record["summary"], summary)
        self.assertEqual(summary["dispatch_p95_ns"], 47_542)
        with self.assertRaises(RuntimeError):
            timing.desktop_pair.check(summary)
        # No historical sample can supply the nested measurements.
        with self.assertRaises(ValueError):
            timing.compare(record["pairs"])

    def test_old_launch_cannot_pass(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(timing, "sim") as sim, \
                patch.object(timing.time, "sleep"):
            out = Path(folder) / "turns.json"
            out.write_text(timing.json.dumps(self.row))
            with self.assertRaisesRegex(RuntimeError, "No completed counter"):
                timing.sample("test", "bare", out)
            self.assertFalse(out.exists())
            sim.assert_called_with("terminate", "test", timing.APP + ".bare")


if __name__ == "__main__":
    unittest.main()
