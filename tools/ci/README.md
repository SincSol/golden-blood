# M0 checks

Run `python3 tools/ci/desktop.py` from a clean checkout with the pinned Blood compiler on PATH. The desktop jobs check and lint the workspace, run the tests and development executable twice, require a cached test verdict, and prove that a broken member is rejected. The failing case lives in a disposable directory. No release or signing step runs.

CI verifies each compiler archive against the SHA-256 for the specific OS and architecture before extraction. To update the pin, review the release assets and the workspace lock together and repeat the toolchain probes. Each pull request starts with a private, empty store. Only trusted main pushes reuse a cache across jobs. The cache key includes compiler, platform, image, SDK information, development mode and dependency inputs. Timing on hosted runners is diagnostic only. Use the paired measurements for performance budgets.
