# Porovnanie v2 (finálne riešenie) a v3 (orezávanie podľa dosiahnuteľnosti) – testovacia sada (60 inštancií)

60 riešiteľných inštancií, 20 seedov (greedy 1 beh), rozpočet 1 000 vyhodnotení. Δ = (f − f_opt) / f_opt, neprípustný beh má Δ = ∞. Vygenerované skriptom `scripts/porovnaj_v2_v3.py`.

## 1. Kvalita, stabilita a čas

| metóda | skupina | behov | prípustné | medián Δ [%] | úspešnosť | σ f [min] | medián času [s] |
|---|---|---|---|---|---|---|---|
| greedy (v2) | K | 18 | 100,0 % | 0,0 | 88,9 % | – | 0,02 |
| greedy (v2) | S | 24 | 100,0 % | 1,1 | 45,8 % | – | 0,01 |
| greedy (v2) | D | 18 | 66,7 % | 45,1 | 22,2 % | – | 0,01 |
| greedy (v2) | spolu | 60 | 90,0 % | 0,0 | 51,7 % | – | 0,01 |
| náhodné (v2) | K | 360 | 100,0 % | 0,0 | 100,0 % | 0,0 | 0,36 |
| náhodné (v2) | S | 480 | 100,0 % | 0,0 | 69,6 % | 1,6 | 0,67 |
| náhodné (v2) | D | 360 | 97,2 % | 0,0 | 57,2 % | 4,2 | 0,76 |
| náhodné (v2) | spolu | 1200 | 99,2 % | 0,0 | 75,0 % | 1,9 | 0,66 |
| ILS (v2) | K | 360 | 100,0 % | 0,0 | 100,0 % | 0,0 | 2,54 |
| ILS (v2) | S | 480 | 100,0 % | 0,0 | 74,8 % | 2,7 | 3,28 |
| ILS (v2) | D | 360 | 93,1 % | 0,0 | 73,9 % | 4,6 | 4,60 |
| ILS (v2) | spolu | 1200 | 97,9 % | 0,0 | 82,1 % | 2,4 | 3,44 |
| mGA (v2) | K | 360 | 100,0 % | 0,0 | 100,0 % | 0,0 | 0,71 |
| mGA (v2) | S | 480 | 100,0 % | 0,0 | 83,5 % | 1,0 | 1,01 |
| mGA (v2) | D | 360 | 96,1 % | 0,0 | 85,8 % | 2,0 | 1,37 |
| mGA (v2) | spolu | 1200 | 98,8 % | 0,0 | 89,2 % | 1,0 | 0,98 |
| IV-R (v2) | K | 360 | 100,0 % | 0,0 | 89,4 % | 0,1 | 0,60 |
| IV-R (v2) | S | 480 | 100,0 % | 1,1 | 45,8 % | 0,6 | 0,62 |
| IV-R (v2) | D | 360 | 68,6 % | 32,0 | 23,6 % | 4,9 | 0,66 |
| IV-R (v2) | spolu | 1200 | 90,6 % | 0,0 | 52,2 % | 1,5 | 0,63 |
| GA (v2) | K | 360 | 100,0 % | 0,0 | 95,3 % | 0,1 | 0,60 |
| GA (v2) | S | 480 | 100,0 % | 1,1 | 49,4 % | 2,9 | 0,63 |
| GA (v2) | D | 360 | 83,3 % | 21,2 | 35,0 % | 8,7 | 0,64 |
| GA (v2) | spolu | 1200 | 95,0 % | 0,0 | 58,8 % | 3,7 | 0,62 |
| náhodné (v3) | K | 360 | 100,0 % | 0,0 | 100,0 % | 0,0 | 0,86 |
| náhodné (v3) | S | 480 | 100,0 % | 0,0 | 71,0 % | 1,3 | 1,37 |
| náhodné (v3) | D | 360 | 100,0 % | 0,0 | 77,5 % | 1,6 | 1,13 |
| náhodné (v3) | spolu | 1200 | 100,0 % | 0,0 | 81,7 % | 1,0 | 1,22 |
| ILS (v3) | K | 360 | 100,0 % | 0,0 | 100,0 % | 0,0 | 2,78 |
| ILS (v3) | S | 480 | 100,0 % | 0,0 | 87,3 % | 1,5 | 3,43 |
| ILS (v3) | D | 360 | 95,8 % | 0,0 | 84,2 % | 0,9 | 3,72 |
| ILS (v3) | spolu | 1200 | 98,8 % | 0,0 | 90,2 % | 0,9 | 3,41 |
| mGA (v3) | K | 360 | 100,0 % | 0,0 | 100,0 % | 0,0 | 1,52 |
| mGA (v3) | S | 480 | 100,0 % | 0,0 | 87,3 % | 0,9 | 1,57 |
| mGA (v3) | D | 360 | 100,0 % | 0,0 | 87,2 % | 1,0 | 1,42 |
| mGA (v3) | spolu | 1200 | 100,0 % | 0,0 | 91,1 % | 0,7 | 1,51 |

## 2. v3 proti v2 (rovnaká metóda)

Lepšie / horšie = počet inštancií, kde má v3 menší / väčší medián Δ. p_Holm cez 3 metódy × 3 skupiny.

| metóda | skupina | lepšie / horšie | p | p_Holm | významne |
|---|---|---|---|---|---|
| náhodné | S | 1 / 1 | 0,65 | 0,65 | nie |
| náhodné | D | 7 / 2 | 0,051 | 0,35 | nie |
| náhodné | spolu | 8 / 3 | 0,041 | 0,33 | nie |
| ILS | S | 4 / 0 | 0,068 | 0,41 | nie |
| ILS | D | 3 / 0 | 0,11 | 0,44 | nie |
| ILS | spolu | 7 / 0 | 0,018 | 0,16 | nie |
| mGA | S | 2 / 0 | 0,18 | 0,54 | nie |
| mGA | D | 2 / 1 | 0,29 | 0,57 | nie |
| mGA | spolu | 4 / 1 | 0,08 | 0,41 | nie |

## 3. v3: Wilcoxon s Holmovou korekciou (6 dvojíc metód v skupine)

| dvojica | skupina | lepšia / horšia | p_Holm | významne lepšia |
|---|---|---|---|---|
| ILS vs. greedy | S | 13 / 0 | 0,0088 | áno |
| ILS vs. greedy | D | 13 / 0 | 0,0059 | áno |
| ILS vs. greedy | spolu | 28 / 0 | 2,3e-05 | áno |
| ILS vs. náhodné | S | 5 / 1 | 0,69 | nie |
| ILS vs. náhodné | D | 0 / 1 | 0,36 | nie |
| ILS vs. náhodné | spolu | 5 / 2 | 0,87 | nie |
| ILS vs. mGA | S | 1 / 1 | 0,69 | nie |
| ILS vs. mGA | D | 0 / 3 | 0,33 | nie |
| ILS vs. mGA | spolu | 1 / 4 | 0,45 | nie |
| mGA vs. greedy | S | 12 / 0 | 0,011 | áno |
| mGA vs. greedy | D | 14 / 0 | 0,0058 | áno |
| mGA vs. greedy | spolu | 28 / 0 | 2,3e-05 | áno |
| mGA vs. náhodné | S | 6 / 0 | 0,083 | nie |
| mGA vs. náhodné | D | 2 / 0 | 0,36 | nie |
| mGA vs. náhodné | spolu | 8 / 0 | 0,035 | áno |
| mGA vs. ILS | S | 1 / 1 | 0,69 | nie |
| mGA vs. ILS | D | 3 / 0 | 0,33 | nie |
| mGA vs. ILS | spolu | 4 / 1 | 0,45 | nie |

## 4. Kritériá vhodnosti (stanovené vopred) – v3

Kritérium 3: významne lepšia ako greedy aj náhodné (v3) v S a D (Holm cez 6 dvojíc v skupine).

| metóda | kritérium | hodnota | splnené |
|---|---|---|---|
| ILS | 1. K a S prípustné ≥ 95 % | 100,0 % | áno |
| ILS | 2. medián Δ ≤ 5 % | 0,0 % | áno |
| ILS | 3. významne lepšia ako greedy aj náhodné v S a D | S vs. greedy: 13/0, p_Holm = 0,0088; S vs. náhodné: 5/1, p_Holm = 0,69; D vs. greedy: 13/0, p_Holm = 0,0059; D vs. náhodné: 0/1, p_Holm = 0,36 | nie |
| ILS | 4. σ f na D < 19 min | 0,9 min (náhodné 1,6) | áno |
| ILS | 5. riešiteľné D prípustné ≥ 95 % | 95,8 % | áno |
| mGA | 1. K a S prípustné ≥ 95 % | 100,0 % | áno |
| mGA | 2. medián Δ ≤ 5 % | 0,0 % | áno |
| mGA | 3. významne lepšia ako greedy aj náhodné v S a D | S vs. greedy: 12/0, p_Holm = 0,011; S vs. náhodné: 6/0, p_Holm = 0,083; D vs. greedy: 14/0, p_Holm = 0,0058; D vs. náhodné: 2/0, p_Holm = 0,36 | nie |
| mGA | 4. σ f na D < 19 min | 1,0 min (náhodné 1,6) | áno |
| mGA | 5. riešiteľné D prípustné ≥ 95 % | 100,0 % | áno |

## 5. Doplnková analýza k bodu 3 (nie je to kritérium, iba vysvetlenie)

Mediánový test v bode 3 rozhoduje iba o inštanciách, kde sa mediány metód líšia; na väčšine
inštancií je medián oboch metód 0 %. Doplnok porovnáva **úspešnosť na inštanciu** (podiel behov, ktoré našli optimum) proti náhodnému hľadaniu (v3), párový Wilcoxon. p bez korekcie a p_Holm cez 4 testy (ILS a mGA × S a D) v danej sade.

| sada | metóda | skupina | úspešnosť metódy / náhodné | lepšia / horšia | p | p_Holm |
|---|---|---|---|---|---|---|
| táto sada | ILS | S | 87,3 % / 71,0 % | 10 / 2 | 0,012 | 0,023 |
| táto sada | ILS | D | 84,2 % / 77,5 % | 8 / 1 | 0,037 | 0,037 |
| táto sada | mGA | S | 87,3 % / 71,0 % | 11 / 0 | 0,0033 | 0,013 |
| táto sada | mGA | D | 87,2 % / 77,5 % | 9 / 0 | 0,0075 | 0,022 |
| obe sady spolu | ILS | S | 85,2 % / 70,1 % | 19 / 2 | 0,00021 | 0,00078 |
| obe sady spolu | ILS | D | 80,7 % / 70,3 % | 14 / 3 | 0,028 | 0,028 |
| obe sady spolu | mGA | S | 84,6 % / 70,1 % | 18 / 0 | 0,0002 | 0,00078 |
| obe sady spolu | mGA | D | 86,2 % / 70,3 % | 15 / 0 | 0,00064 | 0,0013 |

Kontrola f ≥ f_opt (v2): v poriadku (6060 behov).
Kontrola f ≥ f_opt (v3): v poriadku (3660 behov).
