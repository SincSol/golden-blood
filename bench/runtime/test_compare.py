import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from compare import CHECKSUM, FIELDS, verify


class Comparison(unittest.TestCase):
    def setUp(self):
        target = dict(entry="dispatch", cpu="test", triple="test-only", build_mode="bin")
        summary = dict(insns=100, buffer_copies=0, heap_allocs=3, load_elevated=False, runs=6,
                       run_results=[dict(checksum=CHECKSUM, exit_code=0, signal=None)] * 6)
        self.base = dict(**target, **summary, args=[], failure=None, checksum=CHECKSUM,
                         cpu_count=4, loadavg_1m=1, schema="blood.profile.receipt.v2")
        self.run = dict(target=dict(target, checksum=CHECKSUM), summary=summary, ok=True, exit_code=0, failure=None,
                        schema="blood.profile.v1", compare=dict(checksum_ok=True, verdict="FASTER"))

    def test_each_counter(self):
        self.assertEqual(verify(self.base, self.run), (0, []))
        same = dict(checksum_ok=True, verdict="NOISE", note="within noise (no decisive win or regression)")
        self.assertEqual(verify(self.base, dict(self.run, compare=same)), (0, []))
        for key in FIELDS:
            summary = self.run["summary"].copy()
            summary[key] += 1
            self.assertEqual(verify(self.base, dict(self.run, summary=summary)), (1, [key]))

    def test_same_binary_path_and_result_required(self):
        for changes in (dict(entry="other"), dict(entry=None), dict(checksum=0)):
            with self.assertRaises(ValueError):
                verify(self.base, dict(self.run, target={**self.run["target"], **changes}))
        with self.assertRaises(ValueError):
            verify(dict(self.base, entry=""), self.run)

    def test_canonical_receipt_and_alias(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "child").mkdir()
            alias = root / "child" / ".."
            base = dict(self.base, entry=str(root.resolve() / "dispatch"))
            run = dict(self.run, target=dict(self.run["target"], entry=str(alias / "dispatch")))
            self.assertEqual(verify(base, run), (0, []))

    def test_not_comparable(self):
        for field in ("insns", "heap_allocs", "buffer_copies", "load_elevated"):
            with self.assertRaises(ValueError):
                verify(self.base, dict(self.run, summary={**self.run["summary"], field: None}))
        with self.assertRaises(ValueError):
            verify(self.base, dict(self.run, compare=dict(checksum_ok=True, verdict="NOISE")))
        with self.assertRaises(ValueError):
            verify(dict(self.base, checksum=0), self.run)


if __name__ == "__main__":
    unittest.main()
