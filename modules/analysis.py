from collections import Counter
from itertools import combinations
from statistics import mean, median
from modules.database import get_all_draws

def load_draws() -> list[dict]:
    """Načte losování z databáze a převede je do přehledné podoby."""
    database_rows = get_all_draws()
    draws = []

    for row in database_rows:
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

        draws.append(
            {
                "date": row["draw_date"],
                "main": sorted(main_numbers),
                "euro": sorted(euro_numbers),
            }
        )

    return draws


def calculate_main_frequencies(draws: list[dict]) -> Counter:
    """Spočítá četnost hlavních čísel 1 až 50."""
    frequencies = Counter()

    for draw in draws:
        frequencies.update(draw["main"])

    # Doplnění čísel, která případně ještě nikdy nepadla
    for number in range(1, 51):
        frequencies.setdefault(number, 0)

    return frequencies


def calculate_euro_frequencies(draws: list[dict]) -> Counter:
    """Spočítá četnost Euročísel 1 až 12."""
    frequencies = Counter()

    for draw in draws:
        frequencies.update(draw["euro"])

    for number in range(1, 13):
        frequencies.setdefault(number, 0)

    return frequencies


def calculate_sums(draws: list[dict]) -> list[int]:
    """Vypočítá součet pěti hlavních čísel každého losování."""
    return [
        sum(draw["main"])
        for draw in draws
    ]


def calculate_main_pairs(draws: list[dict]) -> Counter:
    """Spočítá, kolikrát se společně objevily dvojice hlavních čísel."""
    pair_frequencies = Counter()

    for draw in draws:
        pair_frequencies.update(
            combinations(draw["main"], 2)
        )

    return pair_frequencies


def calculate_euro_pairs(draws: list[dict]) -> Counter:
    """Spočítá četnost dvojic Euročísel."""
    pair_frequencies = Counter()

    for draw in draws:
        pair = tuple(draw["euro"])
        pair_frequencies[pair] += 1

    return pair_frequencies


def calculate_consecutive_pairs(draws: list[dict]) -> Counter:
    """
    Spočítá sousední dvojice, například 20–21 nebo 34–35.
    """
    consecutive_pairs = Counter()

    for draw in draws:
        numbers = draw["main"]

        for first, second in zip(numbers, numbers[1:]):
            if second == first + 1:
                consecutive_pairs[(first, second)] += 1

    return consecutive_pairs


def calculate_odd_even_patterns(draws: list[dict]) -> Counter:
    """
    Spočítá poměry lichých a sudých čísel.

    Klíč výsledku je:
    (počet lichých, počet sudých)
    """
    patterns = Counter()

    for draw in draws:
        odd_count = sum(
            1
            for number in draw["main"]
            if number % 2 != 0
        )

        even_count = 5 - odd_count
        patterns[(odd_count, even_count)] += 1

    return patterns


def calculate_low_high_patterns(draws: list[dict]) -> Counter:
    """
    Spočítá rozložení čísel:
    nízká = 1 až 25
    vysoká = 26 až 50
    """
    patterns = Counter()

    for draw in draws:
        low_count = sum(
            1
            for number in draw["main"]
            if number <= 25
        )

        high_count = 5 - low_count
        patterns[(low_count, high_count)] += 1

    return patterns


def calculate_decade_patterns(draws: list[dict]) -> Counter:
    """
    Spočítá obsazení pěti skupin:

    1–10
    11–20
    21–30
    31–40
    41–50
    """
    patterns = Counter()

    for draw in draws:
        groups = [0, 0, 0, 0, 0]

        for number in draw["main"]:
            group_index = min((number - 1) // 10, 4)
            groups[group_index] += 1

        patterns[tuple(groups)] += 1

    return patterns


def calculate_number_gaps(draws: list[dict]) -> Counter:
    """
    Spočítá velikosti mezer mezi seřazenými čísly.

    Například:
    5, 12, 20, 21, 40
    mezery jsou:
    7, 8, 1, 19
    """
    gaps = Counter()

    for draw in draws:
        numbers = draw["main"]

        for first, second in zip(numbers, numbers[1:]):
            gaps[second - first] += 1

    return gaps


def calculate_repeated_from_previous(draws: list[dict]) -> Counter:
    """
    Spočítá, kolik hlavních čísel se opakovalo
    z předchozího losování.

    Data nejdříve obrátíme od nejstaršího tahu.
    """
    repeats = Counter()

    chronological_draws = list(reversed(draws))

    for previous, current in zip(
        chronological_draws,
        chronological_draws[1:],
    ):
        repeated_count = len(
            set(previous["main"]) & set(current["main"])
        )

        repeats[repeated_count] += 1

    return repeats


def print_bar(
    number: int,
    count: int,
    maximum: int,
    bar_width: int = 30,
) -> None:
    """Vytiskne jednoduchý textový sloupec."""
    if maximum == 0:
        bar_length = 0
    else:
        bar_length = round(count / maximum * bar_width)

    bar = "█" * bar_length

    print(f"{number:2d}: {bar:<30} {count:4d}×")


def show_main_frequencies(
    frequencies: Counter,
    limit: int = 15,
) -> None:
    """Zobrazí nejčastější hlavní čísla."""
    print()
    print("NEJČASTĚJŠÍ HLAVNÍ ČÍSLA")
    print("=" * 55)

    most_common = frequencies.most_common(limit)
    maximum = most_common[0][1] if most_common else 0

    for number, count in most_common:
        print_bar(number, count, maximum)


def show_least_common_main_numbers(
    frequencies: Counter,
    limit: int = 10,
) -> None:
    """Zobrazí nejméně častá hlavní čísla."""
    print()
    print("NEJMÉNĚ ČASTÁ HLAVNÍ ČÍSLA")
    print("=" * 55)

    least_common = sorted(
        frequencies.items(),
        key=lambda item: (item[1], item[0]),
    )[:limit]

    for number, count in least_common:
        print(f"{number:2d}: {count:4d}×")


def show_euro_frequencies(frequencies: Counter) -> None:
    """Zobrazí četnosti Euročísel."""
    print()
    print("ČETNOST EUROČÍSEL")
    print("=" * 55)

    most_common = frequencies.most_common()
    maximum = most_common[0][1] if most_common else 0

    for number, count in most_common:
        print_bar(number, count, maximum)


def show_main_pairs(
    pairs: Counter,
    limit: int = 20,
) -> None:
    """Zobrazí nejčastější dvojice hlavních čísel."""
    print()
    print("NEJČASTĚJŠÍ DVOJICE HLAVNÍCH ČÍSEL")
    print("=" * 55)

    for position, (pair, count) in enumerate(
        pairs.most_common(limit),
        start=1,
    ):
        first, second = pair

        print(
            f"{position:2d}. "
            f"{first:2d}–{second:2d}   "
            f"{count:3d}×"
        )


def show_euro_pairs(
    pairs: Counter,
    limit: int = 15,
) -> None:
    """Zobrazí nejčastější dvojice Euročísel."""
    print()
    print("NEJČASTĚJŠÍ DVOJICE EUROČÍSEL")
    print("=" * 55)

    for position, (pair, count) in enumerate(
        pairs.most_common(limit),
        start=1,
    ):
        first, second = pair

        print(
            f"{position:2d}. "
            f"{first:2d}–{second:2d}   "
            f"{count:3d}×"
        )


def show_consecutive_pairs(
    pairs: Counter,
    limit: int = 15,
) -> None:
    """Zobrazí nejčastější sousední dvojice."""
    print()
    print("NEJČASTĚJŠÍ SOUSEDNÍ ČÍSLA")
    print("=" * 55)

    if not pairs:
        print("V databázi nebyla nalezena sousední čísla.")
        return

    for position, (pair, count) in enumerate(
        pairs.most_common(limit),
        start=1,
    ):
        first, second = pair

        print(
            f"{position:2d}. "
            f"{first:2d}–{second:2d}   "
            f"{count:3d}×"
        )


def show_odd_even_patterns(patterns: Counter) -> None:
    """Zobrazí poměry lichých a sudých čísel."""
    print()
    print("POMĚR LICHÝCH A SUDÝCH ČÍSEL")
    print("=" * 55)

    total = sum(patterns.values())

    for (odd_count, even_count), count in patterns.most_common():
        percentage = count / total * 100 if total else 0

        print(
            f"{odd_count} lichých / "
            f"{even_count} sudých: "
            f"{count:4d}× "
            f"({percentage:5.2f} %)"
        )


def show_low_high_patterns(patterns: Counter) -> None:
    """Zobrazí poměry nízkých a vysokých čísel."""
    print()
    print("POMĚR ČÍSEL 1–25 A 26–50")
    print("=" * 55)

    total = sum(patterns.values())

    for (low_count, high_count), count in patterns.most_common():
        percentage = count / total * 100 if total else 0

        print(
            f"{low_count} nízkých / "
            f"{high_count} vysokých: "
            f"{count:4d}× "
            f"({percentage:5.2f} %)"
        )


def show_decade_patterns(
    patterns: Counter,
    limit: int = 15,
) -> None:
    """Zobrazí nejčastější rozložení po desítkách."""
    print()
    print("ROZLOŽENÍ PO DESETICÍCH")
    print("=" * 55)
    print("Formát: 1–10 | 11–20 | 21–30 | 31–40 | 41–50")
    print()

    total = sum(patterns.values())

    for pattern, count in patterns.most_common(limit):
        percentage = count / total * 100 if total else 0
        formatted_pattern = " | ".join(str(value) for value in pattern)

        print(
            f"{formatted_pattern} : "
            f"{count:4d}× "
            f"({percentage:5.2f} %)"
        )


def show_gaps(
    gaps: Counter,
    limit: int = 15,
) -> None:
    """Zobrazí nejčastější mezery mezi čísly."""
    print()
    print("NEJČASTĚJŠÍ MEZERY MEZI ČÍSLY")
    print("=" * 55)

    for gap, count in gaps.most_common(limit):
        print(f"Mezera {gap:2d}: {count:4d}×")


def show_repeats(repeats: Counter) -> None:
    """Zobrazí opakování čísel z předchozího tahu."""
    print()
    print("OPAKOVÁNÍ Z PŘEDCHOZÍHO LOSOVÁNÍ")
    print("=" * 55)

    total = sum(repeats.values())

    for repeated_count in sorted(repeats):
        count = repeats[repeated_count]
        percentage = count / total * 100 if total else 0

        print(
            f"Opakovalo se {repeated_count} čísel: "
            f"{count:4d}× "
            f"({percentage:5.2f} %)"
        )


def get_analysis_data() -> dict:
    """Vrátí základní statistickou analýzu pro GUI."""
    draws = load_draws()

    if not draws:
        return {
            "draw_count": 0,
            "oldest_draw": None,
            "newest_draw": None,
            "main_frequencies": [],
            "least_main_frequencies": [],
            "euro_frequencies": [],
        }

    main_frequencies = calculate_main_frequencies(draws)
    euro_frequencies = calculate_euro_frequencies(draws)

    return {
        "draw_count": len(draws),
        "oldest_draw": draws[-1]["date"],
        "newest_draw": draws[0]["date"],
        "main_frequencies": main_frequencies.most_common(15),
        "least_main_frequencies": sorted(
            main_frequencies.items(),
            key=lambda item: (item[1], item[0]),
        )[:10],
        "euro_frequencies": euro_frequencies.most_common(),
    }


def run_analysis() -> None:
    """Spustí základní analýzu historie EuroJackpotu."""
    print()
    print("=" * 65)
    print("ZÁKLADNÍ ANALÝZA HISTORIE EUROJACKPOTU")
    print("=" * 65)

    draws = load_draws()

    if not draws:
        print()
        print("Databáze neobsahuje žádná losování.")
        print("Nejprve stáhni a importuj historická data.")
        return

    print(f"\nPočet analyzovaných losování: {len(draws)}")
    print(
        f"Rozsah databáze: "
        f"{draws[-1]['date']} až {draws[0]['date']}"
    )

    main_frequencies = calculate_main_frequencies(draws)
    euro_frequencies = calculate_euro_frequencies(draws)

    show_main_frequencies(main_frequencies)
    show_least_common_main_numbers(main_frequencies)
    show_euro_frequencies(euro_frequencies)

    print()
    print("=" * 65)
    print("ZÁKLADNÍ ANALÝZA DOKONČENA")
    print("=" * 65)
    print(
        "Poznámka: historické četnosti nepředpovídají "
        "budoucí losování."
    )


if __name__ == "__main__":
    run_analysis()