from modules.database import count_draws, get_all_draws
from modules.config import (
    DATA_DIR,
    REPORTS_DIR,
    GRAPHS_DIR,
    DATABASE_FILE,
    FILTERS_FILE,
)


def show_status(name: str, exists: bool) -> None:
    """Zobrazí stav kontrolované položky."""
    symbol = "✓" if exists else "✗"
    state = "OK" if exists else "CHYBÍ"

    print(f"{symbol} {name}: {state}")


def check_database_data() -> None:
    """Provede kontrolu konzistence losování v databázi."""
    draws = get_all_draws()

    if not draws:
        print("Databáze neobsahuje žádná losování.")
        return

    duplicate_dates = 0
    invalid_draws = 0
    duplicate_numbers = 0
    invalid_ranges = 0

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

        # Kontrola duplicitního data
        if draw_date in seen_dates:
            duplicate_dates += 1

        seen_dates.add(draw_date)

        # Kontrola počtu čísel
        if len(main_numbers) != 5 or len(euro_numbers) != 2:
            invalid_draws += 1

        # Kontrola duplicit čísel v jednom tahu
        if (
            len(set(main_numbers)) != 5
            or len(set(euro_numbers)) != 2
        ):
            duplicate_numbers += 1

        # Kontrola povoleného rozsahu
        main_range_ok = all(
            1 <= number <= 50
            for number in main_numbers
        )

        euro_range_ok = all(
            1 <= number <= 12
            for number in euro_numbers
        )

        if not main_range_ok or not euro_range_ok:
            invalid_ranges += 1

    newest_draw = draws[0]["draw_date"]
    oldest_draw = draws[-1]["draw_date"]

    print()
    print("=" * 65)
    print("KONTROLA DAT")
    print("=" * 65)

    print(f"Počet losování:              {len(draws)}")
    print(f"První losování:              {oldest_draw}")
    print(f"Poslední losování:           {newest_draw}")

    print()
    print(f"Duplicitní data:             {duplicate_dates}")
    print(f"Vadný počet čísel:           {invalid_draws}")
    print(f"Duplicity čísel v tahu:      {duplicate_numbers}")
    print(f"Čísla mimo povolený rozsah:  {invalid_ranges}")

    print()

    if (
        duplicate_dates == 0
        and invalid_draws == 0
        and duplicate_numbers == 0
        and invalid_ranges == 0
    ):
        print("✓ Databáze je konzistentní.")
    else:
        print("✗ Databáze obsahuje problémy.")


def run_diagnostics() -> None:
    """Provede kompletní kontrolu projektu."""
    print()
    print("=" * 65)
    print("DIAGNOSTIKA PROJEKTU")
    print("=" * 65)

    show_status("Složka data", DATA_DIR.exists())
    show_status("Složka reports", REPORTS_DIR.exists())
    show_status("Složka graphs", GRAPHS_DIR.exists())
    show_status(
        f"Databáze {DATABASE_FILE.name}",
        DATABASE_FILE.exists(),
    )
    show_status(
        "Nastavení filters.json",
        FILTERS_FILE.exists(),
    )

    print()

    if DATABASE_FILE.exists():
        try:
            draw_count = count_draws()
            print(f"Počet losování v databázi: {draw_count}")

            check_database_data()

        except Exception as error:
            print(
                f"Databázi se nepodařilo zkontrolovat: {error}"
            )

    else:
        print(
            "Počet losování nelze zjistit – databáze chybí."
        )

    print("=" * 65)


if __name__ == "__main__":
    run_diagnostics()