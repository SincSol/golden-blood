# Source-line badge

The README badge counts **nonblank physical lines in tracked source files**,
including comments, tests, benchmark probes and development tools. It is a size
metric, not a measure of implemented framework features.

Markdown, configuration, Blood package/workspace manifests, generated artwork,
vendored code and build outputs are excluded. The supported source extensions and
excluded paths are defined in [the counter](../../tools/update_source_lines.py).
The JSON records the count for each file so the total can be inspected.

The source-line workflow refreshes `source-lines.json` after pushes to `main`.
Shields.io caches badge responses, so the displayed count may briefly lag a push.
To regenerate locally, stage new source files first, then run:

```sh
python3 tools/update_source_lines.py
```
