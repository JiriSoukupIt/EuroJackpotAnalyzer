from pathlib import Path
from datetime import datetime
import csv
import io
import zipfile

import requests

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
CSV_FILE = DATA_DIR / "eurojackpot.csv"

PRIMARY_URL = "https://www.westlotto.de/wlinfo/WL_InfoService"
current_year = datetime.now().year

PARAMS = {
    "gruppe": "ErgebnisDownload",
    "client": "thueringen",
    "jahr_von": "2012",
    "jahr_bis": str(current_year),
    "spielart": "EJ",
    "format": "csv",
}

def download_history() -> Path:
    """Stáhne historii EuroJackpotu z německého zdroje."""

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    print()
    print("=" * 60)
    print("STAHOVÁNÍ HISTORIE EUROJACKPOTU")
    print("=" * 60)
    print("Zdroj: LOTTO Thüringen / WestLotto")
    print(f"Období: 2012–{current_year}")
    print("Čekej prosím...")

    try:
        response = requests.get(
            PRIMARY_URL,
            params=PARAMS,
            timeout=30,
            headers={
                "User-Agent": "Mozilla/5.0 EuroJackpotAnalyzer/1.0"
            },
        )

        response.raise_for_status()

    except requests.Timeout as error:
        raise RuntimeError(
            "Německý server neodpověděl v časovém limitu."
        ) from error

    except requests.ConnectionError as error:
        raise RuntimeError(
            "Nepodařilo se připojit k internetu."
        ) from error

    except requests.HTTPError as error:
        raise RuntimeError(
            f"Německý server vrátil HTTP chybu: "
            f"{error.response.status_code}"
        ) from error

    if len(response.content) < 100:
        raise RuntimeError(
            "Stažený soubor je podezřele malý."
        )

    if not zipfile.is_zipfile(io.BytesIO(response.content)):
        raise RuntimeError(
            "Server nevrátil platný ZIP archiv."
        )

    print()
    print(f"HTTP stav: {response.status_code}")
    print(f"Staženo: {len(response.content)} bajtů")

    with zipfile.ZipFile(io.BytesIO(response.content)) as archive:
        csv_names = [
            name
            for name in archive.namelist()
            if name.lower().endswith(".csv")
        ]

        if not csv_names:
            raise RuntimeError(
                "ZIP archiv neobsahuje CSV soubor."
            )

        csv_name = csv_names[0]

        with archive.open(csv_name) as csv_file:
            text = csv_file.read().decode("cp1252")

            if not text.strip():
                raise RuntimeError(
                    "CSV soubor je prázdný."
                )

    reader = csv.reader(
        text.splitlines(),
        delimiter=";",
    )

    next(reader, None)

    normalized_rows = [
        [
            "draw_date",
            "main_numbers",
            "euro_numbers",
        ]
    ]

    for row in reader:
        if len(row) < 8:
            continue

        draw_date = row[0].strip()

        if draw_date.lower() == "datum":
            continue

        main_numbers = [
            row[index].strip()
            for index in range(1, 6)
        ]

        euro_numbers = [
            row[index].strip()
            for index in range(6, 8)
        ]

        normalized_rows.append(
            [
                draw_date,
                " ".join(main_numbers),
                " ".join(euro_numbers),
            ]
        )

    if len(normalized_rows) < 100:
        raise RuntimeError(
            "CSV obsahuje podezřele málo platných losování. "
            "Formát zdrojových dat se mohl změnit."
        )

    total_count = len(normalized_rows) - 1

    unique_rows = []
    seen_dates = set()
    duplicate_count = 0

    for row in normalized_rows[1:]:
        draw_date = row[0]

        if draw_date in seen_dates:
            duplicate_count += 1
            continue

        seen_dates.add(draw_date)
        unique_rows.append(row)

    normalized_rows = [
        [
            "draw_date",
            "main_numbers",
            "euro_numbers",
        ]
    ] + unique_rows

    print()
    print("KONTROLA STAŽENÝCH DAT")
    print("-" * 40)
    print(f"Stažených řádků:       {total_count}")
    print(f"Duplicitních dat:       {duplicate_count}")
    print(f"Unikátních losování:    {len(unique_rows)}")

    with CSV_FILE.open(
            mode="w",
            encoding="utf-8",
            newline="",
    ) as file:
        writer = csv.writer(file)
        writer.writerows(normalized_rows)

    print()
    print(f"CSV uvnitř ZIPu: {csv_name}")
    print(f"Uloženo jako: {CSV_FILE}")
    print(
        f"Počet připravených losování: "
        f"{len(normalized_rows) - 1}"
    )

    return CSV_FILE

def run_download() -> None:
    try:
        download_history()

    except RuntimeError as error:
        print()
        print("=" * 60)
        print("STAŽENÍ NENÍ DOSTUPNÉ")
        print("=" * 60)
        print(error)


if __name__ == "__main__":
    run_download()