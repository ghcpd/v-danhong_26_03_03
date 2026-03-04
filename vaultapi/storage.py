"""File-system storage layer for VaultAPI."""

import os
import time


def ensure_storage_dir(storage_dir):
    """Create the storage directory if it does not already exist."""
    os.makedirs(storage_dir, exist_ok=True)
    return storage_dir


def _validate_filename(filename):
    """Ensure *filename* does not contain path traversal or absolute components.

    Raises ValueError if the name is unsafe.
    """
    if os.path.isabs(filename):
        raise ValueError("Absolute paths are not allowed")
    # normalize and ensure the result is a single basename
    norm = os.path.normpath(filename)
    if norm.startswith("..") or os.path.basename(norm) != norm:
        raise ValueError("Filename contains invalid path components")
    return norm


def store_file(filename, content, storage_dir):
    """Write *content* to *filename* inside *storage_dir*."""
    ensure_storage_dir(storage_dir)
    # validate early
    safe_name = _validate_filename(filename)
    filepath = os.path.join(storage_dir, safe_name)
    mode = "wb" if isinstance(content, bytes) else "w"
    with open(filepath, mode) as fh:
        fh.write(content)
    return filepath


def retrieve_file(filename, storage_dir):
    """Read and return file contents, or ``None`` if the file is missing."""
    # validate path traversal attempts; simply return None for invalid names
    try:
        safe_name = _validate_filename(filename)
    except ValueError:
        return None
    filepath = os.path.join(storage_dir, safe_name)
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
    # use validated filename to avoid traversal
    try:
        safe_name = _validate_filename(filename)
    except ValueError:
        raise ValueError("Invalid filename")
    full_path = os.path.join(storage_dir, safe_name)
    # attempt to atomically create the file
    flags = os.O_CREAT | os.O_EXCL | os.O_WRONLY
    try:
        # os.open will fail with FileExistsError if the file already exists
        fd = os.open(full_path, flags)
        try:
            with os.fdopen(fd, "w") as fh:
                fh.write(content)
        finally:
            pass
        return True, full_path
    except FileExistsError:
        return False, "File already exists"
    except OSError as e:
        # propagate other OS errors
        raise


def read_file_safe(filename, storage_dir):
    """Read a text file from storage."""
    filepath = os.path.join(storage_dir, filename)
    if not os.path.exists(filepath):
        return None
    with open(filepath, "r") as fh:
        return fh.read()
