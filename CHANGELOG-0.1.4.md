# 0.1.4

Release-candidate remediation following the verified 0.1.3 source line.

## Added

- HashBurst Mining Telemetry v2 read-only collection schema.
- Linux/systemd cgroup-v2 interval CPU telemetry adapter.
- Canary/control telemetry comparison with difference-in-differences load reporting.
- Explicit telemetry quality markers for throughput, share acceptance and energy claims.
- Architecture boundary documentation for AI1 mining-specific responsibilities.

## Fixed

- Corrected `tests/test_telemetry_v2.py` to resolve telemetry scripts from the repository `telemetry/` directory.

## Compatibility and safety

- AI1 remains read-only and shadow-only.
- `apply_supported=false` remains mandatory.
- Production apply is not implemented by Mining Accelerator.
- Node identity, controller authorization, TEP, Federation and permanent miner execution remain outside AI1.
- HVM consensus, APoW validity/difficulty/reward rules and HBT execution remain outside AI1.
- Historical policy migration semantics remain `0.1.2 -> 0.1.3`; the software release bump to 0.1.4 does not rewrite that historical policy boundary.
