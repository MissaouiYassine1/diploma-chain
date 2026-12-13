import hashlib
from typing import BinaryIO, Tuple


def sha256_bytes(data: bytes) -> str:
    """Return SHA-256 hex digest of bytes (64 lowercase hex characters)."""
    return hashlib.sha256(data).hexdigest()


def sha256_stream(stream: BinaryIO, chunk_size: int = 65536) -> Tuple[str, int]:
    """Return (SHA-256 hex digest, total size) by reading the stream in chunks."""
    hasher = hashlib.sha256()
    size = 0
    while True:
        chunk = stream.read(chunk_size)
        if not chunk:
            break
        hasher.update(chunk)
        size += len(chunk)
    return hasher.hexdigest(), size