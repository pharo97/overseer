"""Shared helpers for the Overseer test suite. Standard library only."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PY = sys.executable


def run(cmd, cwd=None, env=None, stdin=None, timeout=60):
    full_env = os.environ.copy()
    full_env.update(env or {})
    return subprocess.run(cmd, cwd=cwd, env=full_env, input=stdin, capture_output=True, text=True, timeout=timeout)


def script(*parts):
    return str(ROOT.joinpath(*parts))


def write(path, text):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


class TempDirCase(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="overseer-test-"))

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)


def needs(binary):
    return unittest.skipUnless(shutil.which(binary), f"{binary} not installed")


def load_json(text):
    return json.loads(text) if text.strip() else None
