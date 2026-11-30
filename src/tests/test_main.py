import runpy
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "references"))


class TestPaaohjelma(unittest.TestCase):
    def test_paaohjelma_kaynnistaa_kayttoliittyman(self):
        with patch("user_interface.start") as start:
            runpy.run_module("main", run_name="__main__")
            start.assert_called_once()

    def test_paaohjelman_tuonti_ei_kaynnista_kayttoliittymaa(self):
        with patch("user_interface.start") as start:
            runpy.run_module("main")
            start.assert_not_called()

    def test_paaohjelma_sulkeutuu_lopetusvalinnalla(self):
        with (
            patch("user_interface.init_db"),
            patch("builtins.input", side_effect=["6"]),
            patch("builtins.print") as tulosta,
        ):
            runpy.run_module("main", run_name="__main__")

        tulosta.assert_any_call("Ohjelma suljetaan.")
