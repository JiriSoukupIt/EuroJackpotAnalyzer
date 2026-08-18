# EuroJackpot Analyzer v1.0.0

Autor: Jiří Soukup

## Popis

EuroJackpot Analyzer je analytický nástroj napsaný v Pythonu.

Program pracuje s historií losování EuroJackpotu uloženou v databázi
SQLite a provádí statistické analýzy historických výsledků.

Databáze verze 1.0.0 obsahuje 981 losování od 23. 3. 2012
do 14. 8. 2026.

Součástí programu jsou statistické analýzy, generátory tiketů,
analýza jednotlivých čísel, trendů a vzorů, filtry, grafy,
textové reporty a diagnostika databáze.

Program neslouží k předpovídání budoucích losování a nezvyšuje
matematickou pravděpodobnost výhry.

## Hlavní funkce

- import historie z CSV
- databáze SQLite
- statistická analýza historických losování
- generátor tiketů
- chytrý generátor nejlépe hodnocených tiketů
- analýza jednotlivých čísel
- analýza trendů
- analýza vzorů a kombinací
- statistiky losování
- nastavitelné filtry tiketů
- hodnocení vlastního tiketu
- tvorba textových reportů
- tvorba grafů
- diagnostika projektu a databáze
- ruční přidání losování

## Automatická aktualizace

Automatické stahování výsledků je ve verzi 1.0.0 záměrně vypnuto.

Důvodem je ochrana ověřené historie před přepsáním neúplnými
nebo nekonzistentními daty z externího zdroje.

Program používá ověřený soubor:

data/eurojackpot.csv

Automatická aktualizace z nového ověřeného zdroje je plánována
pro některou z dalších verzí programu.

## Data

Master historie ve verzi 1.0.0 obsahuje:

- počet losování: 981
- první losování: 2012-03-23
- poslední losování: 2026-08-14

Historie byla sestavena ze dvou zdrojových datových sad.

Jejich překrývající se období bylo vzájemně porovnáno.
Kontrola 209 společných losování nezjistila žádný rozdíl.

Program obsahuje diagnostiku, která kontroluje například:

- počet losování
- první a poslední datum
- duplicitní data
- duplicity čísel uvnitř losování
- platné rozsahy hlavních čísel
- platné rozsahy Euročísel

## Jak generátor funguje

Program nevytváří pouze jeden náhodný tiket.

Při chytrém generování nejprve vytvoří velké množství kandidátních
kombinací. Kandidáti procházejí nastavenými filtry a statistickým
hodnocením založeným na historických datech.

Následně program vybere několik nejlépe hodnocených a vzájemně
odlišných tiketů.

Statistické hodnocení však neznamená předpověď budoucího losování.

Každá platná kombinace má při losování stejnou matematickou
pravděpodobnost výhry.

## Struktura projektu

main.py
- hlavní spuštění programu a menu

modules/
- jednotlivé moduly programu

data/
- databáze SQLite
- master CSV
- nastavení filtrů
- zdrojová data

reports/
- vytvořené textové reporty

graphs/
- vytvořené grafy

requirements.txt
- externí Python knihovny potřebné pro projekt

USER_GUIDE.md
- podrobnější návod k používání programu

## Požadavky

Python 3.13 nebo novější

Externí knihovny jsou uvedeny v:

requirements.txt

Instalace:

python -m pip install -r requirements.txt

## Spuštění

Spusť:

python main.py

nebo spusť soubor main.py přímo z PyCharmu.

## Verze

EuroJackpot Analyzer v1.0.0

První stabilní verze programu.

## Licence

Pouze pro studijní a soukromé účely.