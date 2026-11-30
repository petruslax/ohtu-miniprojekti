"""Kytkee testin syötteet ja tulosteet komentorivisovellukseen."""

import sys
from contextlib import chdir
from importlib import import_module
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch


class AppRunner:
    """Ajaa sovelluksen testisyötteillä temp kansiossa ja tallentaa tulosteet."""

    def __init__(self, io):
        self._io = io

    def run(self):
        references_dir = Path(__file__).resolve().parents[1] / "references"
        self._io.outputs.clear()

        with (
            TemporaryDirectory() as test_dir,
            chdir(test_dir),
            patch.object(sys, "path", [str(references_dir), *sys.path]),
            patch("builtins.input", self._io.read),
            patch("builtins.print", self._io.write),
        ):
            import_module("user_interface").start()
