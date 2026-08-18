# EuroJackpot Analyzer v1.0.0

# Uživatelský návod

Autor: Jiří Soukup

---

## 1. Spuštění programu

Spusť:

python main.py

nebo spusť soubor `main.py` přímo z PyCharmu.

Po spuštění program zobrazí hlavní menu, počet losování
v databázi a datum posledního uloženého losování.

Databáze verze 1.0.0 obsahuje:

- 981 losování
- první losování: 2012-03-23
- poslední losování: 2026-08-14

---

## 2. Hlavní menu

Program nabízí tyto funkce:

1 - Stáhnout nejnovější data  
2 - Importovat CSV do databáze  
3 - Aktualizovat data automaticky  
4 - Zobrazit poslední losování  
5 - Ručně přidat losování  
6 - Spustit statistickou analýzu  
7 - Spustit generátor tiketů  
8 - Vytvořit textový report  
9 - Vytvořit grafy  
10 - Analýza jednoho čísla  
11 - Ohodnotit vlastní tiket  
12 - Chytrý generátor nejlepších tiketů  
13 - Trendy čísel  
14 - Vzory a kombinace  
15 - Statistiky losování  
16 - Filtry tiketů  
20 - Diagnostika projektu  
0 - Ukončit program

---

## 3. Aktualizace dat

Automatické stahování dat je ve verzi 1.0.0
záměrně vypnuto.

Volby 1 a 3 proto zobrazí informaci, že automatické
stahování není dostupné.

Důvodem je ochrana ověřené historie před přepsáním
neúplnými nebo nekonzistentními daty z externího zdroje.

Program používá ověřený soubor:

data/eurojackpot.csv

Volbu 2 používej pro import tohoto CSV do databáze.

Pokud jsou všechna losování již v databázi, importer je
rozpozná jako duplicity a znovu je nepřidá.

Nové losování lze ve verzi 1.0.0 přidat také ručně
pomocí volby 5.

---

## 4. Zobrazení posledních losování

Vyber:

4 - Zobrazit poslední losování

Program zobrazí posledních 20 uložených tahů včetně
hlavních čísel a Euročísel.

---

## 5. Ruční přidání losování

Vyber:

5 - Ručně přidat losování

Program požádá o:

- datum ve formátu RRRR-MM-DD
- 5 hlavních čísel
- 2 Euročísla

Program kontroluje počet čísel, jejich rozsah a duplicity.

---

## 6. Statistické funkce

Volby 6 až 16 obsahují jednotlivé analytické nástroje.

Je možné například:

- analyzovat historická losování
- sledovat četnosti a trendy
- analyzovat jednotlivá čísla
- zkoumat vzory kombinací
- hodnotit vlastní tiket
- používat filtry
- generovat kandidátní tikety
- vytvářet grafy a textové reporty

---

## 7. Chytrý generátor

Vyber:

12 - Chytrý generátor nejlepších tiketů

Výchozí nastavení programu:

Počet kandidátů:

25000

Počet výsledných tiketů:

6

Program vytvoří velké množství kandidátních kombinací,
provede jejich filtrování a statistické hodnocení
a vybere několik nejlépe hodnocených tiketů.

Výpočet může podle výkonu počítače chvíli trvat.

Výsledky mohou být uloženy také do reportu.

---

## 8. Filtry tiketů

Vyber:

16 - Filtry tiketů

Filtry umožňují omezovat například:

- součet hlavních čísel
- poměr lichých a sudých čísel
- poměr nízkých a vysokých čísel
- dlouhé řady po sobě jdoucích čísel
- rozpětí kombinace
- počet čísel v jedné desítkové skupině
- opakování čísel z posledního losování

Nastavení je uloženo v:

data/filters.json

---

## 9. Diagnostika

Vyber:

20 - Diagnostika projektu

Diagnostika kontroluje:

- potřebné složky
- databázi
- nastavení filtrů
- počet losování
- první a poslední datum
- duplicitní data
- duplicity čísel v jednom tahu
- čísla mimo povolený rozsah

U správné databáze verze 1.0.0 má diagnostika zobrazit:

Počet losování: 981  
První losování: 2012-03-23  
Poslední losování: 2026-08-14

a závěr:

Databáze je konzistentní.

---

## 10. Reporty a grafy

Textové výstupy jsou ukládány do složky:

reports/

Grafické výstupy jsou ukládány do složky:

graphs/

---

## 11. Doporučený postup ve verzi 1.0.0

Před analýzou můžeš nejprve spustit:

20 - Diagnostika projektu

Tím ověříš stav databáze.

Potom můžeš používat jednotlivé analytické funkce
nebo chytrý generátor.

Po přidání nového losování je vhodné diagnostiku
spustit znovu.

---

## 12. Důležité upozornění

EuroJackpot Analyzer je statistický a studijní nástroj.

Program neumí předpovídat budoucí losování.

Statisticky zajímavá nebo dobře hodnocená kombinace
nemá kvůli hodnocení programu vyšší matematickou
pravděpodobnost vylosování.

Každá platná kombinace má při losování stejnou
matematickou pravděpodobnost.

---

EuroJackpot Analyzer v1.0.0