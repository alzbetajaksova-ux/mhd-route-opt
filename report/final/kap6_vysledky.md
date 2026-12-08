# 6 Výsledky

<!-- Píše C. Všetky čísla sú z results/final/summary.md a results/final/<časť>/
(scripts/run_final.py). Experiment: 18 240 behov, 75 min na 10 procesoch; v žiadnom behu
nie je f < f_opt. -->

Experiment podľa kap. 5 spúšťa jeden príkaz `python scripts/run_final.py --procesy 10`.
Má štyri časti a spolu 18 240 behov. Vo všetkých behoch platí f ≥ f_opt. Opakovaný beh
vzorky (3 inštancie, 6 metód, 2 seedy) dal rovnaké výsledky aj rovnakých kandidátov.

## 6.1 Hlavné porovnanie

Na 60 testovacích inštanciách bežal greedy raz a ostatné metódy 20-krát (seedy 0 – 19),
vždy s 1 000 vyhodnoteniami. Tab. X uvádza kvalitu podľa skupín: prípustné behy,
medián Δ, úspešnosť (podiel behov, ktoré našli optimum) a σ f cez seedy.

Tab. X: Hlavné porovnanie (results/final/summary.md, časť 1)

| metóda | prípustné K / S / D | medián Δ S / D | úspešnosť K / S / D | σ f na D [min] | medián času behu [s] |
|---|---|---|---|---|---|
| greedy | 100 / 100 / 67 % | 1,1 / 45,1 % | 89 / 46 / 22 % | – | 0,01 |
| náhodné (generátor v2) | 100 / 100 / 97 % | 0,0 / 0,0 % | 100 / 70 / 57 % | 4,0 | 0,66 |
| IV-R (verzia 3) | 100 / 100 / 69 % | 1,1 / 32,0 % | 89 / 46 / 24 % | 3,4 | 0,63 |
| GA (verzia 3) | 100 / 100 / 83 % | 1,1 / 21,2 % | 95 / 49 / 35 % | 7,9 | 0,62 |
| **ILS** | 100 / 100 / 93 % | 0,0 / 0,0 % | 100 / 75 / 74 % | 4,2 | 3,44 |
| **mGA** | 100 / 100 / 96 % | 0,0 / 0,0 % | **100 / 84 / 86 %** | **1,8** | 0,98 |

- **Krátke trasy (K)** sú ľahké pre všetky metódy. Greedy tu nájde optimum v 89 %
  inštancií a Friedmanov test medzi metódami nenašiel rozdiel (p = 0,13).
- **Stredné a dlhé trasy (S, D).** ILS a mGA tu majú medián Δ 0 % a nájdu optimum
  v 74 – 86 % behov. Greedy, IV-R a GA verzie 3 majú na D medián Δ 21 – 45 %.
- **Celkové poradie.** Friedmanov test potvrdil rozdiely na S (p = 3,1 · 10⁻⁷) aj na D
  (p = 6,5 · 10⁻¹¹). Najlepšie priemerné poradie má na S aj na D mGA (2,67 a 2,19),
  potom ILS (2,81 a 2,42) a náhodné hľadanie (3,15 a 2,78). Greedy a IV-R sú poslední
  (4,19 a 4,81, resp. 4,19 a 4,72).

![Obr: Odchýlka Δ prípustných behov od optima podľa metódy a skupiny; v nadpise panelu je podiel prípustných behov](../../results/final/odchylka_box.png)

Box ploty ukazujú, že ILS a mGA majú na S a D medián aj horný kvartil Δ takmer na nule.
Greedy, IV-R a GA majú na D horný kvartil 32 – 40 %.

**Párové porovnanie** (Wilcoxonov test mediánov Δ na inštanciu, Holmova korekcia cez
15 dvojíc metód v skupine):

- **ILS aj mGA proti greedy:** na S lepšie na 11 inštanciách a horšie na žiadnej
  (p_Holm = 0,04995). Na D lepšie na 13 a horšie na žiadnej (p_Holm = 0,022). Na ostatných
  13 inštanciách S je medián rovnaký, pričom na 11 z nich greedy nájde optimum a nedá sa
  zlepšiť. Pri 11 nenulových rozdieloch je test na hranici významnosti.
- **ILS aj mGA proti IV-R a GA verzie 3:** významne lepšie na S aj D, spolu 24 – 26
  inštancií v prospech nových metód a najviac 1 v neprospech.
- **Proti náhodnému hľadaniu s generátorom v2** rozdiel významný nie je:
  - mGA je lepší na S na 5 a na D na 8 inštanciách a horší na žiadnej, ale p_Holm je
    0,26 a 0,07. Cez všetkých 60 inštancií je mGA významne lepší (13 / 0, p_Holm = 0,0088),
  - ILS je na S lepší na 5 a horší na 3 inštanciách, na D 5 / 2 (p_Holm ≥ 0,93),
  - mGA a ILS sa medzi sebou významne nelíšia (spolu 6 / 2, p_Holm = 0,70).

![Obr: Konvergencia – medián Δ najlepšieho riešenia podľa počtu vyhodnotení](../../results/final/konvergencia.png)

Graf konvergencie ukazuje, že na D sa ILS a mGA dostanú na medián Δ 0 % po 200
vyhodnoteniach. Náhodné hľadanie sa tam dostane až po 1 000 vyhodnoteniach. GA verzie 3
skončí na 21 % a IV-R na 32 %. Medián poradia vyhodnotenia, ktoré na D našlo najlepšie
riešenie: ILS 36, mGA 88, náhodné hľadanie 230.

**Výpočtové náklady.** Pri rovnakom počte vyhodnotení je ILS najpomalší: medián 3,4 s
na beh, kým mGA 1,0 s a ostatné metódy 0,6 – 0,7 s. Operátory v2 totiž pred vyhodnotením
overujú spoje v cestovnom poriadku. Presná referencia potrebuje 0,30 s na inštanciu
(`results/final/referencia_summary.md`).

## 6.2 Kritériá vhodnosti

Tab. X: Kritériá vhodnosti stanovené pred experimentom (kap. 5)

| kritérium | ILS | mGA |
|---|---|---|
| 1. K a S: prípustné v ≥ 95 % behov | splnené (100 / 100 %) | splnené (100 / 100 %) |
| 2. medián Δ ≤ 5 % | splnené (0,0 %) | splnené (0,0 %) |
| 3. významne lepšia ako greedy aj náhodné hľadanie v S a D | **nesplnené** – proti greedy áno, proti náhodnému hľadaniu nie (p_Holm 0,93 – 0,98) | **nesplnené** – proti greedy áno, proti náhodnému hľadaniu nie (S 5 / 0, p_Holm = 0,26; D 8 / 0, p_Holm = 0,07) |
| 4. σ f na D < 19 min | splnené (4,2 min) | splnené (1,8 min) |
| 5. riešiteľné D: prípustné v ≥ 95 % behov | **nesplnené (93,1 %)** | splnené (96,1 %) |

mGA splnil štyri kritériá z piatich, ILS tri. Pre porovnanie: IV-R a GA verzie 3
nesplnili kritériá 3 ani 5. Prípustné behy na D mali 68,6 % a 83,3 %.

**Kde metódy nenašli prípustnú trasu** (na D, z 360 behov každej metódy):

- **ILS:** 25 behov, z toho 19 na D01-so2200 (O1) a 5 na D05-ut0730 (O6),
- **mGA:** 14 behov, všetky na D01-so2200,
- **náhodné hľadanie:** 10 behov, tiež na D01-so2200.

Na inštancii D01-so2200 (sobota 22:00) je optimum f_opt = 61,0 min s jedným prestupom
(električka a autobus). Neprípustné behy ILS skončia pri trase, ktorá končí 1,4 – 1,7 km
od cieľa (f = 139,7 min).

## 6.3 Ablácia: čo priniesli operátory v2 a pokuta podľa miery porušenia

ILS a mGA sme spustili so štyrmi kombináciami na 42 inštanciách S a D s 10 seedmi:

- operátory a generátor 3. fázy (v1) alebo nové (v2, kap. 4.3),
- pokuta podľa počtu porušení (pocet) alebo podľa ich miery (miera).

Plán uvádzal 35 inštancií. Skupiny S a D však majú spolu 42 inštancií, preto bežali
všetky.

Tab. X: Ablácia – prípustné behy a úspešnosť na D, medián Δ cez S a D
(results/final/summary.md, časť 2)

| metóda | v1 + pocet | v1 + miera | v2 + pocet | v2 + miera |
|---|---|---|---|---|
| ILS – prípustné na D | 77,2 % | 70,6 % | 94,4 % | 93,9 % |
| ILS – úspešnosť na D | 23 % | 23 % | 79 % | 78 % |
| ILS – medián Δ (S + D) | 13,6 % | 15,7 % | 0,0 % | 0,0 % |
| mGA – prípustné na D | 77,2 % | 80,0 % | 97,8 % | 95,6 % |
| mGA – úspešnosť na D | 27 % | 33 % | 90 % | 87 % |
| mGA – medián Δ (S + D) | 11,5 % | 8,5 % | 0,0 % | 0,0 % |
| nedekódovateľní kandidáti (ILS / mGA) | 32 / 34 % | 33 / 33 % | 0 / 0 % | 0 / 0 % |

![Obr: Ablácia – prípustné behy a úspešnosť pre kombinácie operátorov a pokuty](../../results/final/ablacia.png)

- **Operátory a generátor v2 sú hlavná oprava.** Plná verzia (v2 + miera) je proti
  verziám s v1 lepšia na 23 – 25 inštanciách a horšia na žiadnej (Wilcoxon,
  p_Holm ≤ 5,5 · 10⁻⁵). Prípustné behy na D stúpli zo 71 – 80 % na 94 – 98 % a
  nedekódovateľní kandidáti klesli z 32 – 34 % na 0 %.
- **Pokuta podľa miery porušenia významný prínos nemá.** Pri operátoroch v2 je
  „miera“ proti „počtu“ pri ILS lepšia na 4 a horšia na 3 inštanciách (p_Holm = 0,87).
  Pri mGA je lepšia na 1 a horšia na 3 inštanciách (p_Holm = 0,14). Pri operátoroch v1
  pomohla mGA (prípustné na D 77,2 → 80,0 %), ale ILS uškodila (77,2 → 70,6 %).

## 6.4 Citlivosť na rozpočet

Náhodné hľadanie, ILS a mGA bežali na inštanciách S a D s 250, 1 000 a 4 000
vyhodnoteniami (10 seedov).

![Obr: Citlivosť na rozpočet – úspešnosť (podiel behov s nájdeným optimom)](../../results/final/citlivost_rozpocet.png)

- **Poradie metód je pri každom rozpočte rovnaké:** mGA, ILS, náhodné hľadanie
  (Friedmanov test, priemerné poradie 1,58 / 2,11 / 2,31 pri 250; 1,86 / 2,04 / 2,11 pri
  4 000; p ≤ 0,029).
- **Rozdiel sa s rozpočtom zmenšuje.** Na D pri 250 vyhodnoteniach nájde mGA optimum
  v 67 % behov, ILS v 56 % a náhodné hľadanie v 36 %. Pri 4 000 vyhodnoteniach je to
  96 %, 83 % a 76 %.
- **mGA pri 4 000 vyhodnoteniach** nájde na D prípustnú trasu v 99,4 % behov.

## 6.5 Citlivosť na penalizáciu prestupu α

Greedy, ILS a mGA bežali na 60 inštanciách s α ∈ {0, 3, 5, 10} min (10 seedov).
Odchýlka Δ sa počíta voči referencii prepočítanej pre každé α.

Tab. X: Citlivosť na α – priemerný počet prestupov prípustných riešení (results/final/summary.md, časť 4)

| α [min] | optimum | greedy | ILS | mGA |
|---|---|---|---|---|
| 0 | 0,93 | 0,54 | 0,85 | 0,91 |
| 3 | 0,80 | 0,54 | 0,76 | 0,77 |
| 5 | 0,73 | 0,52 | 0,72 | 0,74 |
| 10 | 0,62 | 0,48 | 0,63 | 0,62 |

![Obr: Citlivosť na α – počet prestupov a úspešnosť](../../results/final/citlivost_alfa.png)

- **Prestupy.** S rastúcim α klesá v optime priemerný počet prestupov z 0,93 na 0,62.
  ILS a mGA tento pokles sledujú (0,85 → 0,63 a 0,91 → 0,62).
- **Čas cesty.** Optimum za menej prestupov platí dlhším časom cesty, v priemere
  z 38,9 na 40,2 min.
- **Greedy na α nereaguje** (0,48 – 0,54 prestupu), lebo úseky vyberá iba podľa odhadu
  príchodu. Pri α = 0 má preto medián Δ 7,8 %, pri α ≥ 5 už 0 %.
- **Kvalita ILS a mGA na α nezávisí:** prípustné behy 98,2 – 98,8 %, medián Δ 0 % pri
  každom α.
