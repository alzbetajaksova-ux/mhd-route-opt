# Prvé výsledky s navrhnutými metódami

<!-- Kapitola 6 dokumentu odovzdávky 3. Zložené z kap6_1_metody.md (A, B, C),
kap6_vysledky.md (B) a kap6_zhodnotenie.md (C), zjednodušené a skrátené.
Všetky čísla sú z results/. Do Wordu ju vloží scripts/zloz_dokument.py. -->

## Implementácia metód

Obe metódy z kapitoly 5.6 sú v priečinku `src/mhd/metody/`. Všetky štyri metódy
(greedy, náhodné hľadanie, IV-R a GA) majú rovnaké rozhranie. Vyhodnotenia počíta
spoločný objekt `Rozpocet` a po 1 000 vyhodnoteniach metódu zastaví. Do rozpočtu sa
ráta každé vyhodnotenie, aj pri tvorbe štartovacích kandidátov. Porovnanie je preto
férové.

**Iteratívne vylepšovanie s reštartmi (IV-R)** (`ivr.py`). Prvý beh začne z riešenia
greedy, ďalšie z náhodného kandidáta. V každom kroku metóda vytvorí 15 susedov cez
operátory okolia a presunie sa k najlepšiemu, ak nie je horší ako aktuálny kandidát.
Rovnako dobrého suseda prijme, aby prešla cez plošiny. Po 100 vyhodnoteniach bez
zlepšenia alebo pri prázdnom okolí začne znova. Reštart pri prázdnom okolí sme
pridali oproti návrhu, lebo trasa iba pešo nemá žiadneho suseda.

**Genetický algoritmus (GA)** (`ga.py`). Populácia má 40 jedincov: riešenie greedy
a náhodných kandidátov. Rodičov vyberá turnaj troch jedincov podľa g. Kríženie
(pravdepodobnosť 0,8) spojí začiatok rodiča 1 s koncom rodiča 2 v mieste, kde sa dá
prestúpiť pešo do 400 m. Potomka s viac ako 4 úsekmi skráti operátor `odober_prestup`.
Mutácia (0,25) je náhodný sused z operátorov okolia. Dvaja najlepší jedinci prejdú
do ďalšej generácie bez zmeny a duplicitného potomka nahradí nový náhodný jedinec.
Oproti návrhu sa nezmenená kópia rodiča znova nevyhodnocuje, lebo dekóder je
deterministický.

**Presné optimum.** Aby sme vedeli, ako ďaleko sú metódy od najlepšej trasy, počítame
pre každú inštanciu presné optimum f_opt algoritmom RAPTOR [3] (`src/mhd/referencia.py`).
Algoritmus prechádza sieť po kolách, kolo k znamená k jázd. Používa rovnaké pravidlá
ako dekóder: chôdzu, prestup s rezervou 60 s aj časový horizont 3 h. Inštancia D04
v sobotu o 22:00 nemá žiadnu prípustnú trasu. Na ostatných 59 inštanciách dekóder
ohodnotí nájdenú trasu presne na f_opt. Na testovacej sieti sa f_opt zhoduje
s úplným prehľadávaním všetkých kandidátov.

**Testy.** Na testovacej sieti nájdu IV-R aj GA presné optimum pre všetky dvojice
zastávok. Testy overujú aj to, že rozpočet sa nikdy neprekročí a rovnaký seed dá
rovnaký výsledok. Spolu prechádza 260 testov (`pytest`).

## Návrh experimentu

Porovnávame greedy, náhodné hľadanie, IV-R a GA na všetkých 60 inštanciách z kapitoly
5.2 (krátke K, stredné S a dlhé D trasy v troch časoch odchodu). Každá metóda má
rozpočet 1 000 vyhodnotení. Greedy je deterministický a beží raz. Ostatné metódy
bežia na každej inštancii 20-krát so seedmi 0 – 19, aby sme videli ich stabilitu.
Spolu je to 3 660 behov.

- **Kvalita:** podiel prípustných riešení a odchýlka od optima Δ = (f − f_opt) / f_opt
  v %. Neprípustný beh má Δ = ∞. Úspešnosť je podiel behov, ktoré našli optimum.
- **Náklady:** čas behu a poradie vyhodnotenia, ktoré našlo najlepšie riešenie.
- **Stabilita:** σ f, teda smerodajná odchýlka f cez 20 behov (priemer cez inštancie).
- **Porovnanie:** párový Wilcoxonov test na mediánoch Δ jednotlivých inštancií, p < 0,05.

Vopred sme určili, kedy považujeme metódu za vhodnú:

1. v skupinách K a S nájde prípustné riešenie aspoň v 95 % behov,
2. medián Δ je najviac 5 %,
3. je významne lepšia ako greedy aj náhodné hľadanie v skupinách S a D,
4. σ f na dlhých trasách je menšia ako 19 min (náhodné hľadanie v 2. fáze).

Experiment spustí príkaz `python scripts/run_experiments.py`. Žiadny beh nenašiel f
menšie ako f_opt. To potvrdzuje, že model aj referencia počítajú rovnako.

## Kvalita riešení

Tab: Kvalita riešení podľa skupín (greedy 1 beh, ostatné 20 behov na inštanciu)

| metóda | prípustné K / S / D | medián Δ K / S / D | úspešnosť K / S / D |
|---|---|---|---|
| greedy | 100 / 100 / 61 % | 0,0 / 1,1 / 57,0 % | 89 / 46 / 17 % |
| náhodné | 100 / 100 / 57 % | 0,0 / 49,7 / 99,8 % | 72 / 20 / 3 % |
| IV-R | 100 / 100 / 63 % | 0,0 / 1,1 / 33,2 % | 90 / 46 / 17 % |
| GA | 100 / 100 / 77 % | 0,0 / 0,6 / 24,9 % | 94 / 50 / 29 % |

- **Greedy je silná baseline.** Optimum nájde na 30 z 59 inštancií, ktoré majú
  prípustnú trasu. Na krátkych trasách je takmer vždy optimálny.
- **GA je najlepšia metóda.** Optimum nájde aspoň v jednom behu na 49 inštanciách,
  IV-R na 35. Na dlhých trasách má najviac prípustných riešení a najmenšiu odchýlku.
- **IV-R dáva takmer rovnaké výsledky ako greedy.** Lepší medián Δ má iba na
  1 inštancii.
- **Wilcoxonov test.** GA je na D významne lepší ako greedy aj IV-R: lepší na 8
  inštanciách, horší na žiadnej (p = 0,012). IV-R aj GA sú na S a D významne lepšie
  ako náhodné hľadanie (p ≤ 0,009). Na K a S sa GA, IV-R a greedy významne nelíšia.

![Obr: Odchýlka od optima Δ prípustných behov podľa metódy a skupiny](../results/odchylka_box.png)

## Výpočtové náklady a konvergencia

Jeden beh s 1 000 vyhodnoteniami trvá v mediáne 0,27 s pri náhodnom hľadaní, 0,38 s
pri GA a 0,42 s pri IV-R. Greedy potrebuje 0,007 s. Celý experiment trval asi 6 minút
na štyroch procesoch. Presné optimum trvá 0,39 s na inštanciu. Výpočtové náklady
preto nie sú problém.

Obr. 3 ukazuje, ako sa riešenie zlepšuje s počtom vyhodnotení. Na K a S nájdu IV-R
aj GA najlepšie riešenie hneď v prvom vyhodnotení, teda je to štart z greedy. Na D sa
IV-R ustáli po 20 vyhodnoteniach a zvyšok rozpočtu už nevyužije. GA sa na D zlepšuje
až po 100 vyhodnoteniach, potom však až do konca (medián Δ klesne z 57 % na 24,9 %).
Náhodné hľadanie potrebuje na D 500 vyhodnotení, kým nájde prípustné riešenie
aspoň v polovici behov.

![Obr: Medián odchýlky najlepšieho riešenia podľa počtu vyhodnotení](../results/konvergencia.png)

## Stabilita

Na dlhých trasách je σ f pri IV-R 2,7 min, pri GA 9,2 min a pri náhodnom hľadaní
17,0 min. Na K a S majú IV-R aj GA σ f najviac 3,1 min. IV-R kolíše málo, lebo
takmer vždy skončí pri riešení greedy. GA kolíše najviac na niekoľkých dlhých
trasách, napríklad na D04-ut1300 (σ f = 31,5 min). Na 6 inštanciách D nájde GA
prípustné riešenie iba v 20 – 90 % behov. IV-R na dvoch z nich nenájde prípustné
riešenie nikdy.

## Zhodnotenie vhodnosti metód

Tab: Splnenie kritérií vhodnosti stanovených vopred

| kritérium | IV-R | GA |
|---|---|---|
| 1. K a S prípustné v ≥ 95 % behov | splnené (100 %, 100 %) | splnené (100 %, 100 %) |
| 2. medián Δ ≤ 5 % | splnené (0,0 %) | splnené (0,0 %) |
| 3. významne lepšia ako greedy aj náhodné v S a D | nesplnené: oproti greedy ani S, ani D | nesplnené: oproti greedy iba D (p = 0,012), S nie |
| 4. σ f na D < 19 min | splnené (2,7 min) | splnené (9,2 min) |

Obe metódy splnili kritériá 1, 2 a 4, ale nie kritérium 3. Kritérium 2 sa splní
ľahko, lebo polovica inštancií je jednoduchá a greedy na nich nájde optimum hneď.
Rozdiely medzi metódami sa ukážu až na dlhých trasách.

- **GA je pre úlohu vhodný.** Na dlhých trasách je jasne lepší ako ostatné metódy.
  Na krátkych a stredných trasách však oproti greedy nepridá nič podstatné.
- **IV-R v tejto podobe vhodné nie je.** V 96 % behov pochádza najlepšie riešenie
  z prvého behu, teda z okolia riešenia greedy. Riešenie sa pritom zlepšiť dá:
  na S je greedy optimálny iba na 11 z 24 inštancií.

## Problémy, vylepšenia a plán

Tab: Zistené problémy, navrhované vylepšenia a ich overenie vo 4. fáze

| problém | dôkaz z experimentu | vylepšenie | ako ho overíme |
|---|---|---|---|
| IV-R uviazne pri riešení greedy | najlepšie riešenie z 1. behu v 96 % behov | namiesto reštartu z náhodného kandidáta zmeniť najlepšie riešenie 2 – 3 náhodnými krokmi (perturbácia) | Wilcoxon IV-R vs. greedy na S a D |
| susedia v IV-R porušujú O1 | 73 % kandidátov IV-R je neprípustných kvôli O1 | operátory zmeny nástupu a výstupu budú vyberať iba zastávky do 800 m | podiel O1 medzi kandidátmi |
| veľa nedekódovateľných kandidátov | náhodné hľadanie 67 %, GA 524 nových nedekódovateľných jedincov na beh | generátor overí spoj v časovom okne už pri tvorbe trasy | podiel nedekódovateľných |
| trasa iba pešo nemá susedov | IV-R na K: 58 prázdnych okolí na beh | nový operátor „pridaj prvý úsek“ | počet prázdnych okolí |
| operátory často zlyhajú | vrátia None v 45 % (IV-R) a 59 % (GA) volaní | voliť operátory podľa ich doterajšej úspešnosti | podiel None |
| GA rýchlo konverguje | najlepšie riešenie v 2,8. generácii z 21; iba 9 % potomkov je lepších ako rodičia | lokálne vylepšenie potomkov (memetický GA) | Δ a úspešnosť na D |
| dlhé trasy ďaleko od optima | GA na D: medián Δ 24,9 %, úspešnosť 29 %; 107 z 277 jeho riešení má 2 – 3 prestupy, optimum väčšinou 1 | operátor, ktorý nahradí dva prestupy jedným | úspešnosť na D |

Do 4. fázy patrí aj citlivosť výsledkov na penalizáciu prestupu α ∈ {0, 3, 5, 10} min,
ladenie parametrov IV-R a GA a grafické rozhranie s mapou. Každú zmenu overíme
rovnakým experimentom (60 inštancií, 20 behov, 1 000 vyhodnotení) a porovnáme
s výsledkami z tejto kapitoly.

## Rozhodnutie o metódach

- **GA ponecháme a vylepšíme.** Splnil 3 zo 4 kritérií a na dlhých trasách je
  najlepší. Doplníme lokálne vylepšenie potomkov a lepší generátor kandidátov.
- **IV-R upravíme.** Nesplnilo kritérium 3, lebo takmer vždy vráti riešenie greedy.
  Príčina je v reštartoch a v operátoroch, nie v rozpočte. Reštart preto nahradíme
  perturbáciou najlepšieho riešenia a doplníme operátory (riadky 1 – 4 v Tab. 7).
  Ak ani potom nebude na S a D lepšie ako greedy, nahradíme ho simulovaným žíhaním
  s tými istými operátormi. Simulované žíhanie prijíma aj horšie kroky, a preto sa
  ľahšie dostane z okolia riešenia greedy.
- **Poznámka k úlohe.** RAPTOR vypočíta presné optimum za 0,39 s, teda približne
  za čas jedného behu metaheuristiky. Pre túto úlohu s jedným kritériom preto
  metaheuristiky v praxi nie sú nutné. Používame ich na porovnanie metód podľa
  zadania a RAPTOR slúži ako meradlo ich kvality.
