# Operating AI1 with Node

This source-only integration evaluates real local history on a timer. The published 0.1.4 tarball is unchanged. The timer and worker are deployment examples for a reviewed installation. They have no network access and carry no signing keys. No service is enabled by checkout, packaging or CI.

Use a dedicated local account named `hashburst-ai1`. Install reviewed copies of `operations.py` and the matching `accelerator.py` under root-owned `/opt/hashburst-ai1`. Keep the account unable to edit either program. The collector supplies a private input directory at `/var/lib/hashburst-ai1/input` containing the following files.

- a consistent SQLite history snapshot named `history.sqlite`, prepared with the SQLite backup API, including committed WAL data
- the operator's measured cost and allowed profiles in `policy.json`
- a current two-source `market.json` in the engine's observation format

Validate the units with `systemd-analyze verify deploy/hashburst-ai1.service deploy/hashburst-ai1.timer`. Test with one isolated cycle before scheduling. The output directory must be private, owned by the service user and have mode 0700.

```bash
python3 -I -B operations.py --inputs "$INPUTS" --output "$OUTPUT"
```

The example timer schedules the next cycle 45 seconds after the last one completes. The service withdraws its previous report, reads a transaction, and publishes `recommendations.json` atomically. Consumers must check the timestamp at every use. The lifetime is at most 90 seconds and can end sooner with market, worker health or sample expiry. Treat a missing report, a hold, an expired report, unavailable input or an unapproved profile as no change.

The report is private advisory input. The Installer adapter can consume its decisions. Node must validate worker and profile bindings, current health, approved resources and controller authorization before any provider switch. A signed proposal alone cannot authorize an application. AI2 allocation, worker admission, API acknowledgement and rollback belong to the controller and local provider. No wallet, withdrawal, algorithm or worker change is performed by this timer.

## Operazioni su Linux

Il servizio avvia periodicamente l'analisi di AI1 su una copia coerente dello storico. Usa le due osservazioni di mercato, la politica dei costi e i dati dei worker. Pubblica solo una raccomandazione a scadenza breve. Il processo locale non possiede credenziali delle pool e non può avviare miner tramite questa interfaccia. Il passaggio a un profilo diverso richiede il controllo di Node e la verifica dei limiti assegnati. La versione 0.1.4 già distribuita rimane identificabile con gli stessi digest. Le unità qui descritte sono fornite separatamente.
