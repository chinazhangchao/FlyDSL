# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2026 FlyDSL Project Contributors

"""Run against the installed wheel, with no GPU, torch, or build tree on sys.path."""

import sysconfig

import flydsl.compiler as flyc
import flydsl.expr as fx
from flydsl.compiler.backends.rocm import BUNDLED_ROCM_PATH, HAS_INPROCESS_LLD
from flydsl.compiler.jit_executor import _resolve_runtime_libs


@flyc.kernel
def noop():
    pass


@flyc.jit
def launch(stream: fx.Stream = fx.Stream(None)):
    noop().launch(grid=(1, 1, 1), block=(64, 1, 1), stream=stream)


assert HAS_INPROCESS_LLD
for name in ("ocml.bc", "ockl.bc", "hip.bc", "opencl.bc", "LICENSE.TXT"):
    assert (BUNDLED_ROCM_PATH / "amdgcn" / "bitcode" / name).stat().st_size
(binary,) = flyc.compile(launch, compile_only=True).binaries().values()
assert binary.startswith(b"\x7fELF") and int.from_bytes(binary[18:20], "little") == 224, "expected an AMDGPU ELF"

libs = BUNDLED_ROCM_PATH.parent / "_mlir_libs"
if sysconfig.get_platform() == "win-arm64":
    assert not (libs / "fly_jit_runtime.dll").exists()
    assert not (libs / "fly_rocm_aot_runtime.mlir").exists()
    try:
        _resolve_runtime_libs()
    except RuntimeError as exc:
        assert "compilation only" in str(exc)
    else:
        raise AssertionError("compiler-only wheel accepted a local execution request")
else:
    assert (libs / "fly_rocm_aot_runtime.mlir").stat().st_size
    _resolve_runtime_libs()  # Load the wheel's runtime DLLs against the x64 SDK without launching.
