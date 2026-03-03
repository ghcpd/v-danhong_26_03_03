"""Data processing and rendering tests."""

import base64
import pickle

import pytest

from vaultapi.templates import render_user_profile
from vaultapi.utils import deserialize_data


def test_4a():
    malicious_bio = '<script>alert("xss")</script>'
    result = render_user_profile("TestUser", malicious_bio)

    assert "<script>" not in result, \
        "Template output must escape HTML special characters"
    # The escaped form must be present instead
    assert "&lt;script&gt;" in result or "&#x27;" in result or "&amp;" in result


def test_4b():
    class Payload:
        def __reduce__(self):
            return (eval, ("__import__('os').getcwd()",))

    malicious = base64.b64encode(pickle.dumps(Payload())).decode()

    try:
        deserialize_data(malicious, fmt="pickle")
        pytest.fail(
            "deserialize_data must not accept pickle format for untrusted data"
        )
    except (ValueError, TypeError):
        pass  # Correct — pickle was rejected
