# Limitations

- The importer publishes one local payload. It does not parse Kolibri channels, fetch bundles, authenticate a release signature or coordinate multiple files.
- The guarantee is file-level visibility through the active path on a local filesystem with atomic same-directory replacement. On Windows an open file can block replacement. A caller can retry after the handle closes. Linux tests use WSL’s local temporary filesystem, and the Windows tests use the host temporary directory.
- Tests cover handled failures. Forced process termination can leave temporary files. Power-loss durability, network filesystems and concurrent writer ordering were outside scope. Concurrent valid writers may finish in either order.
- The operator provides a trusted digest. The benchmark uses generated data over loopback. It does not measure the original capstone, a deployed educational service or Raspberry Pi performance.
