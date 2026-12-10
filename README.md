# mhd-route-opt – optimalizácia cesty MHD v Bratislave

Školský projekt z predmetu Moderné prístupy v optimalizácii (TUKE), Zadanie 2, variant 1B.
Pre štart, cieľ, dátum a čas odchodu hľadáme trasu MHD (0 – 4 jazdy a chôdza) s najkratším
časom. Za každý prestup pripočítavame penalizáciu:

- **f** = čas cesty [min] + 5 · počet prestupov,
- **g** = f + pokuta za porušenie limitov (chôdza do 800 m, prestup do 400 m, najviac 3 prestupy,
  príchod do 3 hodín); neprípustnú trasu tak metóda ešte vie porovnávať,
- trasa, na ktorú v cestovnom poriadku nie je spoj, je nedekódovateľná (f = g = ∞).

Porovnávame šesť metód na rovnakých inštanciách a pri rovnakom rozpočte 1 000 vyhodnotení:
greedy, náhodné hľadanie, IV-R a GA (3. fáza), ILS a memetický GA (finálne riešenie). Presné
optimum každej inštancie počíta algoritmus RAPTOR; používame ho iba na meranie kvality.

## Kde nájdem čo

| chcem vidieť | kde |
|---|---|
| **krátka správa (2 strany)** | `dokumentacia/Zadanie2_Finalny_report.pdf` |
| **úplná dokumentácia (23 strán)** | `dokumentacia/Zadanie2_Finalna_odovzdavka.pdf` |
| **prehľad pre prezentáciu** (najjednoduchšia cesta) | priečinok `notebooky/`, pozri nižšie |
| poznámky k snímkam A, B, C | `prezentacia/` |
| kód modelu a metód | `src/mhd/` |
| všetky výsledky (CSV, tabuľky, grafy) | `results/` |
| testy | `tests/` |

### Notebooky (poradie na prezentáciu)

Všetky majú uložené výstupy, takže sa dajú čítať bez spúšťania.

| notebook | čo ukazuje |
|---|---|
| `notebooky/01_model_a_instancie.ipynb` | úloha, dekóder, f a g, jedna trasa krok za krokom, pokuta (počet a miera), presné optimum, sady inštancií a mapa |
| `notebooky/02_metody.ipynb` | všetkých šesť metód na jednej ťažkej trase, graf konvergencie, údaje z behu ILS a mGA |
| `notebooky/03_vysledky_vsetky_fazy.ipynb` | výsledky 2., 3. a 4. fázy: baseline, IV-R a GA, hlavné porovnanie, štatistické testy, kritériá, ablácia, citlivosť, ladenie, operátory pred a po |
| `notebooky/04_vylepsenie_v3.ipynb` | generátor v3 s orezávaním, výsledky na nových inštanciách, doplnok ku kritériu 3 |

### Vývoj podľa fáz

| fáza | čo sa urobilo | výsledky |
|---|---|---|
| 1. analýza | formulácia úlohy, model, návrh metód | – |
| 2. model a baseline | GTFS, dekóder, 60 inštancií, greedy a náhodné hľadanie | `results/faza2/` |
| 3. prvé výsledky | IV-R, GA, presná referencia RAPTOR, 20 behov (hodnotenie C) | `results/faza3/` |
| 4. finálne riešenie | riešiteľné inštancie, pokuta podľa miery, operátory a generátor v2, ILS a mGA, ladenie, ablácia, citlivosť; dodatočne generátor v3 a potvrdenie na nových inštanciách | `results/final/` |

## Štruktúra repozitára

```
README.md
notebooky/        4 notebooky s výsledkami a ukážkami (pozri vyššie)
dokumentacia/     správa (2 strany), úplná dokumentácia (23 strán), zdroje textov a šablóna
prezentacia/      poznámky k snímkam A, B, C
src/mhd/          kód
  model.py, params.py, geo.py, spatial.py, gtfs.py, evaluate.py   model, dekóder, f a g
  instances.py                                                    generovanie inštancií
  baselines/                                                      greedy, náhodné hľadanie, generátory v1 – v3
  neighborhood.py                                                 operátory okolia v1 a v2
  dosah.py                                                        dosiahnuteľnosť cieľa (generátor v3)
  referencia.py                                                   presné optimum (RAPTOR)
  metody/                                                         rozhranie a rozpočet, IV-R, GA, ILS, mGA
  vypis.py                                                        čitateľný výpis trasy
scripts/          príkazy (tabuľka nižšie)
tests/            testy, tests/data/toy_gtfs = malá testovacia sieť
data/             gtfs/ (cestovný poriadok), instances*.json (5 sád inštancií)
config/           parametre_final.json (vyladené parametre ILS a mGA)
results/          faza2/, faza3/, final/ (výsledky podľa fáz)
docs/interne/     plán 4. fázy (iba v gite, nie v zipe)
```

## Inštalácia

Python 3.11 alebo novší. Z koreňa repozitára:

```bash
python -m venv .venv
.venv\Scripts\activate            # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
```

Notebooky (voliteľné): `pip install -r requirements-notebooky.txt`, potom
`python -m ipykernel install --user --name mhd --display-name "mhd (.venv)"` a `jupyter notebook notebooky/`.

## Dáta

- `data/gtfs/` – zafixovaný GTFS Dopravného podniku Bratislava (feed 6. 11. 2026, platný od
  16. 11. 2026; 90 liniek, 1 375 zastávok, 35 932 spojov). Zdroj: otvorené dáta mesta Bratislava,
  <https://data.bratislava.sk/datasets/aba12fd2cbac4843bc7406151bc66106/about> (licencia CC BY 4.0).
  Netreba ho sťahovať; novšia verzia by dala iné čísla.
- `data/instances.json` – 60 testovacích inštancií, všetky riešiteľné (generuje `scripts/make_instances.py`).
- `data/instances_ladenie.json` – 12 ladiacich inštancií (na ladenie parametrov).
- `data/instances_ladenie_tazke.json` – 12 ťažkých dlhých inštancií (na ladenie generátora v3 a pokuty).
- `data/instances_potvrdenie.json` – 60 nových inštancií na potvrdenie v3, nepoužité pri návrhu.
- `data/instances_nepripustne.json` – D04-so2200, ktorá riešenie nemá; testy overujú, že ju metódy ohlásia a nespadnú.
- `data/cache/` – indexy GTFS vytvorené pri prvom načítaní (nie sú v gite).

## Príkazy

Spúšťajú sa z koreňa. Pri rovnakom seede dajú vždy rovnaké výsledky (líšia sa iba časy).

| príkaz | čo robí | výstup | čas |
|---|---|---|---|
| `pytest` | všetky testy | – | ~2 min |
| `python scripts/check_model.py` | načíta GTFS a ohodnotí jednu ručnú trasu | – | ~5 s |
| `python scripts/make_instances.py` | všetkých 5 sád inštancií; inštanciu prijme, iba ak RAPTOR nájde prípustnú trasu | `data/instances*.json` | ~4 min |
| `python scripts/run_referencia.py` | presné optimum (RAPTOR) pre inštancie; `--instancie`, `--alfa`, `--subor`, `--vystup` | `results/final/referencia*.csv` | ~30 s |
| `python scripts/run_baselines.py` | 2. fáza: greedy a náhodné hľadanie na 60 inštanciách | `results/faza2/` | ~2 min |
| `python scripts/demo_examples.py` | 2. fáza: 5 overených trás | `results/faza2/demo_examples.md` | ~1 s |
| `python scripts/bench_eval.py` | 2. fáza: čas `ohodnot`, podiel prípustných, operátory | `results/faza2/bench.md` | ~15 s |
| `python scripts/run_experiments.py` | základ experimentov: vybrané metódy a inštancie, seedy, štatistika a grafy | `results/final/experiment/` | podľa výberu |
| `python scripts/ladenie.py --metoda ils` (alebo `mga`) | ladenie parametrov na 12 ladiacich inštanciách | `results/final/ladenie/`, `config/parametre_final.json` | ILS ~20 min, mGA ~3 min |
| `python scripts/statistika_operatorov.py` | operátory a generátor pred a po | `results/final/operatory.md` | ~30 s |
| `python scripts/run_final.py --procesy 6` | **finálny experiment**: hlavné porovnanie, ablácia, citlivosť na rozpočet a α (18 240 behov) | `results/final/<časť>/`, `summary.md`, grafy | ~1 – 1,5 h |
| `python scripts/porovnanie_v3.py --procesy 6` | generátor v2 a v3 a pokuty na ťažkých ladiacich inštanciách | `results/final/v3/ladenie_tazke.*` | ~10 min |
| `python scripts/porovnaj_v2_v3.py --v2 … --v3 …` | porovnanie dvoch experimentov (v2 a v3): kvalita, Wilcoxon s Holmom, kritériá, doplnok | `results/final/v3/porovnanie_*.md` | ~2 s |
| `python scripts/zloz_dokument.py` | zloží úplnú dokumentáciu (Word) z `dokumentacia/zdroje/` | `dokumentacia/*.docx` | ~2 s |
| `python scripts/zloz_report.py` | zloží 2-stranový report (Word) | `dokumentacia/*.docx` | ~1 s |

PDF sa po zložení uloží z Wordu (Súbor → Uložiť ako → PDF).

**Rýchla kontrola (asi 5 minút):**

```bash
pytest
python scripts/check_model.py
python scripts/run_experiments.py --behy 2 --instancie K01-ut0730,S01-ut0730,D01-ut0730 --vystup results/skuska
```

**Od čistého klonu k všetkým výsledkom:** `make_instances.py` → `run_referencia.py --vystup results/final`
(a varianty pre ladiace sady a α, pozri hlavičku skriptu) → `ladenie.py` → `run_final.py` →
`porovnanie_v3.py` a beh v3 na potvrdzujúcej sade (príkazy v prílohe dokumentácie).

## Použitie v kóde

```python
from mhd.gtfs import CestovnyPoriadok
from mhd.evaluate import Hodnotitel
from mhd.params import Parametre
from mhd.instances import nacitaj_instancie
from mhd.metody import METODY               # greedy, nahodne, ivr, ga, ils, mga
from mhd.referencia import optimum
from mhd.vypis import trasa_text

cp = CestovnyPoriadok.nacitaj("data/gtfs")
par = Parametre(penalizacia="miera", mu=100.0)   # predvolene "pocet"; 4. fáza používa "miera"
p = nacitaj_instancie("data/instances.json")[0]

v = METODY["mga"](Hodnotitel(cp, par), cp, p, par, rozpocet=1000, seed=0, operatory="v3")
print(trasa_text(v.hodnotenie, cp))
print(v.pripustny, v.pocet_vyhodnoteni, v.vyhodnotenie_najlepsieho)
print(optimum(cp, p, par).f_opt)            # presné optimum (RAPTOR)
```

Každé vyhodnotenie kandidáta ide cez `Rozpocet`, ktorý metódu po 1 000 vyhodnoteniach zastaví,
takže porovnanie metód je férové. Operátory a generátor v2 a v3 overujú spoje dotazmi na
cestovný poriadok (nie vyhodnotením), preto uvádzame aj čas behu.

## Odovzdanie

Zip: `git archive --format=zip -o ../mhd-route-opt.zip HEAD`. `docs/` sa do zipu nedostane
(nastavené v `.gitattributes`). Správa na odovzdanie je `dokumentacia/Zadanie2_Finalny_report.pdf`,
úplná dokumentácia (príloha) `dokumentacia/Zadanie2_Finalna_odovzdavka.pdf`.
