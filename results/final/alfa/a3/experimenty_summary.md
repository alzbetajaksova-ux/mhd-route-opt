# Citlivosť na α = 3 min

60 inštancií, metódy greedy, ILS, mGA; greedy 1 beh, ostatné 10 behov (seedy 0 – 9) s rozpočtom 1000 vyhodnotení. Pokuta v g: miera; α = 3 min. Vygenerované skriptom `scripts/run_experiments.py`.

Odchýlka Δ = (f − f_ref) / f_ref · 100 %, kde f_ref je presné optimum f_opt z referencie (RAPTOR, súbor `--referencia`). Neprípustný beh má Δ = ∞ (počíta sa do mediánu aj IQR). Úspech = prípustný beh s f − f_ref ≤ 0,01 min. σ f = priemer cez inštancie zo smerodajnej odchýlky f prípustných behov cez seedy. Podiel prípustných behov sa počíta iba na riešiteľných inštanciách (konečné f_ref).

## Kvalita, náklady a stabilita podľa metódy a skupiny

| metóda | skupina | behov | prípustné | medián Δ | IQR Δ [%] | úspešnosť | σ f [min] | medián času [s] | medián vyhodnotenia s najlepším |
|---|---|---|---|---|---|---|---|---|---|
| greedy | K | 18 | 100 % | 0,0 % | 0,0 – 0,0 | 83 % | – | 0,029 | 1 |
| greedy | S | 24 | 100 % | 7,6 % | 0,0 – 25,2 | 46 % | – | 0,010 | 1 |
| greedy | D | 18 | 67 % | 44,2 % | 12,1 – ∞ | 22 % | – | 0,010 | 1 |
| greedy | spolu | 60 | 90 % | 2,3 % | 0,0 – 31,8 | 50 % | – | 0,010 | 1 |
| ILS | K | 180 | 100 % | 0,0 % | 0,0 – 0,0 | 100 % | 0,0 | 2,905 | 1 |
| ILS | S | 240 | 100 % | 0,0 % | 0,0 – 4,0 | 75 % | 2,8 | 3,120 | 2 |
| ILS | D | 180 | 94 % | 0,0 % | 0,0 – 2,7 | 72 % | 3,3 | 3,942 | 38 |
| ILS | spolu | 600 | 98 % | 0,0 % | 0,0 – 0,0 | 81 % | 2,1 | 3,312 | 2 |
| mGA | K | 180 | 100 % | 0,0 % | 0,0 – 0,0 | 100 % | 0,0 | 0,803 | 1 |
| mGA | S | 240 | 100 % | 0,0 % | 0,0 – 0,0 | 84 % | 0,8 | 0,939 | 2 |
| mGA | D | 180 | 96 % | 0,0 % | 0,0 – 0,0 | 83 % | 1,7 | 1,019 | 95 |
| mGA | spolu | 600 | 99 % | 0,0 % | 0,0 – 0,0 | 88 % | 0,9 | 0,932 | 2 |

## Podľa času odchodu

| metóda | skupina | čas | prípustné | medián Δ | úspešnosť | σ f [min] |
|---|---|---|---|---|---|---|
| greedy | K | ut0730 | 100 % | 0,0 % | 67 % | – |
| greedy | K | ut1300 | 100 % | 0,0 % | 83 % | – |
| greedy | K | so2200 | 100 % | 0,0 % | 100 % | – |
| greedy | S | ut0730 | 100 % | 12,3 % | 38 % | – |
| greedy | S | ut1300 | 100 % | 3,8 % | 50 % | – |
| greedy | S | so2200 | 100 % | 8,4 % | 50 % | – |
| greedy | D | ut0730 | 50 % | ∞ | 17 % | – |
| greedy | D | ut1300 | 67 % | 77,2 % | 17 % | – |
| greedy | D | so2200 | 83 % | 19,9 % | 33 % | – |
| ILS | K | ut0730 | 100 % | 0,0 % | 100 % | 0,0 |
| ILS | K | ut1300 | 100 % | 0,0 % | 100 % | 0,0 |
| ILS | K | so2200 | 100 % | 0,0 % | 100 % | 0,0 |
| ILS | S | ut0730 | 100 % | 0,0 % | 65 % | 4,0 |
| ILS | S | ut1300 | 100 % | 0,0 % | 80 % | 3,5 |
| ILS | S | so2200 | 100 % | 0,0 % | 79 % | 1,0 |
| ILS | D | ut0730 | 98 % | 0,0 % | 73 % | 2,7 |
| ILS | D | ut1300 | 100 % | 0,0 % | 63 % | 5,7 |
| ILS | D | so2200 | 83 % | 0,0 % | 78 % | 1,2 |
| mGA | K | ut0730 | 100 % | 0,0 % | 100 % | 0,0 |
| mGA | K | ut1300 | 100 % | 0,0 % | 100 % | 0,0 |
| mGA | K | so2200 | 100 % | 0,0 % | 100 % | 0,0 |
| mGA | S | ut0730 | 100 % | 0,0 % | 80 % | 0,5 |
| mGA | S | ut1300 | 100 % | 0,0 % | 88 % | 0,0 |
| mGA | S | so2200 | 100 % | 0,0 % | 84 % | 2,1 |
| mGA | D | ut0730 | 100 % | 0,0 % | 93 % | 0,7 |
| mGA | D | ut1300 | 100 % | 0,0 % | 80 % | 0,2 |
| mGA | D | so2200 | 87 % | 0,0 % | 77 % | 4,3 |

## Friedmanov test

Mediány Δ [%] na inštanciu cez všetky metódy; menšie priemerné poradie = lepšia metóda (1 = najlepšia).

| skupina | inštancií | χ² | p | poradie greedy | poradie ILS | poradie mGA |
|---|---|---|---|---|---|---|
| K | 18 | 6,0 | 0,04979 | 2,17 | 1,92 | 1,92 |
| S | 24 | 20,8 | 3e-05 | 2,50 | 1,83 | 1,67 |
| D | 18 | 24,9 | 3,9e-06 | 2,72 | 1,69 | 1,58 |
| spolu | 60 | 51,4 | 7,1e-12 | 2,47 | 1,82 | 1,72 |

## Wilcoxonov párový test s Holmovou korekciou

Medián Δ [%] cez behy pre každú inštanciu, párovo medzi metódami. „lepšia / horšia“ = počet inštancií, kde má prvá metóda menší / väčší medián Δ. p_Holm = p upravené Holmovou korekciou cez všetky dvojice metód v danej skupine. Významne lepšia: p_Holm < 0,05 a viac inštancií „lepšia“ ako „horšia“.

| dvojica | skupina | inštancií | lepšia | horšia | p | p_Holm | významne lepšia |
|---|---|---|---|---|---|---|---|
| mGA vs. ILS | K | 18 | 0 | 0 | 1 | 1 | nie |
| mGA vs. ILS | S | 24 | 5 | 1 | 0,046 | 0,046 | áno |
| mGA vs. ILS | D | 18 | 2 | 0 | 0,18 | 0,18 | nie |
| mGA vs. ILS | spolu | 60 | 7 | 1 | 0,017 | 0,017 | áno |
| mGA vs. greedy | K | 18 | 3 | 0 | 0,11 | 0,33 | nie |
| mGA vs. greedy | S | 24 | 12 | 0 | 0,0022 | 0,0066 | áno |
| mGA vs. greedy | D | 18 | 13 | 0 | 0,0015 | 0,0044 | áno |
| mGA vs. greedy | spolu | 60 | 28 | 0 | 3,8e-06 | 1,1e-05 | áno |
| ILS vs. greedy | K | 18 | 3 | 0 | 0,11 | 0,33 | nie |
| ILS vs. greedy | S | 24 | 12 | 0 | 0,0022 | 0,0066 | áno |
| ILS vs. greedy | D | 18 | 13 | 0 | 0,0015 | 0,0044 | áno |
| ILS vs. greedy | spolu | 60 | 28 | 0 | 3,8e-06 | 1,1e-05 | áno |

## Kritériá vhodnosti

| metóda | kritérium | hodnota | splnené |
|---|---|---|---|
| ILS | 1. K a S prípustné v ≥ 95 % behov | K 100 %, S 100 % | áno |
| ILS | 2. medián Δ ≤ 5 % | 0,00 % | áno |
| ILS | 3. významne lepšia ako greedy aj náhodné (Wilcoxon + Holm) v S a D | S vs. greedy: 12/0, p_Holm = 0,0066; D vs. greedy: 13/0, p_Holm = 0,0044 | áno |
| ILS | 4. σ f na D < 19 min | 3,3 min (náhodné v tomto experimente –) | áno |
| ILS | 5. riešiteľné D prípustné v ≥ 95 % behov | 93,9 % | nie |
| mGA | 1. K a S prípustné v ≥ 95 % behov | K 100 %, S 100 % | áno |
| mGA | 2. medián Δ ≤ 5 % | 0,00 % | áno |
| mGA | 3. významne lepšia ako greedy aj náhodné (Wilcoxon + Holm) v S a D | S vs. greedy: 12/0, p_Holm = 0,0066; D vs. greedy: 13/0, p_Holm = 0,0044 | áno |
| mGA | 4. σ f na D < 19 min | 1,7 min (náhodné v tomto experimente –) | áno |
| mGA | 5. riešiteľné D prípustné v ≥ 95 % behov | 95,6 % | áno |

## Správanie metód (priemer na beh)

| metóda | prípustní kandidáti | neprípustní | nedekódovateľní |
|---|---|---|---|
| greedy | 75,8 % | 24,2 % | 0,0 % |
| ILS | 39,6 % | 60,4 % | 0,0 % |
| mGA | 57,3 % | 42,7 % | 0,0 % |

- greedy – porušenia kandidátov: O1 14,2 %, O6 12,5 %
- ILS – porušenia kandidátov: O1 60,3 %, O6 18,7 %
- mGA – porušenia kandidátov: O1 42,4 %, O6 14,5 %
- ILS: štart greedy 78 %, generator 22 %; perturbácie 57,0, kroky 85,9 (zlepšujúce 58,6, horšie prijaté 0,0), prázdne okolia 17,1; pôvod najlepšieho riešenia: greedy 55 %, perturbacia 29 %, lokalne 12 %, generator 4 %; None z operátorov 43,5 % (`pridaj_prvy_usek` 94,4 %, `odober_prestup` 76,7 %, `vymen_linku` 68,9 %).
- mGA: generácie 38,5 (najlepšie riešenie v priemere v 3,4. generácii), potomkovia lepší ako oba rodičia 15,2 z 337,6 vyhodnotených, lokálne hľadanie 38,0× (366,1 vyhodnotení, 26,6 zlepšení), obnovy populácie 6,9, nahradené duplicity 206,5; pôvod najlepšieho riešenia: greedy 52 %, ls 31 %, potomok 9 %, populacia 4 %, novy 3 %; None z operátorov 47,4 % (`odober_prestup` 93,3 %, `pridaj_prvy_usek` 86,3 %, `oprav_o1` 80,1 %).

## Konvergencia – medián Δ [%] po n vyhodnoteniach

| metóda | skupina | 10 | 20 | 50 | 100 | 200 | 500 | 1000 |
|---|---|---|---|---|---|---|---|---|
| greedy | K | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| greedy | S | 7,6 | 7,6 | 7,6 | 7,6 | 7,6 | 7,6 | 7,6 |
| greedy | D | 44,2 | 44,2 | 44,2 | 44,2 | 44,2 | 44,2 | 44,2 |
| ILS | K | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| ILS | S | 7,6 | 4,4 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| ILS | D | 31,0 | 27,5 | 6,5 | 4,4 | 0,0 | 0,0 | 0,0 |
| mGA | K | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| mGA | S | 7,6 | 4,4 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| mGA | D | 30,9 | 26,6 | 12,0 | 3,7 | 0,0 | 0,0 | 0,0 |
