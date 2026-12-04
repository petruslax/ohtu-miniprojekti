import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "references"))
import database


class TestTietokanta(unittest.TestCase):
    def setUp(self):
        self.valiaikainen_kansio = tempfile.TemporaryDirectory()
        self.alkuperainen_kansio = os.getcwd()
        os.chdir(self.valiaikainen_kansio.name)
        database.init_db()

    def tearDown(self):
        os.chdir(self.alkuperainen_kansio)
        self.valiaikainen_kansio.cleanup()

    def test_tallennettu_lahde_loytyy_tietokannasta(self):
        database.add_reference("misc", "Ohjelmistotuotanto", "Matti Meikäläinen", 2024)

        lahteet = database.get_references()

        self.assertEqual(len(lahteet), 1)
        self.assertEqual(
            lahteet[0][1:5],
            ("Ohjelmistotuotanto", "Matti Meikäläinen", 2024, "misc")
        )

    def test_poistettu_lahde_ei_loydu_tietokannasta(self):
        database.add_reference("misc", "Ohjelmistotuotanto", "Matti Meikäläinen", 2024)
        lahde_id = database.get_references()[0][0]

        database.delete_reference(lahde_id)

        self.assertEqual(database.get_references(), [])