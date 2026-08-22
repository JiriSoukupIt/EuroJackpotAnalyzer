# EuroJackpot Analyzer v1.0.0

# Uživatelský návod

Autor: Jiří Soukup

## 1. Spuštění programu

Spusť:

    python main.py

nebo spusť `main.py` přímo z PyCharmu.

Po spuštění se otevře hlavní grafické okno EuroJackpot Analyzeru. V
horní části je zobrazen aktuální počet losování v databázi a datum
posledního uloženého losování.

Tyto údaje nejsou pevné --- mění se podle aktuálního obsahu databáze.

## 2. Hlavní nabídka

Hlavní okno obsahuje tato tlačítka:

-   **Statistická analýza**
-   **Chytrý generátor tiketů**
-   **Trendy čísel**
-   **Grafy**
-   **Filtry tiketů**
-   **Poslední losování**
-   **Diagnostika**
-   **O programu**
-   **Aktualizovat losování**
-   **Ukončit program**

## 3. Aktualizovat losování

Tlačítko **Aktualizovat losování** slouží k doplnění nejnovější dostupné
historie do databáze.

Program:

1.  stáhne historii losování,
2.  připraví data pro import,
3.  porovná je s databází,
4.  přidá pouze chybějící losování,
5.  přeskočí již existující záznamy,
6.  oznámí počet nových, existujících a chybných záznamů,
7.  obnoví počet losování a datum posledního tahu v hlavním okně.

Opakované spuštění aktualizace nemá vytvářet duplicity.

Při problému se stažením nebo zpracováním dat program zobrazí chybové
hlášení.

## 4. Statistická analýza

Tlačítko **Statistická analýza** otevře přehled historických četností.

K dispozici jsou záložky například pro:

-   nejčastější čísla,
-   nejméně častá čísla,
-   Euročísla.

Tabulky zobrazují pořadí, číslo a počet výskytů.

Historická četnost nepředpovídá budoucí losování.

## 5. Trendy čísel

Okno **Trendy čísel** pracuje s novější částí historie a rozděluje
výsledky do přehledů:

-   žhavá čísla,
-   studená čísla,
-   čísla, která dlouho nepadla,
-   rostoucí trend,
-   klesající trend.

Hlavní čísla a Euročísla jsou zobrazena odděleně.

Trendy jsou pouze statistickým popisem historických výsledků.

## 6. Grafy

Tlačítko **Grafy** otevře grafické přehledy vytvořené z historie
losování.

Grafy zahrnují například:

-   hlavní čísla,
-   Euročísla,
-   rozdělení součtů pěti hlavních čísel.

Grafické výstupy vycházejí z uložené historie.

## 7. Filtry tiketů

Okno **Filtry tiketů** umožňuje zapínat a nastavovat pravidla používaná
při hodnocení kombinací.

Filtry zahrnují například:

-   minimální a maximální součet,
-   lichá a sudá čísla,
-   nízká a vysoká čísla,
-   po sobě jdoucí čísla,
-   minimální a maximální rozpětí,
-   počet čísel v jedné desítkové skupině,
-   opakování čísel z posledního tahu.

Součástí okna je také možnost zadat vlastní pětici hlavních čísel a
nechat ji vyhodnotit.

Nastavení filtrů je uloženo v `data/filters.json`.

## 8. Poslední losování

Tlačítko **Poslední losování** zobrazí nejnovější tahy uložené v
databázi včetně hlavních čísel a Euročísel.

Po aktualizaci databáze se zde používají nově uložená data.

## 9. Diagnostika

Okno **Diagnostika projektu** kontroluje stav databáze.

Zobrazuje například:

-   databázový soubor,
-   počet losování,
-   první losování,
-   poslední losování,
-   duplicitní data,
-   vadný počet čísel,
-   duplicity čísel v tahu,
-   čísla mimo povolený rozsah.

Pokud kontroly projdou, program zobrazí informaci, že databáze je
konzistentní.

Diagnostiku je vhodné spustit po větší aktualizaci dat nebo při
podezření na problém.

## 10. Chytrý generátor tiketů

Tlačítko **Chytrý generátor tiketů** otevře hlavní generátor kombinací.

Výchozí nastavení:

-   počet kandidátů: **25 000**
-   počet výsledných tiketů: **6**

Po stisknutí **Generovat** program vytváří kandidátní kombinace,
kontroluje je pomocí filtrů a statisticky je hodnotí.

Po dokončení zobrazí informace o průběhu, například počet pokusů,
přijatých a vyřazených kandidátů.

Výsledná tabulka obsahuje:

-   hlavní čísla,
-   Euročísla,
-   skóre,
-   součet,
-   počet splněných filtrů.

Tlačítko **Uložit report** uloží výsledky generování do reportu.

Výpočet může podle počtu kandidátů a výkonu počítače chvíli trvat.

## 11. O programu

Tlačítko **O programu** zobrazí základní informace o aplikaci, autorovi
a verzi.

## 12. Ukončení programu

Tlačítko **Ukončit program** zavře hlavní aplikaci.

Jednotlivá pomocná okna mají vlastní tlačítko **Zavřít**.

## 13. Reporty a grafy

Textové reporty jsou ukládány do složky:

`reports/`

Grafické výstupy jsou ukládány do složky:

`graphs/`

## 14. Konzolová varianta

Původní konzolová varianta programu je zachována v souboru:

`console.py`

Běžné používání hotové GUI aplikace probíhá přes `main.py`.

## 15. Doporučený postup

Pro běžné použití:

1.  spusť `main.py`,
2.  podle potřeby použij **Aktualizovat losování**,
3.  případně spusť **Diagnostiku**,
4.  používej statistické nástroje, trendy, grafy a filtry,
5.  v případě zájmu spusť **Chytrý generátor tiketů**,
6.  požadované výsledky ulož do reportu.

## 16. Důležité upozornění

EuroJackpot Analyzer je statistický a studijní nástroj.

Program neumí předpovídat budoucí losování.

Statisticky zajímavá nebo dobře hodnocená kombinace nemá kvůli hodnocení
programu vyšší matematickou pravděpodobnost vylosování.

Každá platná kombinace má při losování stejnou matematickou
pravděpodobnost.

------------------------------------------------------------------------

EuroJackpot Analyzer v1.0.0
