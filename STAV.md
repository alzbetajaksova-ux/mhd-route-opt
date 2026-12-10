# Stav projektu

Aktualizuje každý člen pri svojom pull requeste.

# 4. fáza – finálne riešenie a obhajoba

Plán: `docs/interne/MPO Zadanie 2 – návrh 4. fázy (finálna odovzdávka a obhajoba).pdf`.
Poradie: A → B → C, každý stavia na `main`.

## Vylepšenie v3 (A, dodatočné) – generátor s orezávaním podľa dosiahnuteľnosti ✅ lokálne

Vetva `feat/generator-v3` (nezlúčená, čaká na dohodu tímu, či ide do finálnej správy).
Podrobný text: `report/final/v3_vylepsenie.md`; výsledky: `results/final/v3/`.

- **Kód:** `src/mhd/dosah.py` (dosiahnuteľnosť cieľa podľa počtu jázd, iba topológia),
  `PamatV3` a `nahodny_kandidat_v2` s orezávaním (`random_search.py`), nastavenie
  `operatory="v3"` pre ILS a mGA, `generator="v3"` pre náhodné hľadanie, `--operatory v3
  --generator v3` v `run_experiments.py`. v1 a v2 ostávajú bez zmeny (reprodukovateľné
  výsledky finálnej správy). Nová pokuta `penalizacia="miera_log"` (nepomohla).
- **Inštancie:** `data/instances_ladenie_tazke.json` (12), `data/instances_potvrdenie.json`
  (60, nové dvojice); referencie `results/final/referencia_{ladenie_tazke,potvrdenie}.csv`.
- **Výsledky** (potvrdzujúca sada, D, prípustné v2 → v3): ILS 92,2 → 100 %, mGA 99,4 → 100 %,
  náhodné 96,4 → 100 %. Kritérium 5 splnené pre ILS aj mGA na oboch sadách. Kritérium 3
  ostáva nesplnené (náhodné hľadanie s v3 je tiež silné; p_Holm 0,054 – 0,086).
- **Pozor:** v3 sme navrhovali so znalosťou zlyhaní na testovacej sade, preto ju v texte
  uvádzame ako diagnostiku a čestné číslo je z ťažkých ladiacich a potvrdzujúcej sady.
- **Treba rozhodnúť:** či sa v3 zapojí do finálnej správy (kap. 4.3, 6, 7, 9); potom
  prepísať kap. 6 – 7 (kritérium 5, nové čísla) a znova vytvoriť dokument.

## Osoba A – základ: inštancie, pokuta, operátory, generátor ✅ hotové

| úloha | stav | súbory |
|---|---|---|
| pokuta podľa miery porušenia | ✅ | `src/mhd/params.py`, `evaluate.py`, `model.py` (`Hodnotenie.miera_porusenia`); `tests/test_pokuta.py` |
| operátory v2 (iba dekódovateľní susedia) + `oprav_o1`, `pridaj_prvy_usek`, `nahrad_dva_prestupy` | ✅ | `src/mhd/neighborhood.py` (`OPERATORY_V2`); `tests/test_operatory_v2.py` |
| generátor v2 (iba dekódovateľné úseky, smeruje k cieľu) | ✅ | `src/mhd/baselines/random_search.py` (`nahodny_kandidat_v2`, `PamatV2`); `tests/test_generator_v2.py` |
| riešiteľné testovacie inštancie, 12 ladiacich, D04-so2200 do testov | ✅ | `scripts/make_instances.py`, `data/instances*.json`; `tests/test_instancie_v4.py` |
| referencia pre nové inštancie a α ∈ {0, 3, 5, 10} | ✅ | `scripts/run_referencia.py` (`--alfa`, `--subor`), `results/final/referencia*.csv` |
| štatistika operátorov pred / po | ✅ | `scripts/statistika_operatorov.py` → `results/final/operatory.md` |
| README (postup od čistého klonu), texty správy a snímky A | ✅ | `README.md`, `report/final/` |

**Pre B – ako to zapnúť:**

- **Inštancie:** testovacie `data/instances.json` (60, všetky riešiteľné; D04-so2200 →
  D07-so2200), ladiace `data/instances_ladenie.json` (12: `K01L-ut0730` … `D04L-so2200`;
  `skupina()` a `kod_casu()` fungujú aj pre ne), neriešiteľná `data/instances_nepripustne.json`.
- **Referencia:** `results/final/referencia.csv` (test), `referencia_ladenie.csv`,
  `referencia_alfa{0,3,5,10}.csv` – stĺpce ako v 3. fáze (`instancia`, `f_opt`, …).
  Pozor: `run_experiments.py` má predvolene `results/referencia.csv` z 3. fázy (bez D07) –
  pre 4. fázu treba `--referencia results/final/referencia.csv`.
- **Pokuta:** `Parametre(penalizacia="miera", mu=100.0)`; predvolene `"pocet"` (ako
  v 3. fáze, aby IV-R a GA verzie 3 dávali rovnaké výsledky). μ = 100 min znamená, že
  prekročenie limitu o 100 % (napr. chôdza 1 600 m pri d_max 800 m) stojí 100 min navyše.
  Prípustný kandidát má M = 0, takže f a poradie prípustných sa nemenia. μ sa dá ladiť.
- **Operátory:** `susedia(k, p, cp, par, rng, limit, operatory=OPERATORY_V2)` alebo
  `nahodny_sused(..., operatory=OPERATORY_V2)`; bez parametra v1. Volať s
  `CestovnyPoriadokPamat(cp)`. Náhodný sused v2 trvá ~0,7 ms (v1 ~0,06 ms), lebo overuje
  spoje v cestovnom poriadku. Rozpočet vyhodnotení to nemíňa (ako greedy) – v správe
  uvádzať aj čas behu.
- **Generátor:** `nahodny_kandidat_v2(cp, p, par, rng, PamatV2(cp, p))`; náhodné hľadanie
  `METODY["nahodne"](…, generator="v2")` (predvolene `"v1"`).
- **Pomocné funkcie:** `dekodovatelny(k, p, cp, par)`, `casy_usekov(...)`, `splna_v2(...)`
  v `neighborhood.py` – kontrola bez vyhodnotenia.
- `tests/test_instancie_v4.py` overí na D04-so2200 každú metódu z `METODY` – keď pridáte
  `ils` a `mga`, otestujú sa automaticky.

Kľúčové čísla (`results/final/operatory.md`, 1 800 kandidátov): volania operátorov bez
výsledku 75,4 % → 35,4 %, nedekódovateľní susedia 11,0 % → 0 %, sused bližšie
k prípustnosti 22,2 % → 37,0 %; generátor: dekódovateľní 33,4 % → 100 %, prípustní
7,1 % → 44,5 %. O1 medzi susedmi ostáva ~90 % (jeden krok zriedka posunie koniec trasy
pod 800 m od cieľa) – rieši to pokuta a štart, nie samotný operátor.

## Osoba B – ILS, memetický GA a ladenie ✅ hotové

| úloha | stav | súbory |
|---|---|---|
| ILS (kľúč `ils`): prijatie `lepsi` alebo `metropolis` (žíhanie, T0 → T0/100), perturbácia najlepšieho riešenia | ✅ | `src/mhd/metody/ils.py`; `ivr.py` bez zmeny („verzia 3“) |
| memetický GA (kľúč `mga`): lokálne vylepšenie potomkov, obnova polovice populácie po stagnácii | ✅ | `src/mhd/metody/mga.py`; `ga.py` bez zmeny |
| spoločné pomôcky (sady operátorov v1/v2, generátor, „rozbi a dostavaj“, štatistika operátorov) | ✅ | `src/mhd/metody/pomocne.py` |
| testy: optimum na testovacej sieti (72 dvojíc × po, so, po + miera), rozpočet, reprodukovateľnosť, oba režimy ILS, D04-so2200 | ✅ | `tests/test_ils.py` (62), `tests/test_mga.py` (51) |
| ladenie mriežkou na 12 ladiacich inštanciách × 5 seedov, poradie podľa mediánu Δ | ✅ | `scripts/ladenie.py` → `results/ladenie_{ils,mga}{.md,.csv,_behy.csv}` |
| vyladené parametre | ✅ | `config/parametre_final.json` |
| rozhodnutie ILS vs. žíhanie | ✅ | nižšie |
| kapitoly 4.1, 4.2, 5, 10 a snímky B | ✅ | `report/final/kap4_1_ils.md`, `kap4_2_mga.md`, `kap5_experiment.md`, `kap10_rozdelenie.md`, `snimky_B.md` |
| README: ladenie, nové riadky v „Prehľad pre hodnotenie“ | ✅ | `README.md` |
| `tests/test_metody_zaklad.py` (súbor A) | ✏️ | `test_register_metod` očakáva aj `ils` a `mga` |

**Rozhodnutie ILS vs. žíhanie (`results/ladenie_ils.md`):** finálna metóda je **ILS
s prijatím `lepsi`** (vzorka 15, stagnácia 10, sila 3). Pravidlo z plánu: žíhanie,
ak ILS `lepsi` nie je na ladiacich S a D lepší ako greedy. ILS `lepsi` je lepší na 6
z 8 inštancií a horší na žiadnej, priemer mediánov Δ 3,80 % vs. 48,71 %, Wilcoxon
p = 0,031. Žíhanie (najlepšie: vzorka 5, stagnácia 10, sila 3) má rovnaké priemerné
poradie (40,6) a na S a D rovnaký priemer mediánov Δ (3,80 %), takže nič nepridáva.
Pozor: proti náhodnému hľadaniu s generátorom v2 ILS na ladiacich inštanciách
nevyhral (0 lepších / 1 horšia, 3,80 vs. 2,98 %). mGA áno (2 / 0, 0,00 vs. 2,98 %).

**Odchýlky od plánu (zdôvodnené):**

- **ILS začína aj z generátora, nielen pri neprípustnom greedy.** Greedy často vráti
  prípustnú trasu iba pešo (D01L-so2200: 149 min pri optime 62 min). Každý jej sused
  s jedným úsekom porušuje O1 (g ≥ 450), takže z nej lokálne hľadanie ani perturbácia
  operátormi neuniknú. ILS preto vyhodnotí greedy a 20 kandidátov generátora v2 a začne
  z najlepšieho.
- **Perturbácia „rozbi a dostavaj“ namiesto 2 – 3 operátorov.** Odoberie posledných
  r úsekov (r náhodne z 1 … `sila`) a trasu dostavia logikou generátora v2. Pôvodná
  perturbácia operátormi je dostupná ako `perturbacia='operatory'`. Mutácia mGA
  (sada v2) používa ten istý krok.
- **Stagnácia ILS sa počíta od posledného zlepšenia v aktuálnom behu**, nie od
  globálne najlepšieho riešenia. Inak by po prvom dobrom riešení nasledovala
  perturbácia po každej vzorke.
- **Mriežka ILS je väčšia ako v pláne** (96 kombinácií: vzorka {5, 10, 15, 25},
  stagnácia {10, 20, 30, 50}, sila {2, 3, 4}, prijatie {lepsi, metropolis}). Pri
  rýchlej skúške bol ILS slabší ako náhodné hľadanie s generátorom v2, preto sme
  pridali menšiu vzorku a kratšiu stagnáciu.
- **μ sme neladili**, ostáva 100 min ako u A. Všetkých 96 kombinácií ILS aj 24
  kombinácií mGA nájde na ladiacich inštanciách D prípustné riešenie v 100 % behov,
  takže μ nemá čo zlepšiť.

**Pre C – ako to spustiť:** `METODY["ils"]` a `METODY["mga"]` s
`Parametre(penalizacia="miera", mu=100.0)` a nastaveniami z
`config/parametre_final.json` (`json.load(...)["ils"]`, `["mga"]`). Ablácia
operátorov: nastavenie `operatory="v1"` / `"v2"` (pri v1 sa použije generátor v1 a
perturbácia/mutácia operátormi). `scripts/skuska_metod.py --metody greedy,ils,mga`
prejde s „Kontrola kontraktu: OK“. `info` oboch metód obsahuje pôvod najlepšieho riešenia,
počet perturbácií/generácií, potomkov lepších ako rodičia a štatistiku operátorov.

## Osoba C – finálny experiment, výsledky a diskusia

Vetva `feat/experiment-v4` (stavia na `feat/metody-v4` od B).

| úloha | stav | súbory |
|---|---|---|
| rozšírený `run_experiments.py` (pokuta, μ, α, operátory, generátor, parametre metód, seedy, skupiny; Friedman, Wilcoxon + Holm, 5 kritérií, prípustné iba na riešiteľných) | ✅ | `scripts/run_experiments.py`; bez nových prepínačov rovnaké výsledky ako v 3. fáze (overené) |
| celý finálny experiment jedným príkazom | ✅ | `scripts/run_final.py` → `results/final/{hlavne,ablacia,rozpocet,alfa}/`, `results/final/summary.md`, 5 grafov |
| testy štatistiky a konfigurácie | ✅ | `tests/test_experiment_v4.py` (11); celý `pytest` 525 passed |
| beh: 18 240 behov, 75 min na 10 procesoch, žiadny f < f_opt; opakovaný beh vzorky (33 behov) zhodný | ✅ | `results/final/` |
| kapitola 6 Výsledky, kapitola 7 Diskusia | ✅ | `report/final/kap6_vysledky.md`, `kap7_diskusia.md` |
| čísla „po“ v kap. 8, 9, prílohe a snímkach A (`[C: …]`) | ✅ | `report/final/kap8_obmedzenia.md`, `kap9_spatna_vazba.md`, `priloha_navod.md`, `snimky_A.md` |
| README: `run_final.py`, riadky 4. odovzdávky v „Prehľad pre hodnotenie“ | ✅ | `README.md` |
| finálna správa (Word + PDF, 20 strán, kap. 1 – 10 + príloha) | ✅ | `scripts/zloz_dokument.py --final` → `Zadanie2_Finalna_odovzdavka.docx` / `.pdf`; kap. 5 (B): ablácia na 42, nie 35 inštanciách – opravené |
| prezentácia (12 snímok, poradie A → B → C → A) a podklady C | ✅ | deck v Claude (odkaz v tímovej skupine), `report/final/snimky_C.md` s odpoveďami na otázky z obhajoby |
| zip cez `git archive`, testy v rozbalenom zipe | ✅ | po zlúčení do `main` vytvoriť znova z `main` |
| kap. 9 (A): riadok „odovzdávka 2“ má stále „[doplniť pripomienky, ak nejaké boli]“ | ⏳ | A: doplniť alebo napísať „bez pripomienok“ |

**Hlavné výsledky (`results/final/summary.md`):**

- Na D: prípustné behy ILS 93,1 %, mGA 96,1 % (3. fáza IV-R 63 %, GA 77 %); úspešnosť
  (nájdené optimum) ILS 74 %, mGA 86 %, greedy 22 %, náhodné (generátor v2) 57 %.
- Friedman: najlepšie priemerné poradie mGA, potom ILS a náhodné; na S aj D p < 10⁻⁶.
- Wilcoxon + Holm: ILS aj mGA významne lepšie ako greedy na S (11 / 0, p_Holm = 0,04995)
  aj D (13 / 0, p_Holm = 0,022) a ako IV-R a GA verzie 3. **Proti náhodnému hľadaniu
  s generátorom v2 na S ani D nie** (mGA 5 / 0 a 8 / 0, p_Holm 0,26 a 0,07; spolu cez 60
  inštancií áno: 13 / 0, p_Holm = 0,0088).
- Kritériá: mGA 4 z 5 (nesplnené 3), ILS 3 z 5 (nesplnené 3 a 5 – 93,1 % na D). Neprípustné
  behy sú takmer všetky na D01-so2200.
- Ablácia: prínos je takmer celý z operátorov a generátora v2 (23 – 25 / 0 inštancií,
  p_Holm ≤ 5,5 · 10⁻⁵); pokuta „miera“ proti „pocet“ významne nepomohla (ILS 4 / 3,
  mGA 1 / 3). Text kap. 9 (A) je podľa toho upravený v stĺpci „výsledok“.

**Pre A a B:** ablácia beží na 42 inštanciách S a D (S 24 + D 18), nie na 35, ako uvádzal
plán; číslo v `report/final/kap5_experiment.md` som opravil (C).

# 3. fáza – prvé výsledky s navrhnutými metódami

## Odovzdávka 3 – kontrolný zoznam (stav k 30. 11. 2026)

| bod z plánu | stav | poznámka |
|---|---|---|
| `pytest` prejde (pôvodných 115 aj nové testy) | ✅ | 260 passed |
| `run_referencia.py` vytvorí `referencia.csv` pre 60 inštancií | ✅ | opakovaný beh dal rovnaké f_opt |
| `run_experiments.py` vytvorí výsledky, tabuľky a grafy; žiadny beh nemá f < f_opt | ✅ | opakovaný beh dal rovnaké výsledky vo všetkých 3 660 behoch (líšia sa iba časy) |
| kapitola 6: kvalita, náklady, stabilita, zhodnotenie, problémy, plán, rozhodnutie | ✅ | `report/kap6.md` – zlúčené a zjednodušené texty A, B, C |
| README: nové príkazy a riadky 3. odovzdávky v „Prehľad pre hodnotenie“ | ✅ | |
| dokument premenovaný na odovzdávku 3, PDF z Wordu | ✅ | `Zadanie2_Odovzdavka3_Prve_vysledky.docx` / `.pdf`, 10 strán; vytvára `scripts/zloz_dokument.py` |
| rozsah strán | ❓ | zadanie 3. fázy rozsah neuvádza; pri 2. odovzdávke platilo 4 – 6 strán – overiť v MS Teams |
| rozhodnutie o metódach (6.8) odsúhlasené celým tímom | ❓ | návrh C, treba potvrdiť |
| zip cez `git archive` a odovzdanie | ⏳ | po zlúčení do `main` |

## Osoba C – referencia a vyhodnotenie

| súbor | stav | poznámka |
|---|---|---|
| `src/mhd/referencia.py` | ✅ | `optimum(cp, p, par) -> Referencia(f_opt, kandidat, prestupy, cas_s, info)`; RAPTOR, 4 kolá |
| `tests/test_referencia.py` | ✅ | 25 testov; toy: zhoda s úplným prehľadávaním (72 dvojíc × 7 dní/časov + 4 iné parametre); reálne: 5 inštancií |
| `scripts/run_referencia.py`, `results/referencia.csv`, `referencia_summary.md` | ✅ | 60 inštancií, ~0,4 s na inštanciu |
| `report/kap6_1_metody.md` – odsek o referencii | ✅ | |
| `report/kap6_zhodnotenie.md` (6.6 – 6.8) | ✅ návrh | čísla overené voči výsledkom B vo feat/ga (zhoda vo všetkých 3 660 behoch); 6.8 musí odsúhlasiť tím |
| `README.md` | ✅ | príkaz `run_referencia.py`, riadky 3. odovzdávky v „Prehľad pre hodnotenie“ |
| kapitola 6 v dokumente (docx + PDF) | ✅ | zložila A (`report/kap6.md`, `scripts/zloz_dokument.py`) |

Dôležité pre A a B:

- `results/referencia.csv` má stĺpce `instancia` a `f_opt` (aj `inf`), ktoré číta
  `run_experiments.py`. D04-so2200 nemá žiadnu prípustnú trasu (`f_opt = inf`).
- Pri každej inštancii je overené, že `ohodnot(ref.kandidat).f == f_opt` a greedy nie je
  lepší. Plný experiment (feat/ga + referencia, `--procesy 6`, 188 s) prešiel kontrolou
  f ≥ f_opt bez chyby.
- Greedy je optimálny iba v 30 z 59 inštancií (K 16/18, S 11/24, D 3/17). Medián Δ greedy
  v D je 15 min.
- Referencia predpokladá, že sa spoje tej istej linky nepredbiehajú (FIFO). Kontrolou je,
  že žiadna metóda nenájde f < f_opt.

## Osoba A – spoločné rozhranie a IV-R ✅ hotové

| súbor | stav | poznámka |
|---|---|---|
| `src/mhd/metody/zaklad.py` | ✅ | kontrakt: `VysledokMetody`, `Rozpocet`, `RozpocetMinuty`; navyše `HodnotitelCezRozpocet`, `CestovnyPoriadokPamat` |
| `src/mhd/metody/baseline.py` | ✅ | adaptéry `greedy`, `nahodne` (pôvodné funkcie nezmenené) |
| `src/mhd/metody/__init__.py` | ✅ | `METODY = {'greedy', 'nahodne', 'ivr', 'ga'}` |
| `report/kap6.md`, `scripts/zloz_dokument.py`, dokument odovzdávky 3 | ✅ | kapitola 6 zlúčená z textov A, B, C a vložená do Wordu |
| `src/mhd/metody/ivr.py` | ✅ | IV-R, parametre `vzorka=15`, `stagnacia=100`, `max_pokusov_start=20` |
| `tests/test_metody_zaklad.py`, `tests/test_ivr.py` | ✅ | 85 testov; IV-R = úplné prehľadávanie na všetkých 216 prípadoch toy siete |
| `scripts/skuska_metod.py` | ✅ | rýchla kontrola na reálnych dátach (3 inštancie × 3 seedy, ~5 s) |
| `report/kap6_1_metody.md` | ✅ | odsek o rozhraní a IV-R; B a C doplnia GA a referenciu |

Dôležité pre B a C:

- Volanie: `METODY[m](hod, cp, p, par, rozpocet=1000, seed=s)`. Greedy použije iba
  2 vyhodnotenia a seed ignoruje. Ostatné metódy minú celý rozpočet.
- `historia` = [(poradie vyhodnotenia, najlepšie g)]: prvý záznam pri 1. vyhodnotení,
  potom pri každom ostrom zlepšení. Najlepšie g po n vyhodnoteniach je g posledného
  záznamu s poradím ≤ n.
- Pri rovnakom g ostáva skôr nájdený kandidát, rovnako ako v `nahodne_hladanie`.
  Adaptér `nahodne` dá preto presne rovnaký výsledok ako 2. fáza.
- **GA (B):** existujúci kód, ktorý volá `hodnotitel.ohodnot(k, p)` (napr. `greedy`),
  dostane `HodnotitelCezRozpocet(rozpocet)`, takže míňa ten istý rozpočet. Operátory
  okolia volaj s `CestovnyPoriadokPamat(cp)`. Odpovede sú rovnaké (výsledky IV-R
  s ním aj bez neho sú totožné), ale IV-R je s ním na reálnych dátach ~3× rýchlejšie
  a na toy sieti ~6×. Dotaz `zastavky_v_okoli` trvá ~0,25 ms a `zmen_nastup` sa pýta
  stále na okolie štartu.
- `info` IV-R (JSON): `restarty`, `kroky` (= `rovnake_kroky` + `zlepsujuce_kroky` +
  `nedekodovatelne_kroky`), `prazdne_okolia` a `restarty_stagnacia` (behy ukončené
  prázdnym okolím / stagnáciou), `volania_operatorov`, `none_z_operatorov`,
  `operatory` ({operátor: [volania, None]}), `nedekodovatelne_starty`,
  `starty_bez_dekodovatelneho`, `beh_najlepsieho` (0 = beh zo štartu greedy), `parametre`.

Predbežná kontrola (všetkých 60 inštancií × 3 seedy, rozpočet 1 000; **nie** výsledky
experimentu, tie robí B s 20 seedmi; časy závisia od vyťaženia počítača):

| skupina | prípustné greedy / náhodné / IV-R | IV-R lepšie ako greedy | IV-R vs. náhodné (lepšie / horšie) | medián času IV-R |
|---|---|---|---|---|
| K | 100 / 100 / 100 % | 0 z 54 behov | 16 / 2 | 0,67 s |
| S | 100 / 100 / 100 % | 0 z 72 | 35 / 2 | 0,18 s |
| D | 61 / 56 / 67 % | 14 z 54 | 40 / 11 | 0,18 s |

Pozorovania pre rozbor problémov (C):

- IV-R nie je nikdy horšie ako greedy (začína z neho), ale na K a S ho takmer
  nezlepší. Najlepšie riešenie pochádza z prvého behu (zo štartu greedy) v 172 zo
  180 behov. Ani 10-násobný rozpočet (10 000) nenašiel na K a S lepšie riešenie ako
  greedy. Greedy je tam teda pravdepodobne blízko optima, čo potvrdí referencia RAPTOR.
- Na D je IV-R citlivé na seed, napr. D01-ut0730: seed 1 dá f = 95,0 (prípustné),
  seed 2 neprípustné g = 372,9 a seed 0 ostane pri greedy (iba pešo, g = 488,6). Pri 1 000 vyhodnoteniach
  stihne iba ~8 reštartov.
- Pri K má IV-R v priemere 64 reštartov a 58 prázdnych okolí. Greedy tam často vráti
  trasu iba pešo, ktorá nemá susedov.
- Štart z `nahodny_kandidat` je často nedekódovateľný (15 – 24 pokusov na beh).
- Operátory vracajú None v 40 – 53 % volaní: `odober_prestup` v 91 %,
  `pridaj_prestup` v 62 %, `vymen_linku` v 60 %.

## Osoba B – GA a experiment

| súbor | stav | poznámka |
|---|---|---|
| `src/mhd/metody/ga.py` | ✅ | GA: populácia 40, turnaj 3, kríženie v prestupnom bode 0,8, mutácia 0,25, elita 2 |
| `tests/test_ga.py` | ✅ | 35 testov; GA = úplné prehľadávanie na 144 prípadoch toy siete (po + so) |
| `tests/test_metody_zaklad.py` | ✏️ | `test_ga_je_zatial_hlavicka` nahradený `test_ga_je_v_registri` (GA už nie je hlavička) |
| `report/kap6_1_metody.md` | ✅ | odsek o GA |
| `scripts/run_experiments.py` | ✅ | CSV, konvergencia, súhrn (Wilcoxon, kritériá), grafy; `--procesy` na paralelný beh; bez referencie počíta Δ od najlepšieho známeho riešenia |
| `results/experimenty*.csv`, `konvergencia.*`, `odchylka_box.png` | ✅ | plný beh (20 behov, 352 s s `--procesy 4`); f_opt z `results/referencia.csv` (C) doplnené cez `--iba-suhrn`, kontrola f ≥ f_opt prešla |
| `requirements.txt`, `README.md` | ✅ | `scipy`; príkaz a prepínače `run_experiments.py` |
| `report/kap6_vysledky.md` | ✅ | 6.2 – 6.5 hotové (čísla z `results/experimenty_summary.md`) |

Výsledky experimentu (Δ od presného optima f_opt) – pre C do 6.6 – 6.8:

- Prípustné na D: greedy 61 %, náhodné 57 %, IV-R 63 %, GA 77 %; na K a S všetky 100 %.
- Medián Δ na D: greedy 57,0 %, náhodné 99,8 %, IV-R 33,2 %, GA 24,9 %. Úspešnosť spolu:
  greedy 50 %, náhodné 31 %, IV-R 50 %, GA 57 %.
- Wilcoxon: GA lepšia ako IV-R aj greedy na D (8 / 0, p = 0,012) a spolu (10 / 0, p = 0,005);
  ako náhodné na S a D (14 / 0). Na K a S sa GA, IV-R a greedy významne nelíšia.
- Kritériá 1, 2, 4 spĺňa GA aj IV-R; kritérium 3 nesplní ani jedna (na S nie je lepšia ako
  greedy – greedy je optimálny na 30 zo 60 inštancií).
- σ f na D: IV-R 2,7 min, GA 9,2 min, náhodné 17,0 min.
- D04-so2200 nemá prípustnú trasu (f_opt = ∞), vynechaná z Δ.

Dôležité pre A a C:

- `info` GA (JSON): `generacie`, `generacia_najlepsieho` (0 = počiatočná populácia),
  `krizenia_s_bodom`, `krizenia_bez_bodu`, `opravene`, `opravy_neuspesne`, `mutacie`,
  `mutacie_bez_suseda`, `volania_operatorov`, `none_z_operatorov`,
  `potomkovia_vyhodnoteni`, `potomkovia_lepsi_ako_rodicia`, `kopie_bez_vyhodnotenia`,
  `nahradene_duplicity`, `nedekodovatelne_nove`, `imigranti`, `parametre`.
- Nezmenená kópia rodiča sa nevyhodnocuje (prevezme jeho hodnotenie) – rozpočet ide
  iba na nové genotypy.

Predbežná kontrola (60 inštancií × 3 seedy, rozpočet 1 000; **nie** výsledky experimentu):

| skupina | prípustné GA / IV-R | GA vs. greedy (lepšie / horšie) | GA vs. náhodné | GA vs. IV-R | medián času GA |
|---|---|---|---|---|---|
| K | 54 / 54 z 54 | 2 / 0 | 17 / 1 | 2 / 0 | 0,26 s |
| S | 72 / 72 z 72 | 11 / 0 | 39 / 2 | 11 / 0 | 0,25 s |
| D | 43 / 36 z 54 | 25 / 0 | 47 / 3 | 23 / 1 | 0,25 s |

Pozorovania pre rozbor problémov (C), priemer na beh:

- ~21 generácií; najlepšie riešenie sa nájde v priemere v 2,5. generácii.
- 311 nahradených duplicít – populácia rýchlo konverguje. Noví jedinci z
  `nahodny_kandidat` sú často nedekódovateľní: 524 nedekódovateľných pokusov na beh,
  teda polovica rozpočtu ide na kandidátov s g = inf.
- Kríženie nájde prestupný bod v 40 % prípadov (268 s bodom / 394 bez bodu); 15
  potomkov treba opraviť a 16 sa opraviť nedá.
- Z 248 vyhodnotených potomkov je 23 lepších ako oba rodičia (9 %); 266 potomkov sú
  kópie rodičov.
- Operátory pri mutácii vracajú None v 58 % volaní.

# 2. fáza

## Osoba A – model ✅ hotové

| súbor | stav | poznámka |
|---|---|---|
| `src/mhd/params.py`, `src/mhd/model.py` | ✅ | kontrakt – meniť iba po dohode v tíme |
| `src/mhd/gtfs.py` | ✅ | `CestovnyPoriadok`, cache indexov v `data/cache/` |
| `src/mhd/evaluate.py` | ✅ | `Hodnotitel.ohodnot` |
| `src/mhd/geo.py` | ✅ | **prevzala A od B** (dohoda v skupine) – B ho už nerobí |
| `src/mhd/spatial.py` | ✅ | **prevzala A od B** – `PriestorovyIndex` (BallTree, scikit-learn) |
| `tests/data/toy_gtfs/` | ✅ | očakávané výsledky v `README.md` |
| `tests/test_kontrakt.py`, `test_gtfs.py`, `test_geo.py`, `test_evaluate.py` | ✅ | `pytest` prechádza |
| `scripts/check_model.py` | ✅ | 90 liniek / 1 375 zastávok / 35 932 spojov |
| `report/kap2_model.md` | ✅ | text kapitoly 2 pre C |

Namerané (notebook, Python 3.15): načítanie GTFS z CSV ~4 s, z cache 0,3 s;
jedno vyhodnotenie kandidáta ~12 µs; `zastavky_v_okoli(bod, 800 m)` ~140 µs.

Dôležité pre B a C:

- GTFS v `data/gtfs/` platí **od 16. 11. 2026** do 31. 12. 2027 (feed 6. 11. 2026) –
  dátumy inštancií voľte od 16. 11. 2026. Počet spojov je 35 932 (nie 36 354 ako
  v analýze z 1. fázy).
- Pešia vzdialenosť = haversine (R = 6 371 000 m) · 1,3; čas chôdze zaokrúhlený nahor.
- Nedekódovateľný kandidát má `f = g = inf` a v `porusenia` `'O2'` (linka v ten deň
  nespojí zastávky v tomto smere, vrátane O4) alebo `'O3'` (spoj nie je v časovom okne).
- Užitočné aj mimo kontraktu: `cp.aktivne_sluzby(datum)`, `cp.pocty()`, `cp.je_zastavka(stop_id)`.
- Kandidát s neznámou linkou alebo zastávkou nespadne – vráti sa nedekódovateľný (`O2`).

## Osoba B – inštancie a baseline ✅ hotové

| súbor | stav | poznámka |
|---|---|---|
| `src/mhd/instances.py`, `scripts/make_instances.py`, `data/instances.json` | ✅ | 60 inštancií, seed 42; `nacitaj_instancie(cesta)` |
| `src/mhd/baselines/random_search.py`, `greedy.py` | ✅ | `nahodny_kandidat`, `nahodne_hladanie`, `greedy` |
| `tests/test_instances.py`, `tests/test_baselines.py` | ✅ | `pytest` prechádza (64 testov) |
| `scripts/run_baselines.py`, `results/baselines.csv`, `baselines_summary.md`, `baselines_box.png` | ✅ | 600 120 vyhodnotení, ~2 min |
| `README.md` | ✅ | vrátane sekcií C (`demo_examples.py`, `bench_eval.py`) |
| `report/kap3_instancie.md`, `kap5_baseline.md`, `kap5_5_vysledky_baseline.md` | ✅ | texty pre C (`kap5_5_…` sa v 2. fáze volal `kap6_vysledky.md`; názov sa uvoľnil pre 3. fázu) |

Dôležité pre C:

- `nahodny_kandidat(cp, p, par, rng, pamat=None)` – vždy spĺňa O2, ≤ 4 úseky;
  pri opakovaných volaniach na tej istej požiadavke podaj `Pamat(cp, p)` (zrýchlenie).
- `nahodne_hladanie` vracia `VysledokHladania` s počtami prípustných /
  neprípustných / nedekódovateľných kandidátov a `porusenia` (Counter).
- `greedy(hod, cp, p, par)` vracia `(VysledokHladania, počet volaní najblizsi_odchod)`.
- Na reálnych dátach je ~67 % náhodných kandidátov nedekódovateľných (O3) –
  hlavne nočné a zriedkavé linky, ktoré v daný deň premávajú, ale nie v časovom okne.
- Skripty volajú `sys.stdout.reconfigure(encoding="utf-8")` – inak vo Windows
  konzole pri presmerovaní výstupu padá výpis s diakritikou.

## Osoba C – overenie a správa

| súbor | stav | poznámka |
|---|---|---|
| `src/mhd/neighborhood.py`, `tests/test_neighborhood.py` | ✅ | 6 operátorov + `nahodny_sused`, `susedia`; 51 testov |
| `scripts/demo_examples.py`, `results/demo_examples.md` | ✅ | 5 trás, ručne overené na imhd.sk (zhoda na minútu) |
| `scripts/bench_eval.py`, `results/bench.md` | ✅ | `ohodnot` ~36 µs, prípustných 7,2 %, najčastejšie O3 |
| `report/kap4_overenie.md`, `report/kap7_metody.md` | ✅ | |
| `report/sprava.md` | ✅ | zložená správa (8 kapitol) |
| `README.md` – sekcie o skriptoch C | ✅ | |
| finálny dokument | ✅ | `Zadanie2_Odovzdavka2_Analyza_a_baseline.docx` / `.pdf` (analýza + kap. 5) |
