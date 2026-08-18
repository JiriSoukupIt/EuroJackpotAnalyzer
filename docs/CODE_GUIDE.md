# EuroJackpot Analyzer – průvodce zdrojovým kódem

Tento dokument vysvětluje jednotlivé části programu EuroJackpot Analyzer.
Není určen pouze jako technická dokumentace, ale také jako studijní
materiál pro pochopení toho, jak spolu jednotlivé moduly programu souvisejí.

## Obsah

1. `downloader.py` – stažení a normalizace dat
2. `importer.py` – import CSV
3. `database.py` – SQLite vrstva
4. `config.py` – společná konfigurace
5. `analysis.py` – hlavní analytické funkce
6. `ej_statistics.py` – statistiky losování
7. `patterns.py` – vzory a kombinace
8. `number_analysis.py` – analýza jednoho čísla
9. `trends.py` – trendové analýzy
10. `filters.py` – pravidla a filtry tiketů
11. `generator.py` – generování a hodnocení
12. `ticket_predictor.py` – statistický scoring tiketu
13. `smart_generator.py` – výběr nejlepších kandidátů
14. `ticket_reports.py` – reporty tiketů
15. `reports.py` – textové analytické reporty
16. `graphs.py` – grafické výstupy
17. `diagnostics.py` – kontrola projektu a dat
18. `main.py` – hlavní menu a řízení aplikace
19. `README.md`
20. `USER_GUIDE.md`
21. `requirements.txt`
22. `test_thueringen.py`
23. Celková architektura
24. Python principy použité v projektu
25. Statistická interpretace
26. Jak průvodce používat ke studiu
27. Závěr

---

# 1. Modul downloader.py

## Účel modulu

Modul `downloader.py` zajišťuje získání historie losování EuroJackpotu
z externího zdroje.

Jeho úkolem není provádět statistickou analýzu ani přímo zapisovat
losování do databáze.

Jeho práce končí vytvořením kontrolovaného souboru:

`data/eurojackpot.csv`

Další zpracování tohoto souboru provádí modul `importer.py`.

Zjednodušený tok dat:

LOTTO Thüringen / WestLotto
        ↓
HTTP požadavek
        ↓
ZIP archiv
        ↓
německé CSV
        ↓
kontrola a normalizace
        ↓
data/eurojackpot.csv
        ↓
importer.py
        ↓
SQLite databáze

## 1.1 Importované knihovny

Modul používá následující knihovny:

`Path`

Slouží k práci s cestami k souborům a adresářům.

`datetime`

Používá se pro automatické zjištění aktuálního roku. Díky tomu není
nutné každý rok ručně měnit konečný rok stahované historie.

`csv`

Vestavěný modul Pythonu pro čtení a zápis CSV souborů.

`io`

Umožňuje pracovat se staženými daty přímo v operační paměti.

`zipfile`

Slouží k ověření a rozbalení ZIP archivu získaného ze serveru.

`requests`

Externí knihovna zajišťující HTTP komunikaci se serverem.

## 1.2 Cesty k souborům

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
CSV_FILE = DATA_DIR / "eurojackpot.csv"

`__file__` představuje soubor `downloader.py`.

`resolve()` získá jeho úplnou cestu.

První `.parent` znamená adresář `modules`.
Druhý `.parent` znamená kořenový adresář projektu.

Výsledkem je přibližně:

EuroJackpotAnalyzer/
│
├── main.py
├── data/
│   └── eurojackpot.csv
│
└── modules/
    └── downloader.py

Díky tomu program není závislý na absolutní cestě konkrétního počítače.

## 1.3 Zdroj dat

PRIMARY_URL obsahuje adresu služby, ze které program získává
historická data EuroJackpotu.

Požadavek používá několik parametrů:

gruppe = ErgebnisDownload
    Požadujeme stažení výsledků.

client = thueringen
    Zdroj je používán pro LOTTO Thüringen.

jahr_von = 2012
    Historie EuroJackpotu začíná rokem 2012.

jahr_bis = aktuální rok
    Konečný rok se zjišťuje automaticky.

spielart = EJ
    Identifikátor hry EuroJackpot.

format = csv
    Požadujeme data ve formátu CSV.

Jak jsem na to přišel:

Adresa služby a parametry byly zjištěny analýzou síťového požadavku při ručním stažení CSV na webu LOTTO Thüringen. Díky použití přímého HTTP požadavku program nemusí automatizovat webový prohlížeč, zavírat reklamní okna ani obsluhovat grafické cookie dialogy.

## 1.4 Funkce download_history()

Funkce:

    download_history() -> Path

je hlavní funkcí modulu `downloader.py`.

Jejím úkolem je:

1. připravit adresář pro data,
2. spojit se se serverem,
3. stáhnout ZIP archiv,
4. zkontrolovat stažená data,
5. rozbalit CSV,
6. převést zdrojová data do formátu Analyzeru,
7. odstranit případné duplicity,
8. uložit výsledný soubor `eurojackpot.csv`,
9. vrátit cestu k vytvořenému souboru.

### Návratová hodnota `-> Path`

Zápis:

    def download_history() -> Path:

říká, že funkce má jako výsledek vrátit objekt typu `Path`.

Na konci funkce proto najdeme:

    return CSV_FILE

Funkce tedy nevrací samotná losování. Vrací cestu k vytvořenému
CSV souboru, se kterým mohou následně pracovat další části programu.

### Vytvoření datového adresáře

    DATA_DIR.mkdir(parents=True, exist_ok=True)

Tento příkaz zajistí, že existuje adresář `data`.

`mkdir` znamená vytvoření adresáře.

`parents=True` dovoluje vytvořit také případné chybějící
nadřazené adresáře.

`exist_ok=True` znamená, že pokud adresář již existuje,
nejde o chybu.

Program tedy může tento příkaz bezpečně provést při každém
stahování.

## 1.5 Stažení dat pomocí HTTP

Samotné spojení se serverem provádí:

    response = requests.get(
        PRIMARY_URL,
        params=PARAMS,
        timeout=30,
        headers={
            "User-Agent": "Mozilla/5.0 EuroJackpotAnalyzer/1.0"
        },
    )

`requests.get()` odešle HTTP požadavek metodou GET.

### PRIMARY_URL

Určuje serverovou službu, na kterou požadavek směřuje.

### params=PARAMS

K základní URL připojí parametry požadavku, například hru,
počáteční rok, konečný rok a požadovaný formát CSV.

### timeout=30

Zabraňuje tomu, aby program při problému se serverem čekal
neomezeně dlouho.

### User-Agent

HTTP hlavička identifikuje klienta, který požadavek posílá.

### response

Výsledek požadavku je uložen do proměnné `response`.

Ta neobsahuje pouze stažený soubor. Obsahuje celou HTTP odpověď,
například:

- stavový kód,
- HTTP hlavičky,
- obsah odpovědi.

Samotná binární data jsou dostupná přes:

    response.content

## 1.6 Ošetření chyb pomocí try / except

Komunikace přes internet může selhat z několika důvodů.
Proto je HTTP požadavek umístěn uvnitř bloku `try`.

Princip:

    try:
        proveď operaci

    except určitý_typ_chyby:
        reaguj na konkrétní problém

Downloader rozlišuje několik situací.

### Timeout

    except requests.Timeout as error:

Server neodpověděl ve stanoveném časovém limitu.

Program tuto technickou chybu převede na srozumitelnější:

    RuntimeError(
        "Německý server neodpověděl v časovém limitu."
    )

### ConnectionError

    except requests.ConnectionError as error:

Nepodařilo se vytvořit síťové spojení.

Může jít například o nedostupné internetové připojení.

### HTTPError

    except requests.HTTPError as error:

Server odpověděl, ale vrátil HTTP chybový stav.

Typickými příklady jsou:

    404 - zdroj nebyl nalezen
    500 - chyba serveru

`response.raise_for_status()` právě kontroluje, zda HTTP odpověď
takovou chybu neobsahuje.

### `raise ... from error`

Zápis:

    raise RuntimeError(...) from error

vytvoří naši vlastní srozumitelnou chybu, ale zároveň zachová
informaci o původní technické příčině.

To je užitečné při hledání závady.

## 1.7 Kontrola staženého obsahu

Úspěšný HTTP požadavek ještě automaticky neznamená, že server
vrátil správný soubor.

Proto downloader provádí další kontroly.

### Kontrola velikosti

    if len(response.content) < 100:
        raise RuntimeError(
            "Stažený soubor je podezřele malý."
        )

`response.content` obsahuje binární data získaná ze serveru.

Funkce `len()` zjistí jejich velikost v bajtech.

Kompletní historie EuroJackpotu musí obsahovat podstatně více dat.
Velmi malá odpověď proto může znamenat například chybovou stránku
nebo jinou neočekávanou odpověď serveru.

Hodnota 100 zde není očekávaná přesná velikost souboru.
Jde pouze o jednoduchou ochranu proti zjevně nesprávnému výsledku.


### Kontrola ZIP archivu

    if not zipfile.is_zipfile(io.BytesIO(response.content)):
        raise RuntimeError(
            "Server nevrátil platný ZIP archiv."
        )

Německý server neposílá CSV přímo. Výsledkem požadavku je ZIP archiv.

`io.BytesIO(response.content)` vytvoří ze stažených bajtů objekt,
se kterým lze pracovat podobně jako se souborem.

Výhodou je, že ZIP zatím nemusíme ukládat na disk.

`zipfile.is_zipfile()` následně ověří, zda stažená data skutečně
představují platný ZIP archiv.

Tok dat v této fázi:

server
  ↓
response
  ↓
response.content
  ↓
BytesIO
  ↓
kontrola ZIP
  ↓
další zpracování

## 1.8 Otevření ZIP archivu

ZIP je otevřen přímo z operační paměti:

    with zipfile.ZipFile(
        io.BytesIO(response.content)
    ) as archive:

Proměnná `archive` nyní představuje otevřený ZIP archiv.

### `with`

Konstrukce `with` se používá pro bezpečnou práci se zdroji,
které je po dokončení práce potřeba uzavřít.

Po opuštění bloku `with` Python archiv automaticky uzavře.

Nemusíme tedy ručně volat například:

    archive.close()


### Vyhledání CSV

Program nepočítá s přesným názvem souboru.

Místo toho získá seznam obsahu ZIPu a vybere soubory končící
příponou `.csv`:

    csv_names = [
        name
        for name in archive.namelist()
        if name.lower().endswith(".csv")
    ]

`archive.namelist()` vrátí seznam názvů souborů uvnitř ZIPu.

`name.lower()` převede název na malá písmena.

`endswith(".csv")` ověří příponu.

Díky tomu downloader není závislý na tom, zda se soubor jmenuje
například:

    EJ_ab_2012.csv

nebo jiným názvem, pokud jde stále o CSV.


### Chybějící CSV

    if not csv_names:
        raise RuntimeError(
            "ZIP archiv neobsahuje CSV soubor."
        )

Platný ZIP tedy sám o sobě nestačí.

Downloader zároveň požaduje, aby uvnitř existoval CSV soubor.

## 1.9 Kódování německého CSV

CSV se z archivu načte:

    with archive.open(csv_name) as csv_file:
        text = csv_file.read().decode("cp1252")

`csv_file.read()` vrátí binární data.

Ta je potřeba převést na text pomocí `decode()`.


### Proč ne UTF-8?

Při prvním testu byl použit:

    decode("utf-8-sig")

Výsledkem byla chyba:

    UnicodeDecodeError

Zdrojový německý soubor tedy nebyl uložen v UTF-8.

Pro jeho správné načtení bylo použito kódování:

    cp1252

Windows-1252 je znakové kódování používané pro západoevropské
jazyky a obsahuje mimo jiné německé znaky.


### Vstupní a výstupní kódování

Je důležité rozlišovat:

zdrojový německý CSV
        ↓
      CP1252
        ↓
     Python
        ↓
normalizovaný CSV Analyzeru
        ↓
      UTF-8

Analyzer tedy nemusí interně přebírat kódování externího zdroje.
Při importu data přečte a při vlastním zápisu používá moderní UTF-8.

## 1.10 Čtení CSV

Načtený text je předán modulu `csv`:

    reader = csv.reader(
        text.splitlines(),
        delimiter=";",
    )

`text.splitlines()` rozdělí text na jednotlivé řádky.

`csv.reader()` následně rozděluje každý řádek na jednotlivá pole.

### delimiter=";"

Německý soubor nepoužívá jako oddělovač čárku, ale středník.

Například:

    02.01.2026;10;29;34;15;38;2;9;...

Po zpracování pomocí `csv.reader` můžeme s řádkem pracovat
přibližně jako se seznamem:

    row[0] = datum
    row[1] = první hlavní číslo
    row[2] = druhé hlavní číslo
    ...
    row[5] = páté hlavní číslo
    row[6] = první Euročíslo
    row[7] = druhé Euročíslo

Další pole obsahují údaje o výhrách a výherních třídách.
EuroJackpot Analyzer je pro svoji analýzu nepotřebuje.

## 1.11 Opakované hlavičky ve zdrojových datech

První hlavičku CSV přeskočí:

    next(reader, None)

Při testování kompletní historie se ale ukázalo, že zdrojová data
obsahují další opakované hlavičky mezi jednotlivými částmi historie.

Takový řádek začíná hodnotou:

    Datum

Proto downloader provádí ještě jednu kontrolu:

    draw_date = row[0].strip()

    if draw_date.lower() == "datum":
        continue

`strip()` odstraní mezery na začátku a konci textu.

`lower()` převede text na malá písmena.

`continue` ukončí zpracování aktuálního řádku a pokračuje
dalším řádkem cyklu.

Bez této kontroly byly opakované hlavičky omylem považovány
za datové řádky.

Při testu se problém projevil výsledkem:

    Stažených řádků:       995
    Duplicitních dat:       13
    Unikátních losování:    982

Po správném odstranění opakovaných hlaviček:

    Stažených řádků:       981
    Duplicitních dat:       0
    Unikátních losování:    981

Tento příklad ukazuje, proč nestačí pouze stáhnout externí data.
Je nutné také ověřovat jejich skutečnou strukturu.

## 1.12 Normalizace zdrojových dat

Zdrojové německé CSV obsahuje mnohem více informací, než Analyzer
potřebuje. Kromě čísel losování například obsahuje výherní třídy,
počty výherců a výše výher.

Analyzer potřebuje pouze:

- datum losování,
- 5 hlavních čísel,
- 2 Euročísla.

Proto jsou z každého řádku vybrána pouze pole 0 až 7.

Hlavní čísla:

    main_numbers = [
        row[index].strip()
        for index in range(1, 6)
    ]

Euročísla:

    euro_numbers = [
        row[index].strip()
        for index in range(6, 8)
    ]

Výsledný řádek je následně převeden do jednotného formátu Analyzeru:

    normalized_rows.append(
        [
            draw_date,
            " ".join(main_numbers),
            " ".join(euro_numbers),
        ]
    )

`" ".join(...)` spojí jednotlivá čísla do jednoho textového řetězce.

Například:

    ["10", "29", "34", "15", "38"]

se změní na:

    "10 29 34 15 38"

Výsledný interní CSV tedy používá jednoduchou strukturu:

    draw_date,main_numbers,euro_numbers

Tím je Analyzer oddělen od složité struktury externího německého CSV.

## 1.13 Kontrola minimálního počtu losování

Po zpracování zdrojových dat následuje bezpečnostní kontrola:

    if len(normalized_rows) < 100:
        raise RuntimeError(
            "CSV obsahuje podezřele málo platných losování. "
            "Formát zdrojových dat se mohl změnit."
        )

Downloader stahuje kompletní historii od roku 2012.

Pokud by tedy dokázal načíst například pouze několik řádků,
je pravděpodobné, že se struktura externího CSV změnila.

Hodnota 100 nepředstavuje očekávaný přesný počet losování.
Jde o spodní bezpečnostní hranici.

Díky tomu počet losování může v budoucnu přirozeně růst, aniž by
bylo nutné každý rok měnit program.

## 1.14 Kontrola duplicit pomocí množiny `set`

Downloader před uložením kontroluje, zda se stejné datum losování
nevyskytuje vícekrát.

K tomu používá:

    seen_dates = set()

`set` je v Pythonu množina.

Množina je vhodná pro situace, kdy potřebujeme rychle zjistit,
zda jsme určitou hodnotu již viděli.

Další pomocné proměnné:

    unique_rows = []
    duplicate_count = 0

`unique_rows` bude obsahovat pouze unikátní losování.

`duplicate_count` počítá nalezené duplicity.

Kontrola probíhá:

    if draw_date in seen_dates:
        duplicate_count += 1
        continue

Pokud už datum v `seen_dates` existuje, řádek se nepřidá.

Pokud jde o nové datum:

    seen_dates.add(draw_date)
    unique_rows.append(row)

datum si program zapamatuje a losování uloží.

Princip:

    nové datum
        ↓
    je v seen_dates?
       /       \
     NE         ANO
      ↓          ↓
    uložit     přeskočit
      ↓
    přidat do
    seen_dates

Kontrola podle data je zároveň v souladu s databází Analyzeru,
kde jedno datum představuje jedno losování.

## 1.15 Uložení normalizovaného CSV

Po kontrole dat je vytvořen soubor:

    data/eurojackpot.csv

Zápis probíhá:

    with CSV_FILE.open(
        mode="w",
        encoding="utf-8",
        newline="",
    ) as file:
        writer = csv.writer(file)
        writer.writerows(normalized_rows)

### mode="w"

Soubor je otevřen pro zápis.

Předchozí obsah souboru je nahrazen nově staženou a zkontrolovanou
historií.

### encoding="utf-8"

Původní německé CSV bylo načteno jako CP1252.

Vlastní soubor Analyzeru už ukládáme v UTF-8.

### newline=""

Tento parametr se používá při práci s modulem `csv`, aby Python
správně zacházel s konci řádků.

### csv.writer

Vytvoří objekt určený k zápisu CSV.

### writerows()

Zapíše všechny připravené řádky.

## 1.16 Návratová hodnota

Na konci hlavní funkce je:

    return CSV_FILE

`return` ukončí funkci a předá výsledek volajícímu kódu.

V tomto případě je výsledkem objekt `Path` ukazující na:

    data/eurojackpot.csv

Downloader tedy nepředává databázi jednotlivá losování přímo.

Jeho výsledkem je připravený datový soubor, který následně zpracuje
modul `importer.py`.

## 1.17 Samostatné spuštění downloaderu

Modul obsahuje také funkci:

    run_download()

Ta zavolá:

    download_history()

a zachytí případný `RuntimeError`.

Díky tomu lze uživateli zobrazit srozumitelnou chybovou zprávu místo
neošetřené výjimky.

Na konci souboru se nachází:

    if __name__ == "__main__":
        run_download()

Tento zápis znamená:

Pokud je `downloader.py` spuštěn přímo, spustí se `run_download()`.

Pokud je ale downloader importován z jiného modulu, například
z `main.py`, tento blok se automaticky nespustí.

Díky tomu může jeden Python soubor fungovat současně jako:

1. samostatně spustitelný modul,
2. modul použitelný jinou částí aplikace.

## 1.18 Celý tok downloaderu

Následující schéma shrnuje cestu dat od volby v hlavním menu až po
normalizovaný CSV soubor připravený pro importer:

```text
UŽIVATEL
   │
   │  možnost 1 nebo 3
   ▼
download_history()
   │
   ▼
LOTTO Thüringen / WestLotto
   │
   │ HTTP GET
   ▼
response
   │
   ├── Timeout? ─────────────► chyba
   ├── ConnectionError? ─────► chyba
   ├── HTTPError? ───────────► chyba
   │
   ▼
kontrola velikosti
   │
   ▼
je obsah ZIP?
   │
   ▼
otevření ZIPu v paměti
   │
   ▼
nalezení CSV
   │
   ▼
CP1252 → text
   │
   ▼
csv.reader(";")
   │
   ▼
odstranění hlaviček "Datum"
   │
   ▼
datum + 5 čísel + 2 Euročísla
   │
   ▼
normalizace
   │
   ▼
kontrola počtu záznamů
   │
   ▼
kontrola duplicit
   │
   ▼
UTF-8
   │
   ▼
data/eurojackpot.csv
   │
   ▼
importer.py
   │
   ▼
SQLite
```

---

# 2. Modul importer.py

## Účel modulu

Modul `importer.py` tvoří prostředníka mezi CSV souborem
a SQLite databází EuroJackpot Analyzeru.

Downloader připraví:

    data/eurojackpot.csv

Importer tento soubor:

1. otevře,
2. rozpozná jeho strukturu,
3. převede datum do jednotného formátu,
4. převede text čísel na skutečná čísla,
5. zkontroluje počet hlavních a Euročísel,
6. předá losování modulu `database.py`,
7. počítá přidaná, duplicitní a chybná losování.

Tok dat:

downloader.py
     ↓
data/eurojackpot.csv
     ↓
 importer.py
     ↓
 database.py
     ↓
eurojackpot.db

from modules.database import add_draw

downloader.py  → získává a připravuje data
importer.py    → čte a interpretuje CSV
database.py    → stará se o databázi

## 2.1 Cesta ke vstupnímu souboru

Stejně jako downloader používá importer `Path`:

    BASE_DIR = Path(__file__).resolve().parent.parent
    CSV_FILE = BASE_DIR / "data" / "eurojackpot.csv"

Výsledkem je cesta:

EuroJackpotAnalyzer/
│
├── data/
│   └── eurojackpot.csv
│
└── modules/
    └── importer.py

Importer tedy přesně ví, kde má hledat soubor vytvořený
modulem `downloader.py`.

## 2.2 Normalizace data

Externí data nemusí zapisovat datum vždy stejným způsobem.

Funkce:

    normalize_date(value)

proto zkouší několik formátů:

    "%Y-%m-%d"
    "%d.%m.%Y"
    "%d/%m/%Y"
    "%d-%m-%Y"

Pro každý formát provede:

    datetime.strptime(value, date_format)

`strptime()` se pokusí převést text na datum.

Pokud formát neodpovídá, vznikne `ValueError`.

Ten zde ale není důvodem k ukončení programu:

    except ValueError:
        continue

`continue` způsobí, že program zkusí další formát.

Jakmile některý formát uspěje:

    return parsed_date.strftime("%Y-%m-%d")

datum se převede do jednotného interního formátu.

Například:

    14.08.2026

se změní na:

    2026-08-14

Pokud neodpovídá žádný podporovaný formát, funkce vyvolá:

    ValueError("Neznámý formát data...")

## 2.3 Flexibilní hledání sloupců

Funkce `find_value()` umožňuje importeru přijmout více názvů
pro stejný typ informace.

Nejdříve normalizuje názvy sloupců:

    key.strip().lower()

`strip()` odstraní přebytečné mezery.

`lower()` převede název na malá písmena.

Například:

    " Draw_Date "

se při porovnávání chová jako:

    "draw_date"

Importer potom postupně zkouší možné názvy.

Pro datum například:

    ["draw_date", "date"]

Díky tomu není importer zbytečně závislý na jediné přesné
variantě hlavičky CSV.

Pokud žádný očekávaný sloupec nenajde, vyvolá `KeyError`.

## 2.4 Převod textu na seznam čísel

Funkce:

    parse_numbers(value, expected_count, description)

převede textovou reprezentaci čísel na seznam typu `list[int]`.

Nejprve sjednotí možné oddělovače:

    value.replace(",", " ")
         .replace(";", " ")
         .replace("|", " ")

Například:

    "5,8,21,37,46"

se změní na:

    "5 8 21 37 46"

`split()` text rozdělí:

    ["5", "8", "21", "37", "46"]

a `int()` jednotlivé položky převede na čísla:

    [5, 8, 21, 37, 46]

Následuje kontrola počtu:

    if len(numbers) != expected_count:

Pro hlavní čísla požadujeme přesně 5 hodnot.

Pro Euročísla přesně 2 hodnoty.

Pokud počet nesouhlasí, vznikne `ValueError`.

CSV:
"14.08.2026","28 26 5 30 40","6 3"
          │
          ▼
normalize_date()
          │
          ├──► 2026-08-14
          │
find_value()
          │
          ├──► najde správné sloupce
          │
parse_numbers()
          │
          ├──► [28, 26, 5, 30, 40]
          └──► [6, 3]

## 2.5 Funkce import_csv()

Funkce:

    import_csv(csv_file: Path = CSV_FILE) -> tuple[int, int, int]

je hlavní funkcí modulu `importer.py`.

Jejím úkolem je:

1. ověřit existenci CSV souboru,
2. otevřít ho,
3. rozpoznat oddělovač,
4. načíst hlavičku,
5. projít jednotlivá losování,
6. převést datum a čísla,
7. předat data do databáze,
8. spočítat přidané, duplicitní a chybné řádky.

Návratová hodnota:

    tuple[int, int, int]

obsahuje tři čísla:

    počet nově přidaných losování,
    počet duplicit,
    počet chybných řádků.

## 2.6 Kontrola existence CSV

Než se program pokusí CSV otevřít, ověří:

    if not csv_file.exists():

Pokud soubor neexistuje, vyvolá:

    FileNotFoundError

Díky tomu importer neselže později na méně srozumitelném místě.

Program rovnou ví, že chybí vstupní soubor.

## 2.7 Počítadla importu

Importer si před zpracováním vytvoří tři počítadla:

    added_count = 0
    duplicate_count = 0
    error_count = 0

Každé z nich sleduje jiný výsledek:

`added_count`
    kolik losování bylo skutečně přidáno do databáze.

`duplicate_count`
    kolik losování už v databázi existovalo.

`error_count`
    kolik řádků se nepodařilo správně zpracovat.

Na konci funkce se tato tři čísla vrátí volajícímu kódu.

## 2.8 Otevření CSV souboru

Soubor se otevírá:

    with csv_file.open(
        mode="r",
        encoding="utf-8-sig",
        newline="",
    ) as file:

`mode="r"`
    soubor se otevírá pro čtení.

`encoding="utf-8-sig"`
    dovoluje načíst běžné UTF-8 i variantu obsahující BOM.

`newline=""`
    je doporučené nastavení při práci s modulem `csv`.

Konstrukce `with` zajistí, že se soubor po dokončení práce automaticky zavře.

## 2.9 Automatické rozpoznání formátu CSV

Importer nejprve načte malý vzorek souboru:

    sample = file.read(4096)

Poté vrátí pozici čtení zpět na začátek:

    file.seek(0)

To je důležité, protože prvních 4096 znaků jsme už jednou přečetli.

Následně se Python pokusí rozpoznat oddělovač:

    dialect = csv.Sniffer().sniff(
        sample,
        delimiters=",;|\t",
    )

Importer tedy dokáže pracovat například s CSV odděleným:

    čárkou,
    středníkem,
    svislou čarou,
    tabulátorem.

Pokud `Sniffer` formát nerozpozná, použije se záložní:

    csv.excel

To odpovídá běžnému CSV s čárkami.

## 2.10 DictReader – řádek jako slovník

Po rozpoznání formátu se vytvoří:

    reader = csv.DictReader(file, dialect=dialect)

`DictReader` nevrací řádek jen jako seznam hodnot.

Použije názvy sloupců z hlavičky a každý řádek reprezentuje jako slovník.

Například CSV:

    draw_date,main_numbers,euro_numbers
    2026-08-14,28 26 5 30 40,6 3

může být načten přibližně jako:

    {
        "draw_date": "2026-08-14",
        "main_numbers": "28 26 5 30 40",
        "euro_numbers": "6 3"
    }

Díky tomu nemusí importer pracovat s pozicemi typu `row[0]`, `row[1]`, `row[2]`.

Místo toho hledá hodnoty podle významu názvu sloupce.

## 2.11 Procházení jednotlivých řádků

Řádky se procházejí:

    for line_number, row in enumerate(reader, start=2):

`enumerate()` vrací současně:

1. pořadové číslo,
2. samotný řádek.

`start=2` znamená, že první datový řádek je označen číslem 2.

Je to logické, protože řádek 1 obsahuje hlavičku CSV.

Pokud při importu nastane chyba, program proto může uživateli říct například:

    Chyba na řádku 18

## 2.12 Zpracování jednoho řádku

Každý řádek projde několika kroky.

### 1. Datum

Importer nejprve hledá datum:

    date_text = find_value(
        row,
        ["draw_date", "date"],
    )

Následně jej normalizuje:

    draw_date = normalize_date(date_text)

### 2. Hlavní čísla

Najde text hlavních čísel:

    main_text = find_value(
        row,
        ["main_numbers"],
    )

A převede ho:

    main_numbers = parse_numbers(
        value=main_text,
        expected_count=5,
        description="Hlavní čísla",
    )

### 3. Euročísla

Podobně vyhledá:

    ["extra_numbers", "euro_numbers"]

a požaduje přesně dvě čísla.

Výsledkem jednoho správně zpracovaného řádku je například:

    draw_date = "2026-08-14"

    main_numbers = [28, 26, 5, 30, 40]

    euro_numbers = [6, 3]

## 2.13 Předání dat databázové vrstvě

Importer sám nevytváří SQL příkaz.

Místo toho zavolá funkci:

    add_draw()

z modulu:

    database.py

Předá jí:

- datum,
- 5 hlavních čísel,
- 2 Euročísla.

Tím jsou oddělené odpovědnosti:

importer.py
    rozumí CSV

database.py
    rozumí SQLite

Importer tedy nemusí vědět, jak přesně je databáze fyzicky vytvořena.

## 2.14 Rozlišení nového losování a duplicity

Funkce `add_draw()` vrací hodnotu:

    True

pokud bylo losování přidáno.

Nebo:

    False

pokud už stejné datum v databázi existovalo.

Importer proto provede:

    if was_added:
        added_count += 1
    else:
        duplicate_count += 1

Díky tomu může import bezpečně projít kompletní historii znovu.

Existující losování nepřepisuje ani znovu nevkládá.

## 2.15 Ošetření chyb jednotlivých řádků

Zpracování každého řádku je uvnitř vlastního `try`.

Importer zachytává:

    ValueError
    KeyError
    TypeError

Pokud je jeden řádek chybný:

    error_count += 1

a vypíše:

    Chyba na řádku X: ...

Import ale pokračuje dalším řádkem.

To znamená, že jeden poškozený záznam nemusí zablokovat import
celé historie.

## 2.16 Výsledek import_csv()

Po dokončení všech řádků funkce vrátí:

    return added_count, duplicate_count, error_count

Například:

    (0, 981, 0)

znamená:

    0 nových losování,
    981 již existujících,
    0 chybných řádků.

## 2.17 Funkce run_import()

`import_csv()` řeší samotnou logiku importu.

`run_import()` řeší především komunikaci s uživatelem.

Spustí:

    added, duplicates, errors = import_csv()

a následně vypíše přehled:

    Nově přidáno
    Duplicity přeskočeny
    Chybné řádky

Pokud vstupní CSV neexistuje, zachytí `FileNotFoundError`
a zobrazí uživateli srozumitelnou informaci.

Ostatní neočekávané problémy zachytí obecný:

    except Exception as error

## 2.18 Celý tok importeru

Následující schéma ukazuje cestu jednoho CSV souboru přes importer až
k databázové vrstvě:

```text
data/eurojackpot.csv
        │
        ▼
existuje soubor?
        │
        ▼
načíst vzorek
        │
        ▼
csv.Sniffer()
        │
        ▼
DictReader
        │
        ▼
řádek č. 2, 3, 4...
        │
        ├── find_value()
        ├── normalize_date()
        ├── parse_numbers()
        │
        ▼
add_draw()
        │
        ▼
database.py
        │
        ├── True  → added_count +1
        └── False → duplicate_count +1
        │
        ▼
další řádek
        │
        ▼
výsledek:
nové / duplicity / chyby
```

---

# 3. Modul database.py

## Účel modulu

Modul `database.py` představuje databázovou vrstvu programu.

Jeho úkolem je komunikovat se SQLite databází.

Ostatní části programu díky tomu nemusí přímo vytvářet SQL příkazy.

Například:

    importer.py
        ↓
      add_draw()
        ↓
    database.py
        ↓
       SQLite

Modul zajišťuje zejména:

1. připojení k databázi,
2. vytvoření databázové tabulky,
3. validaci losování,
4. přidávání nových losování,
5. ochranu před duplicitami,
6. získání všech losování,
7. získání posledního losování,
8. základní informace o databázi.

## 3.1 SQLite

Program používá databázi SQLite.

Na rozdíl od databázových systémů provozovaných jako samostatný server
je SQLite databáze uložena přímo v souboru.

EuroJackpot Analyzer proto nepotřebuje samostatný databázový server.

Databázový soubor je definován v `config.py`.

Modul `database.py` si tyto informace importuje:

    from modules.config import DATA_DIR, DATABASE_FILE

Výhody SQLite pro tento projekt:

- jednoduché použití,
- databáze je jeden soubor,
- není nutná instalace databázového serveru,
- pro databázi o velikosti řádově tisíců losování je její výkon více než dostatečný,
- Python obsahuje podporu SQLite ve standardní knihovně.

## 3.2 Připojení k databázi

Funkce:

    connect() -> sqlite3.Connection

vytváří připojení k databázi.

Nejdříve zajistí existenci datového adresáře:

    DATA_DIR.mkdir(parents=True, exist_ok=True)

Potom otevře databázi:

    connection = sqlite3.connect(DATABASE_FILE)

Pokud databázový soubor ještě neexistuje, SQLite jej může vytvořit.

Následně se nastaví:

    connection.row_factory = sqlite3.Row

Díky tomu lze výsledky SQL dotazů používat nejen podle pozice,
ale také podle názvu sloupce.

Například:

    result["total"]

místo méně čitelného:

    result[0]

Nakonec funkce připojení vrátí:

    return connection

## 3.3 Vytvoření databázové tabulky

Funkce:

    create_database()

vytvoří tabulku `draws`, pokud ještě neexistuje.

Používá SQL příkaz:

    CREATE TABLE IF NOT EXISTS draws

`CREATE TABLE` znamená vytvoření tabulky.

`IF NOT EXISTS` znamená:

    vytvoř ji pouze tehdy, pokud už neexistuje.

Program tedy může `create_database()` bezpečně spouštět opakovaně.

### id

    id INTEGER PRIMARY KEY AUTOINCREMENT

Každé losování dostane vlastní interní identifikační číslo.

`INTEGER`
    celé číslo.

`PRIMARY KEY`
    primární klíč tabulky.

`AUTOINCREMENT`
    SQLite automaticky přiděluje další ID.


### draw_date

    draw_date TEXT NOT NULL UNIQUE

Datum je uloženo jako text ve formátu:

    YYYY-MM-DD

`NOT NULL`
    datum nesmí chybět.

`UNIQUE`
    stejné datum nesmí být v tabulce dvakrát.

Toto omezení je důležitou ochranou proti duplicitním losováním.

## 3.4 Datum jako TEXT

Datum je v SQLite uloženo jako text:

    2026-08-14

Formát `YYYY-MM-DD` má důležitou vlastnost:

textové řazení zároveň odpovídá chronologickému řazení.

Například:

    2024-01-10
    2025-07-20
    2026-08-14

Proto lze jednoduše použít:

    ORDER BY draw_date DESC

a získat losování od nejnovějšího.

## 3.5 Omezení hodnot přímo v databázi

Hlavní čísla jsou definována například:

    number_1 INTEGER NOT NULL
        CHECK(number_1 BETWEEN 1 AND 50)

Euročísla:

    euro_1 INTEGER NOT NULL
        CHECK(euro_1 BETWEEN 1 AND 12)

Databáze tedy sama hlídá povolené rozsahy.

To představuje další ochrannou vrstvu.

Například hodnota:

    number_1 = 87

by porušila databázové pravidlo.

Importer
   ↓
validace Pythonem
   ↓
database.py
   ↓
CHECK v SQLite

## 3.6 Uložení databázové změny

Po vytvoření tabulky se provede:

    connection.commit()

`commit()` potvrdí databázovou transakci.

Zjednodušeně:

    SQL příkaz
        ↓
    změna databáze
        ↓
      commit
        ↓
    změna potvrzena

Stejný princip se používá také při přidávání nového losování.

## 3.7 Zjištění počtu losování

Funkce:

    count_draws() -> int

provede SQL:

    SELECT COUNT(*) AS total
    FROM draws

`COUNT(*)` spočítá počet řádků tabulky.

`AS total` vytvoří pro výsledek název `total`.

Díky nastavenému `sqlite3.Row` lze následně použít:

    result["total"]

Výsledkem funkce je celé číslo.

Například:

    981

## 3.8 Přidání jednoho losování

Funkce:

    add_draw(
        draw_date,
        main_numbers,
        euro_numbers,
    )

přidává jedno losování do databáze.

Vrací:

    True
        losování bylo přidáno

    False
        losování už v databázi existovalo

Než dojde k zápisu, funkce zavolá:

    validate_draw(main_numbers, euro_numbers)

Tím se nejdříve ověří počet čísel, jejich rozsah a případné opakování.

### Seřazení čísel před uložením

Před zápisem do databáze se čísla sjednotí:

    sorted_main = sorted(main_numbers)
    sorted_euro = sorted(euro_numbers)

Například hlavní čísla:

    28 26 5 30 40

se uloží jako:

    5 26 28 30 40

Databáze tak uchovává kombinace v jednotném pořadí bez ohledu na pořadí
ve zdrojových datech.

## 3.9 Validace losování

Funkce `validate_draw()` představuje aplikační kontrolu ještě před samotným
SQL zápisem.

Kontroluje:

- přesně 5 hlavních čísel,
- přesně 2 Euročísla,
- žádné opakování hlavních čísel,
- žádné opakování Euročísel,
- hlavní čísla pouze v rozsahu 1 až 50,
- Euročísla pouze v rozsahu 1 až 12.

Pro kontrolu opakování používá například:

    len(set(main_numbers)) != 5

`set()` vytvoří množinu unikátních hodnot. Pokud je její délka menší než
počet zadaných čísel, některé číslo se opakuje.

Rozsah hodnot kontroluje konstrukce:

    all(1 <= number <= 50 for number in main_numbers)

`all()` vrátí `True` pouze tehdy, pokud podmínka platí pro každé číslo.

Tato Pythonová validace doplňuje databázové `CHECK` podmínky. Program tak
kontroluje data ještě předtím, než se je pokusí uložit do SQLite.

## 3.10 SQL INSERT

Nové losování se zapisuje příkazem:

    INSERT INTO draws (...)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?)

Otazníky jsou zástupná místa pro skutečné hodnoty.

Hodnoty se předávají zvlášť:

    (
        draw_date,
        sorted_main[0],
        ...
        sorted_euro[1],
    )

Tento způsob je správnější než vytváření SQL příkazu
spojováním textových řetězců.

Databázová knihovna se sama postará o bezpečné předání hodnot.

## 3.11 Ochrana proti duplicitě

Sloupec:

    draw_date

má databázové omezení:

    UNIQUE

Pokud se tedy program pokusí vložit datum, které už existuje,
SQLite vyvolá:

    sqlite3.IntegrityError

Funkce tuto situaci zachytí:

    except sqlite3.IntegrityError:
        return False

Proto:

    add_draw(...) == False

znamená pro importer:

    toto losování už existuje.

Importer následně zvýší:

    duplicate_count

## 3.12 Čtení dat z databáze

Databázová vrstva neřeší pouze zápis. Další funkce poskytují zbytku programu
bezpečný a jednotný přístup k uložené historii.

`get_all_draws()` vrací všechna losování seřazená podle data od nejnovějšího.
Právě proto mohou analytické moduly považovat první položku seznamu za
nejnovější tah.

`get_latest_draw()` používá stejné řazení, ale omezuje výsledek na jediný
řádek. Pokud databáze nic neobsahuje, může vrátit `None`.

`get_database_info()` poskytuje rychlý souhrn, zejména počet losování a datum
posledního tahu. Hlavní menu díky tomu nemusí samo skládat SQL dotazy.

## 3.13 Celý tok databázové vrstvy

```text
downloader / CSV / ruční vstup
            │
            ▼
        add_draw()
            │
       validate_draw()
            │
            ▼
     eurojackpot.db
            │
     ┌──────┼───────────┐
     ▼      ▼           ▼
 get_all  latest     database_info
     │
     ▼
analýzy, trendy, filtry, generátory a menu
```

---

# 4. Modul `config.py`

`config.py` je společný konfigurační bod aplikace. Obsahuje název programu,
verzi, autora, čas spuštění, výchozí počty kandidátů a výsledných tiketů a
cesty k adresářům a souborům.

Základ cest tvoří:

    BASE_DIR = Path(__file__).resolve().parent.parent

Program proto není závislý na tom, z jakého pracovního adresáře byl spuštěn.
Z `BASE_DIR` se odvozují `DATA_DIR`, `REPORTS_DIR`, `GRAPHS_DIR`,
`DATABASE_FILE`, `FILTERS_FILE` a další cesty.

Výchozí hodnoty generátoru jsou centralizované, takže je lze měnit na jednom
místě místo hledání stejného čísla v několika modulech.

---

# 5. Modul `analysis.py`

`analysis.py` je jedna z hlavních výpočetních vrstev projektu. Načítá historii
z databáze a převádí ji do formátu vhodného pro statistické zpracování.

## 5.1 `load_draws()`

Databázový řádek obsahuje sloupce `number_1` až `number_5` a `euro_1`,
`euro_2`. Analytické funkce ale dostávají přehlednější strukturu:

```python
{
    "date": "2026-08-14",
    "main": [5, 26, 28, 30, 40],
    "euro": [3, 6],
}
```

Tím se odděluje databázový formát od analytické logiky.

## 5.2 `Counter`

Četnosti hlavních čísel i Euročísel se počítají pomocí `Counter`.
Jde o specializovaný slovník, který velmi jednoduše eviduje, kolikrát se
jednotlivá hodnota objevila.

## 5.3 Kombinace a vzory

Modul zkoumá mimo jiné dvojice čísel, sousední čísla, poměr lichých a sudých,
nízkých a vysokých, rozložení po desítkách, mezery a opakování čísel mezi
tahy.

Důležitý návrhový princip je oddělení funkcí `calculate_*` a `show_*`.
První skupina počítá data, druhá je pouze prezentuje. Výpočet proto může být
později použit i v grafu, reportu nebo jiné části programu.

### Přehled veřejných částí `analysis.py`

| Funkce / třída | Úloha |
|---|---|
| `load_draws` | Načte losování z databáze a převede je do přehledné podoby. |
| `calculate_main_frequencies` | Spočítá četnost hlavních čísel 1 až 50. |
| `calculate_euro_frequencies` | Spočítá četnost Euročísel 1 až 12. |
| `calculate_sums` | Vypočítá součet pěti hlavních čísel každého losování. |
| `calculate_main_pairs` | Spočítá, kolikrát se společně objevily dvojice hlavních čísel. |
| `calculate_euro_pairs` | Spočítá četnost dvojic Euročísel. |
| `calculate_consecutive_pairs` | Spočítá sousední dvojice, například 20–21 nebo 34–35. |
| `calculate_odd_even_patterns` | Spočítá poměry lichých a sudých čísel. |
| `calculate_low_high_patterns` | Spočítá rozložení čísel: |
| `calculate_decade_patterns` | Spočítá obsazení pěti skupin: |
| `calculate_number_gaps` | Spočítá velikosti mezer mezi seřazenými čísly. |
| `calculate_repeated_from_previous` | Spočítá, kolik hlavních čísel se opakovalo |
| `print_bar` | Vytiskne jednoduchý textový sloupec. |
| `show_main_frequencies` | Zobrazí nejčastější hlavní čísla. |
| `show_least_common_main_numbers` | Zobrazí nejméně častá hlavní čísla. |
| `show_euro_frequencies` | Zobrazí četnosti Euročísel. |
| `show_main_pairs` | Zobrazí nejčastější dvojice hlavních čísel. |
| `show_euro_pairs` | Zobrazí nejčastější dvojice Euročísel. |
| `show_consecutive_pairs` | Zobrazí nejčastější sousední dvojice. |
| `show_odd_even_patterns` | Zobrazí poměry lichých a sudých čísel. |
| `show_low_high_patterns` | Zobrazí poměry nízkých a vysokých čísel. |
| `show_decade_patterns` | Zobrazí nejčastější rozložení po desítkách. |
| `show_gaps` | Zobrazí nejčastější mezery mezi čísly. |
| `show_repeats` | Zobrazí opakování čísel z předchozího tahu. |
| `run_analysis` | Spustí základní analýzu historie EuroJackpotu. |

---

# 6. Modul `ej_statistics.py`

Tento modul se zaměřuje na vlastnosti celých losování.

`calculate_sums()` počítá součet pěti hlavních čísel.
`calculate_ranges()` počítá rozpětí `maximum - minimum`.
`calculate_averages()` počítá průměr hlavních čísel každého tahu.

Modul používá statistické funkce jako `mean`, `median`, `pvariance` a
`pstdev`. Nejde tedy jen o prosté četnosti, ale také o popis rozložení
historických výsledků.

### Přehled částí `ej_statistics.py`

| Funkce / třída | Úloha |
|---|---|
| `calculate_sums` | Vrátí součet pěti hlavních čísel pro každé losování. |
| `calculate_ranges` | Vrátí rozpětí hlavních čísel v každém losování. |
| `calculate_averages` | Vrátí průměr pěti hlavních čísel pro každé losování. |
| `show_sum_statistics` | Zobrazí základní statistiky součtů hlavních čísel. |
| `show_sum_intervals` | Zobrazí rozdělení součtů do intervalů po 25 bodech. |
| `show_most_common_sums` | Zobrazí nejčastější součty hlavních čísel. |
| `show_range_statistics` | Zobrazí statistiky rozpětí hlavních čísel. |
| `show_average_statistics` | Zobrazí statistiky průměrné hodnoty čísel v losování. |
| `run_statistics` | Zobrazí nabídku statistických analýz. |

---

# 7. Modul `patterns.py`

`patterns.py` je ovládací vrstva pro analýzu vzorů. Samotné výpočty zbytečně
neduplikuje; importuje je z `analysis.py`.

Uživatel si v podmenu vybírá například dvojice hlavních čísel, dvojice
Euročísel, sousední čísla, lichá/sudá, nízká/vysoká, desítkové skupiny,
mezery nebo opakování z předchozího tahu.

Tento modul je pěkným příkladem principu:

```text
patterns.py = menu
analysis.py = výpočty
```

### Přehled částí `patterns.py`

| Funkce / třída | Úloha |
|---|---|
| `run_patterns` | Zobrazí nabídku analýzy číselných vzorů. |

---

# 8. Modul `number_analysis.py`

Tento modul umožňuje vzít jedno konkrétní hlavní číslo a prozkoumat jeho
historii podrobněji.

`analyze_number()` prochází losování chronologicky a zjišťuje počet výskytů,
procentuální zastoupení, první a poslední výskyt, aktuální pauzu, nejdelší
pauzu, průměrnou pauzu a čísla, která se s vybraným číslem často objevovala.

Pro společně tažená čísla používá opět `Counter`.

Je důležité chápat, že „pauza“ nebo častý společník nejsou předpovědí.
Jsou pouze popisem historie.

### Přehled částí `number_analysis.py`

| Funkce / třída | Úloha |
|---|---|
| `analyze_number` | Spočítá podrobnou statistiku jednoho hlavního čísla. |
| `show_number_analysis` | Vypíše výsledek analýzy jednoho čísla. |
| `read_number` | Načte hlavní číslo od 1 do 50. |
| `run_number_analysis` | Spustí interaktivní analýzu jednoho čísla. |

---

# 9. Modul `trends.py`

`trends.py` se dívá především na novější část historie.

Umí zobrazovat „žhavá“ čísla – tedy čísla s vyšší četností v posledních
N tazích – a „studená“ čísla s nízkou četností. Modul pracuje také s
časovými okny a dalšími trendovými pohledy.

Rozdíl proti celkové analýze je hlavně v časovém rozsahu:

```text
analysis.py → celá dostupná historie
trends.py   → vybraná novější část historie
```

Ani zde vyšší či nižší nedávná četnost nemění matematickou pravděpodobnost
budoucího losování.

### Přehled částí `trends.py`

| Funkce / třída | Úloha |
|---|---|
| `get_last_draws` | Vrátí požadovaný počet posledních losování. |
| `show_hot_numbers` | Zobrazí nejčastější čísla za posledních N losování. |
| `show_cold_numbers` | Zobrazí nejméně častá čísla za posledních N losování. |
| `show_overdue_numbers` | Zobrazí čísla, která nejdéle nepadla. |
| `calculate_trends` | Porovná posledních N tahů s předchozími N tahy. |
| `show_rising_numbers` | Zobrazí čísla s největším růstem četnosti. |
| `show_falling_numbers` | Zobrazí čísla s největším poklesem četnosti. |
| `run_trends` | Zobrazí nabídku trendových analýz. |

---

# 10. Modul `filters.py`

`filters.py` je rozsáhlá pravidlová vrstva pro kontrolu tiketů.

## 10.1 `FilterSettings` a `@dataclass`

Nastavení filtrů je uloženo v datové třídě `FilterSettings`.
`@dataclass` automatizuje běžnou práci s objektem, jehož hlavním účelem je
uchovávat hodnoty.

Mezi pravidla patří například:

- minimální a maximální součet,
- povolený počet lichých čísel,
- povolený počet nízkých čísel,
- maximální délka řady po sobě jdoucích čísel,
- maximum čísel opakovaných z posledního tahu,
- minimální a maximální rozpětí,
- maximum čísel v jedné desítkové skupině.

Každé pravidlo lze zapnout nebo vypnout.

## 10.2 Uložení nastavení

Nastavení filtrů se ukládá do JSON souboru. JSON je pro tento účel vhodný,
protože je textový, čitelný a Python s ním umí pracovat přímo.

## 10.3 Hodnocení tiketu

Filtry nejsou předpovědní systém. Kontrolují pouze, zda kombinace odpovídá
zvoleným strukturálním pravidlům. Stejná pravidla může využít ruční kontrola
i generátor.

### Přehled částí `filters.py`

| Funkce / třída | Úloha |
|---|---|
| `FilterSettings` | Nastavení pravidel pro kontrolu tiketu. |
| `read_integer_setting` | Načte celé číslo s možností ponechat původní hodnotu. |
| `edit_filter_settings` | Umožní upravit číselné hodnoty filtrů. |
| `normalize_ticket` | Převede zadaná čísla na seřazený seznam celých čísel. |
| `check_sum` | Zkontroluje součet čísel. |
| `check_odd_even` | Zkontroluje poměr lichých a sudých čísel. |
| `check_low_high` | Zkontroluje poměr nízkých a vysokých čísel. |
| `get_longest_consecutive_run` | Vrátí délku nejdelší řady po sobě jdoucích čísel. |
| `check_consecutive` | Zkontroluje délku řady po sobě jdoucích čísel. |
| `check_range` | Zkontroluje rozpětí mezi nejnižším a nejvyšším číslem. |
| `get_decade_counts` | Vrátí obsazení skupin: |
| `check_decades` | Zkontroluje maximální počet čísel v jedné desítkové skupině. |
| `get_last_draw_main_numbers` | Vrátí hlavní čísla z posledního losování. |
| `check_repeated_from_last_draw` | Zkontroluje počet čísel opakovaných z posledního losování. |
| `evaluate_ticket` | Provede všechny kontroly tiketu. |
| `show_ticket_result` | Zobrazí výsledek kontroly tiketu. |
| `read_ticket_from_user` | Načte pět hlavních čísel od uživatele. |
| `show_current_settings` | Zobrazí aktuální nastavení filtrů. |
| `show_filter_switches` | Zobrazí, které filtry jsou zapnuté. |
| `toggle_filters` | Umožní zapnout nebo vypnout jednotlivé filtry. |
| `save_filter_settings` | Uloží nastavení filtrů do JSON. |
| `load_filter_settings` | Načte nastavení filtrů z JSON souboru. |
| `run_filters` | Zobrazí nabídku filtrů tiketů. |

---

# 11. Modul `generator.py`

`generator.py` obsahuje klasický generátor a statistické hodnocení
vygenerovaných kombinací.

Základní náhodný tiket vzniká pomocí:

    random.sample(range(1, 51), 5)
    random.sample(range(1, 13), 2)

`random.sample()` vybírá unikátní hodnoty, takže se číslo uvnitř jedné části
tiketu nemůže opakovat.

Modul umí spočítat vlastnosti tiketu – součet, lichá/sudá, nízká/vysoká,
sousední čísla a rozpětí – a připravit historické statistiky potřebné pro
jeho hodnocení.

Normalizovaná skóre převádějí různé vlastnosti na srovnatelnou stupnici.
Výsledné skóre je **hodnocení podle zvoleného modelu**, nikoli
pravděpodobnost výhry.

### Přehled částí `generator.py`

| Funkce / třída | Úloha |
|---|---|
| `generate_random_ticket` | Vygeneruje úplně náhodný tiket. |
| `calculate_ticket_properties` | Spočítá základní vlastnosti tiketu. |
| `prepare_statistics` | Připraví statistické hodnoty potřebné pro hodnocení tiketů. |
| `normalized_frequency_score` | Vrátí skóre četnosti mezi 0 a 1. |
| `pattern_score` | Ohodnotí četnost určitého vzoru. |
| `consecutive_score` | Ohodnotí počet sousedních čísel. |
| `deviation_score` | Ohodnotí vzdálenost od historického průměru. |
| `score_ticket` | Spočítá celkové skóre tiketu. |
| `generate_historical_ticket` | Vygeneruje náhodné tikety, vyřadí ty, které |
| `format_numbers` | Převede čísla na pěkný text. |
| `show_ticket` | Vypíše jeden tiket. |
| `generate_random_tickets` | Vypíše požadovaný počet náhodných tiketů. |
| `generate_historical_tickets` | Vygeneruje tikety podobné historickým tahům. |
| `inspect_ticket` | Umožní ručně zadat tiket a zobrazit jeho skóre. |
| `read_count` | Načte požadovaný počet tiketů. |
| `show_generator_menu` | Hlavní nabídka generátoru. |

---

# 12. Modul `ticket_predictor.py`

Název „predictor“ je potřeba chápat jako **statistický hodnoticí model**,
nikoli skutečné předvídání losování.

Modul připravuje četnosti, dvojice, aktuální pauzy a další historické
charakteristiky. Pomocné funkce je převádějí na dílčí skóre a následně
sestavují celkové hodnocení tiketu.

`normalize_value()` převádí hodnotu do rozsahu 0 až 1. Díky normalizaci lze
kombinovat veličiny, které mají původně různé jednotky a rozsahy.

Jednotlivé části skóre popisují, jak tiket zapadá do historických vlastností
dat. Neříkají, že se taková kombinace stane pravděpodobnější při dalším
náhodném losování.

### Přehled částí `ticket_predictor.py`

| Funkce / třída | Úloha |
|---|---|
| `get_main_frequencies` | Vrátí četnosti hlavních čísel. |
| `get_euro_frequencies` | Vrátí četnosti Euročísel. |
| `get_pair_frequencies` | Vrátí četnosti všech dvojic hlavních čísel. |
| `get_number_gaps` | Spočítá, kolik losování jednotlivé hlavní číslo |
| `normalize_value` | Převede hodnotu do rozsahu 0 až 1. |
| `calculate_frequency_score` | Ohodnotí četnost vybraných čísel. |
| `calculate_gap_score` | Ohodnotí aktuální pauzy čísel. |
| `calculate_odd_even_score` | Ohodnotí poměr sudých a lichých čísel. |
| `calculate_low_high_score` | Ohodnotí poměr nízkých a vysokých čísel. |
| `calculate_decade_score` | Ohodnotí rozložení čísel mezi desítkami. |
| `calculate_sum_score` | Ohodnotí součet čísel podle historických součtů. |
| `calculate_pair_score` | Ohodnotí historickou četnost dvojic v tiketu. |
| `calculate_consecutive_score` | Vyhodnotí počet po sobě jdoucích dvojic. |
| `calculate_recent_draw_similarity_score` | Ohodnotí podobnost s posledními losováními. |
| `calculate_euro_score` | Ohodnotí četnost Euročísel. |
| `validate_ticket` | Zkontroluje správnost tiketu. |
| `get_rating_text` | Převede bodové hodnocení na text. |
| `score_ticket` | Vypočítá celkové skóre zadaného tiketu. |
| `show_ticket_score` | Vypíše podrobné hodnocení tiketu. |
| `read_numbers` | Načte čísla oddělená mezerou nebo čárkou. |
| `run_ticket_predictor` | Spustí interaktivní hodnocení tiketu. |

---

# 13. Modul `smart_generator.py`

`smart_generator.py` propojuje několik předchozích vrstev:

```text
náhodné kombinace
      │
      ▼
    filtry
      │
      ▼
ticket_predictor
      │
      ▼
   skóre
      │
      ▼
výběr nejlepších a různorodých tiketů
      │
      ▼
ticket_reports
```

Výchozí konfigurace pracuje s velkým množstvím kandidátů a z nich vybírá
malý počet výsledků.

`ticket_to_key()` převádí tiket na dvojici n-tic a vytváří tím jednoznačný,
hashovatelný klíč. To pomáhá hlídat duplicity.

`select_diverse_tickets()` navíc brání tomu, aby výsledná sada obsahovala
jen téměř totožné kombinace. U vybraných tiketů kontroluje počet společných
hlavních čísel.

To je důležitý rozdíl mezi „najdi nejvyšší skóre“ a „vytvoř použitelnou
různorodou sadu“.

### Přehled částí `smart_generator.py`

| Funkce / třída | Úloha |
|---|---|
| `generate_random_ticket` | Vytvoří jeden náhodný tiket EuroJackpot. |
| `ticket_to_key` | Vytvoří jednoznačný klíč tiketu. |
| `select_diverse_tickets` | Vybere nejlépe hodnocené tikety tak, aby nebyly |
| `show_top_number_statistics` | Zobrazí četnost čísel v nejlépe hodnocených tiketech. |
| `generate_best_tickets` | Vygeneruje více náhodných tiketů, ohodnotí je |
| `show_best_tickets` | Vypíše nejlepší nalezené tikety. |
| `read_positive_integer` | Načte kladné celé číslo s výchozí hodnotou. |
| `run_smart_generator` | Spustí generování nejlépe hodnocených tiketů. |

---

# 14. Modul `ticket_reports.py`

Tento modul ukládá výsledky chytrého generátoru do textových reportů.

Report obsahuje informace o databázi, počtu porovnaných kandidátů, vybraných
tiketech a jejich skóre. Počítá také souhrn celé sady – například průměrné,
nejlepší a nejnižší skóre a zastoupení použitých čísel.

Název souboru obsahuje čas vytvoření, takže nové výsledky nepřepisují
starší reporty.

### Přehled částí `ticket_reports.py`

| Funkce / třída | Úloha |
|---|---|
| `format_number_word` | Vrátí správný tvar slova 'číslo'. |
| `save_best_tickets` | Uloží nejlepší tikety do podrobného textového reportu. |

---

# 15. Modul `reports.py`

`reports.py` vytváří textový report z běžné analytické části programu.

Zajímavým prvkem je:

    redirect_stdout(file)

Běžný výstup `print()` z `run_analysis()` se dočasně přesměruje z konzole
do souboru. Není tedy nutné psát druhou kopii celé analytické prezentace
jen kvůli exportu.

Report dostává časovou značku a ukládá se do podadresáře reportů.

### Přehled částí `reports.py`

| Funkce / třída | Úloha |
|---|---|
| `create_text_report` | Spustí analýzu a uloží celý její výpis |
| `run_report` | Vytvoří report a vypíše cestu k souboru. |

---

# 16. Modul `graphs.py`

`graphs.py` převádí vybrané statistiky do obrázků pomocí knihovny
Matplotlib.

Vytváří graf četnosti hlavních čísel, graf četnosti Euročísel a histogram
součtů pěti hlavních čísel.

Typický životní cyklus grafu je:

```text
plt.figure()
    ↓
vykreslení dat
    ↓
titulek + popisy os
    ↓
plt.tight_layout()
    ↓
plt.savefig()
    ↓
plt.close()
```

`plt.close()` je důležitý hlavně při vytváření více grafů za sebou, protože
uvolní právě použitou figuru.

### Přehled částí `graphs.py`

| Funkce / třída | Úloha |
|---|---|
| `create_main_frequency_graph` | Vytvoří graf četnosti hlavních čísel 1 až 50. |
| `create_euro_frequency_graph` | Vytvoří graf četnosti Euročísel 1 až 12. |
| `create_sum_distribution_graph` | Vytvoří histogram součtů pěti hlavních čísel. |
| `create_all_graphs` | Vytvoří všechny dostupné grafy. |
| `run_graphs` | Spustí vytváření grafů. |

---

# 17. Modul `diagnostics.py`

Diagnostika ověřuje jak strukturu projektu, tak obsah databáze.

Kontroluje existenci důležitých složek a souborů a následně prochází
losování. Sleduje duplicitní data, správný počet čísel, duplicity uvnitř
jednoho tahu a povolené rozsahy.

Tím vzniká další kontrolní vrstva nad omezeními SQLite a validací při
importu.

Je užitečné rozlišovat:

```text
validace při zápisu → brání vložení chybných dat
diagnostika         → kontroluje stav už existujících dat
```

### Přehled částí `diagnostics.py`

| Funkce / třída | Úloha |
|---|---|
| `show_status` | Zobrazí stav kontrolované položky. |
| `check_database_data` | Provede kontrolu konzistence losování v databázi. |
| `run_diagnostics` | Provede kompletní kontrolu projektu. |

---

# 18. Modul `main.py`

`main.py` je řídicí centrum celé konzolové aplikace. Importuje vstupní
funkce jednotlivých modulů a propojuje je s hlavním menu.

Při spuštění se zavolá:

    if __name__ == "__main__":
        show_menu()

`show_menu()` nejprve zajistí existenci databáze a potom běží ve smyčce.
Před každým zobrazením menu načte aktuální informace o databázi.

## 18.1 Ruční přidání losování

`manual_add_draw()` načte datum, pět hlavních čísel a dvě Euročísla.
Text převede na celá čísla a předá je `add_draw()`. Konečná validace tedy
zůstává v databázové vrstvě a nemusí být znovu ručně implementována v menu.

## 18.2 Aktualizace dat

Aktualizační cesta propojuje downloader a importer:

```text
download_history()
       ↓
run_import()
       ↓
SQLite
```

## 18.3 Hlavní nabídka

Menu funguje jako rozcestník. Každá volba spouští specializovaný modul,
například analýzu, generátor, reporty, grafy, trendy, vzory, filtry nebo
diagnostiku.

### Přehled částí `main.py`

| Funkce / třída | Úloha |
|---|---|
| `show_draws` | Vypíše posledních 20 losování. |
| `manual_add_draw` | Umožní ručně přidat jedno losování. |
| `update_data` | Stáhne nejnovější CSV a importuje jej do databáze. |
| `show_menu` | Zobrazuje hlavní nabídku programu. |

---

# 19. `README.md`

README je stručná vstupní prezentace projektu. Vysvětluje účel aplikace,
hlavní funkce, strukturu adresářů, požadavky a způsob spuštění.

Je určen především člověku, který projekt otevře poprvé – například na
GitHubu.

README správně zdůrazňuje, že statistické hodnocení není předpověď a že
každá platná kombinace má při losování stejnou matematickou
pravděpodobnost.

---

# 20. `USER_GUIDE.md`

`USER_GUIDE.md` je uživatelský návod. Na rozdíl od tohoto `CODE_GUIDE.md`
nevysvětluje hlavně vnitřní konstrukci Pythonu, ale říká uživateli, jak
program spustit a co dělají jednotlivé volby menu.

Rozdělení dokumentace je tedy:

```text
README.md       → co je to za projekt
USER_GUIDE.md   → jak program používat
CODE_GUIDE.md   → jak je program uvnitř postaven
```

---

# 21. `requirements.txt`

Soubor uvádí externí knihovny, které nejsou součástí standardní instalace
Pythonu:

    requests
    matplotlib
    openpyxl

Instalace závislostí se provádí:

    python -m pip install -r requirements.txt

`requests` slouží pro HTTP komunikaci, `matplotlib` pro grafy a `openpyxl`
pro práci s Excelovými soubory tam, kde ji projekt využívá.

---

# 22. `test_thueringen.py`

Tento soubor je vývojový test německého datového zdroje.

Jeho účelem bylo izolovaně ověřit:

1. zda server odpovídá,
2. zda vrací ZIP,
3. jaký CSV soubor ZIP obsahuje,
4. jaké kódování CSV používá,
5. jak vypadají první řádky.

Právě takové malé testovací skripty jsou při vývoji užitečné. Umožní
prozkoumat jednu neznámou část problému bez zásahu do hlavní aplikace.

Po zjištění, že CSV není UTF-8, ale lze jej správně číst jako `cp1252`,
se poznatek mohl přenést do skutečného downloaderu.

---

# 23. Celková architektura EuroJackpot Analyzeru

Nejdůležitější je pochopit, že projekt není jedna dlouhá řada příkazů.
Je rozdělen do vrstev.

```text
                         main.py
                            │
          ┌─────────────────┼─────────────────┐
          │                 │                 │
          ▼                 ▼                 ▼
       DATA              ANALÝZA          GENEROVÁNÍ
          │                 │                 │
 downloader.py         analysis.py       generator.py
 importer.py           statistics        filters.py
 database.py           trends.py         predictor.py
          │            patterns.py       smart_generator.py
          │            number_analysis        │
          ▼                 │                 ▼
     SQLite DB              │          ticket_reports.py
                            │
                  ┌─────────┴─────────┐
                  ▼                   ▼
              reports.py          graphs.py

                 diagnostics.py
                       │
              kontrola projektu
```

## 23.1 Datová cesta

```text
externí CSV
   ↓
downloader
   ↓
normalizované CSV
   ↓
importer
   ↓
database
   ↓
SQLite
   ↓
load_draws()
   ↓
analytické moduly
```

## 23.2 Cesta chytrého generátoru

```text
historická databáze
       ↓
   load_draws()
       ↓
náhodní kandidáti
       ↓
     filtry
       ↓
statistické skóre
       ↓
seřazení kandidátů
       ↓
kontrola podobnosti
       ↓
výsledná sada tiketů
       ↓
textový report
```

---

# 24. Důležité Python principy, které se na projektu učíš

Tento projekt používá velkou část základních stavebních kamenů Pythonu:

- moduly a `import`,
- funkce a návratové hodnoty,
- typové anotace,
- seznamy, slovníky, n-tice a množiny,
- list comprehensions,
- generátorové výrazy,
- `Counter`,
- `dataclass`,
- `try / except`,
- `with` context manager,
- práci se soubory přes `Path`,
- CSV a JSON,
- ZIP archivy,
- HTTP komunikaci,
- SQLite a SQL,
- parametrizované SQL dotazy,
- statistické funkce,
- náhodný výběr,
- Matplotlib,
- oddělení výpočtu od prezentace,
- rozdělení větší aplikace do spolupracujících modulů.

To je důležitější než naučit se jednotlivé řádky nazpaměť. Cílem je postupně
poznat, **proč je určitá konstrukce použita a jakou odpovědnost má daný
modul**.

---

# 25. Co program statisticky znamená – a co ne

EuroJackpot Analyzer analyzuje historická data. Umí popsat, co se v historii
stalo, porovnat strukturu kombinací, filtrovat kandidáty a vytvořit vlastní
hodnoticí model.

Nemůže však z náhodného losování udělat předvídatelný proces.

Proto platí:

```text
vyšší skóre ≠ vyšší matematická šance na vylosování
žhavé číslo ≠ číslo, které musí znovu padnout
studené číslo ≠ číslo, které už „musí přijít“
historický vzor ≠ zákon budoucího losování
```

Toto omezení není slabina programu. Je to správná interpretace statistiky.

---

# 26. Jak tento dokument používat ke studiu

Není potřeba přečíst všechno a zapamatovat si to najednou.

Doporučený postup:

1. otevři si konkrétní modul v PyCharmu,
2. přečti příslušnou kapitolu tohoto průvodce,
3. najdi popisovanou funkci v kódu,
4. sleduj její vstupy,
5. podívej se, co vrací,
6. najdi modul, který ji volá,
7. spusť danou funkci přes menu a sleduj skutečný výsledek.

Tak se začne spojovat:

```text
řádek Pythonu
     ↓
funkce
     ↓
modul
     ↓
část programu
     ↓
viditelný výsledek
```

A právě to je hlavní smysl tohoto `CODE_GUIDE.md`.

---

# 27. Závěr

EuroJackpot Analyzer v1.0.0 už není jen jeden cvičný skript. Má databázovou
vrstvu, import dat, analytickou vrstvu, filtry, několik typů generování,
statistický hodnoticí model, reporty, grafy a diagnostiku.

Pro další vývoj je dobré zachovat stejnou zásadu:

> **Každý modul má mít pokud možno jednu jasnou odpovědnost a ostatním
> částem programu poskytovat malé, srozumitelné funkce.**

Když bude projekt růst, tato struktura pomůže udržet kód čitelný a umožní
vracet se k němu i po delší době.

**EuroJackpot Analyzer v1.0.0**  
**Code Guide / studijní dokumentace**  
**Autor projektu: Jiří Soukup**

