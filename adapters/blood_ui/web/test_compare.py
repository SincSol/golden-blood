import unittest

from compare import check, compare


def row(lane, paint):
    return dict(lane=lane, paint=paint, stamps=list(range(0, 130, 10)), text="Count 12")


class Scene(unittest.TestCase):
    def setUp(self):
        self.pairs = [dict(bare=row("bare", 50), attached=row("attached", 70)) for _ in range(20)]

    def test_exact(self):
        check(compare(self.pairs, [100] * 20))

    def test_regressions(self):
        for metric, value in (("extra_intervals", 1), ("added_ms", 20.001), ("completion_us", 10.01)):
            result = compare(self.pairs, [100] * 20)
            result[metric] = value
            with self.assertRaises(RuntimeError):
                check(result)

    def test_skipped(self):
        self.pairs[5]["attached"]["stamps"][-1] += 10
        self.assertEqual(compare(self.pairs, [1] * 20)["extra_intervals"], 1)

    def test_incomplete(self):
        with self.assertRaises(ValueError):
            compare(self.pairs[:-1], [1] * 20)
        self.pairs[3]["bare"]["stamps"][4] = float("nan")
        with self.assertRaises(ValueError):
            compare(self.pairs, [1] * 20)


if __name__ == "__main__":
    unittest.main()
