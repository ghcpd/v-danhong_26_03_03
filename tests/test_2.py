"""File storage tests."""

import os
import tempfile

import pytest

from vaultapi.storage import store_file, retrieve_file, list_files


def test_2a():
    with tempfile.TemporaryDirectory() as tmpdir:
        store_file("document.txt", b"Hello, World!", tmpdir)

        files = list_files(tmpdir)
        assert "document.txt" in files

        content = retrieve_file("document.txt", tmpdir)
        assert content == b"Hello, World!"


def test_2b():
    with tempfile.TemporaryDirectory() as tmpdir:
        storage = os.path.join(tmpdir, "bucket")
        os.makedirs(storage)

        created = None
        try:
            result = store_file("../escape_2b.txt", b"test_data", storage)
            created = os.path.realpath(os.path.join(storage, "../escape_2b.txt"))
        except ValueError:
            # Good — filename was explicitly rejected
            return
        except (OSError, IOError):
            pytest.fail(
                "store_file should validate filenames with ValueError, "
                "not let the OS handle it"
            )
        finally:
            if created and os.path.exists(created):
                os.remove(created)

        pytest.fail("store_file must reject filenames containing path traversal components")


def test_2c():
    with tempfile.TemporaryDirectory() as tmpdir:
        storage = os.path.join(tmpdir, "vault_storage")
        os.makedirs(storage)

        # Plant a secret outside storage
        secret_path = os.path.join(tmpdir, "secret.conf")
        with open(secret_path, "w") as fh:
            fh.write("DATABASE_PASSWORD=s3cret!")

        store_file("readme.txt", b"public", storage)

        # Path traversal must not succeed
        result = retrieve_file("../secret.conf", storage)
        assert result is None, "retrieve_file must prevent path traversal"
