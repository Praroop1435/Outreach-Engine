"""Regression guard for the uvicorn dependency floor.

uvicorn 0.55.0 is the first release with the security/compatibility fixes this
project relies on (Python >= 3.11 baseline, raw_path access logging, safer
request-target and header handling). This test exercises the existing project
metadata, so it fails while the old pin is in place and passes once uvicorn is
upgraded to 0.55.0 or newer.
"""

import re
import tomllib
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
MIN_UVICORN = (0, 55, 0)


def _version_tuple(value: str) -> tuple[int, int, int]:
    parts = [int(p) for p in re.findall(r"\d+", value.split("+")[0])[:3]]
    return tuple(parts + [0] * (3 - len(parts)))


class UvicornVersionTest(unittest.TestCase):
    def test_uvicorn_is_pinned_to_at_least_0_55_0(self):
        pyproject = tomllib.loads((REPO_ROOT / "pyproject.toml").read_text())
        uvicorn_reqs = [
            dep
            for dep in pyproject["project"]["dependencies"]
            if dep.lower().startswith("uvicorn")
        ]
        self.assertEqual(len(uvicorn_reqs), 1, "expected exactly one uvicorn requirement")
        specifier = uvicorn_reqs[0].split(">=", 1)[1]
        self.assertGreaterEqual(
            _version_tuple(specifier),
            MIN_UVICORN,
            f"pyproject.toml still requires uvicorn {specifier}",
        )

        lock = tomllib.loads((REPO_ROOT / "uv.lock").read_text())
        locked = [pkg["version"] for pkg in lock["package"] if pkg["name"] == "uvicorn"]
        self.assertEqual(len(locked), 1, "expected exactly one locked uvicorn package")
        self.assertGreaterEqual(
            _version_tuple(locked[0]),
            MIN_UVICORN,
            f"uv.lock still resolves uvicorn {locked[0]}",
        )


if __name__ == "__main__":
    unittest.main()
