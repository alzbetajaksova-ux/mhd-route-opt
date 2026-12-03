# Použité metódy

<!-- Report odovzdávky 3 (2 – 3 strany). Skrátená verzia kapitoly 6 (report/kap6.md),
všetky čísla sú z results/. Do Wordu ho zloží scripts/zloz_report.py. -->

Hľadáme trasu MHD v Bratislave (GTFS DPB) medzi dvoma polohami pre zvolený čas odchodu.
Kandidát je zoznam 0 – 4 úsekov (linka, nástupná, výstupná zastávka); časy dopočíta
deterministický dekóder. Minimalizujeme f = čas príchodu − t₀ + α · počet prestupov
(α = 5 min). Metódy porovnávajú kandidátov podľa g = f + λ · V, kde V je počet
porušených obmedzení O1, O5, O6 a λ = 200 min. Všetky metódy majú spoločné rozhranie
a spoločný rozpočet 1 000 vyhodnotení g, do ktorého sa ráta každé vyhodnotenie
vrátane štartovacích kandidátov.

Tab: Porovnávané metódy a ich nastavenie

| metóda | princíp | nastavenie |
|---|---|---|
| greedy (baseline) | po úsekoch vyberá linku a zastávky s najmenším odhadom príchodu do cieľa | deterministický, 1 beh |
| náhodné hľadanie (baseline) | náhodní kandidáti z generátora, ponechá najlepšieho | 1 000 vyhodnotení |
| IV-R – iteratívne vylepšovanie s reštartmi | prvý beh zo štartu greedy, ďalšie z náhodného kandidáta; presun k najlepšiemu susedovi, ak nie je horší | 15 susedov na krok, reštart po 100 vyhodnoteniach bez zlepšenia alebo pri prázdnom okolí |
| GA – genetický algoritmus | populácia greedy + náhodní kandidáti; kríženie v mieste pešieho prestupu, mutácia = náhodný sused | 40 jedincov, turnaj 3, kríženie 0,8, mutácia 0,25, elitizmus 2 |
| RAPTOR (referencia) | presný algoritmus po kolách (kolo k = k jázd), rovnaké pravidlá ako dekóder | presné optimum f_opt |

**IV-R** (`src/mhd/metody/ivr.py`) prijíma aj rovnako dobrého suseda, aby prešlo cez
plošiny. Susedov tvoria operátory okolia (zmena nástupu, výstupu, posun prestupu,
výmena linky, pridanie a odobratie prestupu). **GA** (`ga.py`) spojí začiatok rodiča 1 s koncom rodiča 2
v mieste, kde sa dá prestúpiť pešo do 400 m; potomka s viac ako 4 úsekmi skráti
operátor `odober_prestup` a duplicitného potomka nahradí nový náhodný jedinec.
**RAPTOR** (`src/mhd/referencia.py`) slúži iba ako meradlo: Δ = (f − f_opt) / f_opt.
Na testovacej sieti sa jeho výsledok zhoduje s úplným prehľadávaním a IV-R aj GA
tam nájdu optimum pre všetky dvojice zastávok (spolu 260 testov).

**Experiment.** 60 inštancií: krátke (K), stredné (S) a dlhé (D) trasy v troch časoch
odchodu (ut 7:30, ut 13:00, so 22:00). Greedy beží raz, ostatné metódy 20-krát
(seedy 0 – 19), spolu 3 660 behov. Sledujeme podiel prípustných behov, medián Δ
(neprípustný beh má Δ = ∞), úspešnosť (beh našiel optimum), σ f cez behy a čas behu.
Metódy porovnávame párovým Wilcoxonovým testom na mediánoch Δ inštancií (p < 0,05).
Inštancia D04 v sobotu o 22:00 nemá prípustnú trasu, preto Δ počítame na 59
inštanciách. Experiment spustí `python scripts/run_experiments.py`.

# Dosiahnuté výsledky

Tab: Výsledky podľa skupín K / S / D (greedy 1 beh, ostatné metódy 20 behov na inštanciu)

| metóda | prípustné [%] | medián Δ [%] | úspešnosť [%] | σ f na D [min] | čas behu [s] |
|---|---|---|---|---|---|
| greedy | 100 / 100 / 61 | 0,0 / 1,1 / 57,0 | 89 / 46 / 17 | – | 0,007 |
| náhodné | 100 / 100 / 57 | 0,0 / 49,7 / 99,8 | 72 / 20 / 3 | 17,0 | 0,27 |
| IV-R | 100 / 100 / 63 | 0,0 / 1,1 / 33,2 | 90 / 46 / 17 | 2,7 | 0,42 |
| **GA** | **100 / 100 / 77** | **0,0 / 0,6 / 24,9** | **94 / 50 / 29** | 9,2 | 0,38 |

- **GA je najlepšia metóda.** Optimum nájde aspoň v jednom behu na 49 z 59 inštancií
  (IV-R na 35, greedy na 30). Na dlhých trasách má najviac prípustných riešení
  a najmenšiu odchýlku.
- **Wilcoxonov test.** GA je na D významne lepší ako greedy aj IV-R (lepší na
  8 inštanciách, horší na žiadnej, p = 0,012). IV-R aj GA sú na S a D významne lepšie
  ako náhodné hľadanie (p ≤ 0,009). Na K a S sa GA, IV-R a greedy významne nelíšia.
- **Náklady a konvergencia.** Beh s 1 000 vyhodnoteniami trvá menej ako 0,5 s,
  celý experiment asi 6 minút na štyroch procesoch. Na K a S nájdu IV-R aj GA
  najlepšie riešenie hneď v 1. vyhodnotení (štart z greedy). Na D sa IV-R ustáli po
  20 vyhodnoteniach, GA sa zlepšuje od 100. vyhodnotenia až do konca rozpočtu
  (medián Δ z 57 % na 24,9 %).
- **Stabilita.** IV-R kolíše málo (σ f na D 2,7 min), lebo takmer vždy skončí pri
  riešení greedy. GA kolíše viac na niektorých dlhých trasách (D04-ut1300:
  σ f = 31,5 min).

![Obr: Odchýlka od optima Δ prípustných behov podľa metódy a skupiny](../results/odchylka_box.png)

# Diskusia výsledkov

Vopred sme stanovili štyri kritériá vhodnosti metódy: (1) na K a S prípustné riešenie
v ≥ 95 % behov, (2) medián Δ ≤ 5 %, (3) významne lepšia ako greedy aj náhodné hľadanie
na S a D, (4) σ f na D < 19 min. **IV-R aj GA splnili kritériá 1, 2 a 4, ale nie 3:**
IV-R nie je lepšie ako greedy ani na S, ani na D a GA je lepší ako greedy iba na D.
Kritérium 2 sa splní ľahko, lebo greedy je na polovici inštancií optimálny už sám.
Rozdiely medzi metódami sa ukážu až na dlhých trasách.

Hlavné príčiny slabších výsledkov sme našli v záznamoch behov:

- **IV-R uviazne pri riešení greedy:** v 96 % behov pochádza najlepšie riešenie
  z prvého behu. Náhodný reštart začína ďaleko od dobrých riešení a 73 % susedov
  porušuje O1 (chôdza nad 800 m).
- **Veľa zbytočných vyhodnotení:** operátory vrátia prázdny výsledok v 45 % (IV-R)
  a 59 % (GA) volaní, GA vytvorí 524 nedekódovateľných jedincov na beh a trasa iba
  pešo nemá žiadnych susedov.
- **GA rýchlo konverguje:** najlepšie riešenie vzniká v priemere v 2,8. generácii
  z 21 a iba 9 % potomkov je lepších ako rodičia. Na D má 107 z 277 jeho riešení
  2 – 3 prestupy, hoci optimum má väčšinou 1.

**Rozhodnutie.** GA ponecháme a vo 4. fáze ho doplníme o lokálne vylepšenie potomkov
(memetický GA), operátor nahrádzajúci dva prestupy jedným a generátor, ktorý overí
spoj v časovom okne už pri tvorbe trasy. IV-R upravíme: náhodný reštart nahradíme
perturbáciou najlepšieho riešenia (2 – 3 náhodné kroky), operátory nástupu a výstupu
obmedzíme na zastávky do 800 m a pridáme operátor „pridaj prvý úsek“. Ak ani potom
nebude na S a D významne lepšie ako greedy, nahradíme ho simulovaným žíhaním s tými
istými operátormi. Každú zmenu overíme rovnakým experimentom (60 inštancií,
20 behov, 1 000 vyhodnotení) a doplníme citlivosť na α ∈ {0, 3, 5, 10} min.

Treba dodať, že RAPTOR vypočíta presné optimum za 0,39 s, teda približne za čas
jedného behu metaheuristiky. Pre túto jednokriteriálnu úlohu preto metaheuristiky
v praxi nie sú nutné; používame ich na porovnanie metód podľa zadania a RAPTOR je
meradlom ich kvality. Kód, podrobné tabuľky a úplná dokumentácia sú v priloženom
zip súbore (súbor `Zadanie2_Odovzdavka3_Prve_vysledky.pdf` a priečinok `results/`).
