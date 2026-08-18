import json
from dataclasses import dataclass, asdict
from typing import Iterable
from modules.config import FILTERS_FILE
from modules.analysis import load_draws


@dataclass
class FilterSettings:
    """Nastavení pravidel pro kontrolu tiketu."""

    enable_sum: bool = True
    enable_odd_even: bool = True
    enable_low_high: bool = True
    enable_consecutive: bool = True
    enable_range: bool = True
    enable_decades: bool = True
    enable_repeat_last_draw: bool = True

    minimum_sum: int = 80
    maximum_sum: int = 180

    allowed_odd_counts: tuple[int, ...] = (2, 3)
    allowed_low_counts: tuple[int, ...] = (2, 3)

    maximum_consecutive_run: int = 2
    maximum_repeated_from_last_draw: int = 2

    minimum_range: int = 20
    maximum_range: int = 49

    maximum_numbers_in_one_decade: int = 3


DEFAULT_SETTINGS = FilterSettings()


def read_integer_setting(
        prompt: str,
        current_value: int,
        minimum_value: int,
        maximum_value: int,
) -> int:
    """Načte celé číslo s možností ponechat původní hodnotu."""
    value = input(
        f"{prompt} [Enter = {current_value}]: "
    ).strip()

    if not value:
        return current_value

    number = int(value)

    if number < minimum_value or number > maximum_value:
        raise ValueError(
            f"Hodnota musí být od "
            f"{minimum_value} do {maximum_value}."
        )

    return number


def edit_filter_settings(
        settings: FilterSettings = DEFAULT_SETTINGS,
) -> None:
    """Umožní upravit číselné hodnoty filtrů."""
    while True:
        print()
        print("=" * 65)
        print("ÚPRAVA HODNOT FILTRŮ")
        print("=" * 65)
        print(
            f"1 - Minimální součet: "
            f"{settings.minimum_sum}"
        )
        print(
            f"2 - Maximální součet: "
            f"{settings.maximum_sum}"
        )
        print(
            f"3 - Nejdelší řada po sobě: "
            f"{settings.maximum_consecutive_run}"
        )
        print(
            f"4 - Maximum opakovaných čísel: "
            f"{settings.maximum_repeated_from_last_draw}"
        )
        print(
            f"5 - Minimální rozpětí: "
            f"{settings.minimum_range}"
        )
        print(
            f"6 - Maximální rozpětí: "
            f"{settings.maximum_range}"
        )
        print(
            f"7 - Maximum čísel v jedné desítce: "
            f"{settings.maximum_numbers_in_one_decade}"
        )
        print("0 - Zpět")
        print("=" * 65)

        choice = input("Vyber možnost: ").strip()

        try:
            if choice == "1":
                settings.minimum_sum = read_integer_setting(
                    "Nový minimální součet",
                    settings.minimum_sum,
                    15,
                    settings.maximum_sum,
                )

            elif choice == "2":
                settings.maximum_sum = read_integer_setting(
                    "Nový maximální součet",
                    settings.maximum_sum,
                    settings.minimum_sum,
                    240,
                )

            elif choice == "3":
                settings.maximum_consecutive_run = (
                    read_integer_setting(
                        "Nejdelší povolená řada",
                        settings.maximum_consecutive_run,
                        1,
                        5,
                    )
                )

            elif choice == "4":
                settings.maximum_repeated_from_last_draw = (
                    read_integer_setting(
                        "Maximum opakovaných čísel",
                        settings.maximum_repeated_from_last_draw,
                        0,
                        5,
                    )
                )

            elif choice == "5":
                settings.minimum_range = read_integer_setting(
                    "Nové minimální rozpětí",
                    settings.minimum_range,
                    4,
                    settings.maximum_range,
                )

            elif choice == "6":
                settings.maximum_range = read_integer_setting(
                    "Nové maximální rozpětí",
                    settings.maximum_range,
                    settings.minimum_range,
                    49,
                )

            elif choice == "7":
                settings.maximum_numbers_in_one_decade = (
                    read_integer_setting(
                        "Maximum čísel v jedné desítce",
                        settings.maximum_numbers_in_one_decade,
                        1,
                        5,
                    )
                )

            elif choice == "0":
                break

            else:
                print()
                print("Neplatná volba. Zadej číslo 0 až 7.")

        except ValueError as error:
            print()
            print(f"Chyba: {error}")


def normalize_ticket(numbers: Iterable[int]) -> list[int]:
    """
    Převede zadaná čísla na seřazený seznam celých čísel.

    Vyvolá ValueError, pokud tiket není platný.
    """
    ticket = sorted(int(number) for number in numbers)

    if len(ticket) != 5:
        raise ValueError("Tiket musí obsahovat přesně 5 hlavních čísel.")

    if len(set(ticket)) != 5:
        raise ValueError("Čísla na tiketu se nesmí opakovat.")

    if any(number < 1 or number > 50 for number in ticket):
        raise ValueError("Hlavní čísla musí být v rozsahu 1 až 50.")

    return ticket


def check_sum(
        ticket: list[int],
        settings: FilterSettings = DEFAULT_SETTINGS,
) -> tuple[bool, str]:
    """Zkontroluje součet čísel."""
    ticket_sum = sum(ticket)

    passed = settings.minimum_sum <= ticket_sum <= settings.maximum_sum

    message = (
        f"Součet {ticket_sum} "
        f"(povoleno {settings.minimum_sum} až {settings.maximum_sum})"
    )

    return passed, message


def check_odd_even(
        ticket: list[int],
        settings: FilterSettings = DEFAULT_SETTINGS,
) -> tuple[bool, str]:
    """Zkontroluje poměr lichých a sudých čísel."""
    odd_count = sum(number % 2 != 0 for number in ticket)
    even_count = len(ticket) - odd_count

    passed = odd_count in settings.allowed_odd_counts

    message = f"{odd_count} lichých / {even_count} sudých"

    return passed, message


def check_low_high(
        ticket: list[int],
        settings: FilterSettings = DEFAULT_SETTINGS,
) -> tuple[bool, str]:
    """Zkontroluje poměr nízkých a vysokých čísel."""
    low_count = sum(number <= 25 for number in ticket)
    high_count = len(ticket) - low_count

    passed = low_count in settings.allowed_low_counts

    message = f"{low_count} nízkých / {high_count} vysokých"

    return passed, message


def get_longest_consecutive_run(ticket: list[int]) -> int:
    """Vrátí délku nejdelší řady po sobě jdoucích čísel."""
    longest_run = 1
    current_run = 1

    for first, second in zip(ticket, ticket[1:]):
        if second == first + 1:
            current_run += 1
            longest_run = max(longest_run, current_run)
        else:
            current_run = 1

    return longest_run


def check_consecutive(
        ticket: list[int],
        settings: FilterSettings = DEFAULT_SETTINGS,
) -> tuple[bool, str]:
    """Zkontroluje délku řady po sobě jdoucích čísel."""
    longest_run = get_longest_consecutive_run(ticket)

    passed = longest_run <= settings.maximum_consecutive_run

    message = (
        f"Nejdelší souvislá řada: {longest_run} "
        f"(maximum {settings.maximum_consecutive_run})"
    )

    return passed, message


def check_range(
        ticket: list[int],
        settings: FilterSettings = DEFAULT_SETTINGS,
) -> tuple[bool, str]:
    """Zkontroluje rozpětí mezi nejnižším a nejvyšším číslem."""
    ticket_range = max(ticket) - min(ticket)

    passed = settings.minimum_range <= ticket_range <= settings.maximum_range

    message = (
        f"Rozpětí {ticket_range} "
        f"(povoleno {settings.minimum_range} až {settings.maximum_range})"
    )

    return passed, message


def get_decade_counts(ticket: list[int]) -> list[int]:
    """
    Vrátí obsazení skupin:

    1–10
    11–20
    21–30
    31–40
    41–50
    """
    groups = [0, 0, 0, 0, 0]

    for number in ticket:
        group_index = min((number - 1) // 10, 4)
        groups[group_index] += 1

    return groups


def check_decades(
        ticket: list[int],
        settings: FilterSettings = DEFAULT_SETTINGS,
) -> tuple[bool, str]:
    """Zkontroluje maximální počet čísel v jedné desítkové skupině."""
    groups = get_decade_counts(ticket)
    largest_group = max(groups)

    passed = largest_group <= settings.maximum_numbers_in_one_decade

    formatted_groups = " | ".join(str(value) for value in groups)

    message = (
        f"Rozložení {formatted_groups}, "
        f"maximum v jedné skupině: {largest_group}"
    )

    return passed, message


def get_last_draw_main_numbers() -> set[int]:
    """Vrátí hlavní čísla z posledního losování."""
    draws = load_draws()

    if not draws:
        return set()

    return set(draws[0]["main"])


def check_repeated_from_last_draw(
        ticket: list[int],
        last_draw: set[int],
        settings: FilterSettings = DEFAULT_SETTINGS,
) -> tuple[bool, str]:
    """Zkontroluje počet čísel opakovaných z posledního losování."""
    repeated_numbers = sorted(set(ticket) & last_draw)
    repeated_count = len(repeated_numbers)

    passed = repeated_count <= settings.maximum_repeated_from_last_draw

    if repeated_numbers:
        numbers_text = ", ".join(str(number) for number in repeated_numbers)
    else:
        numbers_text = "žádná"

    message = (
        f"Opakovaná čísla: {numbers_text}; "
        f"počet {repeated_count} "
        f"(maximum {settings.maximum_repeated_from_last_draw})"
    )

    return passed, message


def evaluate_ticket(
        numbers: Iterable[int],
        settings: FilterSettings = DEFAULT_SETTINGS,
) -> dict:
    """
    Provede všechny kontroly tiketu.

    Vrátí slovník s tiketam, výsledky jednotlivých filtrů
    a celkovým výsledkem.
    """
    ticket = normalize_ticket(numbers)
    last_draw = get_last_draw_main_numbers()

    checks = []

    if settings.enable_sum:
        checks.append(
            ("Součet", *check_sum(ticket, settings))
        )

    if settings.enable_odd_even:
        checks.append(
            ("Lichá a sudá", *check_odd_even(ticket, settings))
        )

    if settings.enable_low_high:
        checks.append(
            ("Nízká a vysoká", *check_low_high(ticket, settings))
        )

    if settings.enable_consecutive:
        checks.append(
            ("Po sobě jdoucí", *check_consecutive(ticket, settings))
        )

    if settings.enable_range:
        checks.append(
            ("Rozpětí", *check_range(ticket, settings))
        )

    if settings.enable_decades:
        checks.append(
            ("Desítkové skupiny", *check_decades(ticket, settings))
        )

    if settings.enable_repeat_last_draw:
        checks.append(
            (
                "Opakování posledního tahu",
                *check_repeated_from_last_draw(
                    ticket,
                    last_draw,
                    settings,
                ),
            )
        )

    passed_count = sum(passed for _, passed, _ in checks)
    total_count = len(checks)

    return {
        "ticket": ticket,
        "checks": checks,
        "passed_count": passed_count,
        "total_count": total_count,
        "passed": passed_count == total_count,
    }


def show_ticket_result(result: dict) -> None:
    """Zobrazí výsledek kontroly tiketu."""
    ticket_text = " ".join(f"{number:02d}" for number in result["ticket"])

    print()
    print("=" * 65)
    print(f"TEST TIKETU: {ticket_text}")
    print("=" * 65)

    for name, passed, message in result["checks"]:
        symbol = "✓" if passed else "✗"
        print(f"{symbol} {name}: {message}")

    print()
    print(
        f"Výsledek: {result['passed_count']} "
        f"z {result['total_count']} filtrů splněno."
    )

    if result["passed"]:
        print("Tiket prošel všemi filtry.")
    else:
        print("Tiket neprošel všemi filtry.")


def read_ticket_from_user() -> list[int]:
    """Načte pět hlavních čísel od uživatele."""
    user_input = input(
        "Zadej 5 hlavních čísel oddělených mezerou: "
    ).strip()

    parts = user_input.replace(",", " ").split()

    return normalize_ticket(parts)


def show_current_settings(
        settings: FilterSettings = DEFAULT_SETTINGS,
) -> None:
    """Zobrazí aktuální nastavení filtrů."""
    print()
    print("AKTUÁLNÍ NASTAVENÍ FILTRŮ")
    print("=" * 65)
    print(
        f"Součet: "
        f"{settings.minimum_sum} až {settings.maximum_sum}"
    )
    print(
        f"Povolený počet lichých: "
        f"{', '.join(map(str, settings.allowed_odd_counts))}"
    )
    print(
        f"Povolený počet nízkých: "
        f"{', '.join(map(str, settings.allowed_low_counts))}"
    )
    print(
        f"Nejdelší řada po sobě: "
        f"{settings.maximum_consecutive_run}"
    )
    print(
        f"Opakování posledního tahu: "
        f"maximálně {settings.maximum_repeated_from_last_draw}"
    )
    print(
        f"Rozpětí: "
        f"{settings.minimum_range} až {settings.maximum_range}"
    )
    print(
        f"Čísel v jedné desítkové skupině: "
        f"maximálně {settings.maximum_numbers_in_one_decade}"
    )


def show_filter_switches(
        settings: FilterSettings = DEFAULT_SETTINGS,
) -> None:
    """Zobrazí, které filtry jsou zapnuté."""
    filters = [
        ("Součet", settings.enable_sum),
        ("Lichá a sudá", settings.enable_odd_even),
        ("Nízká a vysoká", settings.enable_low_high),
        ("Po sobě jdoucí", settings.enable_consecutive),
        ("Rozpětí", settings.enable_range),
        ("Desítkové skupiny", settings.enable_decades),
        (
            "Opakování posledního tahu",
            settings.enable_repeat_last_draw,
        ),
    ]

    print()
    print("STAV FILTRŮ")
    print("=" * 60)

    for number, (name, enabled) in enumerate(filters, start=1):
        state = "ZAPNUTO" if enabled else "VYPNUTO"
        print(f"{number} - {name}: {state}")


def toggle_filters(
        settings: FilterSettings = DEFAULT_SETTINGS,
) -> None:
    """Umožní zapnout nebo vypnout jednotlivé filtry."""
    attributes = {
        "1": "enable_sum",
        "2": "enable_odd_even",
        "3": "enable_low_high",
        "4": "enable_consecutive",
        "5": "enable_range",
        "6": "enable_decades",
        "7": "enable_repeat_last_draw",
    }

    while True:
        show_filter_switches(settings)

        print()
        print("Zadej číslo filtru pro přepnutí.")
        print("0 - Zpět")

        choice = input("Vyber možnost: ").strip()

        if choice == "0":
            break

        attribute = attributes.get(choice)

        if attribute is None:
            print("\nNeplatná volba.")
            continue

        current_value = getattr(settings, attribute)
        setattr(settings, attribute, not current_value)

        new_state = "zapnut" if not current_value else "vypnut"
        print(f"\nFiltr byl {new_state}.")


def save_filter_settings(
        settings: FilterSettings = DEFAULT_SETTINGS,
) -> None:
    """Uloží nastavení filtrů do JSON."""
    with open(
            FILTERS_FILE,
            "w",
            encoding="utf-8",
    ) as file:
        json.dump(
            asdict(settings),
            file,
            indent=4,
            ensure_ascii=False,
        )

    print()
    print("Nastavení bylo uloženo.")


def load_filter_settings(
    settings: FilterSettings = DEFAULT_SETTINGS,
    show_message: bool = True,
) -> bool:
    """Načte nastavení filtrů z JSON souboru."""
    if not FILTERS_FILE.exists():
        if show_message:
            print()
            print("Uložené nastavení zatím neexistuje.")

        return False

    try:
        with open(
            FILTERS_FILE,
            "r",
            encoding="utf-8",
        ) as file:
            saved_data = json.load(file)

        tuple_attributes = {
            "allowed_odd_counts",
            "allowed_low_counts",
        }

        for attribute, value in saved_data.items():
            if not hasattr(settings, attribute):
                continue

            if attribute in tuple_attributes:
                value = tuple(value)

            setattr(settings, attribute, value)

        if show_message:
            print()
            print("Nastavení bylo načteno.")

        return True

    except (OSError, json.JSONDecodeError, TypeError) as error:
        if show_message:
            print()
            print(f"Nastavení se nepodařilo načíst: {error}")

        return False


def run_filters() -> None:
    """Zobrazí nabídku filtrů tiketů."""
    while True:
        print()
        print("=" * 65)
        print("FILTRY TIKETŮ")
        print("=" * 65)
        print("1 - Test vlastního tiketu")
        print("2 - Zobrazit nastavení filtrů")
        print("3 - Zapnout nebo vypnout filtry")
        print("4 - Upravit hodnoty filtrů")
        print("5 - Uložit nastavení")
        print("6 - Načíst uložené nastavení")
        print("0 - Zpět do hlavního menu")
        print("=" * 65)

        choice = input("Vyber možnost: ").strip()

        if choice == "1":
            try:
                ticket = read_ticket_from_user()
                result = evaluate_ticket(ticket)
                show_ticket_result(result)

            except ValueError as error:
                print()
                print(f"Chyba: {error}")

        elif choice == "2":
            show_current_settings()


        elif choice == "3":

            toggle_filters()


        elif choice == "4":

            edit_filter_settings()


        elif choice == "5":

            save_filter_settings()

        elif choice == "6":

            load_filter_settings()


        elif choice == "0":
            break

        else:
            print()
            print("Neplatná volba. Zadej číslo 0 až 6.")

load_filter_settings(show_message=False)


if __name__ == "__main__":
    run_filters()
