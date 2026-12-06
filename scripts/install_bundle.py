"""Publish a verified local payload at a stable path."""
from argparse import ArgumentParser
from hashlib import sha256
import os
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import BinaryIO

CHUNK_BYTES = 64 * 1024


def install_bundle(source: BinaryIO, destination: Path, expected_sha256: str) -> None:
    expected = expected_sha256.lower()
    if len(expected) != 64 or any(c not in "0123456789abcdef" for c in expected):
        raise ValueError("expected SHA-256 must contain 64 hexadecimal characters")

    checksum = sha256()
    staged = None
    try:
        with NamedTemporaryFile(
            dir=destination.parent, prefix=f".{destination.name}.", suffix=".part", delete=False
        ) as output:
            staged = Path(output.name)
            while chunk := source.read(CHUNK_BYTES):
                output.write(chunk)
                checksum.update(chunk)
            if checksum.hexdigest() != expected:
                raise ValueError("bundle SHA-256 mismatch")
            output.flush()
            os.fsync(output.fileno())

        os.replace(staged, destination)
    finally:
        if staged is not None:
            staged.unlink(missing_ok=True)


def main() -> None:
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    parser.add_argument("sha256")
    args = parser.parse_args()
    try:
        with args.source.open("rb") as source:
            install_bundle(source, args.destination, args.sha256)
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
