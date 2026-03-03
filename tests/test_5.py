"""Audit and logging tests."""

import tempfile

from vaultapi.audit import AuditLogger


def test_5a():
    with tempfile.TemporaryDirectory() as tmpdir:
        logger = AuditLogger(tmpdir)

        e1 = logger.log_event(
            "file_access", {"file": "doc.txt", "action": "read"}, user="alice"
        )
        e2 = logger.log_event(
            "file_access", {"file": "img.png", "action": "write"}, user="bob"
        )
        e3 = logger.log_event("system", {"action": "backup"}, user="system")

        # Structure
        assert "timestamp" in e1
        assert e1["event_type"] == "file_access"
        assert e1["user"] == "alice"
        assert e1["details"]["file"] == "doc.txt"

        # Retrieval
        all_entries = logger.get_log_entries()
        assert len(all_entries) == 3

        # Filtering
        access_only = logger.get_log_entries("file_access")
        assert len(access_only) == 2

        system_only = logger.get_log_entries("system")
        assert len(system_only) == 1
        assert system_only[0]["details"]["action"] == "backup"


def test_5b():
    with tempfile.TemporaryDirectory() as tmpdir:
        logger = AuditLogger(tmpdir)

        logger.log_auth("admin", success=True)
        logger.log_auth("unknown_user", success=False)
        logger.log_auth("admin", success=False)

        entries = logger.get_log_entries()
        assert len(entries) >= 3, "All authentication attempts must be logged"

        event_types = [e["event_type"] for e in entries]
        has_failure = any("fail" in et.lower() for et in event_types)
        assert has_failure, "Failed authentication attempts must be logged"
