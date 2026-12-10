# Porovnanie v2 (finálne riešenie) a v3 (orezávanie podľa dosiahnuteľnosti) – potvrdzujúca sada (60 nových inštancií)

60 riešiteľných inštancií, 20 seedov (greedy 1 beh), rozpočet 1 000 vyhodnotení. Δ = (f − f_opt) / f_opt, neprípustný beh má Δ = ∞. Vygenerované skriptom `scripts/porovnaj_v2_v3.py`.

## 1. Kvalita, stabilita a čas

| metóda | skupina | behov | prípustné | medián Δ [%] | úspešnosť | σ f [min] | medián času [s] |
|---|---|---|---|---|---|---|---|
| greedy (v2) | K | 18 | 100,0 % | 0,0 | 72,2 % | – | 0,01 |
| greedy (v2) | S | 24 | 100,0 % | 0,0 | 54,2 % | – | 0,01 |
| greedy (v2) | D | 18 | 88,9 % | 60,5 | 22,2 % | – | 0,01 |
| greedy (v2) | spolu | 60 | 96,7 % | 0,9 | 50,0 % | – | 0,01 |
| náhodné (v2) | K | 360 | 100,0 % | 0,0 | 81,7 % | 0,1 | 0,43 |
| náhodné (v2) | S | 480 | 100,0 % | 0,0 | 70,6 % | 0,9 | 0,46 |
| náhodné (v2) | D | 360 | 96,4 % | 0,9 | 48,9 % | 2,8 | 0,55 |
| náhodné (v2) | spolu | 1200 | 98,9 % | 0,0 | 67,4 % | 1,2 | 0,48 |
| ILS (v2) | K | 360 | 100,0 % | 0,0 | 86,4 % | 0,1 | 2,25 |
| ILS (v2) | S | 480 | 100,0 % | 0,0 | 79,6 % | 1,0 | 3,10 |
| ILS (v2) | D | 360 | 92,2 % | 0,0 | 61,1 % | 5,3 | 3,12 |
| ILS (v2) | spolu | 1200 | 97,7 % | 0,0 | 76,1 % | 2,0 | 2,82 |
| mGA (v2) | K | 360 | 100,0 % | 0,0 | 87,8 % | 0,1 | 0,61 |
| mGA (v2) | S | 480 | 100,0 % | 0,0 | 81,7 % | 0,5 | 0,80 |
| mGA (v2) | D | 360 | 99,4 % | 0,0 | 75,3 % | 1,8 | 1,02 |
| mGA (v2) | spolu | 1200 | 99,8 % | 0,0 | 81,6 % | 0,8 | 0,79 |
| IV-R (v2) | K | 360 | 100,0 % | 0,0 | 73,1 % | 0,6 | 0,48 |
| IV-R (v2) | S | 480 | 100,0 % | 0,0 | 64,6 % | 3,0 | 0,50 |
| IV-R (v2) | D | 360 | 88,9 % | 52,7 | 22,2 % | 1,7 | 0,42 |
| IV-R (v2) | spolu | 1200 | 96,7 % | 0,0 | 54,4 % | 1,9 | 0,46 |
| GA (v2) | K | 360 | 100,0 % | 0,0 | 74,2 % | 0,9 | 0,44 |
| GA (v2) | S | 480 | 100,0 % | 0,0 | 67,7 % | 2,0 | 0,44 |
| GA (v2) | D | 360 | 89,7 % | 21,7 | 29,2 % | 13,0 | 0,41 |
| GA (v2) | spolu | 1200 | 96,9 % | 0,0 | 58,1 % | 4,8 | 0,44 |
| náhodné (v3) | K | 360 | 100,0 % | 0,0 | 79,7 % | 0,1 | 1,02 |
| náhodné (v3) | S | 480 | 100,0 % | 0,0 | 69,2 % | 1,0 | 1,00 |
| náhodné (v3) | D | 360 | 100,0 % | 0,0 | 63,1 % | 1,4 | 0,98 |
| náhodné (v3) | spolu | 1200 | 100,0 % | 0,0 | 70,5 % | 0,8 | 1,00 |
| ILS (v3) | K | 360 | 100,0 % | 0,0 | 89,4 % | 0,1 | 2,31 |
| ILS (v3) | S | 480 | 100,0 % | 0,0 | 83,1 % | 0,6 | 3,03 |
| ILS (v3) | D | 360 | 100,0 % | 0,0 | 77,2 % | 3,0 | 3,07 |
| ILS (v3) | spolu | 1200 | 100,0 % | 0,0 | 83,2 % | 1,2 | 2,75 |
| mGA (v3) | K | 360 | 100,0 % | 0,0 | 88,1 % | 0,1 | 1,17 |
| mGA (v3) | S | 480 | 100,0 % | 0,0 | 81,9 % | 0,4 | 1,35 |
| mGA (v3) | D | 360 | 100,0 % | 0,0 | 85,3 % | 1,0 | 1,16 |
| mGA (v3) | spolu | 1200 | 100,0 % | 0,0 | 84,8 % | 0,5 | 1,23 |

## 2. v3 proti v2 (rovnaká metóda)

Lepšie / horšie = počet inštancií, kde má v3 menší / väčší medián Δ. p_Holm cez 3 metódy × 3 skupiny.

| metóda | skupina | lepšie / horšie | p | p_Holm | významne |
|---|---|---|---|---|---|
| náhodné | S | 2 / 1 | 0,59 | 1 | nie |
| náhodné | D | 4 / 1 | 0,14 | 0,76 | nie |
| náhodné | spolu | 6 / 2 | 0,12 | 0,76 | nie |
| ILS | S | 2 / 0 | 0,18 | 0,76 | nie |
| ILS | D | 4 / 0 | 0,068 | 0,54 | nie |
| ILS | spolu | 7 / 0 | 0,018 | 0,16 | nie |
| mGA | S | 1 / 2 | 1 | 1 | nie |
| mGA | D | 3 / 0 | 0,11 | 0,76 | nie |
| mGA | spolu | 5 / 2 | 0,24 | 0,76 | nie |

## 3. v3: Wilcoxon s Holmovou korekciou (6 dvojíc metód v skupine)

| dvojica | skupina | lepšia / horšia | p_Holm | významne lepšia |
|---|---|---|---|---|
| ILS vs. greedy | S | 10 / 0 | 0,03 | áno |
| ILS vs. greedy | D | 13 / 0 | 0,0088 | áno |
| ILS vs. greedy | spolu | 27 / 0 | 3,4e-05 | áno |
| ILS vs. náhodné | S | 6 / 0 | 0,083 | nie |
| ILS vs. náhodné | D | 6 / 0 | 0,055 | nie |
| ILS vs. náhodné | spolu | 14 / 0 | 0,0029 | áno |
| ILS vs. mGA | S | 1 / 0 | 0,32 | nie |
| ILS vs. mGA | D | 1 / 1 | 0,65 | nie |
| ILS vs. mGA | spolu | 3 / 2 | 0,35 | nie |
| mGA vs. greedy | S | 10 / 0 | 0,03 | áno |
| mGA vs. greedy | D | 13 / 0 | 0,0088 | áno |
| mGA vs. greedy | spolu | 26 / 0 | 4,1e-05 | áno |
| mGA vs. náhodné | S | 5 / 0 | 0,086 | nie |
| mGA vs. náhodné | D | 7 / 0 | 0,054 | nie |
| mGA vs. náhodné | spolu | 14 / 0 | 0,0029 | áno |
| mGA vs. ILS | S | 0 / 1 | 0,32 | nie |
| mGA vs. ILS | D | 1 / 1 | 0,65 | nie |
| mGA vs. ILS | spolu | 2 / 3 | 0,35 | nie |

## 4. Kritériá vhodnosti (stanovené vopred) – v3

Kritérium 3: významne lepšia ako greedy aj náhodné (v3) v S a D (Holm cez 6 dvojíc v skupine).

| metóda | kritérium | hodnota | splnené |
|---|---|---|---|
| ILS | 1. K a S prípustné ≥ 95 % | 100,0 % | áno |
| ILS | 2. medián Δ ≤ 5 % | 0,0 % | áno |
| ILS | 3. významne lepšia ako greedy aj náhodné v S a D | S vs. greedy: 10/0, p_Holm = 0,03; S vs. náhodné: 6/0, p_Holm = 0,083; D vs. greedy: 13/0, p_Holm = 0,0088; D vs. náhodné: 6/0, p_Holm = 0,055 | nie |
| ILS | 4. σ f na D < 19 min | 3,0 min (náhodné 1,4) | áno |
| ILS | 5. riešiteľné D prípustné ≥ 95 % | 100,0 % | áno |
| mGA | 1. K a S prípustné ≥ 95 % | 100,0 % | áno |
| mGA | 2. medián Δ ≤ 5 % | 0,0 % | áno |
| mGA | 3. významne lepšia ako greedy aj náhodné v S a D | S vs. greedy: 10/0, p_Holm = 0,03; S vs. náhodné: 5/0, p_Holm = 0,086; D vs. greedy: 13/0, p_Holm = 0,0088; D vs. náhodné: 7/0, p_Holm = 0,054 | nie |
| mGA | 4. σ f na D < 19 min | 1,0 min (náhodné 1,4) | áno |
| mGA | 5. riešiteľné D prípustné ≥ 95 % | 100,0 % | áno |

## 5. Doplnková analýza k bodu 3 (nie je to kritérium, iba vysvetlenie)

Mediánový test v bode 3 rozhoduje iba o inštanciách, kde sa mediány metód líšia; na väčšine
inštancií je medián oboch metód 0 %. Doplnok porovnáva **úspešnosť na inštanciu** (podiel behov, ktoré našli optimum) proti náhodnému hľadaniu (v3), párový Wilcoxon. p bez korekcie a p_Holm cez 4 testy (ILS a mGA × S a D) v danej sade.

| sada | metóda | skupina | úspešnosť metódy / náhodné | lepšia / horšia | p | p_Holm |
|---|---|---|---|---|---|---|
| táto sada | ILS | S | 83,1 % / 69,2 % | 9 / 0 | 0,0077 | 0,031 |
| táto sada | ILS | D | 77,2 % / 63,1 % | 6 / 2 | 0,16 | 0,16 |
| táto sada | mGA | S | 81,9 % / 69,2 % | 7 / 0 | 0,018 | 0,053 |
| táto sada | mGA | D | 85,3 % / 63,1 % | 6 / 0 | 0,027 | 0,055 |
| obe sady spolu | ILS | S | 85,2 % / 70,1 % | 19 / 2 | 0,00021 | 0,00078 |
| obe sady spolu | ILS | D | 80,7 % / 70,3 % | 14 / 3 | 0,028 | 0,028 |
| obe sady spolu | mGA | S | 84,6 % / 70,1 % | 18 / 0 | 0,0002 | 0,00078 |
| obe sady spolu | mGA | D | 86,2 % / 70,3 % | 15 / 0 | 0,00064 | 0,0013 |

Kontrola f ≥ f_opt (v2): v poriadku (6060 behov).
Kontrola f ≥ f_opt (v3): v poriadku (3660 behov).
