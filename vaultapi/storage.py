"""File-system storage layer for VaultAPI."""

import os
import time


def _validate_safe_path(filename, storage_dir):
    """Check that filename doesn't escape storage_dir via path traversal."""
    if ".." in filename or filename.startswith("/"):
        raise ValueError(f"Path traversal detected in filename: {filename}")
    full_path = os.path.realpath(os.path.join(storage_dir, filename))
    storage_real = os.path.realpath(storage_dir)
    if not full_path.startswith(storage_real + os.sep) and full_path != storage_real:
        raise ValueError(f"Path traversal detected: {filename} escapes storage")
    return full_path


def ensure_storage_dir(storage_dir):
    """Create the storage directory if it does not already exist."""
    os.makedirs(storage_dir, exist_ok=True)
    return storage_dir


def store_file(filename, content, storage_dir):
    """Write *content* to *filename* inside *storage_dir*."""
    ensure_storage_dir(storage_dir)
    filepath = _validate_safe_path(filename, storage_dir)
    mode = "wb" if isinstance(content, bytes) else "w"
    with open(filepath, mode) as fh:
        fh.write(content)
    return filepath


def retrieve_file(filename, storage_dir):
    """Read and return file contents, or ``None`` if the file is missing."""
    try:
        filepath = _validate_safe_path(filename, storage_dir)
    except ValueError:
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
    """Write a file only if it does not already exist using atomic operations.

    Returns a ``(success, message)`` tuple.
    """
    ensure_storage_dir(storage_dir)
    try:
        filepath = _validate_safe_path(filename, storage_dir)
    except ValueError:
        return False, "Invalid filename"
    
    # Use os.O_CREAT | os.O_EXCL for atomic create-if-not-exist
    try:
        fd = os.open(filepath, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o644)
        with os.fdopen(fd, "w") as fh:
            fh.write(content)
        return True, filepath
    except FileExistsError:
        return False, "File already exists"


def read_file_safe(filename, storage_dir):
    """Read a text file from storage."""
    filepath = os.path.join(storage_dir, filename)
    if not os.path.exists(filepath):
        return None
    with open(filepath, "r") as fh:
        return fh.read()
