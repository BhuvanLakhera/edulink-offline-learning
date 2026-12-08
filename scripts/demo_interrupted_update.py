"""Demonstrate preservation and retry using generated local bytes."""
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory

from scripts.install_bundle import install_bundle


class InterruptedStream(BytesIO):
    def read(self, size: int = -1) -> bytes:
        if self.tell():
            raise OSError("simulated input interruption")
        return super().read(min(size, 6) if size >= 0 else 6)


def main() -> None:
    old = b"lesson bundle v1\n"
    new = b"lesson bundle v2\n"
    digest = sha256(new).hexdigest()

    with TemporaryDirectory() as directory:
        active = Path(directory) / "active.bin"
        active.write_bytes(old)
        print("Before update:", active.read_bytes().decode().strip())
        try:
            install_bundle(InterruptedStream(new), active, digest)
        except OSError as error:
            if str(error) != "simulated input interruption":
                raise
        else:
            raise RuntimeError("Expected an interrupted update")
        if active.read_bytes() != old or list(active.parent.iterdir()) != [active]:
            raise RuntimeError("Interrupted update did not preserve the original bundle")
        print("After interruption:", active.read_bytes().decode().strip())

        install_bundle(BytesIO(new), active, digest)
        if active.read_bytes() != new:
            raise RuntimeError("Retry did not publish the new bundle")
        print("After retry:", active.read_bytes().decode().strip())


if __name__ == "__main__":
    main()
