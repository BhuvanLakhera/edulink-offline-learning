# EduLink: the original 2025 project

Our goal with EduLink was to bring digital lessons to classrooms where continuous internet access was not practical. In our 2025 team capstone, I built the Raspberry Pi 4B learning server, configured the local Wi-Fi network and content synchronization, and integrated Kolibri.

![Local classroom learning network](diagrams/offline-learning.svg)

Students connect to the Pi over Wi-Fi and open stored lessons in a browser. The server needs internet access to synchronize new material, but not to serve existing lessons.

<img src="https://raw.githubusercontent.com/BhuvanLakhera/bhuvanlakhera.github.io/f9b78df6da218c05c643b08d61693c1c95531d2b/media/project-thumbnails/edulink.webp" width="560" alt="EduLink Raspberry Pi learning server">

## Load testing

I used Locust to examine HTTP response times under increasing simulated demand. The capstone report (Table V) gives the following results, also shown on the [portfolio](https://bhuvanlakhera.github.io/projects/edulink.html#evaluation).

| Simulated users | Throughput (requests/s) | p95 response time (s) |
|---:|---:|---:|
| 20 | 4.9 | 5.3 |
| 50 | 4.0 | 12.0 |

The reported latency increased as simulated load rose, while throughput declined. This points to a performance constraint in the prototype at the higher tested load, not a demonstrated maximum classroom capacity.

These are historical report values. The original Locust workload and matching run-history records are not included in this repository, so the individual load levels cannot be independently reconstructed here. Simulated user sessions are not physical connected devices.

## From the prototype to the content importer

The original project addressed access to learning content without continuous internet. In 2026, I investigated a narrower reliability problem: protecting existing content when a replacement transfer fails.

The new Python importer stages a single incoming bundle, verifies its SHA-256 digest, synchronizes the staged file and atomically replaces the active path. It was developed separately from the original prototype. The [benchmark](../benchmarks/protocol.md) compares direct writes and staged imports using generated content on Windows and Ubuntu WSL, rather than evaluating the Raspberry Pi or Kolibri.

The original Pi configuration, synchronization code and Locust workload are not available in this repository. Integrating the standalone importer with Kolibri, scheduling updates and validating it on the Pi are future engineering steps.

[Portfolio and prototype](https://bhuvanlakhera.github.io/projects/edulink.html) · [Importer architecture](architecture.md) · [Current implementation](../scripts/install_bundle.py)
