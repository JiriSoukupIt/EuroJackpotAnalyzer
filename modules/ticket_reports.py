from datetime import datetime
from pathlib import Path
from modules.config import (
    PROGRAM_NAME,
    PROGRAM_VERSION,
)
from collections import Counter

BASE_DIR = Path(__file__).resolve().parent.parent
REPORT_DIR = BASE_DIR / "reports" / "tickets"


def format_number_word(count: int) -> str:
    """Vrátí správný tvar slova 'číslo'."""

    if count == 1:
        return "číslo"

    if 2 <= count <= 4:
        return "čísla"

    return "čísel"

def save_best_tickets(
    tickets: list[dict],
    candidate_count: int,
    draw_count: int,
    last_draw_date: str,
) -> Path:
    """
    Uloží nejlepší tikety do podrobného textového reportu.
    """
    if not tickets:
        raise ValueError("Seznam tiketů je prázdný.")

    REPORT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    filename = (
        "best_tickets_"
        + datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        + ".txt"
    )

    file = REPORT_DIR / filename

    with open(
        file,
        "w",
        encoding="utf-8",
    ) as output:

        output.write(
            f"{'Databáze obsahuje':40s}: "
            f"{draw_count} losování\n"
        )

        output.write(
            f"{'Poslední losování':40s}: "
            f"{last_draw_date}\n\n"
        )

        output.write("=" * 80 + "\n")
        output.write("NEJLEPŠÍ VYGENEROVANÉ TIKETY\n")
        output.write("=" * 80 + "\n")

        output.write(
            f"{PROGRAM_NAME} v{PROGRAM_VERSION}\n"
        )

        output.write(
            "Datum vytvoření: "
            + datetime.now().strftime("%d.%m.%Y %H:%M:%S")
            + "\n\n"
        )

        output.write(
            f"Porovnáno kombinací: "
            f"{candidate_count}\n"
        )

        output.write(
            f"Počet uložených tiketů: "
            f"{len(tickets)}\n\n"
        )

        scores = [
            ticket["total_score"]
            for ticket in tickets
        ]



        average_score = sum(scores) / len(scores)
        best_score = max(scores)
        worst_score = min(scores)

        output.write("=" * 80 + "\n")
        output.write("PŘEHLED SADY TIKETŮ\n")
        output.write("=" * 80 + "\n\n")

        output.write(
            f"{'Průměrné skóre sady':40s}: "
            f"{average_score:6.2f} / 100\n"
        )

        output.write(
            f"{'Nejlepší skóre':40s}: "
            f"{best_score:6.2f} / 100\n"
        )

        output.write(
            f"{'Nejnižší skóre':40s}: "
            f"{worst_score:6.2f} / 100\n"
        )

        output.write(
            f"{'Rozdíl skóre':40s}: "
            f"{best_score - worst_score:6.2f} bodů\n"
        )



        used_main = set()
        used_euro = set()

        for ticket in tickets:
            used_main.update(ticket["main_numbers"])
            used_euro.update(ticket["euro_numbers"])

        main_counter = Counter()
        euro_counter = Counter()

        for ticket in tickets:
            main_counter.update(ticket["main_numbers"])
            euro_counter.update(ticket["euro_numbers"])

        output.write("\n")
        output.write("OPAKOVÁNÍ ČÍSEL V SADĚ\n")
        output.write("-" * 80 + "\n")

        repeated_main = [
            (number, count)
            for number, count in sorted(main_counter.items())
            if count > 1
        ]

        repeated_euro = [
            (number, count)
            for number, count in sorted(euro_counter.items())
            if count > 1
        ]

        if repeated_main:
            main_text = ", ".join(
                f"{number:02d} ×{count}"
                for number, count in repeated_main
            )
        else:
            main_text = "Žádná hlavní čísla se neopakují."

        if repeated_euro:
            euro_text = ", ".join(
                f"{number:02d} ×{count}"
                for number, count in repeated_euro
            )
        else:
            euro_text = "Žádná euročísla se neopakují."

        output.write(
            f"{'Hlavní čísla':20s}: {main_text}\n"
        )

        output.write(
            f"{'Euročísla':20s}: {euro_text}\n\n"
        )

        output.write(
            f"{'Použitá hlavní čísla':40s}: "
            f"{len(used_main):2d} z 50\n"
        )

        output.write(
            f"{'Použitá euročísla':40s}: "
            f"{len(used_euro):2d} z 12\n\n"
        )

        output.write("=" * 80 + "\n")
        output.write("TIKETY K OPSÁNÍ\n")
        output.write("=" * 80 + "\n\n")

        if average_score >= 90:
            set_rating = "★★★★★ VÝJIMEČNÁ"

        elif average_score >= 85:
            set_rating = "★★★★☆ VELMI DOBRÁ"

        elif average_score >= 80:
            set_rating = "★★★☆☆ DOBRÁ"

        elif average_score >= 75:
            set_rating = "★★☆☆☆ PRŮMĚRNÁ"

        else:
            set_rating = "★☆☆☆☆ SLABÁ"

        output.write(
            f"{'Hodnocení celé sady':40s}: "
            f"{set_rating}\n\n"
        )

        if len(used_main) >= 22:
            verdict = (
                "Sada je dobře rozložená a nabízí "
                "velmi dobrou rozmanitost čísel."
            )
        else:
            verdict = (
                "Sada obsahuje více opakujících se čísel. "
                "Zvažte novou generaci."
            )

        output.write(
            f"{'Verdikt':40s}: "
            f"{verdict}\n\n"
        )

        for index, ticket in enumerate(
            tickets,
            start=1,
        ):
            main = " ".join(
                f"{number:02d}"
                for number in ticket["main_numbers"]
            )

            euro = " ".join(
                f"{number:02d}"
                for number in ticket["euro_numbers"]
            )

            output.write(
                f"{index}. {main} | Euro {euro}\n"
            )

        output.write("\n")

        for index, ticket in enumerate(
            tickets,
            start=1,
        ):

            main = " ".join(
                f"{number:02d}"
                for number in ticket["main_numbers"]
            )

            euro = " ".join(
                f"{number:02d}"
                for number in ticket["euro_numbers"]
            )

            output.write("=" * 80 + "\n")

            output.write(
                f"TIKET č. {index} / {len(tickets)}\n"
            )

            output.write(
                f"{main} | Euro {euro}\n"
            )

            output.write("=" * 80 + "\n\n")

            output.write(
                f"{'Pořadí v sadě':30s}: "
                f"{index} / {len(tickets)}\n"
            )

            output.write(
                f"{'Celkové skóre':30s}: "
                f"{ticket['total_score']:6.2f} / 100\n"
            )

            output.write(
                f"{'Hodnocení':30s}: "
                f"{ticket['rating']}\n\n"
            )

            output.write("VLASTNOSTI TIKETU\n")
            output.write("-" * 80 + "\n")

            difference = (
                    ticket["ticket_sum"]
                    - ticket["average_sum"]
            )

            output.write(
                f"{'Součet hlavních čísel':35s}: "
                f"{ticket['ticket_sum']}\n"
            )

            output.write(
                f"{'Historický průměr':35s}: "
                f"{ticket['average_sum']:.1f}\n"
            )

            output.write(
                f"{'Odchylka od průměru':35s}: "
                f"{difference:+.1f}\n"
            )

            output.write(
                f"Lichá / sudá: "
                f"{ticket['odd_count']} / "
                f"{ticket['even_count']}\n"
            )

            output.write(
                f"Nízká / vysoká: "
                f"{ticket['low_count']} / "
                f"{ticket['high_count']}\n"
            )

            output.write(
                f"Navazující dvojice: "
                f"{ticket['consecutive_count']}\n"
            )

            overlap = ticket.get("recent_overlap", 0)

            output.write(
                "Největší shoda s posledními losováními: "
                f"{overlap} "
                f"{format_number_word(overlap)}\n"
            )

            if "filters_passed" in ticket:
                output.write(
                    f"Splněné filtry: "
                    f"{ticket['filters_passed']} / "
                    f"{ticket['filters_total']}\n"
                )

            output.write("\n")
            output.write("DÍLČÍ HODNOCENÍ\n")
            output.write("-" * 80 + "\n")

            for name, values in ticket["details"].items():
                score, weight = values
                contribution = score * weight

                output.write(
                    f"{name:45s}: "
                    f"{score:6.1f} bodů | "
                    f"váha {weight * 100:4.0f} % | "
                    f"přínos {contribution:5.2f}\n"
                )

            output.write("\n")


        output.write("\n")
        output.write("=" * 80 + "\n")
        output.write("KONEC REPORTU\n")
        output.write(
            f"Děkujeme za použití programu "
            f"{PROGRAM_NAME} v{PROGRAM_VERSION}\n"
        )
        output.write("=" * 80 + "\n")

        return file