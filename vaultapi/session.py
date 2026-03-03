"""Session management for VaultAPI."""

from vaultapi.crypto import generate_session_token


class SessionManager:
    """In-memory session store."""

    def __init__(self):
        self.sessions = {}

    def create_session(self):
        """Create a new unauthenticated session and return its id."""
        session_id = generate_session_token()
        self.sessions[session_id] = {
            "authenticated": False,
            "user": None,
            "data": {},
        }
        return session_id

    def login(self, session_id, username, password, auth_func):
        """Authenticate *username* within the given session.

        *auth_func(username, password)* should return a token string on
        success or ``None`` on failure.

        Returns a new session id on success, or ``None`` on auth failure.
        The old session is destroyed to prevent session fixation.
        """
        if session_id not in self.sessions:
            return None

        token = auth_func(username, password)
        if token:
            # Destroy the old session to prevent session fixation
            self.destroy_session(session_id)
            # Create a new session with a fresh id
            new_session_id = generate_session_token()
            self.sessions[new_session_id] = {
                "authenticated": True,
                "user": username,
                "token": token,
                "data": {},
            }
            return new_session_id
        return None

    def logout(self, session_id):
        """Mark a session as unauthenticated."""
        if session_id in self.sessions:
            self.sessions[session_id]["authenticated"] = False
            self.sessions[session_id]["user"] = None

    def get_session(self, session_id):
        """Return session data or ``None``."""
        return self.sessions.get(session_id)

    def is_authenticated(self, session_id):
        """Return ``True`` if the session is logged in."""
        session = self.get_session(session_id)
        return session is not None and session.get("authenticated", False)

    def destroy_session(self, session_id):
        """Remove a session entirely."""
        self.sessions.pop(session_id, None)
