from collections import Counter
from statistics import mean

from modules.analysis import load_draws


def analyze_number(
    number: int,
    draws: list[dict],
) -> dict:
    """Spočítá podrobnou statistiku jednoho hlavního čísla."""
    chronological_draws = list(reversed(draws))

    occurrence_positions = []
    occurrence_dates = []
    companion_numbers = Counter()

    for index, draw in enumerate(chronological_draws):
        if number in draw["main"]:
            occurrence_positions.append(index)
            occurrence_dates.append(draw["date"])

            for companion in draw["main"]:
                if companion != number:
                    companion_numbers[companion] += 1

    occurrence_count = len(occurrence_positions)
    total_draws = len(draws)

    percentage = (
        occurrence_count / total_draws * 100
        if total_draws
        else 0
    )

    gaps = []

    for previous, current in zip(
        occurrence_positions,
        occurrence_positions[1:],
    ):
        gap = current - previous - 1
        gaps.append(gap)

    if occurrence_positions:
        current_gap = (
            len(chronological_draws)
            - occurrence_positions[-1]
            - 1
        )
    else:
        current_gap = total_draws

    longest_gap = max(gaps, default=current_gap)
    longest_gap = max(longest_gap, current_gap)

    average_gap = mean(gaps) if gaps else 0

    last_date = (
        occurrence_dates[-1]
        if occurrence_dates
        else None
    )

    first_date = (
        occurrence_dates[0]
        if occurrence_dates
        else None
    )

    return {
        "number": number,
        "total_draws": total_draws,
        "occurrence_count": occurrence_count,
        "percentage": percentage,
        "first_date": first_date,
        "last_date": last_date,
        "current_gap": current_gap,
        "longest_gap": longest_gap,
        "average_gap": average_gap,
        "companions": companion_numbers,
    }


def show_number_analysis(
    result: dict,
    companion_limit: int = 10,
) -> None:
    """Vypíše výsledek analýzy jednoho čísla."""
    print()
    print("=" * 65)
    print(f"ANALÝZA HLAVNÍHO ČÍSLA {result['number']}")
    print("=" * 65)

    print(
        f"Počet analyzovaných losování: "
        f"{result['total_draws']}"
    )
    print(
        f"Počet výskytů:               "
        f"{result['occurrence_count']}×"
    )
    print(
        f"Podíl všech losování:         "
        f"{result['percentage']:.2f} %"
    )

    if result["last_date"] is None:
        print("Číslo v databázi nikdy nepadlo.")
        return

    print(
        f"První zaznamenaný výskyt:     "
        f"{result['first_date']}"
    )
    print(
        f"Poslední zaznamenaný výskyt:  "
        f"{result['last_date']}"
    )
    print(
        f"Aktuální pauza:               "
        f"{result['current_gap']} losování"
    )
    print(
        f"Nejdelší pauza:               "
        f"{result['longest_gap']} losování"
    )
    print(
        f"Průměrná pauza:               "
        f"{result['average_gap']:.2f} losování"
    )

    print()
    print("NEJČASTĚJŠÍ DOPROVODNÁ ČÍSLA")
    print("-" * 65)

    companions = result["companions"].most_common(
        companion_limit
    )

    if not companions:
        print("Nejsou dostupná žádná doprovodná čísla.")
        return

    for position, (number, count) in enumerate(
        companions,
        start=1,
    ):
        print(
            f"{position:2d}. číslo {number:2d}  "
            f"společně {count:3d}×"
        )


def read_number() -> int:
    """Načte hlavní číslo od 1 do 50."""
    value = input(
        "Zadej hlavní číslo od 1 do 50: "
    ).strip()

    number = int(value)

    if not 1 <= number <= 50:
        raise ValueError(
            "Číslo musí být v rozsahu 1 až 50."
        )

    return number


def run_number_analysis() -> None:
    """Spustí interaktivní analýzu jednoho čísla."""
    draws = load_draws()

    if not draws:
        print("\nDatabáze neobsahuje žádná losování.")
        return

    print()
    print("=" * 65)
    print("ANALÝZA JEDNOTLIVÉHO ČÍSLA")
    print("=" * 65)

    try:
        number = read_number()
        result = analyze_number(number, draws)
        show_number_analysis(result)

    except ValueError as error:
        print(f"\nChyba: {error}")


if __name__ == "__main__":
    run_number_analysis()