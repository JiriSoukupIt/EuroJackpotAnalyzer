from pathlib import Path

import matplotlib.pyplot as plt

from modules.analysis import (
    load_draws,
    calculate_main_frequencies,
    calculate_euro_frequencies,
    calculate_sums,
)
from modules.config import GRAPHS_DIR


def create_main_frequency_graph(draws: list[dict]) -> Path:
    """Vytvoří graf četnosti hlavních čísel 1 až 50."""
    frequencies = calculate_main_frequencies(draws)

    numbers = list(range(1, 51))
    counts = [frequencies[number] for number in numbers]

    output_file = GRAPHS_DIR / "cetnost_hlavnich_cisel.png"

    plt.figure(figsize=(14, 7))
    plt.bar(numbers, counts)
    plt.title("Četnost hlavních čísel EuroJackpot")
    plt.xlabel("Číslo")
    plt.ylabel("Počet výskytů")
    plt.xticks(numbers)
    plt.grid(axis="y", alpha=0.3)
    plt.tight_layout()
    plt.savefig(output_file, dpi=200, bbox_inches="tight", pad_inches=0.15)
    plt.close()

    return output_file


def create_euro_frequency_graph(draws: list[dict]) -> Path:
    """Vytvoří graf četnosti Euročísel 1 až 12."""
    frequencies = calculate_euro_frequencies(draws)

    numbers = list(range(1, 13))
    counts = [frequencies[number] for number in numbers]

    output_file = GRAPHS_DIR / "cetnost_eurocisel.png"

    plt.figure(figsize=(10, 6))
    plt.bar(numbers, counts)
    plt.title("Četnost Euročísel")
    plt.xlabel("Euročíslo")
    plt.ylabel("Počet výskytů")
    plt.xticks(numbers)
    plt.grid(axis="y", alpha=0.3)
    plt.tight_layout()
    plt.savefig(output_file, dpi=200, bbox_inches="tight", pad_inches=0.15)
    plt.close()

    return output_file


def create_sum_distribution_graph(draws: list[dict]) -> Path:
    """Vytvoří histogram součtů pěti hlavních čísel."""
    sums = calculate_sums(draws)

    output_file = GRAPHS_DIR / "rozdeleni_souctu.png"

    plt.figure(figsize=(12, 7))
    plt.hist(sums, bins=25, edgecolor="black")
    plt.title("Rozdělení součtů pěti hlavních čísel")
    plt.xlabel("Součet")
    plt.ylabel("Počet losování")
    plt.grid(axis="y", alpha=0.3)
    plt.tight_layout()
    plt.savefig(output_file, dpi=200, bbox_inches="tight", pad_inches=0.15)
    plt.close()

    return output_file


def create_all_graphs() -> list[Path]:
    """Vytvoří všechny dostupné grafy."""
    GRAPHS_DIR.mkdir(parents=True, exist_ok=True)

    draws = load_draws()

    if not draws:
        raise ValueError(
            "Databáze neobsahuje žádná losování."
        )

    created_files = [
        create_main_frequency_graph(draws),
        create_euro_frequency_graph(draws),
        create_sum_distribution_graph(draws),
    ]

    return created_files


def run_graphs() -> None:
    """Spustí vytváření grafů."""
    print()
    print("=" * 60)
    print("VYTVÁŘENÍ GRAFŮ")
    print("=" * 60)

    try:
        created_files = create_all_graphs()

        print("Grafy byly úspěšně vytvořeny.")

        for file_path in created_files:
            print(f"Soubor: {file_path}")

    except Exception as error:
        print(f"\nVytvoření grafů selhalo: {error}")


if __name__ == "__main__":
    run_graphs()