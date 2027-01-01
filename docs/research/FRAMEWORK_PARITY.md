# M0-14 · Packaging and update evidence

Keep the Golden command independent of the packaging backend.<br>
Trial Zroship as an isolated packager for unsigned desktop inputs.<br>
Require a separate signer and installer check for each format.<br>
Keep update trust, replay protection and rollback under Golden's control.<br>
The [planning comparison](https://github.com/SincSol/golden-blood/blob/planning/v1/docs/research/FRAMEWORK_PARITY.md) covers Tauri and Flutter.

## Pin and maintenance

I compared Zroship v0.3.0 with [0f4a464](https://github.com/StringNick/zroship/blob/0f4a4646ea5a33c20a431193880a6e665561f1b7/LICENSE). The only change was the MIT licence. Retain its notice if redistributing. This check covers Zroship alone. Inventory helper tools and bundled dependencies before redistribution. The [workspace](https://github.com/StringNick/zroship/blob/0f4a4646ea5a33c20a431193880a6e665561f1b7/workspace.blood) pins Blood 0.0.28 and [locks image](https://github.com/StringNick/zroship/blob/0f4a4646ea5a33c20a431193880a6e665561f1b7/package.lock). [v0.3.1](https://github.com/StringNick/zroship/commit/c58443ccc02154474fd50984dd4a8e0f5919f454) moved to 0.0.29. The two tested packages differ only in their manifests across these pins. This shows recent maintenance, with no evidence of a long-term compatibility commitment. Keep the backend out of the app workspace. Retest every version change.

## Reproduce without accounts

Use Python 3.10+, Git, tar, a local Zroship clone containing 0f4a464 and Blood 0.0.28 on PATH. From the Golden checkout run `python3 -B bench/packaging/replay.py /path/to/zroship`. The [workflow](../../.github/workflows/packaging-evidence.yml) checks out the exact revision. No signing or store access is needed.

A full offline workspace test stopped with exit 2 because the image receipt was missing. The [probe](../../bench/packaging/replay.py) extracts just the unmodified patch and client packages into a fresh workspace, adds two negative tests and runs each case with its own name filter. This does not validate the complete CLI. On macOS 26.6.2 arm64, Blood 0.0.28 build 43475fb3 executed five tests, one per filter. All five passed with zero skips and refusals.

1. [Archive and delta](https://github.com/StringNick/zroship/blob/0f4a4646ea5a33c20a431193880a6e665561f1b7/pkg/patch/compat_tests.blood#L25) checked pinned hashes, extracted 4,187 full bytes and replayed a 263-byte delta against a 4,096-byte base. The resulting payloads matched.
2. The [negative control](../../bench/packaging/negative.blood) first verified the intact archive. Flipping one bit at byte offset 2,093 with the same length and digest expectation produced `CompressedHashMismatch`.
3. [Test identities](https://github.com/StringNick/zroship/blob/0f4a4646ea5a33c20a431193880a6e665561f1b7/pkg/client/policy_verify_tests.blood#L95) validated both example envelopes through the test entry point. The production verifier rejected the test key even with a different key ID.
4. [Changing the manifest schema](../../bench/packaging/envelope.blood) from 1 to 2 while retaining the test signature produced `InvalidSignature`. No identity was created. [The verifier](https://github.com/StringNick/zroship/blob/0f4a4646ea5a33c20a431193880a6e665561f1b7/pkg/client/envelope.blood#L144) calls std.crypto. This experiment does not qualify it as a production dependency under [ADR 0008](https://github.com/SincSol/golden-blood/blob/planning/v1/docs/adr/0008.md).
5. [Selection](https://github.com/StringNick/zroship/blob/0f4a4646ea5a33c20a431193880a6e665561f1b7/pkg/client/policy_verify_tests.blood#L211) accepted the matching tree and size 200. Size 199 and the wrong tree yielded no delta. The full descriptor parsed separately.

**Fallback boundary.** I read [reconstruct](https://github.com/StringNick/zroship/blob/0f4a4646ea5a33c20a431193880a6e665561f1b7/pkg/updater/app.blood#L124). No chain or a mismatched starting tree leads to the full archive. Once a matching chain starts, a failed transfer or patch propagates an error. An automatic full retry at that point is UNVERIFIED. For Golden, leave the installed app untouched on failure. Allow one separately verified full download for an unusable base. Stop on invalid metadata or signature. Test interruption, restart, downgrade refusal and health rollback before enabling updates.

## Format decisions for ADR 0009

These are proposed choices based on source and the tests above. Every packaged output, signing flow and store submission remains UNVERIFIED. On the Mac, xcrun located codesign, hdiutil, notarytool and stapler. No identity, notary service or store was used.

Target | Format | Packaging decision and required evidence
---|---|---
macOS | .app | Trial [bundle assembly](https://github.com/StringNick/zroship/blob/0f4a4646ea5a33c20a431193880a6e665561f1b7/pkg/pack/macos.blood) against an Xcode export. Verify nested signatures and entitlements with [codesign](https://github.com/StringNick/zroship/blob/0f4a4646ea5a33c20a431193880a6e665561f1b7/pkg/release/sign.blood#L266) before allowing distribution.
macOS | .dmg | Trial [hdiutil wrapper](https://github.com/StringNick/zroship/blob/0f4a4646ea5a33c20a431193880a6e665561f1b7/pkg/release/dmg.blood#L94), fall back to direct hdiutil. [Submission and stapling](https://github.com/StringNick/zroship/blob/0f4a4646ea5a33c20a431193880a6e665561f1b7/pkg/release/notary.blood#L54) exist in source. Require ticket validation on a clean Mac.
Windows | .exe | Trial the [NSIS wrapper](https://github.com/StringNick/zroship/blob/0f4a4646ea5a33c20a431193880a6e665561f1b7/pkg/pack/windows.blood) for an installer. Keep direct makensis as fallback. [Builders produce unsigned outputs](https://github.com/StringNick/zroship/blob/0f4a4646ea5a33c20a431193880a6e665561f1b7/docs/windows.md#L19). Require a separate Windows SDK SignTool step and verification.
Windows | MSI | Prefer a native Windows build until [wixl](https://github.com/StringNick/zroship/blob/0f4a4646ea5a33c20a431193880a6e665561f1b7/pkg/pack/microsoft.blood#L125) passes upgrade and rollback tests. Keep the upgrade identity fixed.
Windows | MSIX | Prefer direct [MakeAppx](https://github.com/StringNick/zroship/blob/0f4a4646ea5a33c20a431193880a6e665561f1b7/pkg/pack/microsoft.blood#L147). Check publisher identity and install on a clean machine.
Linux | .deb | Trial the [ar writer](https://github.com/StringNick/zroship/blob/0f4a4646ea5a33c20a431193880a6e665561f1b7/pkg/pack/linux.blood#L76) against dpkg-deb. Verify ownership and uninstall.
Linux | .rpm | Prefer direct rpmbuild until [wrapper](https://github.com/StringNick/zroship/blob/0f4a4646ea5a33c20a431193880a6e665561f1b7/pkg/pack/portable.blood) metadata and signature checks pass.
Linux | AppImage | Trial [appimagetool wrapper](https://github.com/StringNick/zroship/blob/0f4a4646ea5a33c20a431193880a6e665561f1b7/docs/linux.md#L6) against direct output. Require mounted and extracted runs.
Web | static | Keep the adapter host recipe. No desktop installer or native self-update. Check deployed asset consistency.
iOS | .ipa | Keep Xcode archive and export. [Mobile delivery guide](https://github.com/StringNick/zroship/blob/0f4a4646ea5a33c20a431193880a6e665561f1b7/docs/testflight.md) alone cannot prove provisioning or acceptance.
Android | .aab | Keep Gradle and bundletool. Compare [AAB output](https://github.com/StringNick/zroship/blob/0f4a4646ea5a33c20a431193880a6e665561f1b7/docs/android-release.md) by installed split and certificate.
Android | .apk | Keep Gradle and apksigner. Verify signer continuity and install before claiming parity.

## Open questions

Can an independently verified full package recover from an interrupted delta on each desktop? Which candidate formats survive install, upgrade and removal on clean machines? Resolve these in M8 before adopting a backend.
