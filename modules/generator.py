import random
from collections import Counter
from statistics import mean, pstdev

from modules.analysis import (
    calculate_main_frequencies,
    calculate_euro_frequencies,
    calculate_odd_even_patterns,
    calculate_low_high_patterns,
    load_draws,
)
from modules.ej_statistics import calculate_sums
from modules.filters import evaluate_ticket

def generate_random_ticket() -> tuple[list[int], list[int]]:
    """Vygeneruje úplně náhodný tiket."""
    main_numbers = sorted(random.sample(range(1, 51), 5))
    euro_numbers = sorted(random.sample(range(1, 13), 2))

    return main_numbers, euro_numbers


def calculate_ticket_properties(
    main_numbers: list[int],
) -> dict[str, int]:
    """Spočítá základní vlastnosti tiketu."""
    odd_count = sum(
        1
        for number in main_numbers
        if number % 2 != 0
    )

    even_count = 5 - odd_count

    low_count = sum(
        1
        for number in main_numbers
        if number <= 25
    )

    high_count = 5 - low_count

    consecutive_count = sum(
        1
        for first, second in zip(
            main_numbers,
            main_numbers[1:],
        )
        if second == first + 1
    )

    return {
        "sum": sum(main_numbers),
        "odd": odd_count,
        "even": even_count,
        "low": low_count,
        "high": high_count,
        "consecutive": consecutive_count,
        "range": main_numbers[-1] - main_numbers[0],
    }


def prepare_statistics(draws: list[dict]) -> dict:
    """Připraví statistické hodnoty potřebné pro hodnocení tiketů."""
    sums = calculate_sums(draws)
    odd_even_patterns = calculate_odd_even_patterns(draws)
    low_high_patterns = calculate_low_high_patterns(draws)

    ranges = [
        draw["main"][-1] - draw["main"][0]
        for draw in draws
    ]

    consecutive_counts = []

    for draw in draws:
        count = sum(
            1
            for first, second in zip(
                draw["main"],
                draw["main"][1:],
            )
            if second == first + 1
        )

        consecutive_counts.append(count)

    return {
        "sum_mean": mean(sums),
        "sum_std": pstdev(sums) or 1,
        "range_mean": mean(ranges),
        "range_std": pstdev(ranges) or 1,
        "odd_even_patterns": odd_even_patterns,
        "low_high_patterns": low_high_patterns,
        "consecutive_patterns": Counter(consecutive_counts),
        "main_frequencies": calculate_main_frequencies(draws),
        "euro_frequencies": calculate_euro_frequencies(draws),
        "draw_count": len(draws),
    }


def normalized_frequency_score(
    numbers: list[int],
    frequencies: Counter,
    total_draws: int,
    numbers_per_draw: int,
    number_range: int,
) -> float:
    """
    Vrátí skóre četnosti mezi 0 a 1.

    Hodnota blízko 1 znamená, že čísla mají četnost
    blízkou historickému průměru.
    """
    expected_frequency = (
        total_draws
        * numbers_per_draw
        / number_range
    )

    differences = [
        abs(frequencies[number] - expected_frequency)
        / expected_frequency
        for number in numbers
    ]

    average_difference = mean(differences)

    return max(0.0, 1.0 - average_difference)


def pattern_score(
    pattern: tuple[int, int],
    patterns: Counter,
) -> float:
    """Ohodnotí četnost určitého vzoru."""
    if not patterns:
        return 0.0

    maximum = max(patterns.values())

    if maximum == 0:
        return 0.0

    return patterns.get(pattern, 0) / maximum


def consecutive_score(
    consecutive_count: int,
    patterns: Counter,
) -> float:
    """Ohodnotí počet sousedních čísel."""
    if not patterns:
        return 0.0

    maximum = max(patterns.values())

    return patterns.get(consecutive_count, 0) / maximum


def deviation_score(
    value: float,
    average: float,
    standard_deviation: float,
) -> float:
    """
    Ohodnotí vzdálenost od historického průměru.

    1 znamená blízko průměru.
    0 znamená velmi daleko.
    """
    distance = abs(value - average) / standard_deviation

    return max(0.0, 1.0 - distance / 3)


def score_ticket(
    main_numbers: list[int],
    euro_numbers: list[int],
    statistics: dict,
) -> tuple[float, dict[str, float]]:
    """Spočítá celkové skóre tiketu."""
    properties = calculate_ticket_properties(main_numbers)

    sum_score = deviation_score(
        properties["sum"],
        statistics["sum_mean"],
        statistics["sum_std"],
    )

    range_score = deviation_score(
        properties["range"],
        statistics["range_mean"],
        statistics["range_std"],
    )

    odd_even_score = pattern_score(
        (
            properties["odd"],
            properties["even"],
        ),
        statistics["odd_even_patterns"],
    )

    low_high_score = pattern_score(
        (
            properties["low"],
            properties["high"],
        ),
        statistics["low_high_patterns"],
    )

    consecutive_numbers_score = consecutive_score(
        properties["consecutive"],
        statistics["consecutive_patterns"],
    )

    main_frequency_score = normalized_frequency_score(
        numbers=main_numbers,
        frequencies=statistics["main_frequencies"],
        total_draws=statistics["draw_count"],
        numbers_per_draw=5,
        number_range=50,
    )

    euro_frequency_score = normalized_frequency_score(
        numbers=euro_numbers,
        frequencies=statistics["euro_frequencies"],
        total_draws=statistics["draw_count"],
        numbers_per_draw=2,
        number_range=12,
    )

    detail_scores = {
        "sum": sum_score,
        "range": range_score,
        "odd_even": odd_even_score,
        "low_high": low_high_score,
        "consecutive": consecutive_numbers_score,
        "main_frequency": main_frequency_score,
        "euro_frequency": euro_frequency_score,
    }

    weights = {
        "sum": 0.20,
        "range": 0.15,
        "odd_even": 0.15,
        "low_high": 0.15,
        "consecutive": 0.10,
        "main_frequency": 0.15,
        "euro_frequency": 0.10,
    }

    total_score = sum(
        detail_scores[name] * weights[name]
        for name in detail_scores
    )

    return total_score * 100, detail_scores


def generate_historical_ticket(
    statistics: dict,
    attempts: int = 5000,
) -> tuple[list[int], list[int], float, dict[str, float]]:
    """
    Vygeneruje náhodné tikety, vyřadí ty, které
    neprojdou filtry, a vrátí tiket s nejvyšším skóre.
    """
    best_main = []
    best_euro = []
    best_score = -1.0
    best_details = {}

    for _ in range(attempts):
        main_numbers, euro_numbers = generate_random_ticket()

        filter_result = evaluate_ticket(main_numbers)

        if not filter_result["passed"]:
            continue

        score, details = score_ticket(
            main_numbers,
            euro_numbers,
            statistics,
        )

        if score > best_score:
            best_main = main_numbers
            best_euro = euro_numbers
            best_score = score
            best_details = details

    if not best_main:
        raise RuntimeError(
            "Nepodařilo se vytvořit tiket, který prošel filtry."
        )

    return (
        best_main,
        best_euro,
        best_score,
        best_details,
    )


def format_numbers(numbers: list[int]) -> str:
    """Převede čísla na pěkný text."""
    return " ".join(
        f"{number:02d}"
        for number in numbers
    )


def show_ticket(
    position: int,
    main_numbers: list[int],
    euro_numbers: list[int],
    score: float | None = None,
) -> None:
    """Vypíše jeden tiket."""
    text = (
        f"{position:2d}. "
        f"{format_numbers(main_numbers)}"
        f"  | Euro: {format_numbers(euro_numbers)}"
    )

    if score is not None:
        text += f"  | Skóre: {score:.1f}/100"

    print(text)


def generate_random_tickets(count: int) -> None:
    """Vypíše požadovaný počet náhodných tiketů."""
    print()
    print("NÁHODNÉ TIKETY")
    print("=" * 75)

    generated = set()
    position = 1

    while position <= count:
        main_numbers, euro_numbers = generate_random_ticket()

        ticket_key = (
            tuple(main_numbers),
            tuple(euro_numbers),
        )

        if ticket_key in generated:
            continue

        generated.add(ticket_key)

        show_ticket(
            position,
            main_numbers,
            euro_numbers,
        )

        position += 1


def generate_historical_tickets(
    count: int,
    statistics: dict,
) -> None:
    """Vygeneruje tikety podobné historickým tahům."""
    print()
    print("STATISTICKY PODOBNÉ TIKETY")
    print("=" * 75)

    generated = set()
    position = 1

    while position <= count:
        (
            main_numbers,
            euro_numbers,
            score,
            _,
        ) = generate_historical_ticket(statistics)

        ticket_key = (
            tuple(main_numbers),
            tuple(euro_numbers),
        )

        if ticket_key in generated:
            continue

        generated.add(ticket_key)

        show_ticket(
            position,
            main_numbers,
            euro_numbers,
            score,
        )

        position += 1


def inspect_ticket(statistics: dict) -> None:
    """Umožní ručně zadat tiket a zobrazit jeho skóre."""
    print()
    print("HODNOCENÍ VLASTNÍHO TIKETU")
    print("=" * 60)

    try:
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

        if len(main_numbers) != 5:
            raise ValueError(
                "Musíš zadat přesně 5 hlavních čísel."
            )

        if len(euro_numbers) != 2:
            raise ValueError(
                "Musíš zadat přesně 2 Euročísla."
            )

        if len(set(main_numbers)) != 5:
            raise ValueError(
                "Hlavní čísla se nesmějí opakovat."
            )

        if len(set(euro_numbers)) != 2:
            raise ValueError(
                "Euročísla se nesmějí opakovat."
            )

        if not all(
            1 <= number <= 50
            for number in main_numbers
        ):
            raise ValueError(
                "Hlavní čísla musí být od 1 do 50."
            )

        if not all(
            1 <= number <= 12
            for number in euro_numbers
        ):
            raise ValueError(
                "Euročísla musí být od 1 do 12."
            )

        score, details = score_ticket(
            main_numbers,
            euro_numbers,
            statistics,
        )

        properties = calculate_ticket_properties(
            main_numbers
        )

        filter_result = evaluate_ticket(main_numbers)

        print()
        print(
            f"Tiket: {format_numbers(main_numbers)} "
            f"| Euro: {format_numbers(euro_numbers)}"
        )
        print(f"Celkové skóre: {score:.1f}/100")
        print()
        print(f"Součet čísel: {properties['sum']}")
        print(
            f"Lichá/sudá: "
            f"{properties['odd']}/{properties['even']}"
        )
        print(
            f"Nízká/vysoká: "
            f"{properties['low']}/{properties['high']}"
        )
        print(
            f"Sousední dvojice: "
            f"{properties['consecutive']}"
        )
        print(f"Rozpětí: {properties['range']}")
        print()
        print("Dílčí skóre:")

        for name, value in details.items():
            print(
                f"{name:16s}: {value * 100:5.1f} %"
            )
        print()
        print("VÝSLEDEK FILTRŮ")
        print("=" * 60)

        for name, passed, message in filter_result["checks"]:
            symbol = "✓" if passed else "✗"
            print(f"{symbol} {name}: {message}")

        print()
        print(
            f"Splněno {filter_result['passed_count']} "
            f"z {filter_result['total_count']} filtrů."
        )

        if filter_result["passed"]:
            print("Tiket prošel všemi filtry.")
        else:
            print("Tiket neprošel všemi filtry.")

    except ValueError as error:
        print(f"\nChyba: {error}")


def read_count() -> int:
    """Načte požadovaný počet tiketů."""
    value = input(
        "Kolik tiketů chceš vytvořit? "
    ).strip()

    count = int(value)

    if not 1 <= count <= 50:
        raise ValueError(
            "Počet tiketů musí být od 1 do 50."
        )

    return count


def show_generator_menu() -> None:
    """Hlavní nabídka generátoru."""
    draws = load_draws()

    if not draws:
        print("Databáze neobsahuje žádná losování.")
        return

    print(
        f"Načteno {len(draws)} historických losování."
    )
    print("Připravuji statistiky...")

    statistics = prepare_statistics(draws)

    while True:
        print()
        print("=" * 65)
        print("GENERÁTOR EUROJACKPOTU")
        print("=" * 65)
        print("1 - Vygenerovat náhodné tikety")
        print("2 - Vygenerovat statisticky podobné tikety")
        print("3 - Ohodnotit vlastní tiket")
        print("4 - Ukončit generátor")
        print("=" * 65)

        choice = input("Vyber možnost: ").strip()

        try:
            if choice == "1":
                count = read_count()
                generate_random_tickets(count)

            elif choice == "2":
                count = read_count()
                generate_historical_tickets(
                    count,
                    statistics,
                )


            elif choice == "3":

                inspect_ticket(statistics)


            elif choice == "4":

                print("\nGenerátor byl ukončen.")

                break


            else:

                print(

                    "\nNeplatná volba. "

                    "Zadej číslo 1 až 4."

                )


        except (ValueError, RuntimeError) as error:
            print(f"\nChyba: {error}")

if __name__ == "__main__":
    show_generator_menu()