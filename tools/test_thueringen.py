import io
import zipfile

import requests


URL = "https://www.westlotto.de/wlinfo/WL_InfoService"

PARAMS = {
    "gruppe": "ErgebnisDownload",
    "client": "thueringen",
    "jahr_von": "2026",
    "jahr_bis": "2026",
    "spielart": "EJ",
    "format": "csv",
}


print("Připojuji se k německému serveru...")

response = requests.get(
    URL,
    params=PARAMS,
    timeout=30,
)

print("HTTP stav:", response.status_code)
print("Typ obsahu:", response.headers.get("Content-Type"))
print("Velikost:", len(response.content), "bajtů")

response.raise_for_status()

with zipfile.ZipFile(io.BytesIO(response.content)) as archive:
    print("\nObsah ZIP archivu:")

    for filename in archive.namelist():
        print(" -", filename)

        with zipfile.ZipFile(io.BytesIO(response.content)) as archive:
            filename = archive.namelist()[0]

            with archive.open(filename) as csv_file:
                text = csv_file.read().decode("cp1252")

                print("\nPrvních 10 řádků CSV:")
                print("-" * 60)

                for line in text.splitlines()[:10]:
                    print(line)