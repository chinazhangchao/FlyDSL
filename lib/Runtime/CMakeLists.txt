# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2025 FlyDSL Project Contributors
#
# Per-vendor JIT runtime subdirectories.
option(FLYDSL_BUILD_ROCM_RUNTIME "Build the HIP host runtimes for kernel execution and AOT export" ON)
if("rocdl" IN_LIST FLYDSL_BACKENDS AND FLYDSL_BUILD_ROCM_RUNTIME)
  add_subdirectory(ROCm)
endif()
