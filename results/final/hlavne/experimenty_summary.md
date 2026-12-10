# Hlavné porovnanie (4. fáza)

60 inštancií, metódy greedy, náhodné, IV-R, GA, ILS, mGA; greedy 1 beh, ostatné 20 behov (seedy 0 – 19) s rozpočtom 1000 vyhodnotení. Pokuta v g: miera; α = 5 min. Vygenerované skriptom `scripts/run_experiments.py`.

Odchýlka Δ = (f − f_ref) / f_ref · 100 %, kde f_ref je presné optimum f_opt z referencie (RAPTOR, súbor `--referencia`). Neprípustný beh má Δ = ∞ (počíta sa do mediánu aj IQR). Úspech = prípustný beh s f − f_ref ≤ 0,01 min. σ f = priemer cez inštancie zo smerodajnej odchýlky f prípustných behov cez seedy. Podiel prípustných behov sa počíta iba na riešiteľných inštanciách (konečné f_ref).

## Kvalita, náklady a stabilita podľa metódy a skupiny

| metóda | skupina | behov | prípustné | medián Δ | IQR Δ [%] | úspešnosť | σ f [min] | medián času [s] | medián vyhodnotenia s najlepším |
|---|---|---|---|---|---|---|---|---|---|
| greedy | K | 18 | 100 % | 0,0 % | 0,0 – 0,0 | 89 % | – | 0,024 | 1 |
| greedy | S | 24 | 100 % | 1,1 % | 0,0 – 22,1 | 46 % | – | 0,010 | 1 |
| greedy | D | 18 | 67 % | 45,1 % | 11,7 – ∞ | 22 % | – | 0,010 | 1 |
| greedy | spolu | 60 | 90 % | 0,0 % | 0,0 – 32,3 | 52 % | – | 0,011 | 1 |
| náhodné | K | 360 | 100 % | 0,0 % | 0,0 – 0,0 | 100 % | 0,0 | 0,362 | 12 |
| náhodné | S | 480 | 100 % | 0,0 % | 0,0 – 7,7 | 70 % | 1,6 | 0,672 | 54 |
| náhodné | D | 360 | 97 % | 0,0 % | 0,0 – 12,1 | 57 % | 4,0 | 0,756 | 230 |
| náhodné | spolu | 1200 | 99 % | 0,0 % | 0,0 – 0,2 | 75 % | 1,8 | 0,657 | 44 |
| IV-R | K | 360 | 100 % | 0,0 % | 0,0 – 0,0 | 89 % | 0,1 | 0,598 | 1 |
| IV-R | S | 480 | 100 % | 1,1 % | 0,0 – 20,9 | 46 % | 0,6 | 0,625 | 1 |
| IV-R | D | 360 | 69 % | 32,0 % | 8,5 – ∞ | 24 % | 3,4 | 0,662 | 1 |
| IV-R | spolu | 1200 | 91 % | 0,0 % | 0,0 – 30,6 | 52 % | 1,2 | 0,627 | 1 |
| GA | K | 360 | 100 % | 0,0 % | 0,0 – 0,0 | 95 % | 0,1 | 0,602 | 1 |
| GA | S | 480 | 100 % | 1,1 % | 0,0 – 20,9 | 49 % | 2,9 | 0,630 | 1 |
| GA | D | 360 | 83 % | 21,2 % | 0,0 – 66,6 | 35 % | 7,9 | 0,637 | 2 |
| GA | spolu | 1200 | 95 % | 0,0 % | 0,0 – 20,9 | 59 % | 3,5 | 0,624 | 1 |
| ILS | K | 360 | 100 % | 0,0 % | 0,0 – 0,0 | 100 % | 0,0 | 2,544 | 1 |
| ILS | S | 480 | 100 % | 0,0 % | 0,0 – 1,1 | 75 % | 2,6 | 3,280 | 2 |
| ILS | D | 360 | 93 % | 0,0 % | 0,0 – 3,5 | 74 % | 4,2 | 4,604 | 36 |
| ILS | spolu | 1200 | 98 % | 0,0 % | 0,0 – 0,0 | 82 % | 2,3 | 3,442 | 2 |
| mGA | K | 360 | 100 % | 0,0 % | 0,0 – 0,0 | 100 % | 0,0 | 0,706 | 1 |
| mGA | S | 480 | 100 % | 0,0 % | 0,0 – 0,0 | 84 % | 1,0 | 1,011 | 2 |
| mGA | D | 360 | 96 % | 0,0 % | 0,0 – 0,0 | 86 % | 1,8 | 1,370 | 88 |
| mGA | spolu | 1200 | 99 % | 0,0 % | 0,0 – 0,0 | 89 % | 0,9 | 0,975 | 2 |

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
| náhodné | K | ut0730 | 100 % | 0,0 % | 100 % | 0,0 |
| náhodné | K | ut1300 | 100 % | 0,0 % | 100 % | 0,0 |
| náhodné | K | so2200 | 100 % | 0,0 % | 100 % | 0,0 |
| náhodné | S | ut0730 | 100 % | 0,0 % | 61 % | 2,0 |
| náhodné | S | ut1300 | 100 % | 0,0 % | 72 % | 0,2 |
| náhodné | S | so2200 | 100 % | 0,0 % | 76 % | 2,5 |
| náhodné | D | ut0730 | 100 % | 0,0 % | 62 % | 3,7 |
| náhodné | D | ut1300 | 100 % | 0,0 % | 61 % | 2,9 |
| náhodné | D | so2200 | 92 % | 4,6 % | 49 % | 5,6 |
| IV-R | K | ut0730 | 100 % | 0,0 % | 68 % | 0,2 |
| IV-R | K | ut1300 | 100 % | 0,0 % | 100 % | 0,0 |
| IV-R | K | so2200 | 100 % | 0,0 % | 100 % | 0,0 |
| IV-R | S | ut0730 | 100 % | 8,4 % | 38 % | 0,5 |
| IV-R | S | ut1300 | 100 % | 0,6 % | 50 % | 1,0 |
| IV-R | S | so2200 | 100 % | 5,2 % | 50 % | 0,3 |
| IV-R | D | ut0730 | 53 % | 30,6 % | 18 % | 0,8 |
| IV-R | D | ut1300 | 69 % | 57,0 % | 18 % | 8,3 |
| IV-R | D | so2200 | 83 % | 20,3 % | 34 % | 0,2 |
| GA | K | ut0730 | 100 % | 0,0 % | 86 % | 0,2 |
| GA | K | ut1300 | 100 % | 0,0 % | 100 % | 0,0 |
| GA | K | so2200 | 100 % | 0,0 % | 100 % | 0,0 |
| GA | S | ut0730 | 100 % | 1,1 % | 39 % | 3,1 |
| GA | S | ut1300 | 100 % | 0,0 % | 54 % | 3,2 |
| GA | S | so2200 | 100 % | 0,0 % | 55 % | 2,3 |
| GA | D | ut0730 | 73 % | 28,4 % | 31 % | 8,0 |
| GA | D | ut1300 | 89 % | 47,9 % | 31 % | 13,5 |
| GA | D | so2200 | 88 % | 8,5 % | 43 % | 2,2 |
| ILS | K | ut0730 | 100 % | 0,0 % | 100 % | 0,0 |
| ILS | K | ut1300 | 100 % | 0,0 % | 100 % | 0,0 |
| ILS | K | so2200 | 100 % | 0,0 % | 100 % | 0,0 |
| ILS | S | ut0730 | 100 % | 0,0 % | 65 % | 4,1 |
| ILS | S | ut1300 | 100 % | 0,0 % | 78 % | 3,0 |
| ILS | S | so2200 | 100 % | 0,0 % | 81 % | 0,8 |
| ILS | D | ut0730 | 96 % | 0,0 % | 68 % | 4,5 |
| ILS | D | ut1300 | 99 % | 0,0 % | 78 % | 6,2 |
| ILS | D | so2200 | 84 % | 0,0 % | 77 % | 1,9 |
| mGA | K | ut0730 | 100 % | 0,0 % | 100 % | 0,0 |
| mGA | K | ut1300 | 100 % | 0,0 % | 100 % | 0,0 |
| mGA | K | so2200 | 100 % | 0,0 % | 100 % | 0,0 |
| mGA | S | ut0730 | 100 % | 0,0 % | 81 % | 0,9 |
| mGA | S | ut1300 | 100 % | 0,0 % | 88 % | 0,0 |
| mGA | S | so2200 | 100 % | 0,0 % | 82 % | 2,0 |
| mGA | D | ut0730 | 100 % | 0,0 % | 92 % | 0,5 |
| mGA | D | ut1300 | 100 % | 0,0 % | 94 % | 0,8 |
| mGA | D | so2200 | 88 % | 0,0 % | 71 % | 4,3 |

## Friedmanov test

Mediány Δ [%] na inštanciu cez všetky metódy; menšie priemerné poradie = lepšia metóda (1 = najlepšia).

| skupina | inštancií | χ² | p | poradie greedy | poradie náhodné | poradie IV-R | poradie GA | poradie ILS | poradie mGA |
|---|---|---|---|---|---|---|---|---|---|
| K | 18 | 8,5 | 0,13 | 3,69 | 3,36 | 3,69 | 3,53 | 3,36 | 3,36 |
| S | 24 | 38,4 | 3,1e-07 | 4,19 | 3,15 | 4,19 | 4,00 | 2,81 | 2,67 |
| D | 18 | 56,5 | 6,5e-11 | 4,81 | 2,78 | 4,72 | 4,08 | 2,42 | 2,19 |
| spolu | 60 | 101,7 | 2,3e-20 | 4,22 | 3,10 | 4,20 | 3,88 | 2,86 | 2,73 |

## Wilcoxonov párový test s Holmovou korekciou

Medián Δ [%] cez behy pre každú inštanciu, párovo medzi metódami. „lepšia / horšia“ = počet inštancií, kde má prvá metóda menší / väčší medián Δ. p_Holm = p upravené Holmovou korekciou cez všetky dvojice metód v danej skupine. Významne lepšia: p_Holm < 0,05 a viac inštancií „lepšia“ ako „horšia“.

| dvojica | skupina | inštancií | lepšia | horšia | p | p_Holm | významne lepšia |
|---|---|---|---|---|---|---|---|
| mGA vs. ILS | K | 18 | 0 | 0 | 1 | 1 | nie |
| mGA vs. ILS | S | 24 | 3 | 1 | 0,47 | 0,98 | nie |
| mGA vs. ILS | D | 18 | 3 | 1 | 0,47 | 0,93 | nie |
| mGA vs. ILS | spolu | 60 | 6 | 2 | 0,26 | 0,7 | nie |
| mGA vs. GA | K | 18 | 1 | 0 | 0,32 | 1 | nie |
| mGA vs. GA | S | 24 | 11 | 0 | 0,0033 | 0,04995 | áno |
| mGA vs. GA | D | 18 | 12 | 1 | 0,0046 | 0,037 | áno |
| mGA vs. GA | spolu | 60 | 24 | 1 | 5,1e-05 | 0,00041 | áno |
| mGA vs. IV-R | K | 18 | 2 | 0 | 0,18 | 1 | nie |
| mGA vs. IV-R | S | 24 | 11 | 0 | 0,0033 | 0,04995 | áno |
| mGA vs. IV-R | D | 18 | 13 | 0 | 0,0015 | 0,022 | áno |
| mGA vs. IV-R | spolu | 60 | 26 | 0 | 8,3e-06 | 0,00012 | áno |
| mGA vs. náhodné | K | 18 | 0 | 0 | 1 | 1 | nie |
| mGA vs. náhodné | S | 24 | 5 | 0 | 0,043 | 0,26 | nie |
| mGA vs. náhodné | D | 18 | 8 | 0 | 0,012 | 0,07 | nie |
| mGA vs. náhodné | spolu | 60 | 13 | 0 | 0,0015 | 0,0088 | áno |
| mGA vs. greedy | K | 18 | 2 | 0 | 0,18 | 1 | nie |
| mGA vs. greedy | S | 24 | 11 | 0 | 0,0033 | 0,04995 | áno |
| mGA vs. greedy | D | 18 | 13 | 0 | 0,0015 | 0,022 | áno |
| mGA vs. greedy | spolu | 60 | 26 | 0 | 8,3e-06 | 0,00012 | áno |
| ILS vs. GA | K | 18 | 1 | 0 | 0,32 | 1 | nie |
| ILS vs. GA | S | 24 | 11 | 0 | 0,0033 | 0,04995 | áno |
| ILS vs. GA | D | 18 | 12 | 0 | 0,0022 | 0,022 | áno |
| ILS vs. GA | spolu | 60 | 24 | 0 | 1,8e-05 | 0,0002 | áno |
| ILS vs. IV-R | K | 18 | 2 | 0 | 0,18 | 1 | nie |
| ILS vs. IV-R | S | 24 | 11 | 0 | 0,0033 | 0,04995 | áno |
| ILS vs. IV-R | D | 18 | 13 | 0 | 0,0015 | 0,022 | áno |
| ILS vs. IV-R | spolu | 60 | 26 | 0 | 8,3e-06 | 0,00012 | áno |
| ILS vs. náhodné | K | 18 | 0 | 0 | 1 | 1 | nie |
| ILS vs. náhodné | S | 24 | 5 | 3 | 0,33 | 0,98 | nie |
| ILS vs. náhodné | D | 18 | 5 | 2 | 0,31 | 0,93 | nie |
| ILS vs. náhodné | spolu | 60 | 10 | 5 | 0,23 | 0,7 | nie |
| ILS vs. greedy | K | 18 | 2 | 0 | 0,18 | 1 | nie |
| ILS vs. greedy | S | 24 | 11 | 0 | 0,0033 | 0,04995 | áno |
| ILS vs. greedy | D | 18 | 13 | 0 | 0,0015 | 0,022 | áno |
| ILS vs. greedy | spolu | 60 | 26 | 0 | 8,3e-06 | 0,00012 | áno |
| GA vs. IV-R | K | 18 | 1 | 0 | 0,32 | 1 | nie |
| GA vs. IV-R | S | 24 | 3 | 0 | 0,11 | 0,54 | nie |
| GA vs. IV-R | D | 18 | 6 | 0 | 0,028 | 0,11 | nie |
| GA vs. IV-R | spolu | 60 | 10 | 0 | 0,0051 | 0,02 | áno |
| GA vs. náhodné | K | 18 | 0 | 1 | 0,32 | 1 | nie |
| GA vs. náhodné | S | 24 | 3 | 11 | 0,026 | 0,23 | nie |
| GA vs. náhodné | D | 18 | 1 | 12 | 0,0071 | 0,04993 | nie |
| GA vs. náhodné | spolu | 60 | 4 | 24 | 0,00027 | 0,0019 | nie |
| GA vs. greedy | K | 18 | 1 | 0 | 0,32 | 1 | nie |
| GA vs. greedy | S | 24 | 3 | 0 | 0,11 | 0,54 | nie |
| GA vs. greedy | D | 18 | 7 | 0 | 0,018 | 0,09 | nie |
| GA vs. greedy | spolu | 60 | 11 | 0 | 0,0033 | 0,017 | áno |
| IV-R vs. náhodné | K | 18 | 0 | 2 | 0,18 | 1 | nie |
| IV-R vs. náhodné | S | 24 | 3 | 11 | 0,026 | 0,23 | nie |
| IV-R vs. náhodné | D | 18 | 0 | 13 | 0,0015 | 0,022 | nie |
| IV-R vs. náhodné | spolu | 60 | 3 | 26 | 3,1e-05 | 0,00031 | nie |
| IV-R vs. greedy | K | 18 | 0 | 0 | 1 | 1 | nie |
| IV-R vs. greedy | S | 24 | 0 | 0 | 1 | 1 | nie |
| IV-R vs. greedy | D | 18 | 1 | 0 | 0,32 | 0,93 | nie |
| IV-R vs. greedy | spolu | 60 | 1 | 0 | 0,32 | 0,7 | nie |
| náhodné vs. greedy | K | 18 | 2 | 0 | 0,18 | 1 | nie |
| náhodné vs. greedy | S | 24 | 11 | 3 | 0,026 | 0,23 | nie |
| náhodné vs. greedy | D | 18 | 13 | 0 | 0,0015 | 0,022 | áno |
| náhodné vs. greedy | spolu | 60 | 26 | 3 | 3,1e-05 | 0,00031 | áno |

## Kritériá vhodnosti

| metóda | kritérium | hodnota | splnené |
|---|---|---|---|
| IV-R | 1. K a S prípustné v ≥ 95 % behov | K 100 %, S 100 % | áno |
| IV-R | 2. medián Δ ≤ 5 % | 0,00 % | áno |
| IV-R | 3. významne lepšia ako greedy aj náhodné (Wilcoxon + Holm) v S a D | S vs. greedy: 0/0, p_Holm = 1; S vs. náhodné: 3/11, p_Holm = 0,23; D vs. greedy: 1/0, p_Holm = 0,93; D vs. náhodné: 0/13, p_Holm = 0,022 | nie |
| IV-R | 4. σ f na D < 19 min | 3,4 min (náhodné v tomto experimente 4,0) | áno |
| IV-R | 5. riešiteľné D prípustné v ≥ 95 % behov | 68,6 % | nie |
| GA | 1. K a S prípustné v ≥ 95 % behov | K 100 %, S 100 % | áno |
| GA | 2. medián Δ ≤ 5 % | 0,00 % | áno |
| GA | 3. významne lepšia ako greedy aj náhodné (Wilcoxon + Holm) v S a D | S vs. greedy: 3/0, p_Holm = 0,54; S vs. náhodné: 3/11, p_Holm = 0,23; D vs. greedy: 7/0, p_Holm = 0,09; D vs. náhodné: 1/12, p_Holm = 0,04993 | nie |
| GA | 4. σ f na D < 19 min | 7,9 min (náhodné v tomto experimente 4,0) | áno |
| GA | 5. riešiteľné D prípustné v ≥ 95 % behov | 83,3 % | nie |
| ILS | 1. K a S prípustné v ≥ 95 % behov | K 100 %, S 100 % | áno |
| ILS | 2. medián Δ ≤ 5 % | 0,00 % | áno |
| ILS | 3. významne lepšia ako greedy aj náhodné (Wilcoxon + Holm) v S a D | S vs. greedy: 11/0, p_Holm = 0,04995; S vs. náhodné: 5/3, p_Holm = 0,98; D vs. greedy: 13/0, p_Holm = 0,022; D vs. náhodné: 5/2, p_Holm = 0,93 | nie |
| ILS | 4. σ f na D < 19 min | 4,2 min (náhodné v tomto experimente 4,0) | áno |
| ILS | 5. riešiteľné D prípustné v ≥ 95 % behov | 93,1 % | nie |
| mGA | 1. K a S prípustné v ≥ 95 % behov | K 100 %, S 100 % | áno |
| mGA | 2. medián Δ ≤ 5 % | 0,00 % | áno |
| mGA | 3. významne lepšia ako greedy aj náhodné (Wilcoxon + Holm) v S a D | S vs. greedy: 11/0, p_Holm = 0,04995; S vs. náhodné: 5/0, p_Holm = 0,26; D vs. greedy: 13/0, p_Holm = 0,022; D vs. náhodné: 8/0, p_Holm = 0,07 | nie |
| mGA | 4. σ f na D < 19 min | 1,8 min (náhodné v tomto experimente 4,0) | áno |
| mGA | 5. riešiteľné D prípustné v ≥ 95 % behov | 96,1 % | áno |

## Správanie metód (priemer na beh)

| metóda | prípustní kandidáti | neprípustní | nedekódovateľní |
|---|---|---|---|
| greedy | 75,8 % | 24,2 % | 0,0 % |
| náhodné | 44,7 % | 55,3 % | 0,0 % |
| IV-R | 11,1 % | 73,5 % | 15,4 % |
| GA | 13,7 % | 30,9 % | 55,4 % |
| ILS | 39,2 % | 60,8 % | 0,0 % |
| mGA | 57,2 % | 42,8 % | 0,0 % |

- greedy – porušenia kandidátov: O1 14,2 %, O6 12,5 %
- náhodné – porušenia kandidátov: O1 54,2 %, O6 24,2 %
- IV-R – porušenia kandidátov: O1 73,4 %, O6 29,9 %, O3 15,4 %
- GA – porušenia kandidátov: O3 55,4 %, O1 30,7 %, O6 13,9 %
- ILS – porušenia kandidátov: O1 60,7 %, O6 19,1 %
- mGA – porušenia kandidátov: O1 42,5 %, O6 14,5 %
- IV-R: reštarty 24,4, kroky 73,1 (zlepšujúce 20,8), prázdne okolia 18,7, None z operátorov 45,1 %, nedekódovateľné štarty 20,6.
- GA: generácie 21,3 (najlepšie riešenie v priemere v 2,1. generácii), kríženia s bodom 39,6 %, potomkovia lepší ako oba rodičia 22,8 z 248,7 vyhodnotených, kópie bez vyhodnotenia 270,2, nahradené duplicity 309,9, nedekódovateľní noví jedinci 524,6, None z operátorov 58,8 %.
- ILS: štart greedy 81 %, generator 19 %; perturbácie 56,8, kroky 85,9 (zlepšujúce 58,7, horšie prijaté 0,0), prázdne okolia 17,0; pôvod najlepšieho riešenia: greedy 57 %, perturbacia 28 %, lokalne 11 %, generator 4 %; None z operátorov 43,2 % (`pridaj_prvy_usek` 94,0 %, `odober_prestup` 76,2 %, `vymen_linku` 68,8 %).
- mGA: generácie 38,5 (najlepšie riešenie v priemere v 3,3. generácii), potomkovia lepší ako oba rodičia 15,0 z 336,3 vyhodnotených, lokálne hľadanie 38,0× (365,8 vyhodnotení, 26,6 zlepšení), obnovy populácie 6,9, nahradené duplicity 207,9; pôvod najlepšieho riešenia: greedy 54 %, ls 31 %, potomok 8 %, populacia 4 %, novy 3 %; None z operátorov 47,3 % (`odober_prestup` 93,6 %, `pridaj_prvy_usek` 85,3 %, `oprav_o1` 80,1 %).

## Konvergencia – medián Δ [%] po n vyhodnoteniach

| metóda | skupina | 10 | 20 | 50 | 100 | 200 | 500 | 1000 |
|---|---|---|---|---|---|---|---|---|
| greedy | K | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| greedy | S | 1,1 | 1,1 | 1,1 | 1,1 | 1,1 | 1,1 | 1,1 |
| greedy | D | 45,1 | 45,1 | 45,1 | 45,1 | 45,1 | 45,1 | 45,1 |
| náhodné | K | 2,8 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| náhodné | S | 49,7 | 23,5 | 7,7 | 1,1 | 0,0 | 0,0 | 0,0 |
| náhodné | D | 77,1 | 41,0 | 21,5 | 15,6 | 8,7 | 1,1 | 0,0 |
| IV-R | K | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| IV-R | S | 1,1 | 1,1 | 1,1 | 1,1 | 1,1 | 1,1 | 1,1 |
| IV-R | D | 33,2 | 33,2 | 32,0 | 32,0 | 32,0 | 32,0 | 32,0 |
| GA | K | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| GA | S | 1,1 | 1,1 | 1,1 | 1,1 | 1,1 | 1,1 | 1,1 |
| GA | D | 45,1 | 45,1 | 45,1 | 45,1 | 33,2 | 30,6 | 21,2 |
| ILS | K | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| ILS | S | 1,1 | 1,1 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| ILS | D | 32,0 | 28,4 | 8,5 | 6,0 | 0,0 | 0,0 | 0,0 |
| mGA | K | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| mGA | S | 1,1 | 1,1 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| mGA | D | 32,0 | 28,2 | 13,1 | 3,1 | 0,0 | 0,0 | 0,0 |
