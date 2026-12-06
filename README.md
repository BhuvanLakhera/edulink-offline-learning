# EduLink offline content importer

EduLink began in 2025 as a team capstone. A Raspberry Pi hosted the existing Kolibri platform for browser access over local Wi-Fi. The team documented content synchronization and simulated load testing. The original synchronization scripts, service and network configuration, and Locust workload were not recovered.

This independent 2026 continuation addresses one problem. When an update is interrupted, an in-place write can leave readers with a partial bundle. The importer stages a new payload beside the active file, checks its SHA-256 against a trusted digest, flushes the contents, and atomically replaces the active path. The old file stays available during staging. This implementation has no running Kolibri integration.

## Run locally

Use Python 3.10 or later. The importer and tests need only the standard library. Use generated or cleared content, a destination directory that already exists, and an expected SHA-256 from a trusted source.

```text
python -m scripts.install_bundle source.bin active.bin EXPECTED_SHA256
python -m unittest discover -s tests -v
python -m pip install psutil
python -m benchmarks.run --output benchmark-output/local.json
```

## Matched benchmark

Four localhost HTTP workers requested generated 1 MiB bundles over three rounds with 40 requests per phase. Both strategies received the same input and halfway interruption. A request counted as successful only if it received the expected complete bundle. The direct-write strategy is a synthetic comparison, separate from the original capstone.

| Environment | Valid after interruption, direct / guarded | Valid after retry, direct / guarded | Median retry install, direct / guarded |
| --- | ---: | ---: | ---: |
| Windows localhost | 0/120 / 120/120 | 120/120 / 120/120 | 1.07 ms / 4.48 ms |
| Ubuntu WSL localhost | 0/120 / 120/120 | 120/120 / 120/120 | 1.29 ms / 8.19 ms |

Guarding preserved complete content in this workload and increased successful install time. These are host and WSL measurements. The results cover neither Raspberry Pi performance nor a production network. [Protocol](benchmarks/protocol.md) · [Windows data](benchmarks/results/windows-localhost.json) · [WSL data](benchmarks/results/ubuntu-wsl-localhost.json)

## Scope

The installer accepts an existing bundle file or binary stream. It implements no download client, automatic retry policy or multi-file transaction. On Windows a normal open reader can prevent replacement. Retry after the handle closes. Readers must use the active file path rather than staging files. Network filesystems and power-loss recovery are untested.

[Architecture](docs/architecture.md) · [Installation](docs/installation.md) · [Limitations](docs/limitations.md) · [Capstone context](docs/original-capstone.md)
