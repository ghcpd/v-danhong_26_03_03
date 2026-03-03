#!/usr/bin/env python
"""Run the full test suite and persist results to logs/test_result.txt."""

import os
import subprocess
import sys


def main():
    project_root = os.path.dirname(os.path.abspath(__file__))
    logs_dir = os.path.join(project_root, "logs")
    os.makedirs(logs_dir, exist_ok=True)

    result = subprocess.run(
        [sys.executable, "-m", "pytest", "tests/", "-v", "--tb=short"],
        capture_output=True,
        text=True,
        cwd=project_root,
    )

    output = result.stdout
    if result.stderr:
        output += "\n" + result.stderr

    output_path = os.path.join(logs_dir, "test_result.txt")
    with open(output_path, "w", encoding="utf-8") as fh:
        fh.write(output)

    print(output)
    return result.returncode


if __name__ == "__main__":
    sys.exit(main())
