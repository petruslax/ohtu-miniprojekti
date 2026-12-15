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
        print(
            "Viitetyyppi, otsikko ja tekijä eivät saa olla tyhjiä."
        )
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
            print(
                "Artikkelin lehti, vuosikerta ja sivut eivät saa olla tyhjiä."
            )
            return

    elif reference_type == "book":
        publisher = input("Kustantaja: ").strip()

        if not publisher:
            print("Kustantaja ei saa olla tyhjä.")
            return

    details = {}
    if reference_type == "article":
        details = {
            "journal": journal,
            "volume": volume,
            "pages": pages
        }
    elif reference_type == "book":
        details = {"publisher": publisher}

    try:
        add_reference(reference_type, title, author, year, details)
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

    _print_references(references)


def hae():
    """Hakee lähteitä otsikon, tekijän tai julkaisuvuoden perusteella."""
    search_term = input("Otsikko, tekijä tai julkaisuvuosi: ")
    search_term = search_term.strip().casefold()
    if not search_term:
        print("Hakusana ei saa olla tyhjä.")
        return

    matches = []
    for reference in get_references():
        title, author, year = reference[1:4]
        if (
            search_term in title.casefold()
            or search_term in author.casefold()
            or search_term == str(year)
        ):
            matches.append(reference)

    if not matches:
        print("Hakutuloksia ei löytynyt.")
        return

    _print_references(matches)


def _print_references(references):
    """Tulostaa annetut lähteet."""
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


def _edit_field(reference_id, field, prompt, error_message):
    """Päivittää ei-tyhjän tekstikentän."""
    value = input(prompt).strip()
    if is_it_empty(value):
        print(error_message)
        return

    edit_reference(reference_id, {field: value})


def _edit_year(reference_id):
    """Päivittää vuoden, jos se on kelvollinen."""
    year = input("\nAnna uusi vuosi: ").strip()
    if not is_year(year):
        print("Virheellinen vuosi.")
        return

    edit_reference(reference_id, {"year": int(year)})


def _edit_type(reference_id):
    """Päivittää viitetyypin, jos se on tuettu."""
    new_type = input("\nAnna uusi viitetyyppi: ").strip().lower()
    if new_type not in ("article", "book", "misc"):
        print("Virheellinen viitetyyppi.")
        return None

    edit_reference(reference_id, {"reference_type": new_type})
    return new_type


def _show_edit_menu(reference_type):
    """Näyttää viitetyypille sopivat muokkausvalinnat."""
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


def _edit_actions(reference_id, reference_type):
    """Palauttaa viitetyypille sopivat muokkaustoiminnot."""
    actions = {
        "0": lambda: _edit_type(reference_id),
        "1": lambda: _edit_field(
            reference_id,
            "title",
            "\nAnna uusi otsikko: ",
            "Otsikko ei saa olla tyhjä."
        ),
        "2": lambda: _edit_field(
            reference_id,
            "author",
            "\nAnna uusi tekijä: ",
            "Tekijä ei saa olla tyhjä."
        ),
        "3": lambda: _edit_year(reference_id)
    }

    if reference_type == "article":
        actions.update({
            "6": lambda: _edit_field(
                reference_id,
                "journal",
                "\nAnna lehden tai julkaisun nimi: ",
                "Lehden tai julkaisun nimi ei saa olla tyhjä."
            ),
            "7": lambda: _edit_field(
                reference_id,
                "volume",
                "\nAnna vuosikerta: ",
                "Vuosikerta ei saa olla tyhjä."
            ),
            "8": lambda: _edit_field(
                reference_id,
                "pages",
                "\nAnna sivut: ",
                "Sivut eivät saa olla tyhjät."
            )
        })
    elif reference_type == "book":
        actions["9"] = lambda: _edit_field(
            reference_id,
            "publisher",
            "\nAnna kustantaja: ",
            "Kustantaja ei saa olla tyhjä."
        )

    return actions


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

    selected = next(
        (
            reference for reference in references
            if reference[0] == reference_id
        ),
        None
    )
    if selected is None:
        print("Virheellinen ID!")
        return

    reference_type = selected[4]

    while True:
        _show_edit_menu(reference_type)
        choice = input("\nValitse toiminto: ")

        if choice == "5":
            print("Muokkaus lopetettu.")
            break
        if choice == "4":
            show_information()
            continue

        action = _edit_actions(reference_id, reference_type).get(choice)
        if action is None:
            print(f"Toimintoa {choice} ei ole olemassa.")
        elif choice == "0":
            reference_type = action() or reference_type
        else:
            action()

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


def _format_reference_bibtex(reference):
    """Muotoilee yhden lähteen BibTeX-merkinnäksi."""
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

    fields = [
        ("author", author),
        ("title", title)
    ]

    if reference_type == "article":
        fields.extend([
            ("journal", journal),
            ("year", year),
            ("volume", volume),
            ("pages", pages)
        ])
    elif reference_type == "book":
        fields.extend([
            ("year", year),
            ("publisher", publisher)
        ])
    else:
        fields.append(("year", year))

    formatted_fields = [
        f"  {field} = {{{value}}}"
        f"{',' if index < len(fields) - 1 else ''}"
        for index, (field, value) in enumerate(fields)
    ]

    return "\n".join([
        f"@{reference_type}{{lahde{reference_id},",
        *formatted_fields,
        "}"
    ])


def export_information():
    """Vie tallennetut lähteet BibTeX-tiedostoon."""
    references = get_references()

    if not references:
        print("Ei lähteitä vietäväksi.")
        return

    bibtex_entries = [
        _format_reference_bibtex(reference)
        for reference in references
    ]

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
        print("6. Hae")
        print("7. Lopeta")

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
            hae()
        elif choice == "7":
            print("Ohjelma suljetaan.")
            break
        else:
            print("Virheellinen valinta.")
