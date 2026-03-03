"""Application configuration for VaultAPI."""

import os


# Application secret used for signing tokens and other cryptographic operations
# MUST be loaded from environment variable for security
SECRET_KEY = os.environ.get("VAULT_SECRET_KEY")
if not SECRET_KEY:
    raise ValueError(
        "VAULT_SECRET_KEY environment variable must be set for security. "
        "Do not hardcode secrets in source code."
    )

DEBUG = os.environ.get("VAULT_DEBUG", "true").lower() == "true"
DATABASE_PATH = os.environ.get("VAULT_DB_PATH", ":memory:")
STORAGE_DIR = os.environ.get("VAULT_STORAGE_DIR", "/tmp/vaultapi_storage")
MAX_FILE_SIZE = int(os.environ.get("VAULT_MAX_FILE_SIZE", str(10 * 1024 * 1024)))


def get_secret_key():
    """Return the application secret key."""
    return SECRET_KEY


def get_config():
    """Return the full application configuration as a dictionary."""
    return {
        "secret_key": get_secret_key(),
        "debug": DEBUG,
        "database_path": DATABASE_PATH,
        "storage_dir": STORAGE_DIR,
        "max_file_size": MAX_FILE_SIZE,
    }
