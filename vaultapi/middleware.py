"""HTTP response building and middleware for VaultAPI."""


class ResponseBuilder:
    """Construct an HTTP-like response dictionary."""

    def __init__(self):
        self.headers = {}
        self.body = ""
        self.status_code = 200

    def set_body(self, body):
        self.body = body
        return self

    def set_status(self, code):
        self.status_code = code
        return self

    def add_header(self, key, value):
        self.headers[key] = value
        return self

    def build(self):
        """Return the final response dictionary."""
        response = {
            "status_code": self.status_code,
            "headers": dict(self.headers),
            "body": self.body,
        }
        # default content type
        if "Content-Type" not in response["headers"]:
            response["headers"]["Content-Type"] = "text/html; charset=utf-8"
        # add security headers if not already present
        response["headers"].setdefault("X-Content-Type-Options", "nosniff")
        response["headers"].setdefault("X-Frame-Options", "DENY")
        response["headers"].setdefault(
            "Content-Security-Policy", "default-src 'self'"
        )
        return response
