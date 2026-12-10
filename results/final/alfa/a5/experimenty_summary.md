# Citlivosť na α = 5 min

60 inštancií, metódy greedy, ILS, mGA; greedy 1 beh, ostatné 10 behov (seedy 0 – 9) s rozpočtom 1000 vyhodnotení. Pokuta v g: miera; α = 5 min. Vygenerované skriptom `scripts/run_experiments.py`.

Odchýlka Δ = (f − f_ref) / f_ref · 100 %, kde f_ref je presné optimum f_opt z referencie (RAPTOR, súbor `--referencia`). Neprípustný beh má Δ = ∞ (počíta sa do mediánu aj IQR). Úspech = prípustný beh s f − f_ref ≤ 0,01 min. σ f = priemer cez inštancie zo smerodajnej odchýlky f prípustných behov cez seedy. Podiel prípustných behov sa počíta iba na riešiteľných inštanciách (konečné f_ref).

## Kvalita, náklady a stabilita podľa metódy a skupiny

| metóda | skupina | behov | prípustné | medián Δ | IQR Δ [%] | úspešnosť | σ f [min] | medián času [s] | medián vyhodnotenia s najlepším |
|---|---|---|---|---|---|---|---|---|---|
| greedy | K | 18 | 100 % | 0,0 % | 0,0 – 0,0 | 89 % | – | 0,026 | 1 |
| greedy | S | 24 | 100 % | 1,1 % | 0,0 – 22,1 | 46 % | – | 0,010 | 1 |
| greedy | D | 18 | 67 % | 45,1 % | 11,7 – ∞ | 22 % | – | 0,009 | 1 |
| greedy | spolu | 60 | 90 % | 0,0 % | 0,0 – 32,3 | 52 % | – | 0,010 | 1 |
| ILS | K | 180 | 100 % | 0,0 % | 0,0 – 0,0 | 100 % | 0,0 | 3,079 | 1 |
| ILS | S | 240 | 100 % | 0,0 % | 0,0 – 1,1 | 74 % | 2,6 | 3,178 | 2 |
| ILS | D | 180 | 94 % | 0,0 % | 0,0 – 0,0 | 78 % | 2,3 | 3,927 | 40 |
| ILS | spolu | 600 | 98 % | 0,0 % | 0,0 – 0,0 | 83 % | 1,7 | 3,462 | 2 |
| mGA | K | 180 | 100 % | 0,0 % | 0,0 – 0,0 | 100 % | 0,0 | 0,863 | 1 |
| mGA | S | 240 | 100 % | 0,0 % | 0,0 – 0,0 | 82 % | 0,8 | 0,913 | 2 |
| mGA | D | 180 | 96 % | 0,0 % | 0,0 – 0,0 | 87 % | 1,9 | 1,093 | 87 |
| mGA | spolu | 600 | 99 % | 0,0 % | 0,0 – 0,0 | 89 % | 0,9 | 0,945 | 2 |

## Podľa času odchodu

| metóda | skupina | čas | prípustné | medián Δ | úspešnosť | σ f [min] |
|---|---|---|---|---|---|---|
| greedy | K | ut0730 | 100 % | 0,0 % | 67 % | – |
| greedy | K | ut1300 | 100 % | 0,0 % | 100 % | – |
| greedy | K | so2200 | 100 % | 0,0 % | 100 % | – |
| greedy | S | ut0730 | 100 % | 8,4 % | 38 % | – |
| greedy | S | ut1300 | 100 % | 0,6 % | 50 % | – |
| greedy | S | so2200 | 100 % | 5,2 % | 50 % | – |
| greedy | D | ut0730 | 50 % | ∞ | 17 % | – |
| greedy | D | ut1300 | 67 % | 71,6 % | 17 % | – |
| greedy | D | so2200 | 83 % | 20,3 % | 33 % | – |
| ILS | K | ut0730 | 100 % | 0,0 % | 100 % | 0,0 |
| ILS | K | ut1300 | 100 % | 0,0 % | 100 % | 0,0 |
| ILS | K | so2200 | 100 % | 0,0 % | 100 % | 0,0 |
| ILS | S | ut0730 | 100 % | 0,0 % | 65 % | 4,3 |
| ILS | S | ut1300 | 100 % | 0,0 % | 79 % | 2,8 |
| ILS | S | so2200 | 100 % | 0,0 % | 79 % | 0,8 |
| ILS | D | ut0730 | 98 % | 0,0 % | 72 % | 3,1 |
| ILS | D | ut1300 | 100 % | 0,0 % | 82 % | 2,5 |
| ILS | D | so2200 | 83 % | 0,0 % | 80 % | 1,1 |
| mGA | K | ut0730 | 100 % | 0,0 % | 100 % | 0,0 |
| mGA | K | ut1300 | 100 % | 0,0 % | 100 % | 0,0 |
| mGA | K | so2200 | 100 % | 0,0 % | 100 % | 0,0 |
| mGA | S | ut0730 | 100 % | 0,0 % | 81 % | 0,7 |
| mGA | S | ut1300 | 100 % | 0,0 % | 88 % | 0,0 |
| mGA | S | so2200 | 100 % | 0,0 % | 79 % | 1,6 |
| mGA | D | ut0730 | 100 % | 0,0 % | 93 % | 0,5 |
| mGA | D | ut1300 | 100 % | 0,0 % | 97 % | 0,3 |
| mGA | D | so2200 | 87 % | 0,0 % | 70 % | 4,9 |

## Friedmanov test

Mediány Δ [%] na inštanciu cez všetky metódy; menšie priemerné poradie = lepšia metóda (1 = najlepšia).

| skupina | inštancií | χ² | p | poradie greedy | poradie ILS | poradie mGA |
|---|---|---|---|---|---|---|
| K | 18 | 4,0 | 0,14 | 2,11 | 1,94 | 1,94 |
| S | 24 | 18,7 | 8,5e-05 | 2,48 | 1,81 | 1,71 |
| D | 18 | 24,2 | 5,6e-06 | 2,72 | 1,67 | 1,61 |
| spolu | 60 | 46,6 | 7,7e-11 | 2,44 | 1,81 | 1,75 |

## Wilcoxonov párový test s Holmovou korekciou

Medián Δ [%] cez behy pre každú inštanciu, párovo medzi metódami. „lepšia / horšia“ = počet inštancií, kde má prvá metóda menší / väčší medián Δ. p_Holm = p upravené Holmovou korekciou cez všetky dvojice metód v danej skupine. Významne lepšia: p_Holm < 0,05 a viac inštancií „lepšia“ ako „horšia“.

| dvojica | skupina | inštancií | lepšia | horšia | p | p_Holm | významne lepšia |
|---|---|---|---|---|---|---|---|
| mGA vs. ILS | K | 18 | 0 | 0 | 1 | 1 | nie |
| mGA vs. ILS | S | 24 | 5 | 2 | 0,24 | 0,24 | nie |
| mGA vs. ILS | D | 18 | 2 | 1 | 0,28 | 0,28 | nie |
| mGA vs. ILS | spolu | 60 | 7 | 3 | 0,14 | 0,14 | nie |
| mGA vs. greedy | K | 18 | 2 | 0 | 0,18 | 0,54 | nie |
| mGA vs. greedy | S | 24 | 11 | 0 | 0,0033 | 0,0067 | áno |
| mGA vs. greedy | D | 18 | 13 | 0 | 0,0015 | 0,0044 | áno |
| mGA vs. greedy | spolu | 60 | 26 | 0 | 8,3e-06 | 1,7e-05 | áno |
| ILS vs. greedy | K | 18 | 2 | 0 | 0,18 | 0,54 | nie |
| ILS vs. greedy | S | 24 | 12 | 0 | 0,0022 | 0,0067 | áno |
| ILS vs. greedy | D | 18 | 13 | 0 | 0,0015 | 0,0044 | áno |
| ILS vs. greedy | spolu | 60 | 27 | 0 | 5,6e-06 | 1,7e-05 | áno |

## Kritériá vhodnosti

| metóda | kritérium | hodnota | splnené |
|---|---|---|---|
| ILS | 1. K a S prípustné v ≥ 95 % behov | K 100 %, S 100 % | áno |
| ILS | 2. medián Δ ≤ 5 % | 0,00 % | áno |
| ILS | 3. významne lepšia ako greedy aj náhodné (Wilcoxon + Holm) v S a D | S vs. greedy: 12/0, p_Holm = 0,0067; D vs. greedy: 13/0, p_Holm = 0,0044 | áno |
| ILS | 4. σ f na D < 19 min | 2,3 min (náhodné v tomto experimente –) | áno |
| ILS | 5. riešiteľné D prípustné v ≥ 95 % behov | 93,9 % | nie |
| mGA | 1. K a S prípustné v ≥ 95 % behov | K 100 %, S 100 % | áno |
| mGA | 2. medián Δ ≤ 5 % | 0,00 % | áno |
| mGA | 3. významne lepšia ako greedy aj náhodné (Wilcoxon + Holm) v S a D | S vs. greedy: 11/0, p_Holm = 0,0067; D vs. greedy: 13/0, p_Holm = 0,0044 | áno |
| mGA | 4. σ f na D < 19 min | 1,9 min (náhodné v tomto experimente –) | áno |
| mGA | 5. riešiteľné D prípustné v ≥ 95 % behov | 95,6 % | áno |

## Správanie metód (priemer na beh)

| metóda | prípustní kandidáti | neprípustní | nedekódovateľní |
|---|---|---|---|
| greedy | 75,8 % | 24,2 % | 0,0 % |
| ILS | 39,1 % | 60,9 % | 0,0 % |
| mGA | 57,2 % | 42,8 % | 0,0 % |

- greedy – porušenia kandidátov: O1 14,2 %, O6 12,5 %
- ILS – porušenia kandidátov: O1 60,8 %, O6 18,9 %
- mGA – porušenia kandidátov: O1 42,5 %, O6 14,5 %
- ILS: štart greedy 80 %, generator 20 %; perturbácie 56,9, kroky 85,9 (zlepšujúce 58,6, horšie prijaté 0,0), prázdne okolia 17,1; pôvod najlepšieho riešenia: greedy 56 %, perturbacia 28 %, lokalne 11 %, generator 4 %; None z operátorov 43,3 % (`pridaj_prvy_usek` 94,1 %, `odober_prestup` 76,5 %, `vymen_linku` 69,1 %).
- mGA: generácie 38,5 (najlepšie riešenie v priemere v 3,1. generácii), potomkovia lepší ako oba rodičia 14,9 z 336,2 vyhodnotených, lokálne hľadanie 38,0× (366,2 vyhodnotení, 26,6 zlepšení), obnovy populácie 7,0, nahradené duplicity 207,5; pôvod najlepšieho riešenia: greedy 55 %, ls 30 %, potomok 8 %, populacia 4 %, novy 2 %; None z operátorov 47,3 % (`odober_prestup` 93,7 %, `pridaj_prvy_usek` 84,4 %, `oprav_o1` 79,9 %).

## Konvergencia – medián Δ [%] po n vyhodnoteniach

| metóda | skupina | 10 | 20 | 50 | 100 | 200 | 500 | 1000 |
|---|---|---|---|---|---|---|---|---|
| greedy | K | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| greedy | S | 1,1 | 1,1 | 1,1 | 1,1 | 1,1 | 1,1 | 1,1 |
| greedy | D | 45,1 | 45,1 | 45,1 | 45,1 | 45,1 | 45,1 | 45,1 |
| ILS | K | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| ILS | S | 1,1 | 1,1 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| ILS | D | 32,6 | 29,1 | 8,5 | 3,3 | 0,0 | 0,0 | 0,0 |
| mGA | K | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| mGA | S | 1,1 | 1,1 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| mGA | D | 32,0 | 28,8 | 12,9 | 3,1 | 0,0 | 0,0 | 0,0 |
