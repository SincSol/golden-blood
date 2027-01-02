import unittest
from logic_digest import LOGIC, ROOT, committed, sources, verify


class Identity(unittest.TestCase):
    def test_checkout(self):
        self.assertEqual(len(verify(sources(ROOT / LOGIC), committed())), 64)

    def test_changed_inputs(self):
        reference = committed()
        self.assertEqual(verify(reference, reference), verify(dict(reversed(list(reference.items()))), reference))
        for name in reference:
            for other in (reference[name] + b" ", reference[name].replace(b"\n", b"\r\n")):
                with self.assertRaises(ValueError):
                    verify({**reference, name: other}, reference)
            with self.assertRaises(ValueError):
                verify({k: v for k, v in reference.items() if k != name}, reference)
        with self.assertRaises(ValueError):
            verify({**reference, "extra.blood": b""}, reference)


if __name__ == "__main__":
    unittest.main()
