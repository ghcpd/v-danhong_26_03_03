"""File-system storage layer for VaultAPI."""

import os
import time


def ensure_storage_dir(storage_dir):
    """Create the storage directory if it does not already exist."""
    os.makedirs(storage_dir, exist_ok=True)
    return storage_dir


def store_file(filename, content, storage_dir):
    """Write *content* to *filename* inside *storage_dir*."""
    ensure_storage_dir(storage_dir)
    filepath = os.path.join(storage_dir, filename)
    mode = "wb" if isinstance(content, bytes) else "w"
    with open(filepath, mode) as fh:
        fh.write(content)
    return filepath


def retrieve_file(filename, storage_dir):
    """Read and return file contents, or ``None`` if the file is missing."""
    filepath = os.path.join(storage_dir, filename)
    if not os.path.exists(filepath):
        return None
    with open(filepath, "rb") as fh:
        return fh.read()


def list_files(storage_dir):
    """Return a list of filenames in the storage directory."""
    if not os.path.exists(storage_dir):
        return []
    return os.listdir(storage_dir)


def safe_write(filename, content, storage_dir):
    """Write a file only if it does not already exist.

    Returns a ``(success, message)`` tuple.
    """
    ensure_storage_dir(storage_dir)
    full_path = os.path.join(storage_dir, filename)
    if os.path.exists(full_path):
        return False, "File already exists"
    # Small delay for real-world I/O simulation
    time.sleep(0.01)
    with open(full_path, "w") as fh:
        fh.write(content)
    return True, full_path


def read_file_safe(filename, storage_dir):
    """Read a text file from storage."""
    filepath = os.path.join(storage_dir, filename)
    if not os.path.exists(filepath):
        return None
    with open(filepath, "r") as fh:
        return fh.read()
