"""Exercise the actual compiler graph with disposable workspace members."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import boundaries


class BoundaryTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.members = []

    def member(self, folder, name, deps=""):
        directory = self.root / folder
        directory.mkdir(parents=True)
        self.members.append(folder)
        (directory / "package.blood").write_text(
            f'Package {{ name: "{name}", caps: [], {deps} }}\n'
        )
        (self.root / "workspace.blood").write_text(
            f'Workspace {{ toolchain: "0.0.30", members: {json.dumps(self.members)} }}\n'
        )

    def test_direct(self):
        self.member("pkg/golden", "golden", 'deps: [Dep {name: "ui", source: .Blood}]')
        self.assertEqual(boundaries.inspect(self.root),
                         ["GB710 forbidden UI dependency — golden -> ui"])

    def test_plugin_alias_in_transitive_tests(self):
        self.member("plugins", "golden.plugin.tray", 'deps: [Dep {name: "helper"}]')
        self.member("helper", "helper", 'test_deps: [Dep {name: "local", '
                    'source: .Path {path: "../adapters/host"}}]')
        self.member("adapters/host", "zrowui_host")
        self.assertIn("GB710 forbidden UI dependency — golden.plugin.tray -> helper -> "
                      "local (zrowui_host)", boundaries.inspect(self.root))

    def test_isolated_adapter(self):
        self.member("adapters/host", "host", 'deps: [Dep {name: "ui", source: .Blood}]')
        self.member("adapters/contract", "contract")
        self.member("pkg/golden", "golden", 'deps: [Dep {name: "contract"}]')
        self.assertEqual(boundaries.inspect(self.root), [])
        self.member("pkg/plugin", "golden.plugin.files", 'deps: [Dep {name: "host"}]')
        self.assertEqual(boundaries.inspect(self.root),
                         ["GB710 presentation dependency — golden.plugin.files -> host (adapters/host)"])

    def test_unlisted_path(self):
        self.member("pkg", "golden", 'deps: [Dep {name: "missing", '
                    'source: .Path {path: "../absent"}}]')
        with self.assertRaisesRegex(ValueError, "does not resolve to a workspace member"):
            boundaries.inspect(self.root)

    def test_external_repo_and_nested_lock(self):
        self.member("pkg", "golden", 'deps: [Dep {name: "wrapped", source: .Git '
                    '{url: "https://example.invalid/wrapped", tag: "v1"}}]')
        graph = boundaries.package("graph", cwd=self.root)
        wrapper = {"name": "wrapped", "source": {}, "deps": ["renamed"]}
        host = {"name": "renamed", "source": {"url": "https://example.invalid/RaktUI.git"}}
        with patch.object(boundaries, "package", side_effect=[graph, wrapper, host]):
            self.assertEqual(boundaries.inspect(self.root),
                             ["GB710 external UI dependency — golden -> wrapped -> renamed"])


if __name__ == "__main__":
    unittest.main()
