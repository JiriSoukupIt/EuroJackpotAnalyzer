# EuroJackpot Analyzer v1.0.0

Autor: Jiří Soukup

## Popis

EuroJackpot Analyzer je statistický a studijní nástroj napsaný v Pythonu
pro analýzu historických losování EuroJackpotu.

Program používá databázi SQLite a nabízí grafické uživatelské rozhraní
(GUI) v jednotném tmavém černo-zlatém vzhledu. Aktuální počet uložených
losování a datum posledního losování se zobrazují přímo v hlavním okně a
mohou se měnit po aktualizaci databáze.

Program neslouží k předpovídání budoucích losování a nezvyšuje
matematickou pravděpodobnost výhry.

## Hlavní funkce

-   statistická analýza historických losování
-   chytrý generátor tiketů
-   analýza trendů čísel
-   grafické výstupy
-   nastavitelné filtry tiketů
-   zobrazení posledních losování
-   diagnostika databáze
-   automatické stažení a aktualizace historie losování
-   ochrana proti opakovanému vložení již existujících losování
-   ukládání reportů z chytrého generátoru

## Grafické rozhraní

Hlavní GUI se spouští přes `main.py`.

Hlavní nabídka obsahuje:

-   Statistická analýza
-   Chytrý generátor tiketů
-   Trendy čísel
-   Grafy
-   Filtry tiketů
-   Poslední losování
-   Diagnostika
-   O programu
-   Aktualizovat losování
-   Ukončit program

`gui.py` obsahuje grafické rozhraní aplikace.

Původní konzolová varianta programu je zachována v `console.py`.

## Aktualizace losování

Tlačítko **Aktualizovat losování** stáhne dostupnou historii, připraví
CSV a importuje chybějící tahy do databáze.

Importer rozlišuje:

-   nově přidaná losování
-   již existující losování
-   chybné řádky

Existující losování nejsou přidána podruhé.

Po úspěšné aktualizaci se v hlavním okně automaticky obnoví počet
losování a datum posledního uloženého tahu.

## Data a diagnostika

Data jsou uložena v SQLite databázi a v pracovních souborech ve složce
`data/`.

Diagnostika kontroluje zejména:

-   počet losování
-   první a poslední datum
-   duplicitní data
-   duplicity čísel uvnitř losování
-   platné rozsahy hlavních čísel
-   platné rozsahy Euročísel

## Chytrý generátor

Chytrý generátor nejprve vytváří velké množství kandidátních kombinací.
Kandidáti procházejí nastavenými filtry a statistickým hodnocením
založeným na historických datech.

Z kandidátů následně vybere požadovaný počet nejlépe hodnocených a
vzájemně odlišných tiketů.

Výchozí nastavení:

-   počet kandidátů: 25 000
-   počet výsledných tiketů: 6

Výsledek zobrazuje hlavní čísla, Euročísla, skóre, součet a počet
splněných filtrů. Výsledky lze uložit do reportu.

Statistické hodnocení není předpověď budoucího losování. Každá platná
kombinace má při losování stejnou matematickou pravděpodobnost.

## Struktura projektu

`main.py`\
- hlavní vstup do grafické aplikace

`gui.py`\
- grafické uživatelské rozhraní

`console.py`\
- zachovaná konzolová varianta programu

`modules/`\
- jednotlivé moduly programu

`data/`\
- databáze SQLite - CSV historie - nastavení filtrů - pracovní datové
soubory

`reports/`\
- vytvořené textové reporty

`graphs/`\
- vytvořené grafy

`requirements.txt`\
- externí Python knihovny potřebné pro projekt

`USER_GUIDE.md`\
- uživatelský návod

## Požadavky

Projekt používá Python a externí knihovny uvedené v `requirements.txt`:

-   requests
-   matplotlib
-   openpyxl

Instalace:

    python -m pip install -r requirements.txt

## Spuštění

Spusť:

    python main.py

nebo spusť soubor `main.py` přímo z PyCharmu.

## Verze

EuroJackpot Analyzer v1.0.0

První stabilní GUI verze programu.

## Licence

Pouze pro studijní a soukromé účely.
