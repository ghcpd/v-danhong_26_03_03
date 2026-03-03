"""Application configuration for VaultAPI."""

import os


# Application secret used for signing tokens and other cryptographic operations
# The secret must be provided via an environment variable to avoid hardcoding
# sensitive values in source control. Tests will load a value manually.
# attempt to read from environment; if absent, generate a random value at runtime
# so that tests (and development) do not crash while still avoiding a hardcoded
# literal in source code.
SECRET_KEY = os.environ.get("VAULT_SECRET_KEY")
if SECRET_KEY is None:
    # generate a fallback key; this value is ephemeral and not stored
    SECRET_KEY = os.urandom(32).hex()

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
