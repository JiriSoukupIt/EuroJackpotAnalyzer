from collections import Counter

from modules.analysis import load_draws


def get_last_draws(draws: list[dict], last_draws: int) -> list[dict]:
    """Vrátí požadovaný počet posledních losování."""
    return draws[:last_draws]


def show_hot_numbers(last_draws: int = 20) -> None:
    """Zobrazí nejčastější čísla za posledních N losování."""
    draws = load_draws()

    if not draws:
        print("\nDatabáze neobsahuje žádná losování.")
        return

    selected_draws = get_last_draws(draws, last_draws)

    main_counter = Counter()
    euro_counter = Counter()

    for draw in selected_draws:
        main_counter.update(draw["main"])
        euro_counter.update(draw["euro"])

    print()
    print("=" * 60)
    print(f"ŽHAVÁ ČÍSLA – POSLEDNÍCH {len(selected_draws)} LOSOVÁNÍ")
    print("=" * 60)

    print("\nHLAVNÍ ČÍSLA")
    print("-" * 30)

    for position, (number, count) in enumerate(
        main_counter.most_common(15),
        start=1,
    ):
        print(
            f"{position:2d}. "
            f"číslo {number:2d}   "
            f"{count:2d}×"
        )

    print("\nEUROČÍSLA")
    print("-" * 30)

    for position, (number, count) in enumerate(
        euro_counter.most_common(),
        start=1,
    ):
        print(
            f"{position:2d}. "
            f"číslo {number:2d}   "
            f"{count:2d}×"
        )


def show_cold_numbers(last_draws: int = 20) -> None:
    """Zobrazí nejméně častá čísla za posledních N losování."""
    draws = load_draws()

    if not draws:
        print("\nDatabáze neobsahuje žádná losování.")
        return

    selected_draws = get_last_draws(draws, last_draws)

    main_counter = Counter()
    euro_counter = Counter()

    for draw in selected_draws:
        main_counter.update(draw["main"])
        euro_counter.update(draw["euro"])

    for number in range(1, 51):
        main_counter.setdefault(number, 0)

    for number in range(1, 13):
        euro_counter.setdefault(number, 0)

    cold_main = sorted(
        main_counter.items(),
        key=lambda item: (item[1], item[0]),
    )[:15]

    cold_euro = sorted(
        euro_counter.items(),
        key=lambda item: (item[1], item[0]),
    )

    print()
    print("=" * 60)
    print(f"STUDENÁ ČÍSLA – POSLEDNÍCH {len(selected_draws)} LOSOVÁNÍ")
    print("=" * 60)

    print("\nHLAVNÍ ČÍSLA")
    print("-" * 30)

    for position, (number, count) in enumerate(
        cold_main,
        start=1,
    ):
        print(
            f"{position:2d}. "
            f"číslo {number:2d}   "
            f"{count:2d}×"
        )

    print("\nEUROČÍSLA")
    print("-" * 30)

    for position, (number, count) in enumerate(
        cold_euro,
        start=1,
    ):
        print(
            f"{position:2d}. "
            f"číslo {number:2d}   "
            f"{count:2d}×"
        )


def show_overdue_numbers() -> None:
    """Zobrazí čísla, která nejdéle nepadla."""
    draws = load_draws()

    if not draws:
        print("\nDatabáze neobsahuje žádná losování.")
        return

    main_delays = {}
    euro_delays = {}

    for number in range(1, 51):
        delay = next(
            (
                index
                for index, draw in enumerate(draws)
                if number in draw["main"]
            ),
            len(draws),
        )
        main_delays[number] = delay

    for number in range(1, 13):
        delay = next(
            (
                index
                for index, draw in enumerate(draws)
                if number in draw["euro"]
            ),
            len(draws),
        )
        euro_delays[number] = delay

    sorted_main = sorted(
        main_delays.items(),
        key=lambda item: (-item[1], item[0]),
    )[:15]

    sorted_euro = sorted(
        euro_delays.items(),
        key=lambda item: (-item[1], item[0]),
    )

    print()
    print("=" * 60)
    print("ČÍSLA, KTERÁ NEJDÉLE NEPADLA")
    print("=" * 60)

    print("\nHLAVNÍ ČÍSLA")
    print("-" * 30)

    for position, (number, delay) in enumerate(
        sorted_main,
        start=1,
    ):
        print(
            f"{position:2d}. "
            f"číslo {number:2d}   "
            f"nepadlo {delay} tahů"
        )

    print("\nEUROČÍSLA")
    print("-" * 30)

    for position, (number, delay) in enumerate(
        sorted_euro,
        start=1,
    ):
        print(
            f"{position:2d}. "
            f"číslo {number:2d}   "
            f"nepadlo {delay} tahů"
        )


def calculate_trends(
    draws: list[dict],
    draw_count: int = 20,
) -> tuple[list[tuple[int, int]], list[tuple[int, int]]]:
    """
    Porovná posledních N tahů s předchozími N tahy.

    Vrací:
    hlavní čísla a Euročísla ve formátu
    (číslo, rozdíl četnosti).
    """
    recent_draws = draws[:draw_count]
    previous_draws = draws[draw_count:draw_count * 2]

    recent_main = Counter()
    previous_main = Counter()
    recent_euro = Counter()
    previous_euro = Counter()

    for draw in recent_draws:
        recent_main.update(draw["main"])
        recent_euro.update(draw["euro"])

    for draw in previous_draws:
        previous_main.update(draw["main"])
        previous_euro.update(draw["euro"])

    main_trends = [
        (
            number,
            recent_main[number] - previous_main[number],
        )
        for number in range(1, 51)
    ]

    euro_trends = [
        (
            number,
            recent_euro[number] - previous_euro[number],
        )
        for number in range(1, 13)
    ]

    return main_trends, euro_trends


def show_rising_numbers(draw_count: int = 20) -> None:
    """Zobrazí čísla s největším růstem četnosti."""
    draws = load_draws()

    if len(draws) < draw_count * 2:
        print(
            f"\nPro tuto analýzu je potřeba alespoň "
            f"{draw_count * 2} losování."
        )
        return

    main_trends, euro_trends = calculate_trends(
        draws,
        draw_count,
    )

    rising_main = sorted(
        main_trends,
        key=lambda item: (-item[1], item[0]),
    )[:15]

    rising_euro = sorted(
        euro_trends,
        key=lambda item: (-item[1], item[0]),
    )

    print()
    print("=" * 60)
    print("ROSTOUCÍ ČÍSLA")
    print("=" * 60)
    print(
        f"Porovnání posledních {draw_count} tahů "
        f"s předchozími {draw_count} tahy."
    )

    print("\nHLAVNÍ ČÍSLA")
    print("-" * 30)

    for position, (number, difference) in enumerate(
        rising_main,
        start=1,
    ):
        print(
            f"{position:2d}. "
            f"číslo {number:2d}   "
            f"změna {difference:+d}"
        )

    print("\nEUROČÍSLA")
    print("-" * 30)

    for position, (number, difference) in enumerate(
        rising_euro,
        start=1,
    ):
        print(
            f"{position:2d}. "
            f"číslo {number:2d}   "
            f"změna {difference:+d}"
        )


def show_falling_numbers(draw_count: int = 20) -> None:
    """Zobrazí čísla s největším poklesem četnosti."""
    draws = load_draws()

    if len(draws) < draw_count * 2:
        print(
            f"\nPro tuto analýzu je potřeba alespoň "
            f"{draw_count * 2} losování."
        )
        return

    main_trends, euro_trends = calculate_trends(
        draws,
        draw_count,
    )

    falling_main = sorted(
        main_trends,
        key=lambda item: (item[1], item[0]),
    )[:15]

    falling_euro = sorted(
        euro_trends,
        key=lambda item: (item[1], item[0]),
    )

    print()
    print("=" * 60)
    print("KLESAJÍCÍ ČÍSLA")
    print("=" * 60)
    print(
        f"Porovnání posledních {draw_count} tahů "
        f"s předchozími {draw_count} tahy."
    )

    print("\nHLAVNÍ ČÍSLA")
    print("-" * 30)

    for position, (number, difference) in enumerate(
        falling_main,
        start=1,
    ):
        print(
            f"{position:2d}. "
            f"číslo {number:2d}   "
            f"změna {difference:+d}"
        )

    print("\nEUROČÍSLA")
    print("-" * 30)

    for position, (number, difference) in enumerate(
        falling_euro,
        start=1,
    ):
        print(
            f"{position:2d}. "
            f"číslo {number:2d}   "
            f"změna {difference:+d}"
        )


def get_trends_data(draw_count: int = 20) -> dict:
    """Vrátí trendová data pro GUI."""
    draws = load_draws()

    if not draws:
        return {
            "draw_count": 0,
            "hot_main": [],
            "hot_euro": [],
            "cold_main": [],
            "cold_euro": [],
            "overdue_main": [],
            "overdue_euro": [],
            "rising_main": [],
            "rising_euro": [],
            "falling_main": [],
            "falling_euro": [],
        }

    selected_draws = get_last_draws(draws, draw_count)

    main_counter = Counter()
    euro_counter = Counter()

    for draw in selected_draws:
        main_counter.update(draw["main"])
        euro_counter.update(draw["euro"])

    # Doplníme i čísla, která v období nepadla.
    for number in range(1, 51):
        main_counter.setdefault(number, 0)

    for number in range(1, 13):
        euro_counter.setdefault(number, 0)

    hot_main = main_counter.most_common(15)
    hot_euro = euro_counter.most_common()

    cold_main = sorted(
        main_counter.items(),
        key=lambda item: (item[1], item[0]),
    )[:15]

    cold_euro = sorted(
        euro_counter.items(),
        key=lambda item: (item[1], item[0]),
    )

    # Jak dlouho číslo nepadlo.
    main_delays = {}
    euro_delays = {}

    for number in range(1, 51):
        delay = next(
            (
                index
                for index, draw in enumerate(draws)
                if number in draw["main"]
            ),
            len(draws),
        )
        main_delays[number] = delay

    for number in range(1, 13):
        delay = next(
            (
                index
                for index, draw in enumerate(draws)
                if number in draw["euro"]
            ),
            len(draws),
        )
        euro_delays[number] = delay

    overdue_main = sorted(
        main_delays.items(),
        key=lambda item: (-item[1], item[0]),
    )[:15]

    overdue_euro = sorted(
        euro_delays.items(),
        key=lambda item: (-item[1], item[0]),
    )

    rising_main = []
    rising_euro = []
    falling_main = []
    falling_euro = []

    if len(draws) >= draw_count * 2:
        main_trends, euro_trends = calculate_trends(
            draws,
            draw_count,
        )

        rising_main = sorted(
            main_trends,
            key=lambda item: (-item[1], item[0]),
        )[:15]

        rising_euro = sorted(
            euro_trends,
            key=lambda item: (-item[1], item[0]),
        )

        falling_main = sorted(
            main_trends,
            key=lambda item: (item[1], item[0]),
        )[:15]

        falling_euro = sorted(
            euro_trends,
            key=lambda item: (item[1], item[0]),
        )

    return {
        "draw_count": len(selected_draws),
        "hot_main": hot_main,
        "hot_euro": hot_euro,
        "cold_main": cold_main,
        "cold_euro": cold_euro,
        "overdue_main": overdue_main,
        "overdue_euro": overdue_euro,
        "rising_main": rising_main,
        "rising_euro": rising_euro,
        "falling_main": falling_main,
        "falling_euro": falling_euro,
    }


def run_trends() -> None:
    """Zobrazí nabídku trendových analýz."""
    while True:
        print()
        print("=" * 60)
        print("TRENDY ČÍSEL")
        print("=" * 60)
        print("1 - Žhavá čísla")
        print("2 - Studená čísla")
        print("3 - Čísla, která nejdéle nepadla")
        print("4 - Rostoucí čísla")
        print("5 - Klesající čísla")
        print("0 - Zpět do hlavního menu")
        print("=" * 60)

        choice = input("Vyber možnost: ").strip()

        if choice == "1":
            show_hot_numbers()

        elif choice == "2":
            show_cold_numbers()

        elif choice == "3":
            show_overdue_numbers()

        elif choice == "4":
            show_rising_numbers()

        elif choice == "5":
            show_falling_numbers()

        elif choice == "0":
            break

        else:
            print("\nNeplatná volba. Zadej číslo od 0 do 5.")


if __name__ == "__main__":
    run_trends()