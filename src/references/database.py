"""Viitteiden tallennus SQLite-tietokantaan."""

import sqlite3


def init_db():
    """Luo viitetaulun ja lisää puuttuvat sarakkeet."""
    connection = sqlite3.connect("references.db")

    connection.execute("""
        CREATE TABLE IF NOT EXISTS source_references (
            id INTEGER PRIMARY KEY,
            title TEXT NOT NULL,
            author TEXT NOT NULL,
            year INTEGER,
            reference_type TEXT NOT NULL DEFAULT 'misc',
            journal TEXT,
            volume TEXT,
            pages TEXT,
            publisher TEXT
        )
    """)

    columns = [
        column[1]
        for column in connection.execute(
            "PRAGMA table_info(source_references)"
        ).fetchall()
    ]

    if "reference_type" not in columns:
        connection.execute("""
            ALTER TABLE source_references
            ADD COLUMN reference_type TEXT NOT NULL DEFAULT 'misc'
        """)
        columns.append("reference_type")

    for column in ("journal", "volume", "pages", "publisher"):
        if column not in columns:
            connection.execute(
                f"ALTER TABLE source_references ADD COLUMN {column} TEXT"
            )

    connection.commit()
    connection.close()

def add_reference(
    reference_type,
    title,
    author,
    year,
    journal=None,
    volume=None,
    pages=None,
    publisher=None
):
    """Tallentaa uuden lähteen tietokantaan."""
    connection = sqlite3.connect("references.db")

    connection.execute(
        """
        INSERT INTO source_references (
            reference_type, title, author, year,
            journal, volume, pages, publisher
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            reference_type, title, author, year,
            journal, volume, pages, publisher
        )
    )

    connection.commit()
    connection.close()


def get_references():
    """Hakee kaikki tallennetut lähteet."""
    connection = sqlite3.connect("references.db")

    references = connection.execute(
        "SELECT * FROM source_references"
    ).fetchall()

    connection.close()
    return references


def delete_reference(reference_id):
    """Poistaa lähteen tunnisteen perusteella."""
    connection = sqlite3.connect("references.db")

    connection.execute(
        "DELETE FROM source_references WHERE id = ?",
        (reference_id,)
    )

    connection.commit()
    connection.close()


def edit_reference(
    reference_id,
    title=None,
    author=None,
    year=None,
    reference_type=None,
    journal=None,
    volume=None,
    pages=None,
    publisher=None
):
    """Muokkaa lähteen tietoja."""
    connection = sqlite3.connect("references.db")

    try:
        with connection:
            cursor = connection.cursor()
            cursor.execute(
                """
                UPDATE source_references
                SET title = COALESCE(?, title),
                    author = COALESCE(?, author),
                    year = COALESCE(?, year),
                    reference_type = COALESCE(?, reference_type),
                    journal = COALESCE(?, journal),
                    volume = COALESCE(?, volume),
                    pages = COALESCE(?, pages),
                    publisher = COALESCE(?, publisher)
                WHERE id = ?
                """,
                (
                    title, author, year, reference_type,
                    journal, volume, pages, publisher,
                    reference_id
                )
            )
            updated = cursor.rowcount > 0

        return updated
    finally:
        connection.close()
        