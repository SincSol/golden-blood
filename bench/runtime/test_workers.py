import unittest

from workers import violations


class Checks(unittest.TestCase):
    def setUp(self):
        self.sizes = dict(bare=1, burst=2_000_001)
        self.base = dict(threads=1, running=0, rss=2_000_000, switches=5, cpu_units=42)
        self.before = dict(bare=self.base, burst=self.base)
        self.start = dict(bare=self.base, burst=dict(self.base, rss=7_000_000))

    def test_limits(self):
        self.assertEqual(violations(self.before, self.start, self.start, self.sizes), [])
        self.sizes["burst"] += 1
        self.assertEqual(violations(self.before, self.start, self.start, self.sizes), ["stripped size"])

    def test_one_unit_regressions(self):
        for field, reason in (("running", "retained or active workers"),
                              ("threads", "retained or active workers"),
                              ("switches", "switches"), ("cpu_units", "cpu_units"), ("rss", "RSS")):
            burst = self.start["burst"].copy()
            burst[field] += 1
            errors = violations(self.before, self.start, dict(self.start, burst=burst), self.sizes)
            self.assertIn(reason, errors)
            if field == "rss":
                self.assertIn("RSS growth", errors)


if __name__ == "__main__":
    unittest.main()
