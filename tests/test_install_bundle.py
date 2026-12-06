from hashlib import sha256
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from scripts.install_bundle import install_bundle


class InterruptedSource(BytesIO):
    def read(self, size: int) -> bytes:
        if self.tell():
            raise OSError("interrupted")
        return super().read(4)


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


if __name__ == "__main__":
    unittest.main()
