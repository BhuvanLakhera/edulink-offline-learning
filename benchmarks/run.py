"""Run a matched, localhost-only content-integrity experiment."""
from argparse import ArgumentParser
from concurrent.futures import ThreadPoolExecutor
from functools import partial
from hashlib import sha256
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO
import json
import math
from pathlib import Path
import platform
from tempfile import TemporaryDirectory
from threading import Thread
from time import perf_counter, process_time
from urllib.request import urlopen

import psutil

from scripts.install_bundle import CHUNK_BYTES, install_bundle

BYTES = 1024 * 1024
CLIENTS = 4
REQUESTS = 40
ROUNDS = 3


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass


class InterruptedSource(BytesIO):
    def read(self, size: int) -> bytes:
        if self.tell() >= BYTES // 2:
            raise OSError("simulated upstream interruption")
        return super().read(size)


def direct_write(source, destination, _expected_sha256):
    """Comparison strategy for the same synthetic case."""
    with destination.open("wb") as output:
        while chunk := source.read(CHUNK_BYTES):
            output.write(chunk)


def request(url, expected, process):
    start = perf_counter()
    try:
        with urlopen(url, timeout=5) as response:
            digest = sha256(response.read()).hexdigest()
            valid = response.status == 200 and digest == expected
    except OSError:
        valid = False
    return valid, (perf_counter() - start) * 1000, process.memory_info().rss


def workload(url, expected):
    process = psutil.Process()
    cpu, start = process_time(), perf_counter()
    with ThreadPoolExecutor(max_workers=CLIENTS) as pool:
        usage = list(pool.map(lambda _: request(url, expected, process), range(REQUESTS)))
    elapsed = perf_counter() - start
    ok = sum(valid for valid, _, _ in usage)
    latency = sorted(ms for _, ms, _ in usage)
    return {
        "requests": REQUESTS,
        "valid_payloads": ok,
        "failures": REQUESTS - ok,
        "success_rate": ok / REQUESTS,
        "requests_per_second": round(REQUESTS / elapsed, 2),
        "latency_ms": {
            label: round(latency[math.ceil(q * REQUESTS) - 1], 2)
            for label, q in (("median", 0.50), ("p95", 0.95), ("p99", 0.99))
        },
        "process_cpu_seconds": round(process_time() - cpu, 4),
        "peak_at_request_completion_rss_bytes": max(rss for _, _, rss in usage),
    }


def trial(install):
    old, new = b"A" * BYTES, b"B" * BYTES
    old_hash, new_hash = sha256(old).hexdigest(), sha256(new).hexdigest()
    with TemporaryDirectory() as directory:
        folder = Path(directory)
        active = folder / "lesson.bin"
        active.write_bytes(old)
        with ThreadingHTTPServer(("127.0.0.1", 0), partial(QuietHandler, directory=directory)) as server:
            thread = Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                url = f"http://127.0.0.1:{server.server_port}/lesson.bin"
                before = workload(url, old_hash)
                try:
                    install(InterruptedSource(new), active, new_hash)
                except OSError as error:
                    if str(error) != "simulated upstream interruption":
                        raise
                else:
                    raise AssertionError("interruption was not raised")
                interrupted = workload(url, old_hash)
                start = perf_counter()
                install(BytesIO(new), active, new_hash)
                recovery_ms = round((perf_counter() - start) * 1000, 2)
                recovered = workload(url, new_hash)
            finally:
                server.shutdown()
                thread.join()
    return {"before": before, "interrupted": interrupted, "recovery_install_ms": recovery_ms, "recovered": recovered}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    samples = []
    implementations = [("direct_write", direct_write), ("guarded", install_bundle)]
    for index in range(ROUNDS):
        order = implementations if index % 2 == 0 else list(reversed(implementations))
        for name, impl in order:
            samples.append({"round": index + 1, "implementation": name, **trial(impl)})
    data = {
        "environment": {"system": platform.system(), "machine": platform.machine(), "python": platform.python_version()},
        "config": {"payload_bytes": BYTES, "workers": CLIENTS, "requests_per_phase": REQUESTS, "rounds": ROUNDS},
        "samples": samples,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
