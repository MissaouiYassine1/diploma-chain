import pytest
from backend.app.hashing import sha256_bytes, sha256_stream


KNOWN_ANSWER = "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
EMPTY_HASH = "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"


def test_known_answer():
    assert sha256_bytes(b"abc") == KNOWN_ANSWER


def test_empty_string():
    assert sha256_bytes(b"") == EMPTY_HASH


def test_single_byte_change():
    original = b"abc"
    modified = b"abd"  # last byte changed
    assert sha256_bytes(original) != sha256_bytes(modified)


def test_stream_vs_bytes():
    import io
    data = b"x" * (1024 * 1024)  # 1 Mo
    stream = io.BytesIO(data)
    hash_stream, size_stream = sha256_stream(stream)
    hash_bytes = sha256_bytes(data)
    assert hash_stream == hash_bytes
    assert size_stream == len(data)


def test_hash_length():
    assert len(sha256_bytes(b"test")) == 64