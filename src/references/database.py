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
            year INTEGER
        )
    """)

    connection.commit()
    connection.close()


def add_reference(title, author, year):
    """Tallentaa uuden lähteen tietokantaan."""
    connection = sqlite3.connect("references.db")

    connection.execute(
        """
        INSERT INTO source_references (title, author, year)
        VALUES (?, ?, ?)
        """,
        (title, author, year)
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


def edit_reference(reference_id, title=None, author=None, year=None):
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
                WHERE id = ?
                """,
                (title, author, year, reference_id)
            )
            updated = cursor.rowcount > 0

        return updated
    finally:
        connection.close()
