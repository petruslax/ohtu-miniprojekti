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

def add_reference(reference_type, title, author, year, details=None):
    """Tallentaa uuden lähteen tietokantaan."""
    details = details or {}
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
            reference_type,
            title,
            author,
            year,
            details.get("journal"),
            details.get("volume"),
            details.get("pages"),
            details.get("publisher")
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


def edit_reference(reference_id, changes):
    """Muokkaa lähteen tietoja."""
    columns = (
        "title",
        "author",
        "year",
        "reference_type",
        "journal",
        "volume",
        "pages",
        "publisher"
    )
    assignments = ", ".join(
        f"{column} = COALESCE(?, {column})" for column in columns
    )
    values = tuple(changes.get(column) for column in columns) + (reference_id,)
    connection = sqlite3.connect("references.db")

    try:
        with connection:
            cursor = connection.execute(
                f"UPDATE source_references SET {assignments} WHERE id = ?",
                values
            )
            updated = cursor.rowcount > 0

        return updated
    finally:
        connection.close()
