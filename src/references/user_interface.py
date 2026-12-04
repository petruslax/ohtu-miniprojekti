"""Lähdeviitteiden komentorivikäyttöliittymä."""

import sqlite3
from datetime import datetime


from database import (
    init_db,
    add_reference,
    get_references,
    delete_reference,
    edit_reference,
)


def add_information():
    """Lisää uuden lähteen."""

    print("\nLisää uusi lähde")
    print("----------------")

    reference_type = input("Viitetyyppi (article/book/misc): ").strip().lower()
    title = input("Otsikko: ").strip()
    author = input("Tekijä: ").strip()

    if not reference_type or not title or not author:
        print("Viitetyyppi, otsikko ja tekijä eivät saa olla tyhjiä.")
        return

    if reference_type not in ("article", "book", "misc"):
        print("Virheellinen viitetyyppi.")
        return

    try:
        year = int(input("Julkaisuvuosi: "))
    except ValueError:
        print("Virheellinen vuosiluku!")
        return

    journal = None
    volume = None
    pages = None
    publisher = None

    if reference_type == "article":
        journal = input("Lehti tai julkaisu: ").strip()
        volume = input("Vuosikerta: ").strip()
        pages = input("Sivut: ").strip()

        if not journal or not volume or not pages:
            print("Artikkelin lehti, vuosikerta ja sivut eivät saa olla tyhjiä.")
            return

    elif reference_type == "book":
        publisher = input("Kustantaja: ").strip()

        if not publisher:
            print("Kustantaja ei saa olla tyhjä.")
            return

    try:
        add_reference(
            reference_type, title, author, year,
            journal, volume, pages, publisher
        )
    except sqlite3.Error:
        print("Lähteen tallennus epäonnistui.")
        return

    print("\nLähde tallennettu!")


def show_information():
    """Näyttää tallennetut lähteet."""

    references = get_references()

    print("\nTallennetut lähteet")
    print("-------------------")

    if not references:
        print("Ei vielä tallennettuja lähteitä.")
        return

    for reference in references:
        (
            reference_id,
            title,
            author,
            year,
            reference_type,
            journal,
            volume,
            pages,
            publisher
        ) = reference

        details = ""
        if reference_type == "article":
            details = (
                f" | Lehti: {journal}"
                f" | Vuosikerta: {volume}"
                f" | Sivut: {pages}"
            )
        elif reference_type == "book":
            details = f" | Kustantaja: {publisher}"

        print(
            f"ID: {reference_id} | "
            f"Viitetyyppi: {reference_type} | "
            f"Otsikko: {title} | "
            f"Tekijä: {author} | "
            f"Vuosi: {year}"
            f"{details}"
        )


def remove_information():
    """Poistaa valitun lähteen."""

    show_information()
    references = get_references()

    if not references:
        return

    try:
        reference_id = int(input("\nAnna poistettavan lähteen ID: "))
    except ValueError:
        print("Virheellinen ID!")
        return

    delete_reference(reference_id)
    print("Lähteen poistopyyntö suoritettu.")


def edit_information():
    """Muokkaa tallennetun lähteen tietoja."""

    show_information()
    references = get_references()

    if not references:
        return

    try:
        reference_id = int(input("\nAnna muokattavan lähteen ID: "))
    except ValueError:
        print("Virheellinen ID!")
        return

    selected_reference = next(
        (reference for reference in references if reference[0] == reference_id),
        None
    )

    if selected_reference is None:
        print("Virheellinen ID!")
        return

    reference_type = selected_reference[4]

    while True:
        print("\nMitä haluat muokata?")
        print("0. Muokkaa viitetyyppiä")
        print("1. Muokkaa otsikkoa")
        print("2. Muokkaa tekijää")
        print("3. Muokkaa vuotta")

        if reference_type == "article":
            print("6. Muokkaa lehteä tai julkaisua")
            print("7. Muokkaa vuosikertaa")
            print("8. Muokkaa sivuja")
        elif reference_type == "book":
            print("9. Muokkaa kustantajaa")

        print("4. Näytä lähteet")
        print("5. Lopeta muokkaus")

        choice = input("\nValitse toiminto: ")

        if choice == "0":
            new_type = input("\nAnna uusi viitetyyppi: ").strip().lower()
            if new_type not in ("article", "book", "misc"):
                print("Virheellinen viitetyyppi.")
            else:
                edit_reference(reference_id, reference_type=new_type)
                reference_type = new_type

        elif choice == "1":
            title = input("\nAnna uusi otsikko: ").strip()
            if is_it_empty(title):
                print("Otsikko ei saa olla tyhjä.")
            else:
                edit_reference(reference_id, title=title)

        elif choice == "2":
            author = input("\nAnna uusi tekijä: ").strip()
            if is_it_empty(author):
                print("Tekijä ei saa olla tyhjä.")
            else:
                edit_reference(reference_id, author=author)

        elif choice == "3":
            year = input("\nAnna uusi vuosi: ").strip()
            if is_year(year):
                edit_reference(reference_id, year=int(year))
            else:
                print("Virheellinen vuosi.")

        elif choice == "6" and reference_type == "article":
            journal = input("\nAnna lehden tai julkaisun nimi: ").strip()
            if is_it_empty(journal):
                print("Lehden tai julkaisun nimi ei saa olla tyhjä.")
            else:
                edit_reference(reference_id, journal=journal)

        elif choice == "7" and reference_type == "article":
            volume = input("\nAnna vuosikerta: ").strip()
            if is_it_empty(volume):
                print("Vuosikerta ei saa olla tyhjä.")
            else:
                edit_reference(reference_id, volume=volume)

        elif choice == "8" and reference_type == "article":
            pages = input("\nAnna sivut: ").strip()
            if is_it_empty(pages):
                print("Sivut eivät saa olla tyhjät.")
            else:
                edit_reference(reference_id, pages=pages)

        elif choice == "9" and reference_type == "book":
            publisher = input("\nAnna kustantaja: ").strip()
            if is_it_empty(publisher):
                print("Kustantaja ei saa olla tyhjä.")
            else:
                edit_reference(reference_id, publisher=publisher)

        elif choice == "4":
            show_information()

        elif choice == "5":
            print("Muokkaus lopetettu.")
            break

        else:
            print(f"Toimintoa {choice} ei ole olemassa.")


def is_year(year):
    """Tarkistaa, että vuosiluku on kelvollinen."""

    try:
        value = int(year.strip())
    except (AttributeError, ValueError):
        return False

    return 1000 <= value <= datetime.now().year


def is_it_empty(word):
    """Palauttaa True, jos merkkijono on tyhjä tai pelkkää välilyöntiä."""

    return not word.strip()


def export_information():
    """Vie tallennetut lähteet BibTeX-muotoiseen tiedostoon."""

    references = get_references()

    if not references:
        print("Ei lähteitä vietäväksi.")
        return

    bibtex_entries = []

    for (
        reference_id,
        title,
        author,
        year,
        reference_type,
        journal,
        volume,
        pages,
        publisher
    ) in references:
        fields = [
            ("author", author),
            ("title", title),
        ]

        if reference_type == "article":
            fields.extend([
                ("journal", journal),
                ("year", year),
                ("volume", volume),
                ("pages", pages),
            ])
        elif reference_type == "book":
            fields.extend([
                ("year", year),
                ("publisher", publisher),
            ])
        else:
            fields.append(("year", year))

        entry_lines = [f"@{reference_type}{{lahde{reference_id},"]
        for index, (field, value) in enumerate(fields):
            comma = "," if index < len(fields) - 1 else ""
            entry_lines.append(f"  {field} = {{{value}}}{comma}")
        entry_lines.append("}")

        bibtex_entries.append("\n".join(entry_lines))

    try:
        with open("references.bib", "w", encoding="utf-8") as bibtex_file:
            bibtex_file.write("\n\n".join(bibtex_entries))
    except OSError:
        print("BibTeX-tiedoston luominen epäonnistui.")
        return

    print("Lähteet tallennettu tiedostoon references.bib.")


def start():
    """Käynnistää komentorivinäkymän."""

    init_db()

    while True:
        print("\n==========================")
        print(" UPEE JA MAHTI LÄHDEVIITTEIDEN HALLINTA")
        print("==========================")
        print("1. Lisää uusi lähde")
        print("2. Tutki tallennettuja lähteitä")
        print("3. Poista lähde")
        print("4. Muokkaa lähteitä")
        print("5. Luo BibTeX-tiedosto")
        print("6. Lopeta")

        choice = input("\nValitse toiminto: ")

        if choice == "1":
            add_information()
        elif choice == "2":
            show_information()
        elif choice == "3":
            remove_information()
        elif choice == "4":
            edit_information()
        elif choice == "5":
            export_information()
        elif choice == "6":
            print("Ohjelma suljetaan.")
            break
        else:
            print("Virheellinen valinta.")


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
        references[0][1:],
        ("Ohjelmistotuotanto", "Matti Meikäläinen", 2024, "book")
    )
