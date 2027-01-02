import json
from pathlib import Path
import unittest

from results import check, summarize


class AndroidTiming(unittest.TestCase):
    def setUp(self):
        self.rows = [json.loads(s) for s in Path(__file__).with_name("api35.jsonl").read_text().splitlines()]

    def test_receipt(self):
        check(summarize(self.rows))

    def test_missing_frame_and_pair(self):
        with self.assertRaises(ValueError):
            summarize(self.rows[:-1])
        self.rows[-1]["attached"]["present_ns"].pop()
        with self.assertRaises(ValueError):
            summarize(self.rows)

    def test_reject_drift(self):
        for metric, delta in (("first_p95_ms", 21), ("dispatch_p95_ns", 10001), ("missed", 1)):
            report = summarize(self.rows)
            report[metric]["attached"] = report[metric]["bare"] + delta
            with self.assertRaises(RuntimeError):
                check(report)


if __name__ == "__main__":
    unittest.main()
