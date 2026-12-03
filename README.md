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

## Prehľad pre hodnotenie (odovzdávky 2 a 3)

**Obsah odovzdávky 3:** report `Zadanie2_Odovzdavka3_Report.pdf` (3 strany: použité
metódy, tabuľka výsledkov, diskusia; zdroj `report/report3.md`, zloží ho
`python scripts/zloz_report.py`) a tento repozitár ako zip (kód, dáta, výsledky).
Úplná dokumentácia je v repozitári v súbore `Zadanie2_Odovzdavka3_Prve_vysledky.pdf`; obsahuje opravenú analýzu
(kap. 1 – 4), implementáciu modelu a baseline (kap. 5) a novú kapitolu 6 Prvé výsledky
s navrhnutými metódami. Dokument 2. odovzdávky je v histórii gitu. Interné podklady
tímu (`docs/interne/`) sa do odovzdávacieho zipu nedostanú (`git archive` ich vynechá).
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

**Rýchla kontrola (asi 5 minút):** po inštalácii (nižšie) spustite

```bash
pytest                              # 260 passed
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
- `data/cache/` – indexy GTFS (pickle) vytvorené pri prvom načítaní; nie sú v gite.
- `data/instances.json` – 60 inštancií (generuje `scripts/make_instances.py`).

## Príkazy (v tomto poradí, z koreňa repozitára)

| príkaz | čo robí | vytvorí | trvanie |
|---|---|---|---|
| `pytest` | unit testy na malej testovacej sieti `tests/data/toy_gtfs/` | – | ~1 s |
| `python scripts/check_model.py` | načíta GTFS, ohodnotí jednu ručnú trasu, zmeria vyhodnotenie | `data/cache/*.pkl` | ~5 s prvýkrát |
| `python scripts/make_instances.py` | 60 inštancií (seed 42) | `data/instances.json` | ~5 s |
| `python scripts/run_referencia.py` | presné optimum (RAPTOR) pre všetky inštancie; overí, že dekóder ohodnotí optimálnu trasu presne na f_opt | `results/referencia.csv`, `results/referencia_summary.md` | ~30 s |
| `python scripts/run_baselines.py` | greedy + náhodné hľadanie (seedy 0–9, rozpočet 1 000) na všetkých inštanciách | `results/baselines.csv`, `results/baselines_summary.md`, `results/baselines_box.png` | ~2–3 min |
| `python scripts/demo_examples.py` | 5 overených trás na reálnych dátach (ut 24. 11. 2026, 7:30) | `results/demo_examples.md` | ~1 s |
| `python scripts/bench_eval.py` | meranie: načítanie GTFS, čas `ohodnot` na 10 000 náhodných kandidátoch, podiel prípustných, operátory okolia | `results/bench.md` | ~15 s |
| `python scripts/run_experiments.py` | experiment 3. fázy: greedy, náhodné, IV-R a GA na 60 inštanciách, náhodné metódy 20 behov, rozpočet 1 000; odchýlka od optima z `results/referencia.csv` | `results/experimenty.csv`, `results/konvergencia.csv`, `results/experimenty_summary.md`, `results/konvergencia.png`, `results/odchylka_box.png` | ~15 min (s `--procesy 4` ~6 – 8 min) |
| `python scripts/skuska_metod.py` | rýchla kontrola metód cez spoločné rozhranie (3 inštancie × 3 seedy) a kontraktu (rozpočet, história, zhoda adaptéra s náhodným hľadaním) | – (iba výpis) | ~5 s |
| `python scripts/zloz_dokument.py` | vloží kapitolu 6 z `report/kap6.md` do Word dokumentu (pri opakovanom spustení ju nahradí); PDF sa uloží z Wordu | `Zadanie2_Odovzdavka3_Prve_vysledky.docx` | ~1 s |

Užitočné prepínače `run_baselines.py`: `--seedy 2 --rozpocet 200` (rýchla skúška),
`--iba-suhrn` (prepočíta súhrn a graf z existujúceho CSV), `--vystup DIR`.
`run_experiments.py`: `--metody greedy,nahodne,ivr,ga`, `--behy 20`, `--rozpocet 1000`,
`--instancie K01-ut0730,D01-ut0730` (výber inštancií), `--procesy 4` (paralelne),
`--iba-suhrn`, `--vystup DIR`. Ak `results/referencia.csv` ešte nie je, odchýlka sa
počíta od najlepšieho známeho riešenia; ak prípustný beh nájde f < f_opt, skript skončí
s chybou.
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
  metody/                spoločné rozhranie (zaklad.py), IV-R (ivr.py) (A), GA (ga.py) (B)
  referencia.py          presné optimum – RAPTOR                (C)
scripts/                 check_model, make_instances, run_baselines, demo_examples, bench_eval,
                         run_referencia, run_experiments, skuska_metod, zloz_dokument
tests/                   pytest; tests/data/toy_gtfs/ = malá testovacia sieť
results/                 výsledky behov
report/                  texty kapitol (kap6.md = kapitola 6 dokumentu)
Zadanie2_Odovzdavka3_Report.docx / .pdf          report odovzdávky 3 (2 – 3 strany)
Zadanie2_Odovzdavka3_Prve_vysledky.docx / .pdf   úplná dokumentácia (kap. 1 – 6)
```
