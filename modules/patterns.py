from modules.analysis import (
    load_draws,
    calculate_main_pairs,
    calculate_euro_pairs,
    calculate_consecutive_pairs,
    calculate_odd_even_patterns,
    calculate_low_high_patterns,
    calculate_decade_patterns,
    calculate_number_gaps,
    calculate_repeated_from_previous,
    show_main_pairs,
    show_euro_pairs,
    show_consecutive_pairs,
    show_odd_even_patterns,
    show_low_high_patterns,
    show_decade_patterns,
    show_gaps,
    show_repeats,
)


def run_patterns() -> None:
    """Zobrazí nabídku analýzy číselných vzorů."""

    draws = load_draws()

    if not draws:
        print("\nDatabáze neobsahuje žádná losování.")
        return

    while True:
        print()
        print("=" * 60)
        print("VZORY A KOMBINACE")
        print("=" * 60)
        print("1 - Nejčastější dvojice hlavních čísel")
        print("2 - Nejčastější dvojice Euročísel")
        print("3 - Sousední čísla")
        print("4 - Poměr lichých a sudých čísel")
        print("5 - Poměr nízkých a vysokých čísel")
        print("6 - Rozložení čísel po desítkách")
        print("7 - Mezery mezi čísly")
        print("8 - Opakování čísel z minulého tahu")
        print("0 - Zpět do hlavního menu")
        print("=" * 60)

        choice = input("Vyber možnost: ").strip()

        if choice == "1":
            pairs = calculate_main_pairs(draws)
            show_main_pairs(pairs)

        elif choice == "2":
            pairs = calculate_euro_pairs(draws)
            show_euro_pairs(pairs)

        elif choice == "3":
            pairs = calculate_consecutive_pairs(draws)
            show_consecutive_pairs(pairs)

        elif choice == "4":
            patterns = calculate_odd_even_patterns(draws)
            show_odd_even_patterns(patterns)

        elif choice == "5":
            patterns = calculate_low_high_patterns(draws)
            show_low_high_patterns(patterns)

        elif choice == "6":
            patterns = calculate_decade_patterns(draws)
            show_decade_patterns(patterns)

        elif choice == "7":
            gaps = calculate_number_gaps(draws)
            show_gaps(gaps)

        elif choice == "8":
            repeats = calculate_repeated_from_previous(draws)
            show_repeats(repeats)

        elif choice == "0":
            break

        else:
            print("\nNeplatná volba. Zadej číslo od 0 do 8.")


if __name__ == "__main__":
    run_patterns()