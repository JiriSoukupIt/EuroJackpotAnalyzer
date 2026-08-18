import csv
from pathlib import Path
from datetime import datetime

from modules.database import add_draw


BASE_DIR = Path(__file__).resolve().parent.parent
CSV_FILE = BASE_DIR / "data" / "eurojackpot.csv"


def normalize_date(value: str) -> str:
    """Převede datum na formát RRRR-MM-DD."""
    value = value.strip()

    formats = [
        "%Y-%m-%d",
        "%d.%m.%Y",
        "%d/%m/%Y",
        "%d-%m-%Y",
    ]

    for date_format in formats:
        try:
            parsed_date = datetime.strptime(value, date_format)
            return parsed_date.strftime("%Y-%m-%d")
        except ValueError:
            continue

    raise ValueError(f"Neznámý formát data: {value}")


def find_value(
    row: dict[str, str],
    possible_names: list[str],
) -> str:
    """Najde hodnotu podle názvu sloupce."""
    normalized_row = {
        key.strip().lower(): value
        for key, value in row.items()
        if key is not None
    }

    for name in possible_names:
        normalized_name = name.strip().lower()

        if normalized_name in normalized_row:
            value = normalized_row[normalized_name]

            if value is None:
                return ""

            return value.strip()

    raise KeyError(
        f"Nenalezen žádný sloupec z možností: {possible_names}"
    )


def parse_numbers(
    value: str,
    expected_count: int,
    description: str,
) -> list[int]:
    """
    Převede text například '5 8 21 37 46' na seznam čísel.
    Podporuje mezery, čárky i středníky.
    """
    cleaned_value = (
        value.replace(",", " ")
        .replace(";", " ")
        .replace("|", " ")
    )

    numbers = [
        int(item)
        for item in cleaned_value.split()
    ]

    if len(numbers) != expected_count:
        raise ValueError(
            f"{description}: očekáváno {expected_count} čísel, "
            f"ale nalezeno {len(numbers)}. Hodnota: {value!r}"
        )

    return numbers


def import_csv(csv_file: Path = CSV_FILE) -> tuple[int, int, int]:
    """
    Importuje losování z CSV do databáze.

    Vrací:
    počet přidaných losování,
    počet duplicit,
    počet chybných řádků.
    """
    if not csv_file.exists():
        raise FileNotFoundError(
            f"CSV soubor nebyl nalezen:\n{csv_file}"
        )

    added_count = 0
    duplicate_count = 0
    error_count = 0

    with csv_file.open(
        mode="r",
        encoding="utf-8-sig",
        newline="",
    ) as file:
        sample = file.read(4096)
        file.seek(0)

        try:
            dialect = csv.Sniffer().sniff(
                sample,
                delimiters=",;|\t",
            )
        except csv.Error:
            dialect = csv.excel

        reader = csv.DictReader(file, dialect=dialect)

        if reader.fieldnames is None:
            raise ValueError("CSV soubor nemá hlavičku sloupců.")

        print("\nNalezené sloupce v CSV:")
        print(", ".join(reader.fieldnames))
        print()

        for line_number, row in enumerate(reader, start=2):
            try:
                date_text = find_value(
                    row,
                    ["draw_date", "date"],
                )

                draw_date = normalize_date(date_text)

                main_text = find_value(
                    row,
                    ["main_numbers"],
                )

                main_numbers = parse_numbers(
                    value=main_text,
                    expected_count=5,
                    description="Hlavní čísla",
                )

                euro_text = find_value(
                    row,
                    ["extra_numbers", "euro_numbers"],
                )

                euro_numbers = parse_numbers(
                    value=euro_text,
                    expected_count=2,
                    description="Euročísla",
                )

                was_added = add_draw(
                    draw_date=draw_date,
                    main_numbers=main_numbers,
                    euro_numbers=euro_numbers,
                )

                if was_added:
                    added_count += 1
                else:
                    duplicate_count += 1

            except (
                ValueError,
                KeyError,
                TypeError,
            ) as error:
                error_count += 1
                print(
                    f"Chyba na řádku {line_number}: {error}"
                )

    return added_count, duplicate_count, error_count


def run_import() -> None:
    """Spustí import a vypíše výsledek."""
    print("=" * 55)
    print("IMPORT HISTORIE EUROJACKPOTU")
    print("=" * 55)
    print(f"Soubor: {CSV_FILE}")

    try:
        added, duplicates, errors = import_csv()

        print()
        print("=" * 55)
        print("IMPORT DOKONČEN")
        print("=" * 55)
        print(f"Nově přidáno:          {added}")
        print(f"Duplicity přeskočeny:  {duplicates}")
        print(f"Chybné řádky:          {errors}")

    except FileNotFoundError as error:
        print()
        print(error)
        print()
        print(
            "Chybí ověřený soubor data/eurojackpot.csv."
        )

    except Exception as error:
        print(f"\nImport selhal: {error}")


if __name__ == "__main__":
    run_import()