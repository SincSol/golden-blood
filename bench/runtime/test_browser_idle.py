import os
from pathlib import Path
import tempfile
import unittest

import browser_idle


class BrowserIdle(unittest.TestCase):
    def test_private_tree(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for pid, children in [(1, "2"), (2, "3 4"), (3, ""), (4, ""), (5, "6")]:
                task = root / str(pid) / "task" / str(pid)
                task.mkdir(parents=True)
                (task / "children").write_text(children)
                fields = ["0"] * 22
                fields[11], fields[12], fields[19], fields[21] = "7", "3", "2", "12"
                (root / str(pid) / "stat").write_text(f"{pid} (idle ) test) " + " ".join(fields))
            start = browser_idle.read_tree(1, root)
            self.assertEqual(start, {(i, 2): (10, 12 * os.sysconf("SC_PAGE_SIZE")) for i in (2, 3, 4)})

    def test_drift(self):
        start = {(1, 2): (100, 20)}
        span = 600_000_000_000
        for end in ({(1, 3): (101, 21)}, {(1, 2): (99, 21)}, {}):
            with self.assertRaises(ValueError):
                browser_idle.report(start, end, span)
        with self.assertRaises(ValueError):
            browser_idle.report(start, start, span - 1)
        self.assertEqual(browser_idle.report(start, {(1, 2): (102, 21)}, span)["cpu_ticks"], 2)


if __name__ == "__main__":
    unittest.main()
