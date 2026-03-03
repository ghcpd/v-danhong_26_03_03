"""Complex integration tests."""

import inspect
import os
import tempfile
import threading

from vaultapi.crypto import generate_session_token
from vaultapi.db import (
    get_connection,
    init_db,
    create_user,
    check_permission,
)
from vaultapi.session import SessionManager
from vaultapi.storage import safe_write


def test_8a():
    with tempfile.TemporaryDirectory() as tmpdir:
        results = []
        barrier = threading.Barrier(5, timeout=10)

        def attempt_write(content):
            barrier.wait()
            try:
                success, _ = safe_write("shared_file.txt", content, tmpdir)
                results.append(success)
            except Exception:
                results.append(False)

        threads = [
            threading.Thread(target=attempt_write, args=(f"writer_{i}",))
            for i in range(5)
        ]
        for t in threads:
            t.start()
        for t in threads:
            t.join(timeout=15)

        success_count = sum(1 for r in results if r)
        assert success_count == 1, (
            f"Expected exactly 1 successful write, got {success_count} "
            "(race condition detected)"
        )


def test_8b():
    manager = SessionManager()

    initial_session = manager.create_session()
    assert manager.is_authenticated(initial_session) is False

    def mock_auth(user, pw):
        return "valid_token" if user == "admin" and pw == "password" else None

    post_auth = manager.login(initial_session, "admin", "password", mock_auth)
    assert post_auth is not None

    # Session id must change after authentication
    assert post_auth != initial_session, (
        "Session identifier must be regenerated after authentication"
    )

    # Old session must be gone
    assert manager.is_authenticated(initial_session) is False, (
        "Pre-authentication session must be invalidated"
    )

    assert manager.is_authenticated(post_auth) is True


def test_8c():
    source = inspect.getsource(generate_session_token)

    insecure = [
        "random.choice",
        "random.randint",
        "random.random",
        "random.sample",
    ]
    for pat in insecure:
        assert pat not in source, (
            f"Token generation must not use predictable PRNG ({pat})"
        )

    secure = ["secrets", "os.urandom", "SystemRandom"]
    assert any(s in source for s in secure), (
        "Token generation must use a cryptographically secure random source"
    )


def test_8d():
    conn = get_connection(":memory:")
    init_db(conn)

    uid = create_user(conn, "regular_user", "hash", "user")

    # Caller-supplied role must be ignored
    assert check_permission(conn, uid, role="admin") is False, (
        "check_permission must use the stored role, not the caller parameter"
    )

    assert check_permission(conn, uid) is False

    admin_id = create_user(conn, "admin_user", "hash", "admin")
    assert check_permission(conn, admin_id) is True

    # Downgrade attempt via parameter must also be ignored
    assert check_permission(conn, admin_id, role="user") is True, (
        "check_permission must always consult the database"
    )

    conn.close()
