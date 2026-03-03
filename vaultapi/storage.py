"""File-system storage layer for VaultAPI."""

import os
import time


def ensure_storage_dir(storage_dir):
    """Create the storage directory if it does not already exist."""
    os.makedirs(storage_dir, exist_ok=True)
    return storage_dir


def _validate_filename(filename):
    """Reject filenames containing path traversal components."""
    if os.sep in filename or (os.altsep and os.altsep in filename) or '/' in filename or '..' in filename:
        raise ValueError(f"Invalid filename: {filename!r}")
    if os.path.basename(filename) != filename:
        raise ValueError(f"Invalid filename: {filename!r}")


def store_file(filename, content, storage_dir):
    """Write *content* to *filename* inside *storage_dir*."""
    _validate_filename(filename)
    ensure_storage_dir(storage_dir)
    filepath = os.path.join(storage_dir, filename)
    if os.path.realpath(filepath) != os.path.join(os.path.realpath(storage_dir), filename):
        raise ValueError(f"Invalid filename: {filename!r}")
    mode = "wb" if isinstance(content, bytes) else "w"
    with open(filepath, mode) as fh:
        fh.write(content)
    return filepath


def retrieve_file(filename, storage_dir):
    """Read and return file contents, or ``None`` if the file is missing."""
    try:
        _validate_filename(filename)
    except ValueError:
        return None
    filepath = os.path.join(storage_dir, filename)
    if os.path.realpath(filepath) != os.path.join(os.path.realpath(storage_dir), filename):
        return None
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
    try:
        fd = os.open(full_path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError:
        return False, "File already exists"
    try:
        os.write(fd, content.encode() if isinstance(content, str) else content)
    finally:
        os.close(fd)
    return True, full_path


def read_file_safe(filename, storage_dir):
    """Read a text file from storage."""
    filepath = os.path.join(storage_dir, filename)
    if not os.path.exists(filepath):
        return None
    with open(filepath, "r") as fh:
        return fh.read()
