# Benchmark protocol

The benchmark compares direct writes and guarded imports using identical generated 1 MiB bundles on a localhost HTTP server. Both strategies start with the same complete old bundle.

Each environment runs three matched rounds per strategy, alternating which strategy runs first. Every request phase consists of 40 HTTP GET requests dispatched through a pool of four concurrent workers.

1. Request the original complete payload.
2. Interrupt the input stream halfway through an update, then request the old payload.
3. Supply the complete new bundle and time its installation.
4. Request the new payload after the successful retry.

A valid response requires both HTTP status 200 and the SHA-256 digest of the expected complete bundle. A truncated response with status 200 is therefore counted as a failure.

The benchmark records valid responses, request rate, median/p95/p99 latency, process CPU time and peak RSS sampled at request completion. CPU and memory measurements cover the Python harness and local HTTP server together.

The experiment measures content availability and integrity after an interrupted update. It does not reproduce the original 2025 Locust workload or establish Raspberry Pi performance.
