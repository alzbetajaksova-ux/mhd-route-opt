# Výsledky experimentu (3. fáza)

60 inštancií, metódy greedy, náhodné, IV-R, GA; greedy 1 beh, ostatné 20 behov (seedy 0 – 19) s rozpočtom 1000 vyhodnotení. Vygenerované skriptom `scripts/run_experiments.py`.

Odchýlka Δ = (f − f_ref) / f_ref · 100 %, kde f_ref je presné optimum f_opt z `results/referencia.csv` (RAPTOR). Neprípustný beh má Δ = ∞ (počíta sa do mediánu aj IQR). Úspech = prípustný beh s f − f_ref ≤ 0,01 min. σ f = priemer cez inštancie zo smerodajnej odchýlky f prípustných behov cez seedy.

Inštancie bez prípustnej trasy (vynechané z Δ): D04-so2200.

## Kvalita, náklady a stabilita podľa metódy a skupiny

| metóda | skupina | behov | prípustné | medián Δ | IQR Δ [%] | úspešnosť | σ f [min] | medián času [s] | medián vyhodnotenia s najlepším |
|---|---|---|---|---|---|---|---|---|---|
| greedy | K | 18 | 100 % | 0,0 % | 0,0 – 0,0 | 89 % | – | 0,008 | 1 |
| greedy | S | 24 | 100 % | 1,1 % | 0,0 – 22,1 | 46 % | – | 0,007 | 1 |
| greedy | D | 18 | 61 % | 57,0 % | 21,2 – ∞ | 17 % | – | 0,008 | 1 |
| greedy | spolu | 60 | 88 % | 0,0 % | 0,0 – 32,6 | 50 % | – | 0,007 | 1 |
| náhodné | K | 360 | 100 % | 0,0 % | 0,0 – 8,5 | 72 % | 0,9 | 0,328 | 37 |
| náhodné | S | 480 | 100 % | 49,7 % | 1,1 – 94,5 | 20 % | 10,6 | 0,263 | 51 |
| náhodné | D | 360 | 57 % | 99,8 % | 37,0 – ∞ | 3 % | 17,0 | 0,249 | 378 |
| náhodné | spolu | 1200 | 87 % | 26,0 % | 0,0 – 94,5 | 31 % | 9,4 | 0,271 | 102 |
| IV-R | K | 360 | 100 % | 0,0 % | 0,0 – 0,0 | 90 % | 0,1 | 0,441 | 1 |
| IV-R | S | 480 | 100 % | 1,1 % | 0,0 – 22,1 | 46 % | 0,3 | 0,413 | 1 |
| IV-R | D | 360 | 63 % | 33,2 % | 18,5 – ∞ | 17 % | 2,7 | 0,420 | 1 |
| IV-R | spolu | 1200 | 89 % | 0,0 % | 0,0 – 32,0 | 50 % | 0,9 | 0,421 | 1 |
| GA | K | 360 | 100 % | 0,0 % | 0,0 – 0,0 | 94 % | 0,1 | 0,409 | 1 |
| GA | S | 480 | 100 % | 0,6 % | 0,0 – 20,9 | 50 % | 3,1 | 0,352 | 1 |
| GA | D | 360 | 77 % | 24,9 % | 0,0 – 58,2 | 29 % | 9,2 | 0,370 | 307 |
| GA | spolu | 1200 | 93 % | 0,0 % | 0,0 – 20,9 | 57 % | 3,9 | 0,376 | 1 |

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
| greedy | D | so2200 | 67 % | 32,0 % | 17 % | – |
| náhodné | K | ut0730 | 100 % | 0,0 % | 52 % | 1,2 |
| náhodné | K | ut1300 | 100 % | 0,0 % | 83 % | 0,6 |
| náhodné | K | so2200 | 100 % | 0,0 % | 80 % | 0,8 |
| náhodné | S | ut0730 | 100 % | 63,0 % | 10 % | 10,7 |
| náhodné | S | ut1300 | 100 % | 26,1 % | 16 % | 11,3 |
| náhodné | S | so2200 | 100 % | 31,4 % | 35 % | 9,9 |
| náhodné | D | ut0730 | 62 % | 117,9 % | 3 % | 18,4 |
| náhodné | D | ut1300 | 62 % | 86,3 % | 4 % | 18,1 |
| náhodné | D | so2200 | 48 % | 101,1 % | 1 % | 13,5 |
| IV-R | K | ut0730 | 100 % | 0,0 % | 69 % | 0,3 |
| IV-R | K | ut1300 | 100 % | 0,0 % | 100 % | 0,0 |
| IV-R | K | so2200 | 100 % | 0,0 % | 100 % | 0,0 |
| IV-R | S | ut0730 | 100 % | 1,1 % | 38 % | 0,1 |
| IV-R | S | ut1300 | 100 % | 0,6 % | 50 % | 0,8 |
| IV-R | S | so2200 | 100 % | 5,2 % | 50 % | 0,0 |
| IV-R | D | ut0730 | 52 % | 30,6 % | 18 % | 0,7 |
| IV-R | D | ut1300 | 72 % | 57,0 % | 18 % | 6,2 |
| IV-R | D | so2200 | 67 % | 32,0 % | 17 % | 0,0 |
| GA | K | ut0730 | 100 % | 0,0 % | 83 % | 0,2 |
| GA | K | ut1300 | 100 % | 0,0 % | 100 % | 0,0 |
| GA | K | so2200 | 100 % | 0,0 % | 100 % | 0,0 |
| GA | S | ut0730 | 100 % | 1,1 % | 41 % | 4,0 |
| GA | S | ut1300 | 100 % | 0,0 % | 52 % | 2,9 |
| GA | S | so2200 | 100 % | 0,0 % | 57 % | 2,3 |
| GA | D | ut0730 | 75 % | 21,2 % | 37 % | 8,8 |
| GA | D | ut1300 | 86 % | 21,2 % | 30 % | 13,3 |
| GA | D | so2200 | 70 % | 26,3 % | 22 % | 4,9 |

## Wilcoxonov párový test

Medián Δ [%] cez behy pre každú inštanciu, párovo medzi metódami. „lepšia / horšia“ = počet inštancií, kde má prvá metóda menší / väčší medián Δ. Významne lepšia: p < 0,05 a viac inštancií „lepšia“ ako „horšia“.

| dvojica | skupina | inštancií | lepšia | horšia | p | významne lepšia |
|---|---|---|---|---|---|---|
| GA vs. IV-R | K | 18 | 1 | 0 | 0,32 | nie |
| GA vs. IV-R | S | 24 | 1 | 0 | 0,32 | nie |
| GA vs. IV-R | D | 17 | 8 | 0 | 0,012 | áno |
| GA vs. IV-R | spolu | 59 | 10 | 0 | 0,0051 | áno |
| GA vs. náhodné | K | 18 | 4 | 0 | 0,068 | nie |
| GA vs. náhodné | S | 24 | 14 | 0 | 0,00098 | áno |
| GA vs. náhodné | D | 17 | 14 | 0 | 0,00098 | áno |
| GA vs. náhodné | spolu | 59 | 32 | 0 | 8e-07 | áno |
| GA vs. greedy | K | 18 | 1 | 0 | 0,32 | nie |
| GA vs. greedy | S | 24 | 1 | 0 | 0,32 | nie |
| GA vs. greedy | D | 17 | 8 | 0 | 0,012 | áno |
| GA vs. greedy | spolu | 59 | 10 | 0 | 0,0051 | áno |
| IV-R vs. náhodné | K | 18 | 4 | 1 | 0,14 | nie |
| IV-R vs. náhodné | S | 24 | 14 | 0 | 0,00098 | áno |
| IV-R vs. náhodné | D | 17 | 9 | 1 | 0,0093 | áno |
| IV-R vs. náhodné | spolu | 59 | 27 | 2 | 5,9e-06 | áno |
| IV-R vs. greedy | K | 18 | 0 | 0 | 1 | nie |
| IV-R vs. greedy | S | 24 | 0 | 0 | 1 | nie |
| IV-R vs. greedy | D | 17 | 1 | 0 | 0,32 | nie |
| IV-R vs. greedy | spolu | 59 | 1 | 0 | 0,32 | nie |
| náhodné vs. greedy | K | 18 | 1 | 4 | 0,14 | nie |
| náhodné vs. greedy | S | 24 | 0 | 14 | 0,00098 | nie |
| náhodné vs. greedy | D | 17 | 1 | 9 | 0,0093 | nie |
| náhodné vs. greedy | spolu | 59 | 2 | 27 | 5,9e-06 | nie |

## Kritériá vhodnosti

| metóda | kritérium | hodnota | splnené |
|---|---|---|---|
| IV-R | 1. K a S prípustné v ≥ 95 % behov | K 100 %, S 100 % | áno |
| IV-R | 2. medián Δ ≤ 5 % | 0,00 % | áno |
| IV-R | 3. lepšia ako greedy aj náhodné (p < 0,05) v S a D | S vs. greedy: 0/0, p = 1; S vs. náhodné: 14/0, p = 0,00098; D vs. greedy: 1/0, p = 0,32; D vs. náhodné: 9/1, p = 0,0093 | nie |
| IV-R | 4. σ f na D < 19 min | 2,7 min (náhodné v tomto experimente 17,0) | áno |
| GA | 1. K a S prípustné v ≥ 95 % behov | K 100 %, S 100 % | áno |
| GA | 2. medián Δ ≤ 5 % | 0,00 % | áno |
| GA | 3. lepšia ako greedy aj náhodné (p < 0,05) v S a D | S vs. greedy: 1/0, p = 0,32; S vs. náhodné: 14/0, p = 0,00098; D vs. greedy: 8/0, p = 0,012; D vs. náhodné: 14/0, p = 0,00098 | nie |
| GA | 4. σ f na D < 19 min | 9,2 min (náhodné v tomto experimente 17,0) | áno |

## Správanie metód (priemer na beh)

| metóda | prípustní kandidáti | neprípustní | nedekódovateľní |
|---|---|---|---|
| greedy | 75,0 % | 25,0 % | 0,0 % |
| náhodné | 7,0 % | 26,1 % | 66,9 % |
| IV-R | 10,6 % | 73,4 % | 15,9 % |
| GA | 13,3 % | 31,4 % | 55,3 % |

- greedy – porušenia kandidátov: O1 15,0 %, O6 13,3 %
- náhodné – porušenia kandidátov: O3 66,9 %, O1 25,1 %, O6 15,8 %
- IV-R – porušenia kandidátov: O1 73,4 %, O6 30,1 %, O3 15,9 %
- GA – porušenia kandidátov: O3 55,3 %, O1 31,2 %, O6 14,0 %
- IV-R: reštarty 24,2, kroky 72,8 (zlepšujúce 20,5), prázdne okolia 18,6, None z operátorov 45,0 %, nedekódovateľné štarty 20,5.
- GA: generácie 21,2 (najlepšie riešenie v priemere v 2,8. generácii), kríženia s bodom 40,4 %, potomkovia lepší ako oba rodičia 23,2 z 249,0 vyhodnotených, kópie bez vyhodnotenia 268,5, nahradené duplicity 310,2, nedekódovateľní noví jedinci 523,5, None z operátorov 58,5 %.

## Konvergencia – medián Δ [%] po n vyhodnoteniach

| metóda | skupina | 10 | 20 | 50 | 100 | 200 | 500 | 1000 |
|---|---|---|---|---|---|---|---|---|
| greedy | K | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| greedy | S | 1,1 | 1,1 | 1,1 | 1,1 | 1,1 | 1,1 | 1,1 |
| greedy | D | 57,0 | 57,0 | 57,0 | 57,0 | 57,0 | 57,0 | 57,0 |
| náhodné | K | 219,7 | 40,5 | 12,8 | 10,5 | 0,0 | 0,0 | 0,0 |
| náhodné | S | ∞ | 187,6 | 103,3 | 94,5 | 87,7 | 69,3 | 49,7 |
| náhodné | D | ∞ | ∞ | ∞ | ∞ | ∞ | 128,6 | 99,8 |
| IV-R | K | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| IV-R | S | 1,1 | 1,1 | 1,1 | 1,1 | 1,1 | 1,1 | 1,1 |
| IV-R | D | 40,7 | 33,2 | 33,2 | 33,2 | 33,2 | 33,2 | 33,2 |
| GA | K | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| GA | S | 1,1 | 1,1 | 1,1 | 1,1 | 1,1 | 1,1 | 0,6 |
| GA | D | 57,0 | 57,0 | 57,0 | 57,0 | 39,0 | 32,0 | 24,9 |
