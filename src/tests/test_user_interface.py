import os
import sys
import tempfile
import unittest
import sqlite3
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "references"))
import database
import user_interface


class TestKayttoliittyma(unittest.TestCase):
    def setUp(self):
        self.valiaikainen_kansio = tempfile.TemporaryDirectory()
        self.alkuperainen_kansio = os.getcwd()
        os.chdir(self.valiaikainen_kansio.name)
        database.init_db()

    def tearDown(self):
        os.chdir(self.alkuperainen_kansio)
        self.valiaikainen_kansio.cleanup()

    def test_nayttaa_lahteen_tiedot(self):
        database.add_reference("misc", "Ohjelmistotuotanto", "Matti Meikäläinen", 2024)
        tuloste = StringIO()

        with redirect_stdout(tuloste):
            user_interface.show_information()

        self.assertIn("Otsikko: Ohjelmistotuotanto", tuloste.getvalue())
        self.assertIn("Tekijä: Matti Meikäläinen", tuloste.getvalue())
        self.assertIn("Vuosi: 2024", tuloste.getvalue())

    def test_lahteen_lisaaminen_tallentaa_tiedot(self):
        with patch(
            "builtins.input",
            side_effect=["misc", "Ohjelmistotuotanto", "Matti Meikäläinen", "2024"]
        ):
            with redirect_stdout(StringIO()):
                user_interface.add_information()

        lahteet = database.get_references()

        self.assertEqual(len(lahteet), 1)
        self.assertEqual(
            lahteet[0][1:5],
            ("Ohjelmistotuotanto", "Matti Meikäläinen", 2024, "misc")
        )

    def test_valitun_lahteen_poistaminen_poistaa_lahteen(self):
        database.add_reference("misc", "Ohjelmistotuotanto", "Matti Meikäläinen", 2024)
        lahde_id = database.get_references()[0][0]

        with patch("builtins.input", return_value=str(lahde_id)):
            with redirect_stdout(StringIO()):
                user_interface.remove_information()

        self.assertEqual(database.get_references(), [])

    def test_virheellinen_vuosiluku_ei_tallenna_lahdetta(self):
        with patch(
            "builtins.input",
            side_effect=["misc", "Ohjelmistotuotanto", "Matti Meikäläinen", "ei vuosiluku"]
        ):
            with redirect_stdout(StringIO()):
                user_interface.add_information()

        self.assertEqual(database.get_references(), [])

    def test_tyhjasta_lahdelistasta_naytetaan_viesti(self):
        tuloste = StringIO()

        with redirect_stdout(tuloste):
            user_interface.show_information()

        self.assertIn(
            "Ei vielä tallennettuja lähteitä.",
            tuloste.getvalue()
        )

    def test_tyhja_otsikko_ei_tallenna_lahdetta(self):
        with patch(
            "builtins.input",
            side_effect=["misc", "", "Matti Meikäläinen", "2024"]
        ):
            with redirect_stdout(StringIO()):
                user_interface.add_information()

        self.assertEqual(database.get_references(), [])

    def test_tyhja_tekija_ei_tallenna_lahdetta(self):
        with patch(
            "builtins.input",
            side_effect=["misc", "Ohjelmistotuotanto", "", "2024"]
        ):
            with redirect_stdout(StringIO()):
                user_interface.add_information()

        self.assertEqual(database.get_references(), [])

    def test_tietokantavirheesta_naytetaan_virheviesti(self):
        tuloste = StringIO()

        with patch(
            "builtins.input",
            side_effect=["misc", "Ohjelmistotuotanto", "Matti Meikäläinen", "2024"]
        ):
            with patch(
                "user_interface.add_reference",
                side_effect=sqlite3.OperationalError("tietokanta ei käytettävissä")
            ):
                with redirect_stdout(tuloste):
                    user_interface.add_information()

        self.assertIn(
            "Lähteen tallennus epäonnistui.",
            tuloste.getvalue()
        )
        self.assertNotIn("Lähde tallennettu!", tuloste.getvalue())

    def test_bibtex_vienti_tallentaa_lahteen_tiedostoon(self):
        database.add_reference("misc", "Ohjelmistotuotanto", "Matti Meikäläinen", 2024)

        with redirect_stdout(StringIO()):
            user_interface.export_information()

        with open("references.bib", encoding="utf-8") as tiedosto:
            bibtex = tiedosto.read()

        self.assertIn("@misc{lahde1,", bibtex)
        self.assertIn("author = {Matti Meikäläinen}", bibtex)
        self.assertIn("title = {Ohjelmistotuotanto}", bibtex)
        self.assertIn("year = {2024}", bibtex)

    def test_bibtex_vienti_tyhjasta_listasta_ei_luo_tiedostoa(self):
        tuloste = StringIO()

        with redirect_stdout(tuloste):
            user_interface.export_information()

        self.assertIn("Ei lähteitä vietäväksi.", tuloste.getvalue())
        self.assertFalse(os.path.exists("references.bib"))

    def test_bibtex_viennin_hylkäys(self):
        database.add_reference("misc", "Ohjelmistotuotanto", "Matti Meikäläinen", 2024)
        tuloste = StringIO()

        with patch("builtins.open", side_effect=OSError):
            with redirect_stdout(tuloste):
                user_interface.export_information()

        self.assertIn(
            "BibTeX-tiedoston luominen epäonnistui.",
            tuloste.getvalue()
        )

    def test_lahteen_muokkaus_paivittaa_tiedot(self):
        database.add_reference("misc", "Ohjelmistotuotanto", "Matti Meikäläinen", 2024)
        reference_id = database.get_references()[0][0]

        syotteet = [
            str(reference_id),
            "1", "Uusi otsikko",
            "2", "Uusi tekijä",
            "3", "2025",
            "5"
        ]

        with patch("builtins.input", side_effect=syotteet):
            with redirect_stdout(StringIO()):
                user_interface.edit_information()

        references = database.get_references()
        self.assertEqual(
            references[0][1:5],
            ("Uusi otsikko", "Uusi tekijä", 2025, "misc")
        )

    def test_virheelliset_muokkaustiedot_ei_muuta_lahdetta(self):
        database.add_reference("misc", "Ohjelmistotuotanto", "Matti Meikäläinen", 2024)
        reference_id = database.get_references()[0][0]

        syotteet = [
            str(reference_id),
            "1", "   ",
            "2", " ",
            "3", "ei vuosiluku",
            "5"
        ]

        with patch("builtins.input", side_effect=syotteet):
            with redirect_stdout(StringIO()):
                user_interface.edit_information()

        references = database.get_references()
        self.assertEqual(
            references[0][1:5],
            ("Ohjelmistotuotanto", "Matti Meikäläinen", 2024, "misc")
        )

    def test_virheellinen_muokkaus_id_ei_muuta_lahdetta(self):
        database.add_reference("misc", "Ohjelmistotuotanto", "Matti Meikäläinen", 2024)

        with patch("builtins.input", return_value="999"):
            with redirect_stdout(StringIO()):
                user_interface.edit_information()

        references = database.get_references()
        self.assertEqual(
            references[0][1:5],
            ("Ohjelmistotuotanto", "Matti Meikäläinen", 2024, "misc")
        )

    def test_lahteen_viitetyypin_muokkaus_paivittaa_tiedon(self):
        database.add_reference(
            "misc", "Ohjelmistotuotanto", "Matti Meikäläinen", 2024
        )
        reference_id = database.get_references()[0][0]
        syotteet = [str(reference_id), "0", "book", "5"]

        with patch("builtins.input", side_effect=syotteet):
            with redirect_stdout(StringIO()):
                user_interface.edit_information()

        references = database.get_references()
        self.assertEqual(
            references[0][1:5],
            ("Ohjelmistotuotanto", "Matti Meikäläinen", 2024, "book")
        )

    def test_artikkelin_tiedot_viedaan_bibtexiin(self):
        syotteet = [
            "article",
            "Ohjelmoinnin opetus",
            "Matti Meikäläinen",
            "2024",
            "Ohtu-lehti",
            "2",
            "10--20"
        ]

        with patch("builtins.input", side_effect=syotteet):
            with redirect_stdout(StringIO()):
                user_interface.add_information()

        with redirect_stdout(StringIO()):
            user_interface.export_information()

        with open("references.bib", encoding="utf-8") as tiedosto:
            bibtex = tiedosto.read()

        self.assertIn("@article{lahde1,", bibtex)
        self.assertIn("journal = {Ohtu-lehti}", bibtex)
        self.assertIn("volume = {2}", bibtex)
        self.assertIn("pages = {10--20}", bibtex)

    def test_kirjan_tiedot_viedaan_bibtexiin(self):
        syotteet = [
            "book",
            "Hyvä koodi",
            "Matti Meikäläinen",
            "2024",
            "Ohtu-kustannus"
        ]

        with patch("builtins.input", side_effect=syotteet):
            with redirect_stdout(StringIO()):
                user_interface.add_information()

        with redirect_stdout(StringIO()):
            user_interface.export_information()

        with open("references.bib", encoding="utf-8") as tiedosto:
            bibtex = tiedosto.read()

        self.assertIn("@book{lahde1,", bibtex)
        self.assertIn("title = {Hyvä koodi}", bibtex)
        self.assertIn("publisher = {Ohtu-kustannus}", bibtex)

    def test_tuntematon_viitetyyppi_hylataan(self):
        tuloste = StringIO()

        with patch(
            "builtins.input",
            side_effect=["tuntematon", "Testiotsikko", "Matti Meikäläinen"]
        ):
            with redirect_stdout(tuloste):
                user_interface.add_information()

        self.assertEqual(database.get_references(), [])
        self.assertIn("Virheellinen viitetyyppi.", tuloste.getvalue())

    def test_artikkeli_ilman_julkaisua_ei_tallennu(self):
        syotteet = [
            "article", "Testiartikkeli", "Matti Meikäläinen",
            "2024", "", "2", "10--20"
        ]

        with patch("builtins.input", side_effect=syotteet):
            with redirect_stdout(StringIO()):
                user_interface.add_information()

        self.assertEqual(database.get_references(), [])

    def test_kirja_ilman_kustantajaa_ei_tallennu(self):
        syotteet = [
            "book", "Testikirja", "Matti Meikäläinen", "2024", ""
        ]

        with patch("builtins.input", side_effect=syotteet):
            with redirect_stdout(StringIO()):
                user_interface.add_information()

        self.assertEqual(database.get_references(), [])

    def test_artikkelin_ja_kirjan_lisatiedot_naytetaan(self):
        database.add_reference(
            "article",
            "Testiartikkeli",
            "Matti Meikäläinen",
            2024,
            {"journal": "Ohtu-lehti", "volume": "2", "pages": "10--20"}
        )
        database.add_reference(
            "book",
            "Testikirja",
            "Matti Meikäläinen",
            2024,
            {"publisher": "Ohtu-kustannus"}
        )
        tuloste = StringIO()

        with redirect_stdout(tuloste):
            user_interface.show_information()

        self.assertIn("Lehti: Ohtu-lehti", tuloste.getvalue())
        self.assertIn("Vuosikerta: 2", tuloste.getvalue())
        self.assertIn("Sivut: 10--20", tuloste.getvalue())
        self.assertIn("Kustantaja: Ohtu-kustannus", tuloste.getvalue())

    def test_virheellinen_poisto_id_ei_poista_lahdetta(self):
        database.add_reference(
            "misc", "Testilähde", "Matti Meikäläinen", 2024
        )

        with patch("builtins.input", return_value="ei numero"):
            with redirect_stdout(StringIO()):
                user_interface.remove_information()

        self.assertEqual(len(database.get_references()), 1)

    def test_tuntematon_viitetyyppi_hylataan(self):
        tuloste = StringIO()

        with patch(
            "builtins.input",
            side_effect=["tuntematon", "Testiotsikko", "Matti Meikäläinen"]
        ):
            with redirect_stdout(tuloste):
                user_interface.add_information()

        self.assertEqual(database.get_references(), [])
        self.assertIn("Virheellinen viitetyyppi.", tuloste.getvalue())

    def test_artikkeli_ilman_julkaisua_ei_tallennu(self):
        syotteet = [
            "article", "Testiartikkeli", "Matti Meikäläinen",
            "2024", "", "2", "10--20"
        ]

        with patch("builtins.input", side_effect=syotteet):
            with redirect_stdout(StringIO()):
                user_interface.add_information()

        self.assertEqual(database.get_references(), [])

    def test_kirja_ilman_kustantajaa_ei_tallennu(self):
        syotteet = [
            "book", "Testikirja", "Matti Meikäläinen", "2024", ""
        ]

        with patch("builtins.input", side_effect=syotteet):
            with redirect_stdout(StringIO()):
                user_interface.add_information()

        self.assertEqual(database.get_references(), [])

    def test_artikkelin_ja_kirjan_lisatiedot_naytetaan(self):
        database.add_reference(
            "article",
            "Testiartikkeli",
            "Matti Meikäläinen",
            2024,
            {"journal": "Ohtu-lehti", "volume": "2", "pages": "10--20"}
        )
        database.add_reference(
            "book",
            "Testikirja",
            "Matti Meikäläinen",
            2024,
            {"publisher": "Ohtu-kustannus"}
        )
        tuloste = StringIO()

        with redirect_stdout(tuloste):
            user_interface.show_information()

        self.assertIn("Lehti: Ohtu-lehti", tuloste.getvalue())
        self.assertIn("Vuosikerta: 2", tuloste.getvalue())
        self.assertIn("Sivut: 10--20", tuloste.getvalue())
        self.assertIn("Kustantaja: Ohtu-kustannus", tuloste.getvalue())

    def test_virheellinen_poisto_id_ei_poista_lahdetta(self):
        database.add_reference(
            "misc", "Testilähde", "Matti Meikäläinen", 2024
        )

        with patch("builtins.input", return_value="ei numero"):
            with redirect_stdout(StringIO()):
                user_interface.remove_information()

        self.assertEqual(len(database.get_references()), 1)

    def test_muokkauksen_virheellinen_valinta_nayttaa_viestin(self):
        database.add_reference(
            "misc", "Vanha otsikko", "Matti Meikäläinen", 2024
        )
        lahde_id = database.get_references()[0][0]
        tuloste = StringIO()

        with patch(
            "builtins.input",
            side_effect=[str(lahde_id), "9", "5"]
        ):
            with redirect_stdout(tuloste):
                user_interface.edit_information()

        self.assertIn("Toimintoa 9 ei ole olemassa.", tuloste.getvalue())
        self.assertEqual(database.get_references()[0][1], "Vanha otsikko")

    def test_virheellinen_viitetyyppi_sailyttaa_vanhan_tyypin(self):
        database.add_reference(
            "misc", "Otsikko", "Matti Meikäläinen", 2024
        )
        lahde_id = database.get_references()[0][0]

        with patch(
            "builtins.input",
            side_effect=[str(lahde_id), "0", "opinnäyte", "5"]
        ):
            with redirect_stdout(StringIO()):
                user_interface.edit_information()

        self.assertEqual(database.get_references()[0][4], "misc")

    def test_artikkelin_tietojen_muokkaus_paivittaa_tiedot(self):
        with patch(
            "builtins.input",
            side_effect=[
                "article", "Otsikko", "Matti Meikäläinen", "2024",
                "Vanha lehti", "1", "1-10"
            ]
        ):
            with redirect_stdout(StringIO()):
                user_interface.add_information()

        lahde_id = database.get_references()[0][0]

        with patch(
            "builtins.input",
            side_effect=[
                str(lahde_id), "6", "Uusi lehti",
                "7", "2", "8", "2-12", "5"
            ]
        ):
            with redirect_stdout(StringIO()):
                user_interface.edit_information()

        lahde = database.get_references()[0]
        self.assertEqual(lahde[5:8], ("Uusi lehti", "2", "2-12"))

    def test_paavalikon_virheellinen_valinta_nayttaa_viestin(self):
        tuloste = StringIO()

        with patch("builtins.input", side_effect=["x", "7"]):
            with redirect_stdout(tuloste):
                user_interface.start()

        self.assertIn("Virheellinen valinta.", tuloste.getvalue())