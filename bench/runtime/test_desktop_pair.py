import unittest

from desktop_pair import check, compare


class Budget(unittest.TestCase):
    def setUp(self):
        self.pairs = [{key: dict(first_ns=first, frame_ns=[16_666_667] * 12, dispatch_ns=[10_000] * 12)
                       for key, first in (("bare", 123), ("attached", 20_000_123))} for _ in range(20)]

    def test_thresholds_and_nearest_rank(self):
        self.pairs[0]["attached"]["first_ns"] += 1
        check(compare(self.pairs))
        self.pairs[1]["attached"]["first_ns"] += 1
        with self.assertRaises(RuntimeError):
            check(compare(self.pairs))

    def test_late_frame(self):
        self.pairs[4]["attached"]["frame_ns"][10] += 1
        with self.assertRaises(RuntimeError):
            check(compare(self.pairs))

    def test_slow_completion(self):
        for row in self.pairs:
            row["attached"]["dispatch_ns"][0] += 1
        with self.assertRaises(RuntimeError):
            check(compare(self.pairs))

    def test_missing(self):
        with self.assertRaises(ValueError):
            compare(self.pairs[:-1])
        self.pairs[0]["attached"]["dispatch_ns"].pop()
        with self.assertRaises(ValueError):
            compare(self.pairs)


if __name__ == "__main__":
    unittest.main()
