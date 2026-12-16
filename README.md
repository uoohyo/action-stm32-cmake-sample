<!-- markdownlint-disable MD033 MD041 -->
<p align="center">
  <img src="./.github/action-stm32-cmake-sample_banner.png" alt="action-stm32-cmake_banner" width="800" />
</p>

<p align="center">
  <img src="https://img.shields.io/github/v/release/uoohyo/action-stm32-cmake?logo=github" alt="Latest Release" />
  <img src="https://img.shields.io/github/actions/workflow/status/uoohyo/action-stm32-cmake-sample/sync-test-workflows.yml?branch=main&label=workflow%20sync" alt="Workflow Sync" />
  <img src="https://img.shields.io/badge/STM32CubeCLT%20Versions-13-blue" alt="STM32CubeCLT Versions" />
  <img src="https://img.shields.io/badge/Device-STM32F103C8T6-orange" alt="Target Device" />
  <img src="https://img.shields.io/badge/License-MIT-green" alt="License" />
</p>
<!-- markdownlint-enable MD033 MD041 -->

This repository provides **comprehensive compatibility testing** for the [uoohyo/action-stm32-cmake](https://github.com/marketplace/actions/build-with-stm32cubeclt-command-line-tools-using-cmake) GitHub Action across all released versions.

<!-- TEST_RESULTS_START -->

## Test Results

Results below refer to the linked main-branch run, not a moving branch badge. Pending, missing or legacy configuration evidence is not a passing result.

| Version | Recorded status | Debug / Release | Commit | Run updated (UTC) | Details |
|---|---|---|---|---|---|
| v1.23.0 | success | success / success | 3f724863ac0d | 2026-12-16T00:37:43Z | [Run](https://github.com/uoohyo/action-stm32-cmake-sample/actions/runs/49685050317) |
| v1.22.0 | pending | missing / missing | 282cec8b751a | 2026-12-16T00:50:02Z | [Run](https://github.com/uoohyo/action-stm32-cmake-sample/actions/runs/49687104831) |
| v1.21.0 | success | success / success | 76dca62901f0 | 2026-12-15T16:44:48Z | [Run](https://github.com/uoohyo/action-stm32-cmake-sample/actions/runs/49592923919) |
| v1.20.0 | success | success / success | 76dca62901f0 | 2026-12-15T16:45:05Z | [Run](https://github.com/uoohyo/action-stm32-cmake-sample/actions/runs/49592914137) |
| v1.19.0 | success | success / success | 76dca62901f0 | 2026-12-15T16:45:37Z | [Run](https://github.com/uoohyo/action-stm32-cmake-sample/actions/runs/49592904665) |
| v1.18.0 | success | success / success | 76dca62901f0 | 2026-12-15T16:44:10Z | [Run](https://github.com/uoohyo/action-stm32-cmake-sample/actions/runs/49592894542) |
| v1.17.0 | success | success / success | 76dca62901f0 | 2026-12-15T16:44:17Z | [Run](https://github.com/uoohyo/action-stm32-cmake-sample/actions/runs/49592882058) |
| v1.16.0 | success | success / success | 76dca62901f0 | 2026-12-15T16:44:17Z | [Run](https://github.com/uoohyo/action-stm32-cmake-sample/actions/runs/49592869897) |
| v1.15.1 | success | success / success | 76dca62901f0 | 2026-12-15T16:44:16Z | [Run](https://github.com/uoohyo/action-stm32-cmake-sample/actions/runs/49592860755) |
| v1.15.0 | success | success / success | 76dca62901f0 | 2026-12-15T16:43:53Z | [Run](https://github.com/uoohyo/action-stm32-cmake-sample/actions/runs/49592851114) |
| v1.14.0 | success | success / success | 76dca62901f0 | 2026-12-15T16:43:48Z | [Run](https://github.com/uoohyo/action-stm32-cmake-sample/actions/runs/49592841839) |
| v1.13.0 | success | success / success | 76dca62901f0 | 2026-12-15T16:43:52Z | [Run](https://github.com/uoohyo/action-stm32-cmake-sample/actions/runs/49592833213) |
| v1.12.1 | success | success / success | 76dca62901f0 | 2026-12-15T16:43:44Z | [Run](https://github.com/uoohyo/action-stm32-cmake-sample/actions/runs/49592823476) |
| v1.12.0 | success | success / success | 76dca62901f0 | 2026-12-15T16:43:38Z | [Run](https://github.com/uoohyo/action-stm32-cmake-sample/actions/runs/49592814449) |
| v1.11.1 | success | success / success | 76dca62901f0 | 2026-12-15T16:43:43Z | [Run](https://github.com/uoohyo/action-stm32-cmake-sample/actions/runs/49592806530) |

<!-- TEST_RESULTS_END -->

## Purpose

Automatically verify that action-stm32-cmake works correctly across various versions of STM32CubeCLT (Command Line Tools). When new STM32CubeCLT versions are released, workflow tests are automatically generated and build tests are performed.

## Key Features

- **Automated Version Discovery**: Automatically detect new STM32CubeCLT versions via GitHub Releases API
- **Single-Project Testing**: One CMake project tests all action versions for consistent validation
- **Comprehensive Testing**: Coverage of 13 STM32CubeCLT versions (v1.11.1 ~ v1.21.0)
- **Continuous Integration**: Automatic build testing for all versions on push to main branch
- **Real-Time Status Dashboard**: Check build status for each version in the table below

## Target Configuration

- **Device**: STM32F103C8T6 (ARM Cortex-M3, 64KB Flash, 20KB RAM)
- **Manufacturer**: STMicroelectronics
- **Output Format**: ELF (Executable and Linkable Format)
- **Build Configurations**: Debug, Release
- **Toolchain**: ARM GNU Toolchain (arm-none-eabi-gcc)
- **Build System**: CMake 3.22+ with Ninja generator

## License

[MIT License](./LICENSE)

Copyright (c) 2024-2026 [uoohyo](https://github.com/uoohyo)

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.

See [automation validation and support boundaries](docs/automation-validation.md) for result semantics, local tests, and remaining production verification.

## Automatic release verification

An `action-versions-updated` notification reconciles published Action Releases with sample workflows. The dispatcher compares the Action tag commit, Docker image digest and sample source tree. A changed revision starts Debug and Release tests; repeated notifications for the same revision do not start duplicate tests, including after a failed test. Use the linked run's rerun control to retry a transient failure.

Test completion refreshes the README immediately; the periodic collector remains a recovery path. The latest running validation is shown as pending, so an older successful run is not reported as verification of a newly deployed image. Both configurations must pass in the same run attempt. Re-run all jobs after a partial attempt to produce complete evidence.

`PAT_TOKEN` needs Contents and Workflows write access to publish generated workflows. `GITHUB_TOKEN` with Actions write access dispatches the tests. Generated maintenance commits skip push-triggered tests because the dispatcher requests exactly the revisions requiring verification.

Changes to sample sources, templates or automation scripts on `main` use the same revision-aware synchronization workflow as release notifications. Per-version workflows run through explicit dispatch, avoiding duplicate push and notification builds.

The synchronization workflow uses `PAT_TOKEN` with Actions write permission for test dispatch so start/completion events can trigger README collection. The default token is retained for read-only test evidence and README commits.
