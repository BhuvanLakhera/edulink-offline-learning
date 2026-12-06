from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from hashlib import sha256
from http.client import HTTPConnection, IncompleteRead
from http.server import BaseHTTPRequestHandler, HTTPServer
from io import BytesIO
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Event
import unittest
from unittest.mock import patch

from scripts.install_bundle import CHUNK_BYTES, install_bundle


class InterruptedSource(BytesIO):
    def read(self, size: int) -> bytes:
        if self.tell():
            raise OSError("interrupted")
        return super().read(4)


class PausedSource(BytesIO):
    def __init__(self, payload):
        super().__init__(payload)
        self.staged = Event()
        self.resume = Event()

    def read(self, size):
        if self.tell() == CHUNK_BYTES:
            self.staged.set()
            if not self.resume.wait(timeout=5):
                raise TimeoutError("reader did not release the staged update")
        return super().read(size)


class InstallBundleTests(unittest.TestCase):
    def setUp(self):
        private_dir = TemporaryDirectory()
        self.addCleanup(private_dir.cleanup)
        self.directory = Path(private_dir.name)
        self.active = self.directory / "active.bin"
        self.active.write_bytes(b"previous")
        self.payload = b"replacement"
        self.digest = sha256(self.payload).hexdigest()

    def assert_old_restored(self):
        self.assertEqual(self.active.read_bytes(), b"previous")
        self.assertEqual(list(self.directory.iterdir()), [self.active])

    def test_publish_verified_bundle(self):
        install_bundle(BytesIO(self.payload), self.active, self.digest)
        self.assertEqual(self.active.read_bytes(), self.payload)
        self.assertEqual(list(self.directory.iterdir()), [self.active])

    def test_interruption_preserves_previous_bundle(self):
        with self.assertRaisesRegex(OSError, "interrupted"):
            install_bundle(InterruptedSource(self.payload), self.active, self.digest)
        self.assert_old_restored()

    def test_wrong_digest_preserves_previous_bundle(self):
        with self.assertRaisesRegex(ValueError, "mismatch"):
            install_bundle(BytesIO(self.payload), self.active, "0" * 64)
        self.assert_old_restored()

    def test_replace_failure_preserves_previous_bundle(self):
        with patch("scripts.install_bundle.os.replace", side_effect=PermissionError("busy")):
            with self.assertRaisesRegex(PermissionError, "busy"):
                install_bundle(BytesIO(self.payload), self.active, self.digest)
        self.assert_old_restored()

    def test_bad_digest_on_initial_import_leaves_no_payload(self):
        self.active.unlink()
        with self.assertRaisesRegex(ValueError, "64 hexadecimal"):
            install_bundle(BytesIO(self.payload), self.active, "invalid")
        self.assertEqual(list(self.directory.iterdir()), [])


    def test_truncated_bundle_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "mismatch"):
            install_bundle(BytesIO(self.payload[:-1]), self.active, self.digest)
        self.assert_old_restored()

    def test_same_length_corruption_is_rejected(self):
        corrupted = b"X" + self.payload[1:]
        with self.assertRaisesRegex(ValueError, "mismatch"):
            install_bundle(BytesIO(corrupted), self.active, self.digest)
        self.assert_old_restored()

    def test_same_bundle_can_be_installed_repeatedly(self):
        for digest in (self.digest, self.digest.upper()):
            install_bundle(BytesIO(self.payload), self.active, digest)
            self.assertEqual(self.active.read_bytes(), self.payload)
            self.assertEqual(list(self.directory.iterdir()), [self.active])

    def test_interrupted_http_download_can_be_retried(self):
        payload = self.payload

        class TruncatedDownload(BaseHTTPRequestHandler):
            def do_GET(self):
                self.send_response(200)
                self.send_header("Content-Length", str(len(payload)))
                self.end_headers()
                self.wfile.write(payload[:4])

            def log_message(self, *_):
                pass

        with HTTPServer(("127.0.0.1", 0), TruncatedDownload) as server:
            server.timeout = 5
            with ThreadPoolExecutor(max_workers=1) as executor:
                request = executor.submit(server.handle_request)
                with closing(HTTPConnection("127.0.0.1", server.server_port, timeout=5)) as client:
                    client.request("GET", "/bundle")
                    with client.getresponse() as response:
                        self.assertEqual(response.status, 200)
                        with self.assertRaises((ValueError, IncompleteRead)):
                            install_bundle(response, self.active, self.digest)
                request.result(timeout=5)

        self.assert_old_restored()
        install_bundle(BytesIO(payload), self.active, self.digest)
        self.assertEqual(self.active.read_bytes(), payload)
        self.assertEqual(list(self.directory.iterdir()), [self.active])

    def test_concurrent_readers_see_complete_payloads(self):
        payload = b"new!" * CHUNK_BYTES
        digest = sha256(payload).hexdigest()
        source = PausedSource(payload)
        replaced = False

        with self.active.open("rb") as held_reader:
            with ThreadPoolExecutor(max_workers=1) as executor:
                update = executor.submit(install_bundle, source, self.active, digest)
                try:
                    self.assertTrue(source.staged.wait(timeout=5))
                    self.assertEqual(self.active.read_bytes(), b"previous")
                finally:
                    source.resume.set()

                try:
                    update.result(timeout=5)
                    replaced = True
                except PermissionError:
                    # A normal open handle can block replacement on Windows.
                    if os.name != "nt":
                        raise
                    self.assert_old_restored()

                self.assertEqual(held_reader.read(), b"previous")
                self.assertEqual(self.active.read_bytes(), payload if replaced else b"previous")

        if not replaced:
            install_bundle(BytesIO(payload), self.active, digest)
        self.assertEqual(self.active.read_bytes(), payload)
        self.assertEqual(list(self.directory.iterdir()), [self.active])


if __name__ == "__main__":
    unittest.main()
