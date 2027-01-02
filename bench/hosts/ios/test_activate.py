"""Check the simulator driver without booting a device."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import activate


class Scene(unittest.TestCase):
    def test_scene_order_and_cleanup(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "Documents"
            path.mkdir()
            log = path / "scene.log"
            events = []

            def sim(command, *args, **options):
                events.append(command)
                if command == "list":
                    return '{"runtimes":[{"name":"iOS 26.5","version":"26.5","buildversion":"fixture",' \
                           '"identifier":"test","isAvailable":true}]}'
                if command == "create":
                    return "own-device"
                self.assertEqual(args[0], "own-device")
                if command == "get_app_container":
                    return tmp
                if command == "launch":
                    if not log.exists():
                        log.write_text("".join("GBProbe " + s + "\n" for s in
                                               ("entry", "connecting", "visible", "observing", "active 1")))
                    else:
                        with log.open("a") as out:
                            state = "restored 1 stale-rejected 2" if args[1] == activate.APP else "background"
                            out.write(f"GBProbe {state}\n")
                    return args[1] + ": 1234"

            with patch.object(activate, "sim", sim), patch.object(activate.subprocess, "run") as shutdown:
                activate.run(Path("test.app"))
                self.assertEqual(events.count("launch"), 3)
                self.assertEqual(shutdown.call_args.args[0][-2:], ["shutdown", "own-device"])
                self.assertEqual(events[-1], "delete")

    def test_lost_or_reordered_callback(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(activate.time, "sleep"):
            log = Path(tmp) / "scene.log"
            with self.assertRaisesRegex(RuntimeError, "0 confirmed"):
                activate.check(log, ["GBProbe entry"])
            log.write_text("GBProbe background\n")
            with self.assertRaisesRegex(RuntimeError, "Out-of-order"):
                activate.check(log, ["GBProbe entry"])


if __name__ == "__main__":
    unittest.main()
