"""General-purpose utility functions for VaultAPI."""

import base64
import json
import os
import pickle
import subprocess


def process_file(filepath, output_dir):
    """Copy *filepath* into *output_dir* using subprocess with proper safety.

    Returns ``True`` on success.
    """
    os.makedirs(output_dir, exist_ok=True)
    # Use list form and shell=False to prevent shell injection
    # On Windows, use 'copy', on Unix use 'cp'
    if os.name == 'nt':  # Windows
        cmd = ['copy', filepath, output_dir]
    else:  # Unix-like
        cmd = ['cp', filepath, output_dir]
    
    result = subprocess.run(cmd, shell=False, capture_output=True, text=True)
    return result.returncode == 0


def deserialize_data(data_str, fmt="json"):
    """Deserialize *data_str* according to *fmt* (``json`` only).
    
    Pickle format is rejected for security reasons.
    """
    if fmt == "json":
        return json.loads(data_str)
    elif fmt == "pickle":
        raise ValueError("Pickle deserialization is not allowed for untrusted data")
    else:
        raise ValueError(f"Unsupported format: {fmt}")


def serialize_data(data, fmt="json"):
    """Serialize *data* to a string in the given *fmt*."""
    if fmt == "json":
        return json.dumps(data)
    elif fmt == "pickle":
        return base64.b64encode(pickle.dumps(data)).decode()
    else:
        raise ValueError(f"Unsupported format: {fmt}")


def sanitize_input(text):
    """Strip null bytes and surrounding whitespace from *text*."""
    if not isinstance(text, str):
        raise ValueError("Input must be a string")
    text = text.replace("\x00", "")
    return text.strip()
