import random
import time
from collections import Counter

from modules.analysis import load_draws
from modules.ticket_predictor import score_ticket
from modules.ticket_reports import save_best_tickets
from modules.filters import evaluate_ticket


DEFAULT_CANDIDATE_COUNT = 25000
DEFAULT_RESULT_COUNT = 6


def generate_random_ticket() -> tuple[list[int], list[int]]:
    """Vytvoří jeden náhodný tiket EuroJackpot."""
    main_numbers = sorted(
        random.sample(range(1, 51), 5)
    )

    euro_numbers = sorted(
        random.sample(range(1, 13), 2)
    )

    return main_numbers, euro_numbers


def ticket_to_key(
    main_numbers: list[int],
    euro_numbers: list[int],
) -> tuple:
    """Vytvoří jednoznačný klíč tiketu."""
    return (
        tuple(main_numbers),
        tuple(euro_numbers),
    )


def select_diverse_tickets(
    scored_tickets: list[dict],
    result_count: int,
    maximum_shared_main_numbers: int = 3,
) -> list[dict]:
    """
    Vybere nejlépe hodnocené tikety tak, aby nebyly
    všechny téměř stejné.

    Dva vybrané tikety mohou mít společná maximálně
    3 hlavní čísla.
    """
    selected_tickets = []

    for ticket in scored_tickets:
        ticket_numbers = set(ticket["main_numbers"])

        is_too_similar = any(
            len(
                ticket_numbers
                & set(selected["main_numbers"])
            ) > maximum_shared_main_numbers
            for selected in selected_tickets
        )

        if is_too_similar:
            continue

        selected_tickets.append(ticket)

        if len(selected_tickets) >= result_count:
            break

    return selected_tickets

def show_top_number_statistics(
    tickets: list[dict],
    top_count: int = 1000,
) -> None:
    """Zobrazí četnost čísel v nejlépe hodnocených tiketech."""
    selected_tickets = tickets[:top_count]

    main_counter = Counter()
    euro_counter = Counter()

    for ticket in selected_tickets:
        main_counter.update(ticket["main_numbers"])
        euro_counter.update(ticket["euro_numbers"])

    print()
    print("ČETNOST ČÍSEL V NEJLEPŠÍCH TIKETECH")
    print("-" * 50)
    print(
        f"Vyhodnoceno nejlepších tiketů: "
        f"{len(selected_tickets)}"
    )

    print()
    print("Hlavní čísla:")

    for number, count in main_counter.most_common():
        print(f"{number:02d}: {count:4d}×")

    print()
    print("Euročísla:")

    for number, count in euro_counter.most_common():
        print(f"{number:02d}: {count:4d}×")

def generate_best_tickets(
    draws: list[dict],
    candidate_count: int = DEFAULT_CANDIDATE_COUNT,
    result_count: int = DEFAULT_RESULT_COUNT,
) -> tuple[list[dict], dict]:
    """
    Vygeneruje více náhodných tiketů, ohodnotí je
    a vrátí nejlepší unikátní kombinace.
    """
    if candidate_count < 1:
        raise ValueError(
            "Počet kandidátů musí být alespoň 1."
        )

    if result_count < 1:
        raise ValueError(
            "Počet výsledných tiketů musí být alespoň 1."
        )

    if result_count > candidate_count:
        raise ValueError(
            "Počet výsledných tiketů nesmí být vyšší "
            "než počet kandidátů."
        )

    generated_keys = set()
    scored_tickets = []

    maximum_attempts = candidate_count * 5
    attempts = 0

    while (
        len(scored_tickets) < candidate_count
        and attempts < maximum_attempts
    ):
        attempts += 1

        main_numbers, euro_numbers = (
            generate_random_ticket()
        )

        ticket_key = ticket_to_key(
            main_numbers,
            euro_numbers,
        )

        if ticket_key in generated_keys:
            continue

        generated_keys.add(ticket_key)

        filter_result = evaluate_ticket(main_numbers)

        if not filter_result["passed"]:
            continue

        result = score_ticket(
            main_numbers=main_numbers,
            euro_numbers=euro_numbers,
            draws=draws,
        )

        result["filters_passed"] = filter_result["passed_count"]
        result["filters_total"] = filter_result["total_count"]

        scored_tickets.append(result)

    rejected_count = attempts - len(scored_tickets)

    print()
    print("VÝSLEDEK GENEROVÁNÍ")
    print("-" * 40)
    print(f"Celkový počet pokusů:      {attempts}")
    print(f"Tiketů přijatých filtry:   {len(scored_tickets)}")
    print(f"Tiketů vyřazených filtry:  {rejected_count}")

    scored_tickets.sort(
        key=lambda ticket: ticket["total_score"],
        reverse=True,
    )

    diverse_tickets = select_diverse_tickets(
        scored_tickets=scored_tickets,
        result_count=result_count,
    )

    show_top_number_statistics(
        scored_tickets,
        top_count=min(1000, max(100, result_count * 10)),
    )

    generation_statistics = {
        "attempts": attempts,
        "accepted": len(scored_tickets),
        "rejected": rejected_count,
        "unique_generated": len(generated_keys),
    }

    return diverse_tickets, generation_statistics


def show_best_tickets(
    tickets: list[dict],
    candidate_count: int,
) -> None:
    """Vypíše nejlepší nalezené tikety."""
    print()
    print("=" * 78)
    print("NEJLÉPE HODNOCENÉ VYGENEROVANÉ TIKETY")
    print("=" * 78)
    print(
        f"Porovnáno náhodných kombinací: "
        f"{candidate_count}"
    )
    print()

    if not tickets:
        print("Nebyl vytvořen žádný tiket.")
        return

    for position, ticket in enumerate(
        tickets,
        start=1,
    ):
        main_text = " ".join(
            f"{number:02d}"
            for number in ticket["main_numbers"]
        )

        euro_text = " ".join(
            f"{number:02d}"
            for number in ticket["euro_numbers"]
        )

        print(
            f"{position:2d}. "
            f"{main_text}  | Euro: {euro_text}  | "
            f"skóre: {ticket['total_score']:5.1f}"
        )

        print(
            f"    Součet: {ticket['ticket_sum']:3d} | "
            f"lichá/sudá: "
            f"{ticket['odd_count']}/"
            f"{ticket['even_count']} | "
            f"nízká/vysoká: "
            f"{ticket['low_count']}/"
            f"{ticket['high_count']} | "
            f"navazující dvojice: "
            f"{ticket['consecutive_count']} | "
            f"Filtry: "
            f"{ticket['filters_passed']}/"
            f"{ticket['filters_total']}"
        )

    print()
    print(
        "Tikety jsou seřazeny podle statistické "
        "vyváženosti, nikoliv podle skutečné šance výhry."
    )


def read_positive_integer(
    prompt: str,
    default_value: int,
) -> int:
    """Načte kladné celé číslo s výchozí hodnotou."""
    value = input(prompt).strip()

    if not value:
        return default_value

    number = int(value)

    if number < 1:
        raise ValueError(
            "Hodnota musí být kladné celé číslo."
        )

    return number


def run_smart_generator() -> None:
    """Spustí generování nejlépe hodnocených tiketů."""
    draws = load_draws()

    start_time = time.perf_counter()

    if not draws:
        print("\nDatabáze neobsahuje žádná losování.")
        return

    print()
    print("=" * 78)
    print("CHYTRÝ GENERÁTOR TIKETŮ")
    print("=" * 78)
    print(
        "Program vytvoří větší množství kombinací "
        "a ponechá nejlépe hodnocené."
    )
    print()

    try:
        start_time = time.perf_counter()

        candidate_count = read_positive_integer(
            "Kolik kombinací porovnat "
            f"[Enter = {DEFAULT_CANDIDATE_COUNT}]: ",
            DEFAULT_CANDIDATE_COUNT,
        )

        result_count = read_positive_integer(
            "Kolik nejlepších tiketů zobrazit "
            f"[Enter = {DEFAULT_RESULT_COUNT}]: ",
            DEFAULT_RESULT_COUNT,
        )

        if result_count > candidate_count:
            raise ValueError(
                "Počet zobrazených tiketů nesmí být "
                "vyšší než počet porovnávaných kombinací."
            )

        print()
        print(
            f"Generuji a hodnotím "
            f"{candidate_count} kombinací..."
        )

        tickets, generation_statistics = generate_best_tickets(
            draws=draws,
            candidate_count=candidate_count,
            result_count=result_count,
        )

        show_best_tickets(
            tickets=tickets,
            candidate_count=candidate_count,
        )

        report = save_best_tickets(
            tickets=tickets,
            candidate_count=candidate_count,
            draw_count=len(draws),
            last_draw_date=draws[0]["date"],
        )

        print()
        print("Report uložen do:")
        print(report)

        elapsed_time = time.perf_counter() - start_time

        attempts = generation_statistics["attempts"]
        accepted = generation_statistics["accepted"]
        rejected = generation_statistics["rejected"]
        unique_generated = generation_statistics[
            "unique_generated"
        ]

        rejection_percentage = (
            rejected / attempts * 100
            if attempts > 0
            else 0.0
        )

        tickets_per_second = (
            attempts / elapsed_time
            if elapsed_time > 0
            else 0.0
        )

        history_count = len(draws)

        history_comparisons = (
            accepted * history_count
        )

        generated_number_count = attempts * 7

        print()
        print("=" * 78)
        print("STATISTIKA VÝPOČTU")
        print("=" * 78)

        print(
            f"Historických losování:          "
            f"{history_count:,}".replace(",", " ")
        )

        print(
            f"Celkový počet pokusů:           "
            f"{attempts:,}".replace(",", " ")
        )

        print(
            f"Unikátních kombinací:           "
            f"{unique_generated:,}".replace(",", " ")
        )

        print(
            f"Tiketů přijatých filtry:        "
            f"{accepted:,}".replace(",", " ")
        )

        print(
            f"Tiketů vyřazených:              "
            f"{rejected:,}".replace(",", " ")
        )

        print(
            f"Podíl vyřazených tiketů:        "
            f"{rejection_percentage:.1f} %"
        )

        print(
            f"Vygenerovaných čísel:           "
            f"{generated_number_count:,}".replace(",", " ")
        )

        print(
            f"Porovnání tiketů s historií:    "
            f"{history_comparisons:,}".replace(",", " ")
        )

        print(
            f"Rychlost zpracování:            "
            f"{tickets_per_second:,.1f} pokusů/s"
            .replace(",", " ")
        )

        print(
            f"Celková doba výpočtu:           "
            f"{elapsed_time:.2f} sekundy"
        )

        print()
        print("ZAJÍMAVOST")
        print("-" * 78)
        print(
            "Program nevytváří pouze první náhodný tiket. "
            "Nejprve vytvoří"
        )
        print(
            "desetitisíce kandidátů, kontroluje je pomocí "
            "filtrů a přijaté"
        )
        print(
            "kombinace hodnotí podle celé dostupné historie "
            "losování."
        )
        print(
            "Nakonec vybere pouze několik nejlépe "
            "hodnocených a vzájemně"
        )
        print(
            "odlišných tiketů. Proto může výpočet podle "
            "výkonu počítače chvíli trvat."
        )

    except ValueError as error:
        print(f"\nChyba: {error}")

    except KeyboardInterrupt:
        print("\nGenerování bylo přerušeno.")

    except Exception as error:
        print(f"\nGenerování selhalo: {error}")