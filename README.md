# EduLink — Offline Educational Content Delivery

How can students access digital lessons when an internet connection is unreliable or unavailable?

I started working on this problem during my 2025 capstone. Our team built a prototype using a Raspberry Pi 4B and [Kolibri](https://learningequality.org/kolibri/). I worked on the local Wi-Fi network, content synchronization and load testing. Students could open locally stored lessons in a browser without relying on a continuous internet connection.

![Conceptual architecture of the 2025 EduLink prototype: a Raspberry Pi serves stored Kolibri lessons over local Wi-Fi and receives updates when the internet is available.](docs/diagrams/offline-learning.svg)

*2025 team capstone, shown conceptually.* [Prototype photograph and project overview](https://bhuvanlakhera.github.io/projects/edulink.html).

In 2026, I revisited a specific problem with offline content updates: **what happens to the lessons already available if a new content transfer fails halfway through?**

This repository contains the Python content importer I developed to address that problem, together with tests and benchmarks. It is a standalone continuation of EduLink, not the original Raspberry Pi or Kolibri application.

## Keeping content available during updates

Writing a new bundle directly over the existing file can leave the active content incomplete if the input stream fails. Instead, the importer follows four steps:

1. Write the incoming bundle to a temporary file beside the active bundle.
2. Compare its SHA-256 digest with the expected digest from a trusted source.
3. Flush the verified file to the filesystem.
4. Replace the active bundle atomically using `os.replace`.

If a handled read, verification or replacement error occurs, the existing bundle remains available at its original path. A successful retry publishes the complete new bundle.

![Direct writes leave an incomplete active file after an interruption; the standalone importer preserves the old file and publishes a verified new file on retry.](docs/diagrams/interrupted-update.svg)

*2026 standalone importer. The diagram does not depict a deployed Kolibri integration.*

## Results

I compared the importer with a simple direct-write implementation using generated 1 MiB bundles. Each environment ran three matched rounds, with 40 HTTP requests per phase through four concurrent workers. A request counted as successful only if the returned payload matched the expected SHA-256 digest.

| Environment | Direct write: complete after interruption | Guarded importer: complete after interruption |
| --- | ---: | ---: |
| Windows | 0/120 | 120/120 |
| Ubuntu WSL | 0/120 | 120/120 |

Both implementations returned complete updated content in 120/120 requests after a successful retry, in each environment.

The extra integrity check and staging operation come at a cost: median successful retry installation time increased from 1.07 to 4.48 ms on Windows and from 1.29 to 8.19 ms on Ubuntu WSL. The objective here is content integrity, not faster writes.

These are synthetic localhost measurements of the new importer, not Raspberry Pi performance measurements or a comparison against the original capstone implementation.

![Benchmark results: 0 of 120 versus 120 of 120 complete responses in each environment; direct versus guarded median retry times of 1.07 versus 4.48 ms on Windows and 1.29 versus 8.19 ms on Ubuntu WSL.](docs/diagrams/benchmark.svg)

[Benchmark protocol](benchmarks/protocol.md) · [Windows results](benchmarks/results/windows-localhost.json) · [Ubuntu WSL results](benchmarks/results/ubuntu-wsl-localhost.json)

## Try it locally

Python 3.10 or later is required. The importer and unit tests use the standard library.

Try the interrupted-update example without preparing any lesson files:

```bash
git clone https://github.com/BhuvanLakhera/edulink-offline-learning.git
cd edulink-offline-learning
python -m scripts.demo_interrupted_update
```

Expected output:

```text
Before update: lesson bundle v1
After interruption: lesson bundle v1
After retry: lesson bundle v2
```

The [example](scripts/demo_interrupted_update.py) calls the real importer with a generated input stream that fails after the first chunk, checks that the old file and its path are preserved, and retries with the complete new bundle. It uses a temporary directory and requires no server, internet connection, or Raspberry Pi.

To import your own local bundle:

```bash
python -m scripts.install_bundle source.bin active.bin EXPECTED_SHA256
python -m unittest discover -s tests -v
```

Replace `EXPECTED_SHA256` with the trusted digest of the source bundle. The destination directory must already exist.

To run the benchmark:

```bash
python -m pip install psutil
python -m benchmarks.run --output benchmark-output/local.json
```

The ten unit tests cover interrupted transfers, invalid digests, truncated and corrupted bundles, replacement failures, retry, repeated installation and concurrent reading. CI tests the importer on Ubuntu and Windows using Python 3.10 and 3.12.

## Current scope

The importer publishes a single file on a local filesystem supporting atomic replacement. It does not yet download content, manage automatic retries or integrate with Kolibri. On Windows, open file handles may prevent replacement; the caller can retry after the handle closes. Power-loss durability and network filesystems have not been tested.

[Architecture](docs/architecture.md) · [Installation](docs/installation.md) · [Limitations](docs/limitations.md) · [Original EduLink project](docs/original-capstone.md)
