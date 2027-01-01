"""Link the unmodified WindowSet fixture against its reachable desktop dependencies."""
from pathlib import Path
import subprocess
import sys


def sources(package, *names):
    return [f"pkg/{package}/c/{name}" for name in names]


def link(root, ir, output):
    windows = sys.platform == "win32"
    if not windows and sys.platform != "darwin":
        raise RuntimeError("No reduced link recipe for this platform")
    manifest = (ir / "MANIFEST.txt").read_text().splitlines()
    target = "x86_64-pc-windows-msvc" if windows else "aarch64-apple-darwin"
    if manifest[:3] != ["schema: b2.seed.ir.v1", "entry: zloop_probe.main", "target: " + target]:
        raise RuntimeError("Unexpected IR target, schema or entry point")
    shards = sorted(ir.glob("*.ll"))
    if not shards:
        raise RuntimeError("Missing compiler shards")
    # Use relative paths in a response file to avoid command length limits on Windows.
    inputs = ["../" + ir.name + "/" + p.name for p in shards]
    inputs += sources("ffi_shims", "event_ring.c", "thread_shim.c")
    inputs += sources("gpu_vulkan", "vk_builder.c", "vk_dl_bridge.c", "vk_spv_embed.c")
    inputs += sources("text_engine", "hb_bridge.c", "dl_bridge.c")
    flags = ["-Wno-override-module", "-ffunction-sections", "-Ipkg/text_engine/c/harfbuzz"]
    if windows:
        inputs += sources("text_engine", "harfbuzz_source.cc", "win_dwrite.c")
        inputs += sources("gpu_d3d12", "d3d12_shaders_embed.c", "d3d12_dxbc.c",
                          "d3d12_device.c", "d3d12_resources.c", "d3d12_surface.c", "d3d12_bridge.c")
        # The upstream D3D12 C sources use MinGW's descriptor macros. Keep
        # those headers and C++ runtime separate from Blood's MSVC-target IR.
        gcc = Path("C:/msys64/ucrt64/bin/gcc.exe")
        subprocess.run([gcc, "--version"], check=True)
        subprocess.run([gcc, "-shared", "-static", "-DWIN32_LEAN_AND_MEAN", "-DUNICODE",
                        "-D_UNICODE", "-Ipkg/text_engine/c/harfbuzz", *inputs[len(shards):],
                        Path(__file__).with_name("windows_guids.c").resolve(),
                        "-Wl,--export-all-symbols", "-Wl,--out-implib,../fixture.dll.a",
                        "-o", "../fixture.dll", "-lstdc++", "-luser32", "-lole32", "-luuid",
                        "-lgdi32", "-ldwrite", "-lwinpthread"], cwd=root, check=True, timeout=240)
        inputs = inputs[:len(shards)] + ["../fixture.dll.a"]
        flags += ["--target=" + target,
                  "-fms-runtime-lib=dll", "-fuse-ld=lld", "-Wl,/NODEFAULTLIB:libcmt",
                  "-Wl,/STACK:8388608", "-Wl,/OPT:REF", "-lkernel32", "-lsynchronization",
                  "-lbcrypt", "-lws2_32", "-llegacy_stdio_definitions", "-lmsvcrt", "-lucrt",
                  "-lvcruntime", "-luser32", "-lole32", "-luuid"]
    else:
        inputs += sources("gpu_metal", "metal_offscreen.m", "metal_shaders_embed.c", "metal_bridge.c")
        inputs += ["pkg/text_engine/lib/libzrowui_harfbuzz.a"]
        flags += ["--target=arm64-apple-macosx15.0", "-Wl,-dead_strip", "-fobjc-arc", "-lc++"]
        for name in ("Metal", "Foundation", "QuartzCore", "IOSurface", "CoreGraphics"):
            flags += ["-framework", name]
    response = root.parent / "link.rsp"
    response.write_text("\n".join(inputs) + "\n", encoding="ascii")
    subprocess.run(["clang", *flags, "@../link.rsp", "-o", output], cwd=root, check=True, timeout=300)
    print(f"Linked headless WindowSet from {len(shards)} Blood shards for {target}", flush=True)
