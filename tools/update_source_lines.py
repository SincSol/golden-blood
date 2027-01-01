#!/usr/bin/env python3
"""Count nonblank lines in tracked source, including comments and tests.

Documentation, manifests, generated artwork, vendored code and build outputs
are excluded. Update SOURCE_SUFFIXES when adding another implementation language.
"""
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
SOURCE_SUFFIXES = {'.blood', '.py', '.js', '.mjs', '.cjs', '.ts', '.tsx', '.jsx',
                   '.rs', '.c', '.h', '.cpp', '.hpp', '.swift', '.kt', '.java'}
EXCLUDED_DIRS = {'vendor', 'third_party', 'node_modules', 'build', 'dist', '.git'}
MANIFESTS = {'workspace.blood', 'package.blood'}


def main():
    paths = subprocess.check_output(['git', 'ls-files', '-z'], cwd=ROOT).decode().split('\0')
    counts = {}
    for name in paths:
        path = Path(name)
        if (not name or path.suffix not in SOURCE_SUFFIXES
                or path.name in MANIFESTS or EXCLUDED_DIRS.intersection(path.parts)):
            continue
        source = ROOT / path
        if source.is_symlink():
            continue
        counts[name] = sum(bool(line.strip()) for line in source.read_text().splitlines())
    total = sum(counts.values())
    result = {'schemaVersion': 1, 'label': 'source lines', 'message': f'{total:,}',
              'color': 'f0bc42', 'labelColor': '272115', 'style': 'flat-square',
              'description': 'Nonblank tracked source lines, including comments and tests.',
              'files': dict(sorted(counts.items()))}
    out = ROOT / 'docs' / 'metrics' / 'source-lines.json'
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2) + '\n')
    print(f'{total:,} nonblank source lines across {len(counts)} files')


if __name__ == '__main__':
    main()
