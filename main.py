from modules.analysis import run_analysis
from modules.database import (
    create_database,
    add_draw,
    get_all_draws,
    get_database_info,
)
from modules.downloader import download_history
from modules.ej_statistics import run_statistics
from modules.filters import run_filters
from modules.generator import show_generator_menu
from modules.graphs import run_graphs
from modules.importer import run_import
from modules.number_analysis import run_number_analysis
from modules.patterns import run_patterns
from modules.reports import run_report
from modules.smart_generator import run_smart_generator
from modules.ticket_predictor import run_ticket_predictor
from modules.trends import run_trends
from modules.diagnostics import run_diagnostics
from modules.config import (
    AUTHOR,
    PROGRAM_NAME,
    PROGRAM_VERSION,
    PROGRAM_START,
    DEFAULT_CANDIDATE_COUNT,
    DEFAULT_RESULT_COUNT,
)

def show_draws() -> None:
    """Vypíše posledních 20 losování."""
    draws = get_all_draws()

    if not draws:
        print("\nDatabáze neobsahuje žádná losování.")
        return

    print()
    print("=" * 75)
    print("POSLEDNÍ LOSOVÁNÍ")
    print("=" * 75)

    for row in draws[:20]:
        main_numbers = [
            row["number_1"],
            row["number_2"],
            row["number_3"],
            row["number_4"],
            row["number_5"],
        ]

        euro_numbers = [
            row["euro_1"],
            row["euro_2"],
        ]

        main_text = " ".join(
            f"{number:02d}"
            for number in main_numbers
        )

        euro_text = " ".join(
            f"{number:02d}"
            for number in euro_numbers
        )

        print(
            f"{row['draw_date']}  "
            f"{main_text}  | Euro: {euro_text}"
        )


def manual_add_draw() -> None:
    """Umožní ručně přidat jedno losování."""
    print()
    print("=" * 60)
    print("RUČNÍ PŘIDÁNÍ LOSOVÁNÍ")
    print("=" * 60)

    try:
        draw_date = input(
            "Datum losování ve formátu RRRR-MM-DD: "
        ).strip()

        main_text = input(
            "Zadej 5 hlavních čísel oddělených mezerou: "
        )

        euro_text = input(
            "Zadej 2 Euročísla oddělená mezerou: "
        )

        main_numbers = sorted(
            int(value)
            for value in main_text.replace(",", " ").split()
        )

        euro_numbers = sorted(
            int(value)
            for value in euro_text.replace(",", " ").split()
        )

        was_added = add_draw(
            draw_date=draw_date,
            main_numbers=main_numbers,
            euro_numbers=euro_numbers,
        )

        if was_added:
            print("\nLosování bylo úspěšně uloženo.")
        else:
            print(
                "\nLosování s tímto datem už v databázi existuje."
            )

    except ValueError as error:
        print(f"\nChyba: {error}")

    except Exception as error:
        print(f"\nLosování se nepodařilo uložit: {error}")


def update_data() -> None:
    """Stáhne nejnovější CSV a importuje jej do databáze."""
    print()
    print("=" * 60)
    print("AKTUALIZACE DAT")
    print("=" * 60)

    try:
        download_history()
        run_import()

    except Exception as error:
        print(f"\nAktualizace selhala: {error}")


def show_menu() -> None:
    """Zobrazuje hlavní nabídku programu."""
    create_database()

    while True:
        info = get_database_info()

        print()
        print("=" * 70)
        print(f"{PROGRAM_NAME} v{PROGRAM_VERSION}")
        print("=" * 70)
        print(f"{'Autor':25s}: {AUTHOR}")
        print(f"{'Počet losování':25s}: {info['draw_count']}")
        print(f"{'Poslední losování':25s}: {info['last_draw_date']}")
        print(f"{'Spuštěno':25s}: {PROGRAM_START.strftime('%d.%m.%Y %H:%M:%S')}")
        print()
        print("Nastavení generátoru")
        print("-" * 30)
        print(f"{'Počet kandidátů':25s}: {DEFAULT_CANDIDATE_COUNT:,}".replace(",", " "))
        print(f"{'Počet výsledných tiketů':25s}: {DEFAULT_RESULT_COUNT}")
        print()
        print()
        print("1 - Stáhnout nejnovější data")
        print("2 - Importovat CSV do databáze")
        print("3 - Aktualizovat data automaticky")
        print("4 - Zobrazit poslední losování")
        print("5 - Ručně přidat losování")
        print("6 - Spustit statistickou analýzu")
        print("7 - Spustit generátor tiketů")
        print("8 - Vytvořit textový report")
        print("9 - Vytvořit grafy")
        print("10 - Analýza jednoho čísla")
        print("11 - Ohodnotit vlastní tiket")
        print("12 - Chytrý generátor nejlepších tiketů")
        print("13 - Trendy čísel")
        print("14 - Vzory a kombinace")
        print("15 - Statistiky losování")
        print("16 - Filtry tiketů")
        print("20 - Diagnostika projektu")
        print("0 - Ukončit program")
        print("=" * 70)

        choice = input("Vyber možnost: ").strip()

        if choice == "1":
            try:
                download_history()
            except Exception as error:
                print(f"\nStažení selhalo: {error}")

        elif choice == "2":
            run_import()

        elif choice == "3":
            update_data()

        elif choice == "4":
            show_draws()

        elif choice == "5":
            manual_add_draw()

        elif choice == "6":
            run_analysis()

        elif choice == "7":
            show_generator_menu()

        elif choice == "8":
            run_report()

        elif choice == "9":
            run_graphs()

        elif choice == "10":
            run_number_analysis()

        elif choice == "11":
            run_ticket_predictor()

        elif choice == "12":
            run_smart_generator()

        elif choice == "13":
            run_trends()

        elif choice == "14":
            run_patterns()

        elif choice == "15":
            run_statistics()

        elif choice == "16":
            run_filters()

        elif choice == "20":
            run_diagnostics()

        elif choice == "0":
            print("\nProgram byl ukončen.")
            break

        else:
            print(
                "\nNeplatná volba. "
                "Zadej číslo od 0 do 20."
            )


if __name__ == "__main__":
    show_menu()
