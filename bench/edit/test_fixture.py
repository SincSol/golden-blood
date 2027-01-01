import tempfile
import unittest
from pathlib import Path

from fixture import prepare, SCALES


class FixtureTests(unittest.TestCase):
    def test_graph_and_edits(self):
        for name, size in SCALES.items():
            with self.subTest(name=name), tempfile.TemporaryDirectory() as folder:
                root = Path(folder) / name
                variants = prepare(root, name)
                sources = list(root.glob("*/count.blood"))
                self.assertEqual(len(sources), size)
                if name == "growth":
                    self.assertEqual(sum(len(p.read_text().splitlines()) for p in sources), 100000)
                self.assertEqual(sum("shared.count()" in p.read_text() for p in sources), size - 4)
                self.assertEqual(sum("leaf.count()" in p.read_text() for p in sources), 1)
                self.assertEqual(len(variants), 8)
                for (node, kind), (path, original, changed) in variants.items():
                    self.assertEqual(path.parent.name, node)
                    self.assertEqual(path.read_text(), original)
                    self.assertEqual(path.name == "package.blood", kind == "manifest")
                    before, after = original.splitlines(), changed.splitlines()
                    self.assertEqual(len(before), len(after))
                    self.assertEqual(sum(a != b for a, b in zip(before, after)), 1)


if __name__ == "__main__":
    unittest.main()
