import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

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
                (root / str(pid) / "comm").write_bytes(b"chrome\n")
                (root / str(pid) / "cmdline").write_bytes(b"chrome\0--type=renderer\0" if pid == 4 else b"driver")
                (root / str(pid) / "smaps_rollup").write_text("Pss:  8 kB\nPss_Anon: 3 kB\n")
            start = browser_idle.read_tree(1, root)
            self.assertEqual(start, {(i, 2): (10, 12 * os.sysconf("SC_PAGE_SIZE")) for i in (2, 3, 4)})

            summary = browser_idle.memory(start, root)
            self.assertEqual(summary["renderers"], 1)
            self.assertEqual(summary["renderer_pss"], 8192)
            self.assertEqual(summary["tree_pss"], 24576)
            with patch.object(browser_idle, "proportional", return_value=None):
                inaccessible = browser_idle.memory(start, root)
                self.assertIsNone(inaccessible["tree_pss"])
                self.assertIsNone(inaccessible["renderer_pss"])
                self.assertEqual(inaccessible["unavailable"], 3)
            (root / "4/cmdline").write_bytes(b"chrome\0--type=renderer-other\0")
            with self.assertRaises(ValueError):
                browser_idle.memory(start, root)
            (root / "4/cmdline").write_bytes(b"chrome --type=renderer --lang=en\0")
            self.assertEqual(browser_idle.memory(start, root)["renderers"], 1)
            (root / "4/cmdline").write_bytes(b"chrome\0")
            (root / "4/comm").write_bytes(b"CrRendererMain\n")
            self.assertEqual(browser_idle.memory(start, root)["renderers"], 1)
            (root / "2/smaps_rollup").write_text("Pss: 123 bytes")
            with self.assertRaises(ValueError):
                browser_idle.memory(start, root)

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
