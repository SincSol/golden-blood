import contextlib
import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import timing


class Submissions(unittest.TestCase):
    def setUp(self):
        self.row = dict(first_ns=70_000_000, frame_ns=[16_000_000] * 12,
                        dispatch_ns=[1000] * 12)

    def test_reject_bad_turns(self):
        timing.validate(self.row)
        for change in (dict(first_ns=0), dict(frame_ns=[1]), dict(dispatch_ns=[]),
                       dict(dispatch_ns=[17_000_000] * 12)):
            with self.assertRaises(ValueError):
                timing.validate(dict(self.row, **change))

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
                timing.validate(pair[lane])
        summary = timing.desktop_pair.compare(record["pairs"])
        self.assertEqual(record["summary"], summary)
        self.assertEqual(summary["dispatch_p95_ns"], 63_250)
        self.assertEqual(summary["added_late"], 2)
        for field in ("dispatch_p95_ns", "added_late"):
            with self.assertRaises(RuntimeError):
                timing.desktop_pair.check(dict(summary, **{field: 0}))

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
