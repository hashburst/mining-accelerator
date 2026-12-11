# Source provenance: Mining Accelerator 0.1.4 candidate

Release status: **candidate / not yet promoted**

Canonical repository:

`https://github.com/hashburst/mining-accelerator.git`

Release-remediation base:

`f7ccc72bf0d20c11d827131fcf7e7144af45ef25`

Verified historical 0.1.3 source restoration:

`fdfab9d0a74e5e3324cc9f8411fcb64dab0dfcf1`

## Version rationale

The verified 0.1.3 source remains the historical provenance base.

The current main line contains post-0.1.3 runtime telemetry code:

- `telemetry/telemetry-v2.py`
- `telemetry/compare-telemetry-v2.py`

AI1-R1V therefore classified the current source as:

`VERSION_BUMP_REQUIRED`

The 0.1.4 candidate preserves the existing AI1 architecture and safety boundary while incorporating Mining Telemetry v2 and the validated telemetry test-path remediation.

## Safety boundary

- mode: `shadow`
- read-only status: required
- `apply_supported=false`
- production apply: not implemented here
- permanent miner execution: outside AI1
- Node authorization: outside AI1
- TEP/Federation: outside AI1
- HVM consensus/reward/validity rules: outside AI1

## R1/R1R evidence binding

- AI1-R1V: PASS
- AI1-R1: CLOSED_PASS
- R1R patch class: TEST_PATH_ONLY
- R1R production-code change: NO
- unit tests before R2: 11/11 PASS
- telemetry-v2 module assertions: PASS

## Release boundary

This document describes a release **candidate**.

No release tag, GitHub Release or production promotion is authorized by AI1-R2.

Final commit SHA, package SHA-256 and release-manifest SHA-256 must be bound only after the candidate is committed and revalidated by the subsequent release gate.
