"""Database layer tests."""

from vaultapi.db import (
    get_connection,
    init_db,
    create_user,
    get_user,
    get_user_by_id,
)


def test_1a():
    conn = get_connection(":memory:")
    init_db(conn)

    uid = create_user(conn, "alice", "hashed_pw_123", "user")
    assert uid is not None and uid > 0

    user = get_user_by_id(conn, uid)
    assert user is not None
    assert user["username"] == "alice"
    assert user["role"] == "user"

    conn.close()


def test_1b():
    conn = get_connection(":memory:")
    init_db(conn)

    create_user(conn, "admin", "admin_hash", "admin")
    create_user(conn, "regular", "regular_hash", "user")

    # A username that should never match a real user
    crafted = "' OR '1'='1"
    result = get_user(conn, crafted)
    assert result is None, "User lookup must use parameterized queries"

    conn.close()
