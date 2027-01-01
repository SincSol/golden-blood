import contextlib
import io
import subprocess
import unittest
from unittest.mock import patch

import probe


class Diagnostics(unittest.TestCase):
    def test_after_untraced_pair(self):
        seen = []
        binaries = {"bare": "a", "attached": "b"}

        def launch(command, **kwargs):
            self.assertEqual(kwargs["env"]["BLOOD_UI_METAL_TRACE"], "2")
            seen.append(command[0])
            return subprocess.CompletedProcess(command, 0, stderr="private data\nui metal trace: n=2\n")

        log = io.StringIO()
        with patch.object(probe.desktop_pair, "run", lambda _: seen.append("pair")), \
                patch.object(subprocess, "run", launch), contextlib.redirect_stdout(log):
            probe.measure(binaries)
        self.assertEqual(seen, ["pair", "a", "b"])
        self.assertNotIn("private data", log.getvalue())
        self.assertEqual(log.getvalue().count("ui metal trace:"), 2)

    def test_missing_trace_does_not_replace_budget_error(self):
        with patch.object(probe.desktop_pair, "run", side_effect=RuntimeError("budget")), \
                patch.object(probe, "metal_trace", side_effect=RuntimeError("trace")) as trace:
            with self.assertRaisesRegex(RuntimeError, "^budget$"):
                probe.measure({})
            trace.assert_called_once()


if __name__ == "__main__":
    unittest.main()
