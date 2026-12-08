# Running EduLink's content importer

Use Python 3.10 or later. No third-party dependencies are needed to import a bundle or run the tests.

Try the interrupted-update example first. From the repository root:

```bash
python -m scripts.demo_interrupted_update
```

To import your own bundle:

```bash
python -m scripts.install_bundle source.bin active.bin EXPECTED_SHA256
```

Provide an existing source file, an active destination path whose parent directory exists, and the expected SHA-256 digest obtained from a trusted publisher.

Run the tests:

```bash
python -m unittest discover -s tests -v
```

The benchmark additionally uses `psutil` to measure CPU time and memory usage. Install it in a virtual environment if needed:

```bash
python -m pip install psutil
python -m benchmarks.run --output benchmark-output/local.json
```

The importer operates on local files and binary streams. It does not configure a Wi-Fi network, download a bundle or start Kolibri.
