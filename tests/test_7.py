"""External input processing tests."""

import os
import tempfile
from unittest.mock import MagicMock, patch

import pytest

from vaultapi.utils import process_file
from vaultapi.xml_handler import parse_xml_document


def test_7a():
    with tempfile.TemporaryDirectory() as tmpdir:
        test_file = os.path.join(tmpdir, "input.txt")
        output_dir = os.path.join(tmpdir, "output")
        os.makedirs(output_dir, exist_ok=True)

        with open(test_file, "w") as fh:
            fh.write("test content")

        with patch("vaultapi.utils.subprocess.run") as mock_run:
            mock_run.return_value = MagicMock(returncode=0)
            process_file(test_file, output_dir)

            args, kwargs = mock_run.call_args

            assert kwargs.get("shell") is not True, (
                "process_file must not use shell=True in subprocess calls"
            )
            assert isinstance(args[0], (list, tuple)), (
                "Command must be passed as a list, not a string"
            )


def test_7b():
    xml_with_entity = (
        '<?xml version="1.0"?>'
        "<!DOCTYPE foo ["
        '  <!ENTITY xxe "expanded_entity_value">'
        "]>"
        "<root>"
        "  <data>&xxe;</data>"
        "</root>"
    )

    try:
        result = parse_xml_document(xml_with_entity)
    except Exception:
        # Parser rejected the dangerous XML — correct behaviour
        return

    # If parsing succeeded, the entity must not have been expanded
    def _collect_text(d):
        texts = []
        if d.get("text"):
            texts.append(d["text"])
        for child in d.get("children", []):
            texts.extend(_collect_text(child))
        return texts

    all_text = _collect_text(result)
    expanded = any("expanded_entity_value" in t for t in all_text)
    assert not expanded, "XML parser must not process entity declarations"

    # Even if the entity was not expanded, DOCTYPE should have been rejected
    pytest.fail("XML parser must reject documents containing DOCTYPE declarations")
