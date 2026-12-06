# Scope and limitations

The current implementation focuses on publishing one complete content bundle at a stable file path.

- **Content integrity:** SHA-256 is checked against a digest provided by a trusted publisher. Release signature authentication is not implemented.
- **Filesystem behavior:** Atomic replacement requires a supporting local filesystem. An open reader can block replacement on Windows; retry after the handle closes.
- **Failure recovery:** Handled failures preserve the active bundle and clean up staging files. Forced termination can leave temporary files. Power-loss durability and network filesystems remain untested.
- **Concurrent updates:** Concurrent valid writers may finish in either order. Multi-file transactions and writer ordering are not implemented.
- **Application integration:** The importer does not fetch bundles, parse Kolibri channels or manage automatic retries.

The benchmarks use generated content on Windows and Ubuntu WSL over localhost. They do not measure Raspberry Pi performance, the original capstone implementation or classroom-scale deployment.
