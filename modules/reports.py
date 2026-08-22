from contextlib import redirect_stdout
from datetime import datetime
from pathlib import Path
from modules.analysis import run_analysis
from modules.config import REPORTS_DIR as BASE_REPORTS_DIR

REPORTS_DIR = BASE_REPORTS_DIR / "analysis"


def create_text_report() -> Path:
    """
    Spustí analýzu a uloží celý její výpis
    do textového souboru ve složce reports.
    """
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

    report_file = (
        REPORTS_DIR
        / f"analysis_{timestamp}.txt"
    )

    with report_file.open(
        mode="w",
        encoding="utf-8",
    ) as file:
        with redirect_stdout(file):
            run_analysis()

    return report_file


def run_report() -> None:
    """Vytvoří report a vypíše cestu k souboru."""
    print()
    print("=" * 60)
    print("VYTVÁŘENÍ TEXTOVÉHO REPORTU")
    print("=" * 60)

    try:
        report_file = create_text_report()

        print("Report byl úspěšně vytvořen.")
        print(f"Soubor: {report_file}")

    except Exception as error:
        print(f"\nVytvoření reportu selhalo: {error}")


if __name__ == "__main__":
    run_report()