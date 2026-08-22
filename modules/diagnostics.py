from modules.database import count_draws, get_all_draws
from modules.config import (
    DATA_DIR,
    REPORTS_DIR,
    GRAPHS_DIR,
    DATABASE_FILE,
    FILTERS_FILE,
)


def get_diagnostics_data() -> dict:
    """Vrátí diagnostická data projektu a databáze."""
    result = {
        "data_dir_ok": DATA_DIR.exists(),
        "reports_dir_ok": REPORTS_DIR.exists(),
        "graphs_dir_ok": GRAPHS_DIR.exists(),
        "database_ok": DATABASE_FILE.exists(),
        "filters_ok": FILTERS_FILE.exists(),
        "database_name": DATABASE_FILE.name,
        "draw_count": 0,
        "oldest_draw": None,
        "newest_draw": None,
        "duplicate_dates": 0,
        "invalid_draws": 0,
        "duplicate_numbers": 0,
        "invalid_ranges": 0,
        "consistent": False,
    }

    if not DATABASE_FILE.exists():
        return result

    draws = get_all_draws()

    if not draws:
        return result

    seen_dates = set()

    for draw in draws:
        draw_date = draw["draw_date"]

        main_numbers = [
            draw["number_1"],
            draw["number_2"],
            draw["number_3"],
            draw["number_4"],
            draw["number_5"],
        ]

        euro_numbers = [
            draw["euro_1"],
            draw["euro_2"],
        ]

        if draw_date in seen_dates:
            result["duplicate_dates"] += 1

        seen_dates.add(draw_date)

        if len(main_numbers) != 5 or len(euro_numbers) != 2:
            result["invalid_draws"] += 1

        if (
            len(set(main_numbers)) != 5
            or len(set(euro_numbers)) != 2
        ):
            result["duplicate_numbers"] += 1

        if not all(1 <= number <= 50 for number in main_numbers):
            result["invalid_ranges"] += 1

        if not all(1 <= number <= 12 for number in euro_numbers):
            result["invalid_ranges"] += 1

    result["draw_count"] = len(draws)
    result["newest_draw"] = draws[0]["draw_date"]
    result["oldest_draw"] = draws[-1]["draw_date"]

    result["consistent"] = (
        result["duplicate_dates"] == 0
        and result["invalid_draws"] == 0
        and result["duplicate_numbers"] == 0
        and result["invalid_ranges"] == 0
    )

    return result


def show_status(name: str, exists: bool) -> None:
    """Zobrazí stav kontrolované položky."""
    symbol = "✓" if exists else "✗"
    state = "OK" if exists else "CHYBÍ"

    print(f"{symbol} {name}: {state}")


def run_diagnostics() -> None:
    """Provede kompletní konzolovou kontrolu projektu."""
    data = get_diagnostics_data()

    print()
    print("=" * 65)
    print("DIAGNOSTIKA PROJEKTU")
    print("=" * 65)

    show_status("Složka data", data["data_dir_ok"])
    show_status("Složka reports", data["reports_dir_ok"])
    show_status("Složka graphs", data["graphs_dir_ok"])
    show_status(
        f"Databáze {data['database_name']}",
        data["database_ok"],
    )
    show_status("Nastavení filters.json", data["filters_ok"])

    print()

    if not data["database_ok"]:
        print("Databáze chybí.")
        print("=" * 65)
        return

    print(
        f"Počet losování v databázi: "
        f"{data['draw_count']}"
    )

    print()
    print("=" * 65)
    print("KONTROLA DAT")
    print("=" * 65)

    print(
        f"Počet losování:              "
        f"{data['draw_count']}"
    )
    print(
        f"První losování:              "
        f"{data['oldest_draw']}"
    )
    print(
        f"Poslední losování:           "
        f"{data['newest_draw']}"
    )

    print()

    print(
        f"Duplicitní data:             "
        f"{data['duplicate_dates']}"
    )
    print(
        f"Vadný počet čísel:           "
        f"{data['invalid_draws']}"
    )
    print(
        f"Duplicity čísel v tahu:      "
        f"{data['duplicate_numbers']}"
    )
    print(
        f"Čísla mimo povolený rozsah:  "
        f"{data['invalid_ranges']}"
    )

    print()

    if data["consistent"]:
        print("✓ Databáze je konzistentní.")
    else:
        print("✗ Databáze obsahuje problémy.")

    print("=" * 65)


if __name__ == "__main__":
    run_diagnostics()