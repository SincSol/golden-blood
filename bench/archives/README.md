# M0-16 · Prebuilt native assets

Blood 0.0.30 rejected a damaged C archive before compilation. With a fresh valid copy it linked and ran a consumer. Deleting the transport copy left the edited consumer able to rebuild offline. [Raw observations](macos-arm64.txt) and the [producer inventory](producer-inventory.txt) are test evidence only. No binaries or release keys are distributed.

## Repeat the consumer test

Use the [pinned compiler](../../tools/ci/blood.py), Python 3.10+, clang and ar on macOS arm64 or Linux x64. Run `python3 -B bench/archives/probe.py`. The [desktop workflow](../../.github/workflows/desktop.yml) repeats this on both hosts. The producer runs once in a temporary directory before timing. It packs a static library and header and pins the SHA-256 of the compressed bytes in a fresh package. A child-only curl substitute serves just the fixture URL. This exercises the compiler's [archive path](https://github.com/anomalyco/blood/blob/c28f09053cb2fdabfd3bd6ee6aa8222ad3614309/compiler/drive_core/workspace/native_archive.blood#L94) and [digest check](https://github.com/anomalyco/blood/blob/c28f09053cb2fdabfd3bd6ee6aa8222ad3614309/compiler/drive_core/workspace/native_archive.blood#L349). TLS and remote availability remain UNVERIFIED.

Append one byte without changing the pin. Require SHA-256 mismatch and no executable. Restore the bytes, build and require the foreign function to return 42. Remove the download, retain the isolated store, then check, rebuild and edit an error branch before rebuilding again with offline resolution. Both warm binaries must still return success. The compiler wrapper counts invocations and native source arguments. Both install and edit must hit the wrapper. No warm fetch or compilation of the fixture source is allowed. This trace covers the selected driver and explicit input paths only.

## Evidence by target

Target | Measured input and ABI | Remaining evidence
---|---|---
macOS | arm64 C consumer ran. Swift static archive for 15.0 has one exported C entry returning Int32. | Swift link and deployment UNVERIFIED.
Windows | Clang emitted an x64 MSVC COFF object containing the C symbol. | Archive import library and consumer UNVERIFIED.
Linux | x64 ELF header, machine and C symbol checked locally. See the Ubuntu job for the consumer. | Runtime distribution compatibility UNVERIFIED.
Web | Hash the [Node host](../../tools/ci/web.mjs) as data. The [Wasm job](../../.github/workflows/web.yml) checks zero imports and a return of 42. | Local Apple Clang lacked wasm32. Browser loading UNVERIFIED.
iOS | arm64 Swift static archive targeting 17.4. One C export verified with nm and architecture with lipo. | Device linking and execution UNVERIFIED.
Android | Kotlin JVM 1.8 static method descriptor ()I, D8 API 28 DEX header and arm64 ELF C object. | Packaging, JNI invocation and device execution UNVERIFIED.

Run the separate producer experiment on a Mac with Xcode 26.6, SDKs 26.5, Swift 6.3.3, Apple Clang 21.0.0, JDK 21 including javap, Kotlin 2.1.21 and Android build tools 36.0.0. Set KOTLINC and D8 to the executable paths.

```sh
python3 -B bench/archives/producers.py --kotlinc "$KOTLINC" --d8 "$D8"
```

Inventory fields are target, artifact, ABI or format, bytes and SHA-256. Freestanding objects exercise the compiler only. Swift and COFF digests differed between local runs. Pin the exact published bytes in a reviewed manifest. Never adopt a regenerated digest automatically.

## Cost and decision

One sample per phase on an M4 Pro with 24 GB, macOS 26.6.2, Blood build 76630ce8, one worker. Wall times include process launch. Warm check took 61.160 ms against 500 ms. Warm unchanged and edited development builds took 16.863 and 115.516 ms against 5000 ms. The warm unchanged build made zero compiler calls. The edited build made one with zero native source inputs. These observations cannot establish percentiles. Window-free test and reload (3000 ms each) and paired framework overhead (100 ms check, 10% rebuild) remain UNVERIFIED. Use the [edit protocol](../edit/README.md) and a matched application before claiming those budgets.

For [ADR 0010](https://github.com/SincSol/golden-blood/blob/planning/v1/docs/adr/0010.md), prebuild the complete shim including C glue. The [AWS-LC manifest](https://github.com/anomalyco/blood/blob/c28f09053cb2fdabfd3bd6ee6aa8222ad3614309/pkg/crypto/awslc/package.blood#L45) illustrates target pins but also includes source work. Key each artifact by compiler, SDK floor, ABI, target and digest. Keep Kotlin artifacts in the Android packaging lane and Web resources in the host recipe. Reject missing target entries or mismatched bytes. Require separate link and runtime proof before shipping each combination.
