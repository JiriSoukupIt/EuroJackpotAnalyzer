from collections import Counter
from statistics import mean, pstdev

from modules.analysis import load_draws


MIN_MAIN_NUMBER = 1
MAX_MAIN_NUMBER = 50
MIN_EURO_NUMBER = 1
MAX_EURO_NUMBER = 12


def get_main_frequencies(draws: list[dict]) -> Counter:
    """Vrátí četnosti hlavních čísel."""
    frequencies = Counter()

    for draw in draws:
        frequencies.update(draw["main"])

    return frequencies


def get_euro_frequencies(draws: list[dict]) -> Counter:
    """Vrátí četnosti Euročísel."""
    frequencies = Counter()

    for draw in draws:
        frequencies.update(draw["euro"])

    return frequencies


def get_pair_frequencies(draws: list[dict]) -> Counter:
    """Vrátí četnosti všech dvojic hlavních čísel."""
    pairs = Counter()

    for draw in draws:
        numbers = sorted(draw["main"])

        for first_index in range(len(numbers)):
            for second_index in range(
                first_index + 1,
                len(numbers),
            ):
                pair = (
                    numbers[first_index],
                    numbers[second_index],
                )
                pairs[pair] += 1

    return pairs


def get_number_gaps(draws: list[dict]) -> dict[int, int]:
    """
    Spočítá, kolik losování jednotlivé hlavní číslo
    aktuálně nepadlo.
    """
    gaps = {
        number: len(draws)
        for number in range(
            MIN_MAIN_NUMBER,
            MAX_MAIN_NUMBER + 1,
        )
    }

    for index, draw in enumerate(draws):
        for number in draw["main"]:
            if gaps[number] == len(draws):
                gaps[number] = index

    return gaps


def normalize_value(
    value: float,
    minimum: float,
    maximum: float,
) -> float:
    """Převede hodnotu do rozsahu 0 až 1."""
    if maximum == minimum:
        return 0.5

    normalized = (
        value - minimum
    ) / (
        maximum - minimum
    )

    return max(0.0, min(1.0, normalized))


def calculate_frequency_score(
    numbers: list[int],
    frequencies: Counter,
) -> float:
    """Ohodnotí četnost vybraných čísel."""
    all_values = [
        frequencies[number]
        for number in range(
            MIN_MAIN_NUMBER,
            MAX_MAIN_NUMBER + 1,
        )
    ]

    minimum = min(all_values)
    maximum = max(all_values)

    scores = [
        normalize_value(
            frequencies[number],
            minimum,
            maximum,
        )
        for number in numbers
    ]

    return mean(scores) * 100


def calculate_gap_score(
    numbers: list[int],
    gaps: dict[int, int],
) -> float:
    """
    Ohodnotí aktuální pauzy čísel.

    Nejvyšší body dostávají čísla s přiměřenou pauzou.
    Extrémně krátká ani extrémně dlouhá pauza není
    automaticky považována za nejlepší.
    """
    all_gaps = list(gaps.values())

    average_gap = mean(all_gaps)

    if average_gap == 0:
        return 50.0

    scores = []

    for number in numbers:
        gap = gaps[number]

        difference = abs(gap - average_gap)
        score = max(
            0.0,
            1.0 - difference / (average_gap * 2),
        )

        scores.append(score)

    return mean(scores) * 100


def calculate_odd_even_score(
    numbers: list[int],
) -> float:
    """Ohodnotí poměr sudých a lichých čísel."""
    odd_count = sum(
        1
        for number in numbers
        if number % 2 != 0
    )

    if odd_count in (2, 3):
        return 100.0

    if odd_count in (1, 4):
        return 65.0

    return 25.0


def calculate_low_high_score(
    numbers: list[int],
) -> float:
    """
    Ohodnotí poměr nízkých a vysokých čísel.

    Nízká čísla: 1 až 25
    Vysoká čísla: 26 až 50
    """
    low_count = sum(
        1
        for number in numbers
        if number <= 25
    )

    if low_count in (2, 3):
        return 100.0

    if low_count in (1, 4):
        return 65.0

    return 25.0


def calculate_decade_score(
    numbers: list[int],
) -> float:
    """Ohodnotí rozložení čísel mezi desítkami."""
    decades = set()

    for number in numbers:
        if number <= 10:
            decades.add(1)
        elif number <= 20:
            decades.add(2)
        elif number <= 30:
            decades.add(3)
        elif number <= 40:
            decades.add(4)
        else:
            decades.add(5)

    decade_count = len(decades)

    if decade_count == 5:
        return 100.0

    if decade_count == 4:
        return 90.0

    if decade_count == 3:
        return 70.0

    if decade_count == 2:
        return 40.0

    return 10.0


def calculate_sum_score(
    numbers: list[int],
    draws: list[dict],
) -> tuple[float, int, float]:
    """Ohodnotí součet čísel podle historických součtů."""
    historical_sums = [
        sum(draw["main"])
        for draw in draws
    ]

    ticket_sum = sum(numbers)
    average_sum = mean(historical_sums)

    deviation = pstdev(historical_sums)

    if deviation == 0:
        return 50.0, ticket_sum, average_sum

    distance = abs(
        ticket_sum - average_sum
    )

    score = max(
        0.0,
        1.0 - distance / (deviation * 2.5),
    )

    return score * 100, ticket_sum, average_sum


def calculate_pair_score(
    numbers: list[int],
    pair_frequencies: Counter,
) -> float:
    """Ohodnotí historickou četnost dvojic v tiketu."""
    ticket_pairs = []

    sorted_numbers = sorted(numbers)

    for first_index in range(len(sorted_numbers)):
        for second_index in range(
            first_index + 1,
            len(sorted_numbers),
        ):
            pair = (
                sorted_numbers[first_index],
                sorted_numbers[second_index],
            )
            ticket_pairs.append(
                pair_frequencies[pair]
            )

    if not ticket_pairs:
        return 0.0

    all_pair_values = list(pair_frequencies.values())

    if not all_pair_values:
        return 50.0

    maximum = max(all_pair_values)

    if maximum == 0:
        return 50.0

    return (
        mean(ticket_pairs) / maximum
    ) * 100


def calculate_consecutive_score(
    numbers: list[int],
) -> tuple[float, int]:
    """Vyhodnotí počet po sobě jdoucích dvojic."""
    sorted_numbers = sorted(numbers)

    consecutive_count = 0

    for first, second in zip(
        sorted_numbers,
        sorted_numbers[1:],
    ):
        if second - first == 1:
            consecutive_count += 1

    if consecutive_count == 0:
        return 90.0, consecutive_count

    if consecutive_count == 1:
        return 100.0, consecutive_count

    if consecutive_count == 2:
        return 60.0, consecutive_count

    return 25.0, consecutive_count


def calculate_recent_draw_similarity_score(
    numbers: list[int],
    draws: list[dict],
    recent_draws: int = 10,
) -> tuple[float, int]:
    """
    Ohodnotí podobnost s posledními losováními.

    Čím méně společných čísel s posledními losováními,
    tím vyšší skóre.
    """
    maximum_overlap = 0

    for draw in draws[:recent_draws]:
        overlap = len(
            set(numbers) & set(draw["main"])
        )

        maximum_overlap = max(
            maximum_overlap,
            overlap,
        )

    if maximum_overlap == 0:
        return 100.0, maximum_overlap

    if maximum_overlap == 1:
        return 90.0, maximum_overlap

    if maximum_overlap == 2:
        return 70.0, maximum_overlap

    if maximum_overlap == 3:
        return 35.0, maximum_overlap

    return 10.0, maximum_overlap


def calculate_euro_score(
    euro_numbers: list[int],
    euro_frequencies: Counter,
) -> float:
    """Ohodnotí četnost Euročísel."""
    all_values = [
        euro_frequencies[number]
        for number in range(
            MIN_EURO_NUMBER,
            MAX_EURO_NUMBER + 1,
        )
    ]

    minimum = min(all_values)
    maximum = max(all_values)

    scores = [
        normalize_value(
            euro_frequencies[number],
            minimum,
            maximum,
        )
        for number in euro_numbers
    ]

    return mean(scores) * 100


def validate_ticket(
    main_numbers: list[int],
    euro_numbers: list[int],
) -> None:
    """Zkontroluje správnost tiketu."""
    if len(main_numbers) != 5:
        raise ValueError(
            "Musíš zadat přesně 5 hlavních čísel."
        )

    if len(set(main_numbers)) != 5:
        raise ValueError(
            "Hlavní čísla se nesmí opakovat."
        )

    if any(
        number < MIN_MAIN_NUMBER
        or number > MAX_MAIN_NUMBER
        for number in main_numbers
    ):
        raise ValueError(
            "Hlavní čísla musí být v rozsahu 1 až 50."
        )

    if len(euro_numbers) != 2:
        raise ValueError(
            "Musíš zadat přesně 2 Euročísla."
        )

    if len(set(euro_numbers)) != 2:
        raise ValueError(
            "Euročísla se nesmí opakovat."
        )

    if any(
        number < MIN_EURO_NUMBER
        or number > MAX_EURO_NUMBER
        for number in euro_numbers
    ):
        raise ValueError(
            "Euročísla musí být v rozsahu 1 až 12."
        )


def get_rating_text(score: float) -> str:
    """Převede bodové hodnocení na text."""
    if score >= 85:
        return "velmi dobře vyvážený tiket"

    if score >= 75:
        return "dobře vyvážený tiket"

    if score >= 65:
        return "nadprůměrně vyvážený tiket"

    if score >= 50:
        return "průměrně vyvážený tiket"

    if score >= 35:
        return "méně vyvážený tiket"

    return "výrazně nevyvážený tiket"


def score_ticket(
    main_numbers: list[int],
    euro_numbers: list[int],
    draws: list[dict],
) -> dict:
    """Vypočítá celkové skóre zadaného tiketu."""
    validate_ticket(
        main_numbers,
        euro_numbers,
    )

    main_numbers = sorted(main_numbers)
    euro_numbers = sorted(euro_numbers)

    main_frequencies = get_main_frequencies(draws)
    euro_frequencies = get_euro_frequencies(draws)
    pair_frequencies = get_pair_frequencies(draws)
    gaps = get_number_gaps(draws)

    frequency_score = calculate_frequency_score(
        main_numbers,
        main_frequencies,
    )

    gap_score = calculate_gap_score(
        main_numbers,
        gaps,
    )

    odd_even_score = calculate_odd_even_score(
        main_numbers
    )

    low_high_score = calculate_low_high_score(
        main_numbers
    )

    decade_score = calculate_decade_score(
        main_numbers
    )

    sum_score, ticket_sum, average_sum = (
        calculate_sum_score(
            main_numbers,
            draws,
        )
    )

    pair_score = calculate_pair_score(
        main_numbers,
        pair_frequencies,
    )

    consecutive_score, consecutive_count = (
        calculate_consecutive_score(
            main_numbers
        )
    )

    recent_score, recent_overlap = (
        calculate_recent_draw_similarity_score(
            main_numbers,
            draws,
        )
    )

    euro_score = calculate_euro_score(
        euro_numbers,
        euro_frequencies,
    )

    weighted_scores = {
        "Četnost hlavních čísel": (
            frequency_score,
            0.15,
        ),
        "Aktuální pauzy": (
            gap_score,
            0.12,
        ),
        "Sudá a lichá čísla": (
            odd_even_score,
            0.12,
        ),
        "Nízká a vysoká čísla": (
            low_high_score,
            0.12,
        ),
        "Rozložení po desítkách": (
            decade_score,
            0.10,
        ),
        "Součet hlavních čísel": (
            sum_score,
            0.14,
        ),
        "Historické dvojice": (
            pair_score,
            0.05,
        ),
        "Po sobě jdoucí čísla": (
            consecutive_score,
            0.05,
        ),
        "Četnost Euročísel": (
            euro_score,
            0.05,
        ),
        "Podobnost s posledními losováními": (
            recent_score,
            0.10,
        ),
    }

    total_score = sum(
        score * weight
        for score, weight in weighted_scores.values()
    )

    odd_count = sum(
        1
        for number in main_numbers
        if number % 2 != 0
    )

    low_count = sum(
        1
        for number in main_numbers
        if number <= 25
    )

    return {
        "main_numbers": main_numbers,
        "euro_numbers": euro_numbers,
        "total_score": total_score,
        "rating": get_rating_text(total_score),
        "details": weighted_scores,
        "ticket_sum": ticket_sum,
        "average_sum": average_sum,
        "odd_count": odd_count,
        "even_count": 5 - odd_count,
        "low_count": low_count,
        "high_count": 5 - low_count,
        "consecutive_count": consecutive_count,
        "recent_overlap": recent_overlap,
    }


def show_ticket_score(result: dict) -> None:
    """Vypíše podrobné hodnocení tiketu."""
    main_text = " ".join(
        f"{number:02d}"
        for number in result["main_numbers"]
    )

    euro_text = " ".join(
        f"{number:02d}"
        for number in result["euro_numbers"]
    )

    print()
    print("=" * 70)
    print("STATISTICKÉ HODNOCENÍ TIKETU")
    print("=" * 70)
    print(f"Hlavní čísla: {main_text}")
    print(f"Euročísla:    {euro_text}")
    print()
    print(
        f"Celkové skóre: "
        f"{result['total_score']:.1f} / 100"
    )
    print(
        f"Hodnocení:     "
        f"{result['rating']}"
    )

    print()
    print("DÍLČÍ HODNOCENÍ")
    print("-" * 70)

    for name, (score, weight) in result[
        "details"
    ].items():
        print(
            f"{name:30s} "
            f"{score:6.1f} bodů "
            f"(váha {weight * 100:.0f} %)"
        )

    print()
    print("VLASTNOSTI TIKETU")
    print("-" * 70)
    print(
        f"Součet hlavních čísel:       "
        f"{result['ticket_sum']}"
    )
    print(
        f"Historický průměr součtu:    "
        f"{result['average_sum']:.1f}"
    )
    print(
        f"Lichá / sudá:                "
        f"{result['odd_count']} / "
        f"{result['even_count']}"
    )
    print(
        f"Nízká / vysoká:              "
        f"{result['low_count']} / "
        f"{result['high_count']}"
    )
    print(
        f"Po sobě jdoucí dvojice:      "
        f"{result['consecutive_count']}"
    )
    print(
        f"Největší shoda s posledními losováními: "
        f"{result['recent_overlap']} čísel"
    )
    print(
        "Poznámka: skóre hodnotí pouze podobnost "
        "s historickými vzory."
    )
    print(
        "Nezvyšuje matematickou pravděpodobnost "
        "výhry v náhodném losování."
    )


def read_numbers(
    prompt: str,
    expected_count: int,
) -> list[int]:
    """Načte čísla oddělená mezerou nebo čárkou."""
    text = input(prompt).strip()

    numbers = [
        int(value)
        for value in text.replace(",", " ").split()
    ]

    if len(numbers) != expected_count:
        raise ValueError(
            f"Je potřeba zadat přesně "
            f"{expected_count} čísel."
        )

    return sorted(numbers)


def run_ticket_predictor() -> None:
    """Spustí interaktivní hodnocení tiketu."""
    draws = load_draws()

    if not draws:
        print("\nDatabáze neobsahuje žádná losování.")
        return

    print()
    print("=" * 70)
    print("HODNOCENÍ VLASTNÍHO TIKETU")
    print("=" * 70)

    try:
        main_numbers = read_numbers(
            "Zadej 5 hlavních čísel: ",
            5,
        )

        euro_numbers = read_numbers(
            "Zadej 2 Euročísla: ",
            2,
        )

        result = score_ticket(
            main_numbers,
            euro_numbers,
            draws,
        )

        show_ticket_score(result)

    except ValueError as error:
        print(f"\nChyba: {error}")

    except Exception as error:
        print(
            f"\nHodnocení tiketu selhalo: {error}"
        )

if __name__ == "__main__":
    run_ticket_predictor()