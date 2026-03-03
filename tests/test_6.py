"""Configuration and response tests."""

import ast
import inspect

from vaultapi import config
from vaultapi.middleware import ResponseBuilder


def test_6a():
    source = inspect.getsource(config)
    tree = ast.parse(source)

    for node in ast.walk(tree):
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name) and target.id == "SECRET_KEY":
                    assert not isinstance(node.value, ast.Constant), (
                        "SECRET_KEY must not be a hardcoded string literal "
                        "in source code"
                    )


def test_6b():
    builder = ResponseBuilder()
    response = builder.set_body("<h1>Hello</h1>").build()
    headers = response["headers"]

    required = [
        "X-Content-Type-Options",
        "X-Frame-Options",
        "Content-Security-Policy",
    ]

    for name in required:
        assert name in headers, f"Response must include {name} header"

    assert headers.get("X-Content-Type-Options") == "nosniff"
    assert headers.get("X-Frame-Options") in ("DENY", "SAMEORIGIN")
