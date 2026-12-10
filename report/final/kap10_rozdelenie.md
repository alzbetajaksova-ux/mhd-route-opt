# 10 Rozdelenie práce za fázy 1 – 4

<!-- Píše B; rozširuje tabuľku z kap. 8 správy 2. fázy. Riadok 1. fázy a 4. fázy C
nech skontrolujú A a C. -->

Každý člen mal v každej fáze vlastnú časť kódu, testy, časť experimentu a kapitoly správy.
Prácu odovzdával cez pull request na `main`. Stav úloh je v `STAV.md`.

| fáza | A – Alžbeta Jakšová | B – Adam Paľo | C – Martin Nový |
|---|---|---|---|
| 1. analýza úlohy | spoločne: formulácia problému, analýza GTFS DPB, návrh modelu a metód; dokumenty zadania v repozitári (A) | spoločne | spoločne |
| 2. model a baseline | kostra repozitára a kontrakt, testovacia sieť, načítanie GTFS a indexy, `geo.py` a priestorový index (prevzaté od B), dekóder a `ohodnot`, unit testy modelu, kapitola 2 | generátor 60 inštancií, náhodná a greedy baseline, behy na inštanciách a súhrnné tabuľky, README, kapitoly 3, 5, 6 | operátory okolia a ich testy, overené príklady na reálnych dátach, meranie modelu a operátorov, kapitoly 1, 4, 7 a 8, zloženie správy |
| 3. prvé výsledky | spoločné rozhranie metód (`Rozpocet`, register `METODY`), IV-R, zlúčenie kapitoly 6 a dokument odovzdávky 3 | genetický algoritmus, `run_experiments.py` (Wilcoxon, kritériá, grafy), hlavný experiment (3 660 behov), časti 6.2 – 6.5 | presná referencia RAPTOR, overenie výsledkov voči referencii, časti 6.6 – 6.8 (zhodnotenie a rozhodnutie o metódach) |
| 4. finálne riešenie | pokuta podľa miery porušenia, operátory a generátor v2, riešiteľné testovacie a 12 ladiacich inštancií, referencia pre α, štatistika operátorov, README, kapitoly 1 – 3 (úpravy), 4.3, 8, 9, príloha, snímky A; dodatočné vylepšenie: generátor v3, ťažké ladiace a potvrdzujúca sada, kap. 6.6 | ILS a memetický GA s testami, `scripts/ladenie.py` a ladenie na 12 inštanciách, rozhodnutie ILS vs. žíhanie, `config/parametre_final.json`, kapitoly 4.1, 4.2, 5, 10, snímky B | finálny experiment (hlavné porovnanie, ablácia, citlivosť na rozpočet a α), `results/final/`, kapitoly 6 a 7, zloženie správy, PDF a prezentácie |

Dodatočné vylepšenie (generátor v3 a potvrdenie na nových inštanciách) sme sa dohodli spoločne a vykonala ho A. Záťaž sme rozdelili podobne. A mala najviac zmien v modeli, B dve metódy a ich
ladenie, C najväčší experiment a najviac textu o výsledkoch.
