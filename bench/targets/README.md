# Cross-build probe

This is an isolated Blood 0.0.30 workspace with an empty lock. It exports one function named `golden_probe` with a fixed i32 result of 42. Only that symbol is declared for FFI. No application, UI, network or filesystem capability is required. Run `blood check --frozen`, `blood lint` and `blood test` here before changing the fixture.

## Web

From the repository root run `python3 -B tools/ci/web.py` with Blood 0.0.30, Node.js and Ubuntu 24.04’s clang-18 and lld-18 on PATH. The script requires LLVM 18.1.3 and checks that Clang can emit wasm32. Use BLOOD_CC and BLOOD_WASM_LD for explicit paths. GB701 indicates a missing tool. GB702 indicates a mismatched version. GB703 indicates a compiler without WebAssembly support.

The job first checks a deliberately missing linker. It compiles the fixture for wasm32-unknown as a library, rejects any import (including a synthetic env.f test), instantiates the result and calls its export. This demonstrates linking and an import-free call in Node. It does not establish browser UI, device or reload support.

## Mobile

Run `python3 tools/ci/mobile.py ios` on an Apple Silicon Mac with Xcode and its iPhoneOS SDK. The hosted job uses Xcode 26.6. It builds an arm64 device archive, checks the iOS platform and minimum version 17.4, and requires one public probe entry. An explicit 17.3 target must fail.

Run `python3 tools/ci/mobile.py android` on Linux x64 with ANDROID_NDK_HOME pointing to NDK 27.3.13750724. The job builds an arm64 shared library, checks its ELF header, dynamic export and Android API 28 note, and verifies that the compiler rejects an API 27 triple.

Both jobs use temporary output directories and frozen development builds. They establish cross-compilation and ABI evidence only. Device launch, platform lifecycle, signing and store delivery require separate tests.
