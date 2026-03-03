"""Audit logging subsystem for VaultAPI."""

import json
import os
from datetime import datetime


class AuditLogger:
    """Append-only structured audit log backed by a JSON-lines file."""

    def __init__(self, log_dir=None):
        self.log_dir = log_dir or os.path.join(os.getcwd(), "audit_logs")
        os.makedirs(self.log_dir, exist_ok=True)
        self.log_file = os.path.join(self.log_dir, "audit.log")

    # ------------------------------------------------------------------
    # Core API
    # ------------------------------------------------------------------

    def log_event(self, event_type, details, user=None):
        """Persist a structured event and return the entry dict."""
        entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "event_type": event_type,
            "details": details,
            "user": user,
        }
        with open(self.log_file, "a") as fh:
            fh.write(json.dumps(entry) + "\n")
        return entry

    def log_access(self, resource, user, action="read"):
        """Record a resource-access event."""
        return self.log_event(
            "access", {"resource": resource, "action": action}, user=user
        )

    def log_auth(self, username, success):
        """Record an authentication attempt.

        Both successes and failures are recorded so that audit logs remain
        complete and cannot be tampered with by attackers who know valid
        credentials.
        """
        if success:
            return self.log_event(
                "auth_success", {"username": username}, user=username
            )
        else:
            return self.log_event(
                "auth_failure", {"username": username}, user=username
            )

    # ------------------------------------------------------------------
    # Queries
    # ------------------------------------------------------------------

    def get_log_entries(self, event_type=None):
        """Return stored entries, optionally filtered by *event_type*."""
        entries = []
        if not os.path.exists(self.log_file):
            return entries
        with open(self.log_file, "r") as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                entry = json.loads(line)
                if event_type is None or entry.get("event_type") == event_type:
                    entries.append(entry)
        return entries
