import tempfile
import unittest
from pathlib import Path

from fixture import prepare, SCALES
from producer import native


class FixtureTests(unittest.TestCase):
    def test_native_input(self):
        for scale, size in SCALES.items():
            for node in ("leaf", "shared"):
                with self.subTest(scale=scale, node=node), tempfile.TemporaryDirectory() as folder:
                    root = Path(folder) / "app"
                    source, (a, b) = native(root, scale, node)
                    self.assertEqual(source.read_text(), a)
                    self.assertEqual(a.replace("return 1", "return 2"), b)
                    files = list(root.glob("*/count.blood"))
                    self.assertEqual(len(files), size)
                    if scale == "growth":
                        self.assertEqual(sum(len(p.read_text().splitlines()) for p in files), 100000)
                    counter = (root / "counter/count.blood").read_text()
                    self.assertEqual(counter.count(".count(input)"), 1 if node == "leaf" else size - 4)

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
