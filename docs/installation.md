# Local installation

Use Python 3.10 or later. The importer and unit tests use the standard library. The benchmark uses psutil to sample process resources. Run `python -m pip install psutil` in a virtual environment if it is unavailable.

Use `python -m scripts.install_bundle source.bin active.bin EXPECTED_SHA256`. The destination parent must exist. Obtain the expected digest from the trusted publisher of the bundle. The command reads an existing source file. It does not configure networking or start Kolibri.
