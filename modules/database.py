import sqlite3
from typing import Optional

from modules.config import DATA_DIR, DATABASE_FILE


def connect() -> sqlite3.Connection:
    """Vytvoří připojení k databázi."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DATABASE_FILE)
    connection.row_factory = sqlite3.Row

    return connection


def create_database() -> None:
    """Vytvoří tabulku pro losování Eurojackpotu."""
    with connect() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS draws (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                draw_date TEXT NOT NULL UNIQUE,

                number_1 INTEGER NOT NULL CHECK(number_1 BETWEEN 1 AND 50),
                number_2 INTEGER NOT NULL CHECK(number_2 BETWEEN 1 AND 50),
                number_3 INTEGER NOT NULL CHECK(number_3 BETWEEN 1 AND 50),
                number_4 INTEGER NOT NULL CHECK(number_4 BETWEEN 1 AND 50),
                number_5 INTEGER NOT NULL CHECK(number_5 BETWEEN 1 AND 50),

                euro_1 INTEGER NOT NULL CHECK(euro_1 BETWEEN 1 AND 12),
                euro_2 INTEGER NOT NULL CHECK(euro_2 BETWEEN 1 AND 12),

                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )

        connection.commit()


def count_draws() -> int:
    """Vrátí počet losování uložených v databázi."""
    with connect() as connection:
        result = connection.execute(
            "SELECT COUNT(*) AS total FROM draws"
        ).fetchone()

        return int(result["total"])


def add_draw(
    draw_date: str,
    main_numbers: list[int],
    euro_numbers: list[int],
) -> bool:
    """
    Přidá jedno losování.

    Vrátí True, pokud bylo losování přidáno.
    Vrátí False, pokud už losování se stejným datem existuje.
    """
    validate_draw(main_numbers, euro_numbers)

    sorted_main = sorted(main_numbers)
    sorted_euro = sorted(euro_numbers)

    try:
        with connect() as connection:
            connection.execute(
                """
                INSERT INTO draws (
                    draw_date,
                    number_1,
                    number_2,
                    number_3,
                    number_4,
                    number_5,
                    euro_1,
                    euro_2
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    draw_date,
                    sorted_main[0],
                    sorted_main[1],
                    sorted_main[2],
                    sorted_main[3],
                    sorted_main[4],
                    sorted_euro[0],
                    sorted_euro[1],
                ),
            )

            connection.commit()
            return True

    except sqlite3.IntegrityError:
        return False


def validate_draw(
    main_numbers: list[int],
    euro_numbers: list[int],
) -> None:
    """Zkontroluje správnost zadaných čísel."""
    if len(main_numbers) != 5:
        raise ValueError("Musí být zadáno přesně 5 hlavních čísel.")

    if len(euro_numbers) != 2:
        raise ValueError("Musí být zadána přesně 2 Euročísla.")

    if len(set(main_numbers)) != 5:
        raise ValueError("Hlavní čísla se nesmějí opakovat.")

    if len(set(euro_numbers)) != 2:
        raise ValueError("Euročísla se nesmějí opakovat.")

    if not all(1 <= number <= 50 for number in main_numbers):
        raise ValueError("Hlavní čísla musí být v rozsahu 1 až 50.")

    if not all(1 <= number <= 12 for number in euro_numbers):
        raise ValueError("Euročísla musí být v rozsahu 1 až 12.")


def get_all_draws() -> list[sqlite3.Row]:
    """Vrátí všechna losování od nejnovějšího."""
    with connect() as connection:
        result = connection.execute(
            """
            SELECT
                draw_date,
                number_1,
                number_2,
                number_3,
                number_4,
                number_5,
                euro_1,
                euro_2
            FROM draws
            ORDER BY draw_date DESC
            """
        ).fetchall()

        return list(result)


def get_latest_draw() -> Optional[sqlite3.Row]:
    """Vrátí poslední uložené losování."""
    with connect() as connection:
        result = connection.execute(
            """
            SELECT
                draw_date,
                number_1,
                number_2,
                number_3,
                number_4,
                number_5,
                euro_1,
                euro_2
            FROM draws
            ORDER BY draw_date DESC
            LIMIT 1
            """
        ).fetchone()

        return result

def get_database_info() -> dict:
    """Vrátí základní informace o databázi."""

    with connect() as connection:

        result = connection.execute(
            """
            SELECT
                COUNT(*) AS draw_count,
                MAX(draw_date) AS last_draw_date
            FROM draws
            """
        ).fetchone()

        return {
            "draw_count": result["draw_count"],
            "last_draw_date": result["last_draw_date"],
        }