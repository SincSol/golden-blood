import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest

from gate import ABSOLUTE, DELTA, PROFILE, TARGETS, main


class Gate(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.paths = [Path(folder.name) / f"{name}.json" for name in ("approved", "bare", "attached")]
        self.control = json.loads(Path(__file__).with_name("control.json").read_text())
        for path in self.paths:
            path.write_text(json.dumps(dict(self.control, lane=path.stem)))

    def run_gate(self, expected):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(main(list(map(str, self.paths))), expected, out.getvalue())
        return json.loads(out.getvalue())

    def test_regressions(self):
        self.run_gate(0)
        for name in (*PROFILE, *DELTA, *ABSOLUTE):
            with self.subTest(name=name):
                cap = ABSOLUTE.get(name, self.control[name] + DELTA.get(name, 0))
                for extra in (0, 1):
                    row = dict(self.control, lane="attached")
                    row[name] = cap + extra
                    self.paths[2].write_text(json.dumps(row))
                    result = self.run_gate(extra)
                violation, = result["failures"]
                self.assertEqual(violation["metric"], name)
                self.assertEqual(violation["trace"], self.paths[2].resolve().as_uri())
                self.assertEqual(violation["reference"], self.paths[int(name not in PROFILE)].resolve().as_uri())

    def test_all_targets_and_invalid_inputs(self):
        for target in TARGETS:
            for path in self.paths:
                path.write_text(json.dumps(dict(self.control, lane=path.stem, target=target)))
            self.run_gate(0)
        for bad in (dict(driver="different"), dict(idle_seconds=599), dict(soak_seconds=28799),
                    dict(copies=True), dict(instructions=0), dict(missed_frames=None), dict(target="other")):
            row = dict(self.control, target=target, lane="attached")
            self.paths[2].write_text(json.dumps({**row, **bad}))
            self.assertEqual(self.run_gate(2)["code"], "GB761")
        self.paths[2].unlink()
        self.run_gate(2)


if __name__ == "__main__":
    unittest.main()
