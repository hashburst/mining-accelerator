# HashBurst Mining Accelerator

Canonical repository for HashBurst AI1 mining optimization.

## Status

The published **0.1.4** engine evaluates telemetry and emits shadow recommendations with `apply_supported=false`. The [operations guide](docs/OPERATIONS.md) covers the separate recurring evaluation service on this branch. Host installation and changes to worker configurations require separate authorization.

## Responsibility

AI1 analyzes mining telemetry and operating history. HashBurst Node checks the result and signs the proposal.

`OBSERVE -> PREDICT -> DECIDE -> SIGNED PROPOSAL`

It evaluates worker and profile history, telemetry quality, thermal conditions and economic inputs. Node identity, controller authorization, TEP, Federation and permanent miner execution remain outside the Accelerator.

## Safety boundary

The Accelerator produces recommendations and signed proposals. The HashBurst Node control plane decides whether an authorized action may proceed. MiningControlProvider is limited to operations exposed by the locally configured provider.

The release-candidate safety requirements include:

- shadow mode
- `apply_supported=false`
- no arbitrary miner command execution
- no wallet or credential changes
- no unrecorded changes to history or policy

## Compatibility

The current integration target is Mining Accelerator 0.1.4. Compatibility with the HashBurst Node control contract is verified through contract tests covering the exchanged schemas and their required behavior.

AI2 handles solo-mining search-space segmentation as a separate subsystem. Its responsibilities and execution path remain independent from AI1.
