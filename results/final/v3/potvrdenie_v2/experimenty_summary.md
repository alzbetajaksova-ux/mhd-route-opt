# Potvrdzujúca sada: finálne riešenie (v2)

60 inštancií, metódy greedy, náhodné, IV-R, GA, ILS, mGA; greedy 1 beh, ostatné 20 behov (seedy 0 – 19) s rozpočtom 1000 vyhodnotení. Pokuta v g: miera; α = 5 min. Vygenerované skriptom `scripts/run_experiments.py`.

Odchýlka Δ = (f − f_ref) / f_ref · 100 %, kde f_ref je presné optimum f_opt z referencie (RAPTOR, súbor `--referencia`). Neprípustný beh má Δ = ∞ (počíta sa do mediánu aj IQR). Úspech = prípustný beh s f − f_ref ≤ 0,01 min. σ f = priemer cez inštancie zo smerodajnej odchýlky f prípustných behov cez seedy. Podiel prípustných behov sa počíta iba na riešiteľných inštanciách (konečné f_ref).

## Kvalita, náklady a stabilita podľa metódy a skupiny

| metóda | skupina | behov | prípustné | medián Δ | IQR Δ [%] | úspešnosť | σ f [min] | medián času [s] | medián vyhodnotenia s najlepším |
|---|---|---|---|---|---|---|---|---|---|
| greedy | K | 18 | 100 % | 0,0 % | 0,0 – 2,1 | 72 % | – | 0,013 | 1 |
| greedy | S | 24 | 100 % | 0,0 % | 0,0 – 21,7 | 54 % | – | 0,005 | 1 |
| greedy | D | 18 | 89 % | 60,5 % | 5,2 – 167,0 | 22 % | – | 0,007 | 2 |
| greedy | spolu | 60 | 97 % | 0,9 % | 0,0 – 43,7 | 50 % | – | 0,007 | 1 |
| náhodné | K | 360 | 100 % | 0,0 % | 0,0 – 0,0 | 82 % | 0,1 | 0,432 | 11 |
| náhodné | S | 480 | 100 % | 0,0 % | 0,0 – 3,3 | 71 % | 0,9 | 0,458 | 25 |
| náhodné | D | 360 | 96 % | 0,9 % | 0,0 – 10,6 | 49 % | 2,7 | 0,552 | 144 |
| náhodné | spolu | 1200 | 99 % | 0,0 % | 0,0 – 4,4 | 67 % | 1,2 | 0,478 | 29 |
| IV-R | K | 360 | 100 % | 0,0 % | 0,0 – 2,7 | 73 % | 0,6 | 0,484 | 1 |
| IV-R | S | 480 | 100 % | 0,0 % | 0,0 – 19,7 | 65 % | 2,9 | 0,504 | 1 |
| IV-R | D | 360 | 89 % | 52,7 % | 3,9 – 174,0 | 22 % | 1,7 | 0,416 | 2 |
| IV-R | spolu | 1200 | 97 % | 0,0 % | 0,0 – 38,0 | 54 % | 1,8 | 0,462 | 1 |
| GA | K | 360 | 100 % | 0,0 % | 0,0 – 2,7 | 74 % | 0,9 | 0,444 | 1 |
| GA | S | 480 | 100 % | 0,0 % | 0,0 – 8,6 | 68 % | 2,0 | 0,444 | 1 |
| GA | D | 360 | 90 % | 21,7 % | 0,0 – 95,9 | 29 % | 12,0 | 0,408 | 2 |
| GA | spolu | 1200 | 97 % | 0,0 % | 0,0 – 19,7 | 58 % | 4,6 | 0,437 | 1 |
| ILS | K | 360 | 100 % | 0,0 % | 0,0 – 0,0 | 86 % | 0,1 | 2,250 | 1 |
| ILS | S | 480 | 100 % | 0,0 % | 0,0 – 0,0 | 80 % | 1,0 | 3,099 | 1 |
| ILS | D | 360 | 92 % | 0,0 % | 0,0 – 9,0 | 61 % | 5,1 | 3,119 | 24 |
| ILS | spolu | 1200 | 98 % | 0,0 % | 0,0 – 0,0 | 76 % | 2,0 | 2,823 | 2 |
| mGA | K | 360 | 100 % | 0,0 % | 0,0 – 0,0 | 88 % | 0,1 | 0,613 | 1 |
| mGA | S | 480 | 100 % | 0,0 % | 0,0 – 0,0 | 82 % | 0,5 | 0,801 | 1 |
| mGA | D | 360 | 99 % | 0,0 % | 0,0 – 0,0 | 75 % | 1,8 | 1,016 | 62 |
| mGA | spolu | 1200 | 100 % | 0,0 % | 0,0 – 0,0 | 82 % | 0,8 | 0,785 | 2 |

## Podľa času odchodu

| metóda | skupina | čas | prípustné | medián Δ | úspešnosť | σ f [min] |
|---|---|---|---|---|---|---|
| greedy | K | ut0730 | 100 % | 0,0 % | 83 % | – |
| greedy | K | ut1300 | 100 % | 0,0 % | 67 % | – |
| greedy | K | so2200 | 100 % | 0,0 % | 67 % | – |
| greedy | S | ut0730 | 100 % | 4,3 % | 50 % | – |
| greedy | S | ut1300 | 100 % | 0,9 % | 50 % | – |
| greedy | S | so2200 | 100 % | 0,0 % | 62 % | – |
| greedy | D | ut0730 | 83 % | 92,0 % | 17 % | – |
| greedy | D | ut1300 | 83 % | 82,1 % | 17 % | – |
| greedy | D | so2200 | 100 % | 30,9 % | 33 % | – |
| náhodné | K | ut0730 | 100 % | 0,0 % | 100 % | 0,0 |
| náhodné | K | ut1300 | 100 % | 0,0 % | 85 % | 0,1 |
| náhodné | K | so2200 | 100 % | 0,0 % | 60 % | 0,2 |
| náhodné | S | ut0730 | 100 % | 0,0 % | 78 % | 0,5 |
| náhodné | S | ut1300 | 100 % | 0,0 % | 61 % | 1,4 |
| náhodné | S | so2200 | 100 % | 0,0 % | 73 % | 0,8 |
| náhodné | D | ut0730 | 92 % | 3,9 % | 45 % | 2,2 |
| náhodné | D | ut1300 | 98 % | 9,5 % | 36 % | 3,6 |
| náhodné | D | so2200 | 100 % | 0,0 % | 66 % | 2,2 |
| IV-R | K | ut0730 | 100 % | 0,0 % | 84 % | 0,6 |
| IV-R | K | ut1300 | 100 % | 0,0 % | 68 % | 0,7 |
| IV-R | K | so2200 | 100 % | 0,0 % | 67 % | 0,3 |
| IV-R | S | ut0730 | 100 % | 0,0 % | 53 % | 3,5 |
| IV-R | S | ut1300 | 100 % | 0,0 % | 65 % | 3,2 |
| IV-R | S | so2200 | 100 % | 0,0 % | 76 % | 2,0 |
| IV-R | D | ut0730 | 83 % | 92,0 % | 17 % | 0,0 |
| IV-R | D | ut1300 | 83 % | 68,2 % | 17 % | 2,9 |
| IV-R | D | so2200 | 100 % | 30,6 % | 33 % | 2,1 |
| GA | K | ut0730 | 100 % | 0,0 % | 83 % | 0,7 |
| GA | K | ut1300 | 100 % | 0,0 % | 69 % | 1,0 |
| GA | K | so2200 | 100 % | 0,0 % | 70 % | 0,9 |
| GA | S | ut0730 | 100 % | 0,0 % | 61 % | 2,7 |
| GA | S | ut1300 | 100 % | 0,0 % | 64 % | 0,9 |
| GA | S | so2200 | 100 % | 0,0 % | 78 % | 2,3 |
| GA | D | ut0730 | 84 % | 38,0 % | 22 % | 13,2 |
| GA | D | ut1300 | 85 % | 31,8 % | 24 % | 10,2 |
| GA | D | so2200 | 100 % | 9,1 % | 42 % | 12,6 |
| ILS | K | ut0730 | 100 % | 0,0 % | 100 % | 0,0 |
| ILS | K | ut1300 | 100 % | 0,0 % | 85 % | 0,1 |
| ILS | K | so2200 | 100 % | 0,0 % | 74 % | 0,1 |
| ILS | S | ut0730 | 100 % | 0,0 % | 87 % | 1,0 |
| ILS | S | ut1300 | 100 % | 0,0 % | 72 % | 1,1 |
| ILS | S | so2200 | 100 % | 0,0 % | 80 % | 0,9 |
| ILS | D | ut0730 | 88 % | 0,0 % | 53 % | 4,3 |
| ILS | D | ut1300 | 89 % | 2,1 % | 49 % | 6,4 |
| ILS | D | so2200 | 100 % | 0,0 % | 81 % | 4,7 |
| mGA | K | ut0730 | 100 % | 0,0 % | 100 % | 0,0 |
| mGA | K | ut1300 | 100 % | 0,0 % | 86 % | 0,1 |
| mGA | K | so2200 | 100 % | 0,0 % | 78 % | 0,1 |
| mGA | S | ut0730 | 100 % | 0,0 % | 94 % | 0,1 |
| mGA | S | ut1300 | 100 % | 0,0 % | 71 % | 0,7 |
| mGA | S | so2200 | 100 % | 0,0 % | 79 % | 0,7 |
| mGA | D | ut0730 | 99 % | 0,0 % | 83 % | 0,9 |
| mGA | D | ut1300 | 99 % | 0,0 % | 57 % | 3,9 |
| mGA | D | so2200 | 100 % | 0,0 % | 85 % | 0,4 |

## Friedmanov test

Mediány Δ [%] na inštanciu cez všetky metódy; menšie priemerné poradie = lepšia metóda (1 = najlepšia).

| skupina | inštancií | χ² | p | poradie greedy | poradie náhodné | poradie IV-R | poradie GA | poradie ILS | poradie mGA |
|---|---|---|---|---|---|---|---|---|---|
| K | 18 | 11,1 | 0,049 | 3,81 | 3,42 | 3,81 | 3,56 | 3,25 | 3,17 |
| S | 24 | 37,3 | 5,3e-07 | 4,35 | 3,17 | 3,98 | 3,65 | 3,02 | 2,83 |
| D | 18 | 49,4 | 1,8e-09 | 4,58 | 2,97 | 4,58 | 4,17 | 2,58 | 2,11 |
| spolu | 60 | 95,6 | 4,5e-19 | 4,26 | 3,18 | 4,11 | 3,77 | 2,96 | 2,72 |

## Wilcoxonov párový test s Holmovou korekciou

Medián Δ [%] cez behy pre každú inštanciu, párovo medzi metódami. „lepšia / horšia“ = počet inštancií, kde má prvá metóda menší / väčší medián Δ. p_Holm = p upravené Holmovou korekciou cez všetky dvojice metód v danej skupine. Významne lepšia: p_Holm < 0,05 a viac inštancií „lepšia“ ako „horšia“.

| dvojica | skupina | inštancií | lepšia | horšia | p | p_Holm | významne lepšia |
|---|---|---|---|---|---|---|---|
| mGA vs. ILS | K | 18 | 1 | 0 | 0,32 | 1 | nie |
| mGA vs. ILS | S | 24 | 3 | 0 | 0,11 | 0,34 | nie |
| mGA vs. ILS | D | 18 | 4 | 1 | 0,14 | 0,41 | nie |
| mGA vs. ILS | spolu | 60 | 8 | 1 | 0,051 | 0,13 | nie |
| mGA vs. GA | K | 18 | 3 | 0 | 0,11 | 1 | nie |
| mGA vs. GA | S | 24 | 7 | 0 | 0,018 | 0,16 | nie |
| mGA vs. GA | D | 18 | 13 | 0 | 0,0015 | 0,022 | áno |
| mGA vs. GA | spolu | 60 | 23 | 0 | 2,7e-05 | 0,0003 | áno |
| mGA vs. IV-R | K | 18 | 3 | 0 | 0,11 | 1 | nie |
| mGA vs. IV-R | S | 24 | 8 | 0 | 0,012 | 0,14 | nie |
| mGA vs. IV-R | D | 18 | 13 | 0 | 0,0015 | 0,022 | áno |
| mGA vs. IV-R | spolu | 60 | 24 | 0 | 1,8e-05 | 0,00025 | áno |
| mGA vs. náhodné | K | 18 | 2 | 0 | 0,18 | 1 | nie |
| mGA vs. náhodné | S | 24 | 4 | 0 | 0,068 | 0,34 | nie |
| mGA vs. náhodné | D | 18 | 8 | 0 | 0,012 | 0,07 | nie |
| mGA vs. náhodné | spolu | 60 | 14 | 0 | 0,00098 | 0,0059 | áno |
| mGA vs. greedy | K | 18 | 3 | 0 | 0,11 | 1 | nie |
| mGA vs. greedy | S | 24 | 10 | 0 | 0,005 | 0,076 | nie |
| mGA vs. greedy | D | 18 | 13 | 0 | 0,0015 | 0,022 | áno |
| mGA vs. greedy | spolu | 60 | 26 | 0 | 8,3e-06 | 0,00012 | áno |
| ILS vs. GA | K | 18 | 3 | 0 | 0,11 | 1 | nie |
| ILS vs. GA | S | 24 | 7 | 1 | 0,017 | 0,16 | nie |
| ILS vs. GA | D | 18 | 11 | 0 | 0,0033 | 0,04 | áno |
| ILS vs. GA | spolu | 60 | 21 | 1 | 5,3e-05 | 0,00042 | áno |
| ILS vs. IV-R | K | 18 | 3 | 0 | 0,11 | 1 | nie |
| ILS vs. IV-R | S | 24 | 8 | 0 | 0,012 | 0,14 | nie |
| ILS vs. IV-R | D | 18 | 11 | 0 | 0,0033 | 0,04 | áno |
| ILS vs. IV-R | spolu | 60 | 22 | 0 | 4e-05 | 0,0004 | áno |
| ILS vs. náhodné | K | 18 | 1 | 0 | 0,32 | 1 | nie |
| ILS vs. náhodné | S | 24 | 3 | 1 | 0,27 | 0,34 | nie |
| ILS vs. náhodné | D | 18 | 6 | 3 | 0,51 | 1 | nie |
| ILS vs. náhodné | spolu | 60 | 10 | 4 | 0,18 | 0,18 | nie |
| ILS vs. greedy | K | 18 | 3 | 0 | 0,11 | 1 | nie |
| ILS vs. greedy | S | 24 | 10 | 0 | 0,005 | 0,076 | nie |
| ILS vs. greedy | D | 18 | 11 | 0 | 0,0033 | 0,04 | áno |
| ILS vs. greedy | spolu | 60 | 24 | 0 | 1,8e-05 | 0,00025 | áno |
| GA vs. IV-R | K | 18 | 3 | 0 | 0,11 | 1 | nie |
| GA vs. IV-R | S | 24 | 4 | 0 | 0,068 | 0,34 | nie |
| GA vs. IV-R | D | 18 | 5 | 0 | 0,043 | 0,22 | nie |
| GA vs. IV-R | spolu | 60 | 12 | 0 | 0,0022 | 0,0089 | áno |
| GA vs. náhodné | K | 18 | 1 | 3 | 0,14 | 1 | nie |
| GA vs. náhodné | S | 24 | 1 | 5 | 0,12 | 0,34 | nie |
| GA vs. náhodné | D | 18 | 1 | 11 | 0,0047 | 0,043 | nie |
| GA vs. náhodné | spolu | 60 | 3 | 19 | 0,00029 | 0,0021 | nie |
| GA vs. greedy | K | 18 | 3 | 0 | 0,11 | 1 | nie |
| GA vs. greedy | S | 24 | 6 | 0 | 0,028 | 0,19 | nie |
| GA vs. greedy | D | 18 | 5 | 0 | 0,043 | 0,22 | nie |
| GA vs. greedy | spolu | 60 | 14 | 0 | 0,00098 | 0,0059 | áno |
| IV-R vs. náhodné | K | 18 | 1 | 3 | 0,14 | 1 | nie |
| IV-R vs. náhodné | S | 24 | 0 | 8 | 0,012 | 0,14 | nie |
| IV-R vs. náhodné | D | 18 | 1 | 11 | 0,0047 | 0,043 | nie |
| IV-R vs. náhodné | spolu | 60 | 2 | 22 | 4,4e-05 | 0,0004 | nie |
| IV-R vs. greedy | K | 18 | 0 | 0 | 1 | 1 | nie |
| IV-R vs. greedy | S | 24 | 5 | 0 | 0,043 | 0,26 | nie |
| IV-R vs. greedy | D | 18 | 0 | 0 | 1 | 1 | nie |
| IV-R vs. greedy | spolu | 60 | 5 | 0 | 0,043 | 0,13 | nie |
| náhodné vs. greedy | K | 18 | 3 | 1 | 0,14 | 1 | nie |
| náhodné vs. greedy | S | 24 | 10 | 0 | 0,005 | 0,076 | nie |
| náhodné vs. greedy | D | 18 | 11 | 1 | 0,0047 | 0,043 | áno |
| náhodné vs. greedy | spolu | 60 | 24 | 2 | 1,9e-05 | 0,00025 | áno |

## Kritériá vhodnosti

| metóda | kritérium | hodnota | splnené |
|---|---|---|---|
| IV-R | 1. K a S prípustné v ≥ 95 % behov | K 100 %, S 100 % | áno |
| IV-R | 2. medián Δ ≤ 5 % | 0,00 % | áno |
| IV-R | 3. významne lepšia ako greedy aj náhodné (Wilcoxon + Holm) v S a D | S vs. greedy: 5/0, p_Holm = 0,26; S vs. náhodné: 0/8, p_Holm = 0,14; D vs. greedy: 0/0, p_Holm = 1; D vs. náhodné: 1/11, p_Holm = 0,043 | nie |
| IV-R | 4. σ f na D < 19 min | 1,7 min (náhodné v tomto experimente 2,7) | áno |
| IV-R | 5. riešiteľné D prípustné v ≥ 95 % behov | 88,9 % | nie |
| GA | 1. K a S prípustné v ≥ 95 % behov | K 100 %, S 100 % | áno |
| GA | 2. medián Δ ≤ 5 % | 0,00 % | áno |
| GA | 3. významne lepšia ako greedy aj náhodné (Wilcoxon + Holm) v S a D | S vs. greedy: 6/0, p_Holm = 0,19; S vs. náhodné: 1/5, p_Holm = 0,34; D vs. greedy: 5/0, p_Holm = 0,22; D vs. náhodné: 1/11, p_Holm = 0,043 | nie |
| GA | 4. σ f na D < 19 min | 12,0 min (náhodné v tomto experimente 2,7) | áno |
| GA | 5. riešiteľné D prípustné v ≥ 95 % behov | 89,7 % | nie |
| ILS | 1. K a S prípustné v ≥ 95 % behov | K 100 %, S 100 % | áno |
| ILS | 2. medián Δ ≤ 5 % | 0,00 % | áno |
| ILS | 3. významne lepšia ako greedy aj náhodné (Wilcoxon + Holm) v S a D | S vs. greedy: 10/0, p_Holm = 0,076; S vs. náhodné: 3/1, p_Holm = 0,34; D vs. greedy: 11/0, p_Holm = 0,04; D vs. náhodné: 6/3, p_Holm = 1 | nie |
| ILS | 4. σ f na D < 19 min | 5,1 min (náhodné v tomto experimente 2,7) | áno |
| ILS | 5. riešiteľné D prípustné v ≥ 95 % behov | 92,2 % | nie |
| mGA | 1. K a S prípustné v ≥ 95 % behov | K 100 %, S 100 % | áno |
| mGA | 2. medián Δ ≤ 5 % | 0,00 % | áno |
| mGA | 3. významne lepšia ako greedy aj náhodné (Wilcoxon + Holm) v S a D | S vs. greedy: 10/0, p_Holm = 0,076; S vs. náhodné: 4/0, p_Holm = 0,34; D vs. greedy: 13/0, p_Holm = 0,022; D vs. náhodné: 8/0, p_Holm = 0,07 | nie |
| mGA | 4. σ f na D < 19 min | 1,8 min (náhodné v tomto experimente 2,7) | áno |
| mGA | 5. riešiteľné D prípustné v ≥ 95 % behov | 99,4 % | áno |

## Správanie metód (priemer na beh)

| metóda | prípustní kandidáti | neprípustní | nedekódovateľní |
|---|---|---|---|
| greedy | 77,5 % | 22,5 % | 0,0 % |
| náhodné | 43,3 % | 56,7 % | 0,0 % |
| IV-R | 9,6 % | 75,2 % | 15,3 % |
| GA | 14,1 % | 32,3 % | 53,6 % |
| ILS | 39,5 % | 60,5 % | 0,0 % |
| mGA | 56,9 % | 43,1 % | 0,0 % |

- greedy – porušenia kandidátov: O1 17,5 %, O6 6,7 %
- náhodné – porušenia kandidátov: O1 56,0 %, O6 21,4 %
- IV-R – porušenia kandidátov: O1 75,1 %, O6 27,9 %, O3 15,3 %
- GA – porušenia kandidátov: O3 53,6 %, O1 32,2 %, O6 14,4 %
- ILS – porušenia kandidátov: O1 60,3 %, O6 15,7 %
- mGA – porušenia kandidátov: O1 42,8 %, O6 13,2 %
- IV-R: reštarty 8,0, kroky 74,6 (zlepšujúce 20,7), prázdne okolia 2,0, None z operátorov 40,7 %, nedekódovateľné štarty 20,6.
- GA: generácie 21,7 (najlepšie riešenie v priemere v 2,3. generácii), kríženia s bodom 46,1 %, potomkovia lepší ako oba rodičia 23,5 z 278,4 vyhodnotených, kópie bez vyhodnotenia 271,7, nahradené duplicity 295,2, nedekódovateľní noví jedinci 501,9, None z operátorov 52,2 %.
- ILS: štart greedy 79 %, generator 21 %; perturbácie 56,5, kroky 86,1 (zlepšujúce 59,3, horšie prijaté 0,0), prázdne okolia 16,6; pôvod najlepšieho riešenia: greedy 59 %, perturbacia 24 %, lokalne 14 %, generator 3 %; None z operátorov 40,6 % (`pridaj_prvy_usek` 97,3 %, `odober_prestup` 75,9 %, `vymen_linku` 64,5 %).
- mGA: generácie 38,0 (najlepšie riešenie v priemere v 3,4. generácii), potomkovia lepší ako oba rodičia 15,6 z 338,5 vyhodnotených, lokálne hľadanie 37,6× (367,9 vyhodnotení, 26,6 zlepšení), obnovy populácie 6,9, nahradené duplicity 204,2; pôvod najlepšieho riešenia: greedy 56 %, ls 31 %, potomok 8 %, populacia 3 %, novy 2 %; None z operátorov 44,7 % (`odober_prestup` 93,9 %, `oprav_o1` 81,7 %, `nahrad_dva_prestupy` 69,4 %).

## Konvergencia – medián Δ [%] po n vyhodnoteniach

| metóda | skupina | 10 | 20 | 50 | 100 | 200 | 500 | 1000 |
|---|---|---|---|---|---|---|---|---|
| greedy | K | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| greedy | S | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| greedy | D | 60,5 | 60,5 | 60,5 | 60,5 | 60,5 | 60,5 | 60,5 |
| náhodné | K | 5,1 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| náhodné | S | 13,8 | 2,4 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| náhodné | D | 68,2 | 41,6 | 21,7 | 10,6 | 9,1 | 4,4 | 0,9 |
| IV-R | K | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| IV-R | S | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| IV-R | D | 60,5 | 60,5 | 60,5 | 60,5 | 52,7 | 52,7 | 52,7 |
| GA | K | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| GA | S | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| GA | D | 52,7 | 52,7 | 52,7 | 52,7 | 52,7 | 38,0 | 21,7 |
| ILS | K | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| ILS | S | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| ILS | D | 38,0 | 26,0 | 3,9 | 3,9 | 0,0 | 0,0 | 0,0 |
| mGA | K | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| mGA | S | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| mGA | D | 38,0 | 25,8 | 9,1 | 0,0 | 0,0 | 0,0 | 0,0 |
