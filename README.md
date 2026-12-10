# mhd-route-opt – optimalizácia cesty MHD v Bratislave

Školský projekt z predmetu Moderné prístupy v optimalizácii (TUKE), Zadanie 2,
variant 1B. Pre štart, cieľ, dátum a čas odchodu hľadáme trasu MHD
(0 – 4 jazdy + chôdza) s najkratším celkovým časom penalizovaným za prestupy:

- f(x) = (príchod − t₀) / 60 + 5 · P  [min], P = počet prestupov,
- g(x) = f(x) + 200 · V(x), V = počet porušených obmedzení z O1, O5, O6,
- nedekódovateľný kandidát (O2 – O4) má f = g = ∞.

Fáza 2 obsahuje model problému (načítanie GTFS, dekóder, f a g), 60 inštancií
a dve porovnávacie metódy (náhodné hľadanie a greedy). Fáza 3 pridáva dve navrhnuté
metódy (iteratívne vylepšovanie s reštartmi IV-R a genetický algoritmus GA), presné
optimum každej inštancie (RAPTOR) a experiment so všetkými štyrmi metódami.
Fáza 4 (finálne riešenie) opravuje, čo vyčítal cvičiaci k 3. fáze: všetky testovacie
inštancie sú riešiteľné, pokuta podľa miery porušenia vedie hľadanie k prípustnosti
a operátory v2 aj nový generátor tvoria iba dekódovateľné trasy (pozri
[Postup od čistého klonu](#postup-od-čistého-klonu) a `STAV.md`).

## Prehľad pre hodnotenie (odovzdávky 2 – 4)

**Správa (na odovzdanie):** `Zadanie2_Finalny_report.pdf` – 2 strany: iba zmeny od odovzdávky 3
(ako sme opravili tri poznámky cvičiaceho) a celkové výsledky, obmedzenia, spätná väzba
a rozdelenie práce. Zdroj `report/report4.md`, vytvorí ju `python scripts/zloz_report.py --final`
(PDF sa uloží z Wordu).

**Úplná dokumentácia (príloha v zipe):** `Zadanie2_Finalna_odovzdavka.pdf` (23 strán). Rozpisuje
všetky časti riešenia: analýzu a formuláciu, model, baseline, oba vlastné prístupy,
experimenty, ablácie, obmedzenia, spätnú väzbu, návod na spustenie a slovníček pojmov.
Zdroj je `Zadanie2_Finalna_odovzdavka.docx`; vytvorí ho
`python scripts/zloz_dokument.py --final` z textov v `report/final/*.md`. Všetky čísla
v oboch dokumentoch sú z `results/final/`.

Staršie dokumenty (`Zadanie2_Odovzdavka3_Prve_vysledky.*`, `Zadanie2_Odovzdavka3_Report.*`)
sú v repozitári len ako vstup pre skript a história. Do odovzdávacieho zipu sa
nedostanú, rovnako ako interné podklady `docs/interne/` (nastavené v `.gitattributes`).
Pracovné texty `report/` a `STAV.md` nie sú súčasťou hodnotenia.

Odovzdávací zip: `git archive --format=zip -o ../mhd-route-opt.zip HEAD`.

| požiadavka zadania | kde v kóde | kde v správe | ako overiť |
|---|---|---|---|
| reprezentácia kandidátov | `src/mhd/model.py` (`Usek`, `Kandidat`) | kap. 4, 5.1 | `tests/test_kontrakt.py` |
| cieľová a ohodnocovacia funkcia (f, g) | `src/mhd/evaluate.py` (`Hodnotitel.ohodnot`), parametre v `src/mhd/params.py` | kap. 1.3, 5.1 | `tests/test_evaluate.py` – f a g vypočítané ručne |
| vyhodnotenie kandidáta (dekóder) | `src/mhd/evaluate.py`, `src/mhd/gtfs.py` | kap. 5.1 | `python scripts/check_model.py` |
| kontrola obmedzení O1 – O6 | `src/mhd/evaluate.py` | kap. 1.4, 5.1 | `tests/test_evaluate.py` – scenár pre každé obmedzenie |
| inštancie a postup ich vytvorenia | `src/mhd/instances.py`, `scripts/make_instances.py`, `data/instances.json` | kap. 5.2 | `python scripts/make_instances.py` vytvorí rovnaký súbor |
| baseline, ktorá vytvára kandidátov | `src/mhd/baselines/random_search.py`, `greedy.py` | kap. 5.4 | `python scripts/run_baselines.py` |
| narábanie s neprípustnými kandidátmi | tie isté súbory (porovnanie podľa g, príznak `pripustny`) | kap. 5.4 | `tests/test_baselines.py` |
| príklady, že výsledky zodpovedajú formulácii | `scripts/demo_examples.py`, `results/demo_examples.md` | kap. 5.3 | 5 trás porovnaných s cestovným poriadkom na imhd.sk |
| výsledky baseline | `results/baselines.csv`, `results/baselines_summary.md` | kap. 5.5 | `python scripts/run_baselines.py` |
| aspoň dve ďalšie metódy | príprava: `src/mhd/neighborhood.py`, meranie `results/bench.md` | kap. 5.6 | `python scripts/bench_eval.py` |
| **3. odovzdávka:** implementácia oboch metód | `src/mhd/metody/ivr.py`, `ga.py`, spoločné rozhranie `zaklad.py` | kap. 6.1 | `tests/test_ivr.py`, `tests/test_ga.py` |
| presná referencia optima (na posúdenie vhodnosti) | `src/mhd/referencia.py`, `results/referencia.csv` | kap. 6.1 | `python scripts/run_referencia.py`, `tests/test_referencia.py` – zhoda s úplným prehľadávaním |
| test spolu s baseline: kvalita a výpočtové náklady | `scripts/run_experiments.py`, `results/experimenty_summary.md`, grafy v `results/` | kap. 6.2 – 6.4 | `python scripts/run_experiments.py --procesy 4` |
| viac behov – stabilita | `results/experimenty.csv` (20 seedov na metódu a inštanciu) | kap. 6.5 | σ f a IQR Δ v `results/experimenty_summary.md` |
| vhodnosť, problémy, vylepšenia, plán, rozhodnutie | – | kap. 6.6 – 6.8 | každé tvrdenie má číslo z `results/` |
| **4. odovzdávka:** inštancie (iba riešiteľné) a postup ich získania | `scripts/make_instances.py`, `data/instances.json`, `data/instances_ladenie.json`, `data/instances_nepripustne.json` | kap. 3 | `python scripts/make_instances.py`, `tests/test_instancie_v4.py` |
| pokuta podľa miery porušenia | `src/mhd/evaluate.py`, `Parametre(penalizacia="miera", mu=100)` | kap. 1 | `tests/test_pokuta.py` |
| operátory a generátor iba s dekódovateľnými úsekmi | `src/mhd/neighborhood.py` (`OPERATORY_V2`), `random_search.py` (`nahodny_kandidat_v2`) | kap. 4.3 | `python scripts/statistika_operatorov.py` → `results/final/operatory.md` |
| presná referencia pre nové inštancie a každé α | `results/final/referencia*.csv` | kap. 4.3 | `python scripts/run_referencia.py --alfa 0 --vystup results/final --subor referencia_alfa0.csv` |
| vlastné prístupy: ILS a memetický GA | `src/mhd/metody/ils.py`, `mga.py`, `pomocne.py` (kľúče `ils`, `mga`) | kap. 4.1, 4.2 | `tests/test_ils.py`, `tests/test_mga.py` – zhoda s úplným prehľadávaním na testovacej sieti |
| ladenie parametrov na 12 ladiacich inštanciách | `scripts/ladenie.py`, `results/ladenie_ils.md`, `results/ladenie_mga.md`, `config/parametre_final.json` | kap. 4.1, 4.2, 5 | `python scripts/ladenie.py --metoda mga --procesy 6` |
| pravidlá férového porovnania | – | kap. 5 | rozpočet 1 000 vyhodnotení cez `Rozpocet`, ladenie oddelené od testu, RAPTOR iba na meranie |
| finálny experiment: hlavné porovnanie 6 metód (60 inštancií × 20 seedov), ablácia, citlivosť na rozpočet a α | `scripts/run_final.py`, `scripts/run_experiments.py`, `results/final/<časť>/` | kap. 6 | `python scripts/run_final.py --procesy 6` (~1 – 1,5 h); súhrn `results/final/summary.md` |
| výsledky v tabuľkách a grafoch, štatistické testy | `results/final/summary.md`, `odchylka_box.png`, `konvergencia.png`, `ablacia.png`, `citlivost_rozpocet.png`, `citlivost_alfa.png` | kap. 6 | Friedmanov test, Wilcoxon s Holmovou korekciou, 5 kritérií vhodnosti; `tests/test_experiment_v4.py` |
| interpretácia rozdielov medzi metódami | – | kap. 7 | každé tvrdenie má číslo z `results/final/` |

**Rýchla kontrola (asi 5 minút):** po inštalácii (nižšie) spustite

```bash
pytest                              # 641 passed
python scripts/check_model.py       # 90 liniek, 1 375 zastávok, 35 932 spojov; jedna ohodnotená trasa
python scripts/demo_examples.py     # 5 trás vrátane neprípustnej (O1) a nedekódovateľnej (O2)
python scripts/run_baselines.py --seedy 2 --rozpocet 200 --vystup results/skuska   # rýchla skúška baseline
python scripts/skuska_metod.py      # 3. fáza: greedy, náhodné hľadanie a IV-R na 3 inštanciách; „Kontrola kontraktu: OK“
python scripts/run_experiments.py --behy 2 --instancie K01-ut0730,S01-ut0730,D01-ut0730 --vystup results/skuska   # rýchla skúška experimentu (~30 s)
```

Úplné behy vytvoria presne tie isté čísla ako v `results/` a v dokumente, líšia sa iba
namerané časy behu: `python scripts/run_baselines.py` (kap. 5.5, asi 2 min),
`python scripts/run_referencia.py` (presné optimá, asi 30 s) a
`python scripts/run_experiments.py --procesy 4` (kap. 6, asi 6 – 8 min). Zhodu sme
overili opakovaným behom: `referencia.csv`, `experimenty.csv` aj `konvergencia.csv`
vyšli rovnako.

## Postup od čistého klonu

Všetky príkazy sa spúšťajú z koreňa repozitára. Výsledky sú pri rovnakom seede vždy
rovnaké, líšia sa iba namerané časy.

1. **Inštalácia** (Python 3.11 alebo novší, podrobnosti nižšie):
   `python -m venv .venv`, aktivácia, `pip install -r requirements.txt`.
2. **Dáta:** cestovný poriadok je v repozitári v `data/gtfs/` (zafixovaná verzia, pozri
   [Dáta](#dáta)), netreba ho sťahovať. Na kontrolu: `python scripts/check_model.py`
   vypíše 90 liniek, 1 375 zastávok a 35 932 spojov.
3. **Inštancie:** `python scripts/make_instances.py` (~30 s) vytvorí znova
   `data/instances.json` (60 testovacích), `data/instances_ladenie.json` (12 ladiacich) a
   `data/instances_nepripustne.json` (D04-so2200 bez riešenia). Súbory sú v repozitári,
   príkaz ich vytvorí rovnaké.
4. **Presné optimá:** `python scripts/run_referencia.py --vystup results/final` (~30 s);
   pre ladiace inštancie a pre α pozri príklady v hlavičke `scripts/run_referencia.py`.
5. **Testy:** `pytest` (~3 min, 641 testov; testy na reálnych dátach sa bez `data/gtfs/`
   preskočia).
6. **Operátory pred / po:** `python scripts/statistika_operatorov.py` (~30 s) →
   `results/final/operatory.md`.
7. **Ladenie ILS a mGA:** `python scripts/ladenie.py --metoda mga --procesy 6` (~3 min)
   a `python scripts/ladenie.py --metoda ils --procesy 6` (~20 min). Výsledky sú
   v `results/ladenie_<metoda>.md` a víťazné parametre v `config/parametre_final.json`.
   Rýchla skúška: `python scripts/skuska_metod.py --metody greedy,ils,mga`.
8. **Finálny experiment (kap. 6):** `python scripts/run_final.py --procesy 6` spustí jedným
   príkazom všetky štyri časti (spolu 18 240 behov; na 10 procesoch trval 75 min):
   - `hlavne` – greedy, náhodné (generátor v2), ILS, mGA, IV-R a GA verzie 3; 60 inštancií,
     20 seedov, 1 000 vyhodnotení, pokuta podľa miery,
   - `ablacia` – ILS a mGA s operátormi v1 / v2 × pokutou pocet / miera; 42 inštancií S a D,
     10 seedov,
   - `rozpocet` – náhodné, ILS, mGA pri 250 / 1 000 / 4 000 vyhodnoteniach; S a D, 10 seedov,
   - `alfa` – greedy, ILS, mGA pre α ∈ {0, 3, 5, 10}; 60 inštancií, 10 seedov, referencia
     `results/final/referencia_alfa*.csv`.

   Výsledky sú v `results/final/<časť>/` (`experimenty.csv`, `konvergencia.csv`,
   `experimenty_summary.md`, `konfiguracia.json`, grafy), súhrn a grafy v
   `results/final/summary.md`. Výber častí: `--casti hlavne,alfa`; počet seedov
   `--behy 20 --behy-doplnkove 10`; iba súhrn z hotových CSV: `--iba-suhrn`. Každá časť
   skončí s chybou, ak niektorý beh nájde f < f_opt. Opakovaný beh dá rovnaké čísla (líšia
   sa iba časy); overené na vzorke 33 behov.

## Inštalácia

Python 3.11 alebo novší.

```bash
python -m venv .venv
```

Aktivácia: Windows `.venv\Scripts\activate`, Linux/macOS `source .venv/bin/activate`.

```bash
pip install -r requirements.txt
```

`requirements.txt` nainštaluje aj samotný balík `mhd` (`pip install -e .`).
Obsahuje aj `matplotlib` pre graf `results/baselines_box.png`; bez neho
`run_baselines.py` graf iba preskočí.

## Dáta

- `data/gtfs/` – zafixovaný GTFS Dopravného podniku Bratislava (feed 6. 11. 2026,
  platnosť 16. 11. 2026 – 31. 12. 2027; 90 liniek, 1 375 zastávok, 35 932 spojov).
  Zdroj: otvorené dáta mesta Bratislava,
  <https://data.bratislava.sk/datasets/aba12fd2cbac4843bc7406151bc66106/about>
  (licencia CC BY 4.0). Novšia verzia feedu by dala iné čísla, preto je použitá verzia
  uložená v repozitári. Ak ju chcete stiahnuť znova, rozbaľte ZIP s GTFS do `data/gtfs/`
  a zmažte `data/cache/`.
- `data/cache/` – indexy GTFS (pickle) vytvorené pri prvom načítaní; nie sú v gite.
- `data/instances.json` – 60 testovacích inštancií, všetky s prípustnou trasou
  (generuje `scripts/make_instances.py`). Oproti 3. fáze je D04-so2200 nahradená
  D07-so2200, ostatných 59 inštancií je rovnakých. Výsledky 3. fázy v `results/` vznikli
  s pôvodnou sadou (je v histórii gitu).
- `data/instances_ladenie.json` – 12 ladiacich inštancií (4 K, 4 S, 4 D, seed 4242), na
  ladenie parametrov metód; s testovacími nemajú spoločný štart ani cieľ.
- `data/instances_ladenie_tazke.json` – 12 ťažkých dlhých inštancií (seed 777) na ladenie
  generátora v3 a pokuty; vybrané podľa obtiažnosti generátora v2.
- `data/instances_potvrdenie.json` – 60 nových inštancií (seed 2027) na potvrdenie, že
  zlepšenie generátora v3 nie je prispôsobené testovacej sade. Nepoužívajú sa na ladenie.
- `data/instances_nepripustne.json` – D04-so2200, ktorá prípustnú trasu nemá; testy
  overujú, že ju metódy ohlásia ako neprípustnú a nespadnú.

## Príkazy (v tomto poradí, z koreňa repozitára)

| príkaz | čo robí | vytvorí | trvanie |
|---|---|---|---|
| `pytest` | unit testy na malej testovacej sieti `tests/data/toy_gtfs/` | – | ~1 s |
| `python scripts/check_model.py` | načíta GTFS, ohodnotí jednu ručnú trasu, zmeria vyhodnotenie | `data/cache/*.pkl` | ~5 s prvýkrát |
| `python scripts/make_instances.py` | 60 testovacích (seed 42), 12 ladiacich (seed 4242) a neriešiteľná inštancia; prijme iba inštanciu, ktorej RAPTOR nájde prípustnú trasu | `data/instances.json`, `data/instances_ladenie.json`, `data/instances_nepripustne.json` | ~30 s |
| `python scripts/run_referencia.py` | presné optimum (RAPTOR) pre všetky inštancie; overí, že dekóder ohodnotí optimálnu trasu presne na f_opt. `--instancie`, `--alfa`, `--subor`, `--vystup` | `results/referencia.csv`, `results/referencia_summary.md` (4. fáza: `results/final/referencia*.csv`) | ~30 s |
| `python scripts/porovnanie_v3.py` | generátor v2 vs. v3 a pokuty (pocet, miera, miera_log) na ťažkých ladiacich inštanciách | `results/final/v3/ladenie_tazke.{csv,md}` | ~10 min (`--procesy 6`) |
| `python scripts/porovnaj_v2_v3.py --v2 … --v3 …` | porovnanie dvoch experimentov (v2 a v3): kvalita, Wilcoxon + Holm, kritériá | `results/final/v3/porovnanie_*.md` | ~2 s |
| `python scripts/statistika_operatorov.py` | operátory v1 vs. v2 a generátor v1 vs. v2 na rovnakej vzorke (podiel None, nedekódovateľných, O1, prípustných) | `results/final/operatory.md`, `results/final/operatory.csv` | ~30 s |
| `python scripts/run_baselines.py` | greedy + náhodné hľadanie (seedy 0–9, rozpočet 1 000) na všetkých inštanciách | `results/baselines.csv`, `results/baselines_summary.md`, `results/baselines_box.png` | ~2–3 min |
| `python scripts/demo_examples.py` | 5 overených trás na reálnych dátach (ut 24. 11. 2026, 7:30) | `results/demo_examples.md` | ~1 s |
| `python scripts/bench_eval.py` | meranie: načítanie GTFS, čas `ohodnot` na 10 000 náhodných kandidátoch, podiel prípustných, operátory okolia | `results/bench.md` | ~15 s |
| `python scripts/run_experiments.py` | experiment 3. fázy: greedy, náhodné, IV-R a GA na 60 inštanciách, náhodné metódy 20 behov, rozpočet 1 000; odchýlka od optima z `results/referencia.csv` | `results/experimenty.csv`, `results/konvergencia.csv`, `results/experimenty_summary.md`, `results/konvergencia.png`, `results/odchylka_box.png` | ~15 min (s `--procesy 4` ~6 – 8 min) |
| `python scripts/ladenie.py --metoda ils` (alebo `mga`) | ladenie mriežkou na 12 ladiacich inštanciách × 5 seedov, rozpočet 1 000, pokuta miera (μ = 100); poradie podľa mediánu Δ, porovnanie s greedy a náhodným hľadaním (generátor v2). `--mriezka '{...}'`, `--pevne '{...}'`, `--mu`, `--seedy`, `--procesy`, `--iba-suhrn` | `results/ladenie_<m>_behy.csv`, `results/ladenie_<m>.csv`, `results/ladenie_<m>.md`, `config/parametre_final.json` | ils ~20 min, mga ~3 min (`--procesy 6`) |
| `python scripts/run_final.py --procesy 6` | finálny experiment 4. fázy: hlavné porovnanie, ablácia, citlivosť na rozpočet a α (volá `run_experiments.py`) | `results/final/<časť>/`, `results/final/summary.md`, `results/final/*.png` | ~1 – 1,5 h |
| `python scripts/skuska_metod.py` | rýchla kontrola metód cez spoločné rozhranie (3 inštancie × 3 seedy) a kontraktu (rozpočet, história, zhoda adaptéra s náhodným hľadaním) | – (iba výpis) | ~5 s |
| `python scripts/zloz_dokument.py --final` | zloží finálnu správu: z dokumentu odovzdávky 3 vezme kap. 1 – 3 s úpravami (`report/final/kap1_3_upravy.md`), pridá kap. 4 – 10 a prílohu z `report/final/*.md` s grafmi z `results/final/` | `Zadanie2_Finalna_odovzdavka.docx` (PDF z Wordu) | ~1 s |
| `python scripts/zloz_dokument.py` | vloží kapitolu 6 z `report/kap6.md` do Word dokumentu (pri opakovanom spustení ju nahradí); PDF sa uloží z Wordu | `Zadanie2_Odovzdavka3_Prve_vysledky.docx` | ~1 s |

Užitočné prepínače `run_baselines.py`: `--seedy 2 --rozpocet 200` (rýchla skúška),
`--iba-suhrn` (prepočíta súhrn a graf z existujúceho CSV), `--vystup DIR`.
`run_experiments.py`: `--metody greedy,nahodne,ivr,ga`, `--behy 20`, `--rozpocet 1000`,
`--instancie K01-ut0730,D01-ut0730` (výber inštancií), `--procesy 4` (paralelne),
`--iba-suhrn`, `--vystup DIR`. Ak `results/referencia.csv` ešte nie je, odchýlka sa
počíta od najlepšieho známeho riešenia; ak prípustný beh nájde f < f_opt, skript skončí
s chybou. Prepínače 4. fázy (bez nich sa skript správa ako v 3. fáze): `--penalizacia
pocet|miera`, `--mu`, `--alfa`, `--operatory v1|v2` (ILS a mGA), `--generator v1|v2`
(náhodné hľadanie), `--parametre config/parametre_final.json`, `--seedy 0-9`,
`--skupiny S,D`, `--nadpis`. Súhrn obsahuje aj Friedmanov test, Wilcoxon s Holmovou
korekciou a päť kritérií vhodnosti; podiel prípustných sa počíta iba na riešiteľných
inštanciách.
`make_instances.py` má `--seed`. Všetky skripty majú pevný seed, takže
opakované spustenie dá rovnaké výsledky (okrem nameraných časov behu).

### Overené príklady – `scripts/demo_examples.py`

Ohodnotí päť ručne zostavených kandidátov v utorok 24. 11. 2026 s odchodom o 7:30:
(a) priama trasa 93 Hlavná stanica → Jiráskova, (b) trasa s 1 prestupom
93 Hlavná stanica → Zochova, 31 Zochova → Lanfranconi, (c) iba pešo
Hodžovo nám. → Zochova, (d) neprípustná trasa (nástup 1,4 km od štartu, O1) a
(e) nedekódovateľná trasa (linka 93 v opačnom smere, O2). Pre každú vypíše itinerár
s názvami zastávok, časmi, linkami a metrami chôdze, potom f, g a porušenia. Na konci
vypíše tabuľku „vypočítané vs. z cestovného poriadku“, ktorej prázdne stĺpce sa
vypĺňajú ručne podľa dpb.sk / imhd.sk. Výstup uloží aj do `results/demo_examples.md`.
Prepínače: `--gtfs DIR`, `--vystup DIR`.

### Meranie – `scripts/bench_eval.py`

Zmeria čas načítania GTFS z CSV a z cache, priemerný čas jedného `Hodnotitel.ohodnot`
na 10 000 kandidátoch z `nahodny_kandidat` (striedavo na všetkých inštanciách),
podiel prípustných, neprípustných a nedekódovateľných kandidátov a početnosť
porušení. Pre operátory okolia zmeria podiel volaní, ktoré vrátia None, ich čas a
podiel dekódovateľných, prípustných a zlepšujúcich susedov a overí, že žiadny sused
neporušuje O2. Výsledky uloží do `results/bench.md`. Prepínače:
`--pocet 10000` (počet kandidátov), `--pocet-op 2000` (na koľkých sa skúšajú
operátory), `--seed 0`, `--vystup FILE`. Časy závisia od počítača; ostatné čísla sú
pri rovnakom seede rovnaké.

### Presná referencia – `scripts/run_referencia.py`

`mhd.referencia.optimum(cp, p, par)` vypočíta algoritmom po kolách (RAPTOR) presné
optimum f_opt pri tých istých pravidlách, aké používa dekóder. Vráti
`Referencia(f_opt, kandidat, prestupy, cas_s, info)`; `f_opt = inf`, ak prípustná trasa
neexistuje. Skript ju spustí pre všetky inštancie a pri každej overí, že
`Hodnotitel.ohodnot(kandidat)` dá presne f_opt a že greedy nie je lepší. Ak kontrola
zlyhá, skript skončí s chybou. Stĺpce `results/referencia.csv`: `instancia, skupina,
cas, f_opt, prestupy, kandidat` (JSON `[[linka, nástup, výstup], …]`), `cas_s,
iba_pesho, f_po_kolach` (JSON {počet jázd: najlepšie f}), `volani_najblizsi_odchod,
f_greedy, greedy_optimalny`. Súbor číta `run_experiments.py` pri výpočte odchýlky
od optima.

### Operátory okolia – `src/mhd/neighborhood.py`

```python
import random
from mhd.neighborhood import OPERATORY, nahodny_sused, susedia

rng = random.Random(0)
s = nahodny_sused(k, p, cp, par, rng)         # jeden sused alebo None
vzorka = susedia(k, p, cp, par, rng, limit=10)  # najviac 10 rôznych susedov
```

Operátory `zmen_nastup`, `zmen_vystup`, `posun_prestupu`, `vymen_linku`,
`pridaj_prestup`, `odober_prestup` majú tvar `op(k, p, cp, par, rng) -> Kandidat | None`.
Vrátený sused vždy spĺňa O2 a má najviac 4 úseky; pôvodný kandidát sa nemení.

**4. fáza – operátory v2, generátor v2 a pokuta podľa miery porušenia:**

```python
from mhd.neighborhood import OPERATORY_V2, susedia
from mhd.baselines.random_search import nahodny_kandidat_v2, PamatV2
from mhd.params import Parametre

par = Parametre(penalizacia="miera", mu=100.0)   # g = f + λ·V + μ·M; predvolene "pocet"
vzorka = susedia(k, p, cp, par, rng, limit=15, operatory=OPERATORY_V2)
k0 = nahodny_kandidat_v2(cp, p, par, rng, PamatV2(cp, p))
```

`OPERATORY_V2` obsahuje upravené pôvodné operátory a nové `oprav_o1`,
`pridaj_prvy_usek` a `nahrad_dva_prestupy`. Každý vráti iba dekódovateľného suseda
s nástupom do d_max od štartu a prestupmi do d_prestup (spoj overí rovnako ako dekóder,
bez `ohodnot`). `nahodny_sused` im ponúka iba operátory použiteľné na daného kandidáta.
Náhodné hľadanie: `METODY["nahodne"](…, generator="v2")`. Odporúčame volať operátory
s `CestovnyPoriadokPamat(cp)` (z `mhd.metody.zaklad`) – sú tak rýchlejšie.

### Stĺpce `results/baselines.csv`

`instancia, skupina (K/S/D), cas (ut0730/ut1300/so2200), metoda (greedy/nahodne),
seed, f, g, pripustny, prestupy, chodza_m, celkovy_cas_min, pocet_vyhodnoteni,
podiel_pripustnych_kandidatov, podiel_nedekodovatelnych, cas_behu_s`
a doplnkovo `porusenia, pocet_usekov, iba_pesho, podiel_nepripustnych_kandidatov,
porusenia_kandidatov` (napr. `O1:179;O3:689`) a `volani_najblizsi_odchod` (iba greedy).
Podiely kandidátov sa pri greedy nevypĺňajú (vyhodnotí iba 2 kandidátov).

## Použitie v kóde

```python
from mhd.gtfs import CestovnyPoriadok
from mhd.evaluate import Hodnotitel
from mhd.params import Parametre
from mhd.instances import nacitaj_instancie
from mhd.baselines.random_search import nahodne_hladanie, nahodny_kandidat
from mhd.baselines.greedy import greedy

cp = CestovnyPoriadok.nacitaj("data/gtfs")
par = Parametre()
hod = Hodnotitel(cp, par)
p = nacitaj_instancie("data/instances.json")[0]

r = nahodne_hladanie(hod, cp, p, par, rozpocet=1000, seed=0)
print(r.kandidat, r.hodnotenie.f, r.pripustny, r.pocet_pripustnych)
g, volani = greedy(hod, cp, p, par)
```

Každé vyhodnotenie kandidáta ide cez `Hodnotitel.ohodnot`, ktorý počíta volania
(`pocet_vyhodnoteni`), takže rozpočet metód je férovo porovnateľný.

Metódy 3. fázy majú spoločné rozhranie (`src/mhd/metody/`). Rozpočet za ne počíta
objekt `Rozpocet`, ktorý metódu po minutí rozpočtu zastaví:

```python
from mhd.metody import METODY            # 'greedy', 'nahodne', 'ivr', 'ga'
from mhd.referencia import optimum

v = METODY["ga"](hod, cp, p, par, rozpocet=1000, seed=3)
print(v.hodnotenie.f, v.pripustny, v.pocet_vyhodnoteni, v.vyhodnotenie_najlepsieho, v.info)
print(optimum(cp, p, par).f_opt)        # presné optimum (RAPTOR)
```

## Štruktúra repozitára

```
data/gtfs/               GTFS DPB (zafixovaná verzia)
data/instances.json      60 inštancií
src/mhd/
  params.py              Parametre modelu                      (A, kontrakt)
  model.py               dátové triedy Usek, Kandidat, ...      (A, kontrakt)
  geo.py, spatial.py     pešia vzdialenosť, index zastávok      (A)
  gtfs.py                CestovnyPoriadok – načítanie a indexy  (A)
  evaluate.py            Hodnotitel.ohodnot – dekóder, f, g     (A)
  instances.py           generovanie a načítanie inštancií      (B)
  baselines/
    random_search.py     nahodny_kandidat, nahodne_hladanie     (B)
    greedy.py            greedy                                 (B)
  neighborhood.py        operátory okolia                       (C)
  metody/                spoločné rozhranie (zaklad.py), IV-R (ivr.py) (A), GA (ga.py) (B),
                         ILS (ils.py), memetický GA (mga.py), pomocne.py (B, 4. fáza)
  referencia.py          presné optimum – RAPTOR                (C)
scripts/                 check_model, make_instances, run_baselines, demo_examples, bench_eval,
                         run_referencia, run_experiments, run_final, skuska_metod, zloz_dokument, ladenie
config/parametre_final.json  vyladené parametre ILS a mGA (scripts/ladenie.py)
tests/                   pytest; tests/data/toy_gtfs/ = malá testovacia sieť
results/                 výsledky behov
report/                  texty kapitol (kap6.md = kapitola 6 dokumentu)
Zadanie2_Odovzdavka3_Report.docx / .pdf          report odovzdávky 3 (2 – 3 strany)
Zadanie2_Odovzdavka3_Prve_vysledky.docx / .pdf   úplná dokumentácia (kap. 1 – 6)
```
