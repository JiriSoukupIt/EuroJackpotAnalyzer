import csv
from datetime import datetime

from pathlib import Path

import openpyxl


BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"

EXCEL_FILE = DATA_DIR / "Eurojackpot.xlsx"

print("Složka projektu:")
print(BASE_DIR)

print()

print("Složka s daty:")
print(DATA_DIR)

workbook = openpyxl.load_workbook(
    EXCEL_FILE,
    data_only=True,
)

print()
print("Listy v Excelu:")
print(workbook.sheetnames)

excel_draws = []

for sheet_name in workbook.sheetnames:
    sheet = workbook[sheet_name]

    for row in sheet.iter_rows(
        min_row=8,
        values_only=True,
    ):
        draw_date = row[1]

        if draw_date is None:
            continue

        main_numbers = row[3:8]
        euro_numbers = row[8:10]

        if None in main_numbers or None in euro_numbers:
            continue

        excel_draws.append(
            {
                "date": draw_date.strftime("%Y-%m-%d"),
                "main": sorted(main_numbers),
                "euro": sorted(euro_numbers),
            }
        )

print()
print("Počet losování načtených z Excelu:")
print(len(excel_draws))

print()
print("První losování:")
print(excel_draws[0])

print()
print("Poslední losování:")
print(excel_draws[-1])

CSV_FILE = DATA_DIR / "EJ_ab_2018.csv"

csv_draws = []

with CSV_FILE.open(
    mode="r",
    encoding="cp1252",
    newline="",
) as file:
    reader = csv.reader(file, delimiter=";")

    for row in reader:
        if not row:
            continue

        try:
            draw_date = datetime.strptime(
                row[0].strip(),
                "%d.%m.%Y",
            )
        except (ValueError, IndexError):
            continue

        try:
            main_numbers = sorted(
                int(value)
                for value in row[1:6]
            )

            euro_numbers = sorted(
                int(value)
                for value in row[6:8]
            )
        except (ValueError, IndexError):
            continue

        csv_draws.append(
            {
                "date": draw_date.strftime("%Y-%m-%d"),
                "main": main_numbers,
                "euro": euro_numbers,
            }
        )

print()
print("Počet losování načtených z CSV:")
print(len(csv_draws))

print()
print("První losování z CSV:")
print(csv_draws[0])

print()
print("Poslední losování z CSV:")
print(csv_draws[-1])

excel_by_date = {
    draw["date"]: draw
    for draw in excel_draws
}

csv_by_date = {
    draw["date"]: draw
    for draw in csv_draws
}

common_dates = sorted(
    set(excel_by_date)
    & set(csv_by_date)
)

differences = []

for draw_date in common_dates:
    excel_draw = excel_by_date[draw_date]
    csv_draw = csv_by_date[draw_date]

    if (
        excel_draw["main"] != csv_draw["main"]
        or excel_draw["euro"] != csv_draw["euro"]
    ):
        differences.append(
            {
                "date": draw_date,
                "excel": excel_draw,
                "csv": csv_draw,
            }
        )

print()
print("=" * 60)
print("KONTROLA PŘEKRYVU EXCEL × CSV")
print("=" * 60)

print(f"Společných dat: {len(common_dates)}")
print(f"Rozdílů:       {len(differences)}")

if differences:
    print()
    print("Nalezené rozdíly:")

    for difference in differences[:10]:
        print(difference)

else:
    print()
    print("Všechna společná losování se shodují.")

    all_draws_by_date = {}

    for draw in excel_draws:
        all_draws_by_date[draw["date"]] = draw

    for draw in csv_draws:
        all_draws_by_date[draw["date"]] = draw

    master_draws = sorted(
        all_draws_by_date.values(),
        key=lambda draw: draw["date"],
    )

    print()
    print("=" * 60)
    print("MASTER HISTORIE")
    print("=" * 60)
    print(f"Celkový počet losování: {len(master_draws)}")
    print(f"První losování:         {master_draws[0]}")
    print(f"Poslední losování:      {master_draws[-1]}")

    MASTER_FILE = DATA_DIR / "eurojackpot.csv"

    with MASTER_FILE.open(
            mode="w",
            encoding="utf-8",
            newline="",
    ) as file:
        writer = csv.writer(file)

        writer.writerow(
            [
                "date",
                "main_numbers",
                "extra_numbers",
            ]
        )

        for draw in master_draws:
            writer.writerow(
                [
                    draw["date"],
                    " ".join(
                        str(number)
                        for number in draw["main"]
                    ),
                    " ".join(
                        str(number)
                        for number in draw["euro"]
                    ),
                ]
            )

    print()
    print("=" * 60)
    print("MASTER CSV VYTVOŘENO")
    print("=" * 60)
    print(f"Soubor: {MASTER_FILE}")
    print(f"Počet losování: {len(master_draws)}")