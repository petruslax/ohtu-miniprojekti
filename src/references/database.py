"""Viitteiden tallennus SQLite-tietokantaan."""

import sqlite3


def init_db():
    """Luo viiteille taulun SQLite-tietokantaan jos taulua ei ole."""
    connection = sqlite3.connect("references.db")

    connection.execute("""
        CREATE TABLE IF NOT EXISTS source_references (
            id INTEGER PRIMARY KEY,
            title TEXT NOT NULL,
            author TEXT NOT NULL,
            year INTEGER,
            reference_type TEXT NOT NULL DEFAULT 'misc'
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



    connection.commit()
    connection.close()


def add_reference(reference_type, title, author, year):
    """Tallentaa uuden lähteen tietokantaan."""
    connection = sqlite3.connect("references.db")

    connection.execute(
        """
        INSERT INTO source_references (reference_type, title, author, year)
        VALUES (?, ?, ?, ?)
        """,
        (reference_type, title, author, year)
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


def edit_reference(reference_id, title=None, author=None, year=None, reference_type=None):
    """Muokkaa lähteen tietoja käyttäjän antamien tietojen perusteella."""
    connection = sqlite3.connect("references.db")

    try:
        with connection:
            cursor = connection.cursor()
            cursor.execute(
                """
                UPDATE source_references
                SET title = COALESCE(?, title),
                    author = COALESCE(?, author),
                    year = COALESCE(?, year)
                    reference_type = COALESCE(?, reference_type)
                WHERE id = ?
                """,
                (title, author, year, reference_id)
            )
            updated = cursor.rowcount > 0

        return updated
    finally:
        connection.close()
