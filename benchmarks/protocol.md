# Matched synthetic benchmark

Use identical generated 1 MiB payloads and a loopback HTTP server for both import strategies. A direct-write comparison implementation and the guarded importer each start with the same old payload. Three rounds alternate which condition runs first. For each condition, measure 40 sequential local GETs during each timed request phase using a pool of four workers.

1. Request the old payload.
2. Fail the input halfway through an update. Request content while upstream remains unavailable.
3. Supply the complete candidate and time recovery.
4. Request content after recovery.

Phases 1, 2 and 4 contain timed GET workloads. Phase 3 times the update operation. HTTP success requires status 200 and the digest of the expected complete payload, so truncated 200 responses count as failures. Record wall-clock request rate, client latency percentiles, process CPU seconds and peak sampled process RSS. CPU and RSS cover the Python harness and local HTTP server in one process. Steady and failed-source availability are separate metrics. This benchmark does not reproduce the 2025 Locust session.
