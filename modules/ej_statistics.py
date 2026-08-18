from collections import Counter
from statistics import mean, median, pstdev, pvariance

from modules.analysis import load_draws


def calculate_sums(draws: list[dict]) -> list[int]:
    """Vrátí součet pěti hlavních čísel pro každé losování."""
    return [sum(draw["main"]) for draw in draws]


def calculate_ranges(draws: list[dict]) -> list[int]:
    """
    Vrátí rozpětí hlavních čísel v každém losování.

    Rozpětí je rozdíl mezi nejvyšším a nejnižším číslem.
    """
    return [
        max(draw["main"]) - min(draw["main"])
        for draw in draws
    ]


def calculate_averages(draws: list[dict]) -> list[float]:
    """Vrátí průměr pěti hlavních čísel pro každé losování."""
    return [
        mean(draw["main"])
        for draw in draws
    ]


def show_sum_statistics(sums: list[int]) -> None:
    """Zobrazí základní statistiky součtů hlavních čísel."""
    print()
    print("STATISTIKY SOUČTU PĚTI HLAVNÍCH ČÍSEL")
    print("=" * 60)

    if not sums:
        print("Nejsou dostupná žádná data.")
        return

    sum_frequencies = Counter(sums)
    most_common_sum, most_common_count = sum_frequencies.most_common(1)[0]

    print(f"Počet losování:         {len(sums)}")
    print(f"Nejnižší součet:        {min(sums)}")
    print(f"Nejvyšší součet:        {max(sums)}")
    print(f"Průměrný součet:        {mean(sums):.2f}")
    print(f"Medián součtu:          {median(sums):.2f}")
    print(f"Rozptyl součtů:         {pvariance(sums):.2f}")
    print(f"Směrodatná odchylka:    {pstdev(sums):.2f}")
    print(
        f"Nejčastější součet:     "
        f"{most_common_sum} ({most_common_count}×)"
    )


def show_sum_intervals(sums: list[int]) -> None:
    """Zobrazí rozdělení součtů do intervalů po 25 bodech."""
    print()
    print("ROZDĚLENÍ SOUČTŮ DO INTERVALŮ")
    print("=" * 60)

    if not sums:
        print("Nejsou dostupná žádná data.")
        return

    intervals = [
        (15, 49),
        (50, 74),
        (75, 99),
        (100, 124),
        (125, 149),
        (150, 174),
        (175, 199),
        (200, 224),
        (225, 240),
    ]

    total = len(sums)

    for lower, upper in intervals:
        count = sum(
            1
            for value in sums
            if lower <= value <= upper
        )

        percentage = count / total * 100 if total else 0

        print(
            f"{lower:3d}–{upper:3d}: "
            f"{count:4d}× "
            f"({percentage:6.2f} %)"
        )


def show_most_common_sums(
    sums: list[int],
    limit: int = 15,
) -> None:
    """Zobrazí nejčastější součty hlavních čísel."""
    print()
    print("NEJČASTĚJŠÍ SOUČTY")
    print("=" * 60)

    if not sums:
        print("Nejsou dostupná žádná data.")
        return

    frequencies = Counter(sums)

    for position, (value, count) in enumerate(
        frequencies.most_common(limit),
        start=1,
    ):
        print(
            f"{position:2d}. součet {value:3d}: "
            f"{count:4d}×"
        )


def show_range_statistics(ranges: list[int]) -> None:
    """Zobrazí statistiky rozpětí hlavních čísel."""
    print()
    print("ROZPĚTÍ HLAVNÍCH ČÍSEL")
    print("=" * 60)

    if not ranges:
        print("Nejsou dostupná žádná data.")
        return

    frequencies = Counter(ranges)
    most_common_range, most_common_count = frequencies.most_common(1)[0]

    print(f"Nejmenší rozpětí:       {min(ranges)}")
    print(f"Největší rozpětí:       {max(ranges)}")
    print(f"Průměrné rozpětí:       {mean(ranges):.2f}")
    print(f"Medián rozpětí:         {median(ranges):.2f}")
    print(
        f"Nejčastější rozpětí:    "
        f"{most_common_range} ({most_common_count}×)"
    )


def show_average_statistics(averages: list[float]) -> None:
    """Zobrazí statistiky průměrné hodnoty čísel v losování."""
    print()
    print("PRŮMĚRNÁ HODNOTA ČÍSEL V LOSOVÁNÍ")
    print("=" * 60)

    if not averages:
        print("Nejsou dostupná žádná data.")
        return

    print(f"Nejnižší průměr:        {min(averages):.2f}")
    print(f"Nejvyšší průměr:        {max(averages):.2f}")
    print(f"Celkový průměr:         {mean(averages):.2f}")
    print(f"Medián průměrů:         {median(averages):.2f}")


def run_statistics() -> None:
    """Zobrazí nabídku statistických analýz."""
    draws = load_draws()

    if not draws:
        print()
        print("Databáze neobsahuje žádná losování.")
        return

    sums = calculate_sums(draws)
    ranges = calculate_ranges(draws)
    averages = calculate_averages(draws)

    while True:
        print()
        print("=" * 60)
        print("STATISTIKY LOSOVÁNÍ")
        print("=" * 60)
        print("1 - Základní statistiky součtů")
        print("2 - Rozdělení součtů do intervalů")
        print("3 - Nejčastější součty")
        print("4 - Statistiky rozpětí čísel")
        print("5 - Průměrná hodnota čísel v losování")
        print("0 - Zpět do hlavního menu")
        print("=" * 60)

        choice = input("Vyber možnost: ").strip()

        if choice == "1":
            show_sum_statistics(sums)

        elif choice == "2":
            show_sum_intervals(sums)

        elif choice == "3":
            show_most_common_sums(sums)

        elif choice == "4":
            show_range_statistics(ranges)

        elif choice == "5":
            show_average_statistics(averages)

        elif choice == "0":
            break

        else:
            print()
            print("Neplatná volba. Zadej číslo od 0 do 5.")


if __name__ == "__main__":
    run_statistics()