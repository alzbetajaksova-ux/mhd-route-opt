# Finálny experiment (4. fáza)

Vygenerované skriptom `scripts/run_final.py` z výsledkov v `results/final/<časť>/`. Δ = (f − f_opt) / f_opt · 100 % voči presnému optimu (RAPTOR); neprípustný beh má Δ = ∞. Úspešnosť = podiel behov s f − f_opt ≤ 0,01 min. Podiel prípustných iba na riešiteľných inštanciách. Vo všetkých častiach skontrolované, že žiadny beh nemá f < f_opt.

## 1. Hlavné porovnanie

60 testovacích inštancií (všetky riešiteľné), greedy 1 beh, ostatné metódy 20 behov, 1 000 vyhodnotení, pokuta podľa miery porušenia (μ = 100 min). Náhodné hľadanie používa generátor v2; IV-R a GA sú verzie 3 (operátory v1). Úplné tabuľky: `results/final/hlavne/experimenty_summary.md`.

### Kvalita, stabilita a čas

| metóda | skupina | prípustné | medián Δ | IQR Δ [%] | úspešnosť | σ f [min] | medián času [s] |
|---|---|---|---|---|---|---|---|
| greedy | K | 100 % | 0,0 % | 0,0 – 0,0 | 89 % | – | 0,02 |
| greedy | S | 100 % | 1,1 % | 0,0 – 22,1 | 46 % | – | 0,01 |
| greedy | D | 67 % | 45,1 % | 11,7 – ∞ | 22 % | – | 0,01 |
| greedy | spolu | 90 % | 0,0 % | 0,0 – 32,3 | 52 % | – | 0,01 |
| náhodné | K | 100 % | 0,0 % | 0,0 – 0,0 | 100 % | 0,0 | 0,36 |
| náhodné | S | 100 % | 0,0 % | 0,0 – 7,7 | 70 % | 1,6 | 0,67 |
| náhodné | D | 97 % | 0,0 % | 0,0 – 12,1 | 57 % | 4,0 | 0,76 |
| náhodné | spolu | 99 % | 0,0 % | 0,0 – 0,2 | 75 % | 1,8 | 0,66 |
| ILS | K | 100 % | 0,0 % | 0,0 – 0,0 | 100 % | 0,0 | 2,54 |
| ILS | S | 100 % | 0,0 % | 0,0 – 1,1 | 75 % | 2,6 | 3,28 |
| ILS | D | 93 % | 0,0 % | 0,0 – 3,5 | 74 % | 4,2 | 4,60 |
| ILS | spolu | 98 % | 0,0 % | 0,0 – 0,0 | 82 % | 2,3 | 3,44 |
| mGA | K | 100 % | 0,0 % | 0,0 – 0,0 | 100 % | 0,0 | 0,71 |
| mGA | S | 100 % | 0,0 % | 0,0 – 0,0 | 84 % | 1,0 | 1,01 |
| mGA | D | 96 % | 0,0 % | 0,0 – 0,0 | 86 % | 1,8 | 1,37 |
| mGA | spolu | 99 % | 0,0 % | 0,0 – 0,0 | 89 % | 0,9 | 0,98 |
| IV-R | K | 100 % | 0,0 % | 0,0 – 0,0 | 89 % | 0,1 | 0,60 |
| IV-R | S | 100 % | 1,1 % | 0,0 – 20,9 | 46 % | 0,6 | 0,62 |
| IV-R | D | 69 % | 32,0 % | 8,5 – ∞ | 24 % | 3,4 | 0,66 |
| IV-R | spolu | 91 % | 0,0 % | 0,0 – 30,6 | 52 % | 1,2 | 0,63 |
| GA | K | 100 % | 0,0 % | 0,0 – 0,0 | 95 % | 0,1 | 0,60 |
| GA | S | 100 % | 1,1 % | 0,0 – 20,9 | 49 % | 2,9 | 0,63 |
| GA | D | 83 % | 21,2 % | 0,0 – 66,6 | 35 % | 7,9 | 0,64 |
| GA | spolu | 95 % | 0,0 % | 0,0 – 20,9 | 59 % | 3,5 | 0,62 |

### Friedmanov test (priemerné poradie, 1 = najlepšia)

| skupina | inštancií | χ² | p | greedy | náhodné | ILS | mGA | IV-R | GA |
|---|---|---|---|---|---|---|---|---|---|
| K | 18 | 8,5 | 0,13 | 3,69 | 3,36 | 3,36 | 3,36 | 3,69 | 3,53 |
| S | 24 | 38,4 | 3,1e-07 | 4,19 | 3,15 | 2,81 | 2,67 | 4,19 | 4,00 |
| D | 18 | 56,5 | 6,5e-11 | 4,81 | 2,78 | 2,42 | 2,19 | 4,72 | 4,08 |
| spolu | 60 | 101,7 | 2,3e-20 | 4,22 | 3,10 | 2,86 | 2,73 | 4,20 | 3,88 |

### Wilcoxon s Holmovou korekciou – vlastné prístupy proti ostatným

Lepšia / horšia = počet inštancií s menším / väčším mediánom Δ; p_Holm cez všetkých 15 dvojíc metód v skupine.

| dvojica | skupina | lepšia / horšia | p_Holm | významne lepšia |
|---|---|---|---|---|
| ILS vs. greedy | K | 2 / 0 | 1 | nie |
| ILS vs. greedy | S | 11 / 0 | 0,04995 | áno |
| ILS vs. greedy | D | 13 / 0 | 0,022 | áno |
| ILS vs. greedy | spolu | 26 / 0 | 0,00012 | áno |
| ILS vs. náhodné | K | 0 / 0 | 1 | nie |
| ILS vs. náhodné | S | 5 / 3 | 0,98 | nie |
| ILS vs. náhodné | D | 5 / 2 | 0,93 | nie |
| ILS vs. náhodné | spolu | 10 / 5 | 0,7 | nie |
| ILS vs. IV-R | K | 2 / 0 | 1 | nie |
| ILS vs. IV-R | S | 11 / 0 | 0,04995 | áno |
| ILS vs. IV-R | D | 13 / 0 | 0,022 | áno |
| ILS vs. IV-R | spolu | 26 / 0 | 0,00012 | áno |
| ILS vs. GA | K | 1 / 0 | 1 | nie |
| ILS vs. GA | S | 11 / 0 | 0,04995 | áno |
| ILS vs. GA | D | 12 / 0 | 0,022 | áno |
| ILS vs. GA | spolu | 24 / 0 | 0,0002 | áno |
| mGA vs. greedy | K | 2 / 0 | 1 | nie |
| mGA vs. greedy | S | 11 / 0 | 0,04995 | áno |
| mGA vs. greedy | D | 13 / 0 | 0,022 | áno |
| mGA vs. greedy | spolu | 26 / 0 | 0,00012 | áno |
| mGA vs. náhodné | K | 0 / 0 | 1 | nie |
| mGA vs. náhodné | S | 5 / 0 | 0,26 | nie |
| mGA vs. náhodné | D | 8 / 0 | 0,07 | nie |
| mGA vs. náhodné | spolu | 13 / 0 | 0,0088 | áno |
| mGA vs. IV-R | K | 2 / 0 | 1 | nie |
| mGA vs. IV-R | S | 11 / 0 | 0,04995 | áno |
| mGA vs. IV-R | D | 13 / 0 | 0,022 | áno |
| mGA vs. IV-R | spolu | 26 / 0 | 0,00012 | áno |
| mGA vs. GA | K | 1 / 0 | 1 | nie |
| mGA vs. GA | S | 11 / 0 | 0,04995 | áno |
| mGA vs. GA | D | 12 / 1 | 0,037 | áno |
| mGA vs. GA | spolu | 24 / 1 | 0,00041 | áno |
| mGA vs. ILS | K | 0 / 0 | 1 | nie |
| mGA vs. ILS | S | 3 / 1 | 0,98 | nie |
| mGA vs. ILS | D | 3 / 1 | 0,93 | nie |
| mGA vs. ILS | spolu | 6 / 2 | 0,7 | nie |

### Kritériá vhodnosti (stanovené vopred)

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

### Správanie metód

- ILS: štart greedy 81 %, generator 19 %; perturbácie 56,8, kroky 85,9 (zlepšujúce 58,7, horšie prijaté 0,0), prázdne okolia 17,0; pôvod najlepšieho riešenia: greedy 57 %, perturbacia 28 %, lokalne 11 %, generator 4 %; None z operátorov 43,2 % (`pridaj_prvy_usek` 94,0 %, `odober_prestup` 76,2 %, `vymen_linku` 68,8 %).
- mGA: generácie 38,5 (najlepšie riešenie v priemere v 3,3. generácii), potomkovia lepší ako oba rodičia 15,0 z 336,3 vyhodnotených, lokálne hľadanie 38,0× (365,8 vyhodnotení, 26,6 zlepšení), obnovy populácie 6,9, nahradené duplicity 207,9; pôvod najlepšieho riešenia: greedy 54 %, ls 31 %, potomok 8 %, populacia 4 %, novy 3 %; None z operátorov 47,3 % (`odober_prestup` 93,6 %, `pridaj_prvy_usek` 85,3 %, `oprav_o1` 80,1 %).

## 2. Ablácia: operátory a generátor (v1 / v2) × pokuta (počet / miera)

ILS a mGA, 42 inštancií S a D, 10 seedov, 1 000 vyhodnotení. v1 = operátory a generátor 3. fázy, v2 = iba dekódovateľné úseky (kap. 4.3); pocet = g = f + λ·V, miera = navyše μ·M.

| metóda | operátory + pokuta | skupina | prípustné | medián Δ | úspešnosť | nedekódovateľní kandidáti | medián času [s] |
|---|---|---|---|---|---|---|---|
| ILS | v1 + pocet | S | 100,0 % | 1,1 % | 46 % | 27,7 % | 0,75 |
| ILS | v1 + pocet | D | 77,2 % | 29,5 % | 23 % | 38,0 % | 0,94 |
| ILS | v1 + pocet | spolu | 90,2 % | 13,6 % | 36 % | 32,1 % | 0,80 |
| ILS | v1 + miera | S | 100,0 % | 1,1 % | 46 % | 27,4 % | 0,76 |
| ILS | v1 + miera | D | 70,6 % | 32,0 % | 23 % | 40,6 % | 0,97 |
| ILS | v1 + miera | spolu | 87,4 % | 15,7 % | 36 % | 33,1 % | 0,86 |
| ILS | v2 + pocet | S | 100,0 % | 0,0 % | 73 % | 0,0 % | 3,92 |
| ILS | v2 + pocet | D | 94,4 % | 0,0 % | 79 % | 0,0 % | 4,55 |
| ILS | v2 + pocet | spolu | 97,6 % | 0,0 % | 76 % | 0,0 % | 4,30 |
| ILS | v2 + miera | S | 100,0 % | 0,0 % | 74 % | 0,0 % | 3,92 |
| ILS | v2 + miera | D | 93,9 % | 0,0 % | 78 % | 0,0 % | 4,99 |
| ILS | v2 + miera | spolu | 97,4 % | 0,0 % | 76 % | 0,0 % | 4,43 |
| mGA | v1 + pocet | S | 100,0 % | 1,1 % | 48 % | 30,8 % | 0,65 |
| mGA | v1 + pocet | D | 77,2 % | 30,6 % | 27 % | 36,9 % | 0,63 |
| mGA | v1 + pocet | spolu | 90,2 % | 11,5 % | 39 % | 33,5 % | 0,64 |
| mGA | v1 + miera | S | 100,0 % | 1,1 % | 48 % | 30,6 % | 0,65 |
| mGA | v1 + miera | D | 80,0 % | 27,2 % | 33 % | 36,2 % | 0,63 |
| mGA | v1 + miera | spolu | 91,4 % | 8,5 % | 41 % | 33,0 % | 0,64 |
| mGA | v2 + pocet | S | 100,0 % | 0,0 % | 83 % | 0,0 % | 1,20 |
| mGA | v2 + pocet | D | 97,8 % | 0,0 % | 90 % | 0,0 % | 1,25 |
| mGA | v2 + pocet | spolu | 99,0 % | 0,0 % | 86 % | 0,0 % | 1,21 |
| mGA | v2 + miera | S | 100,0 % | 0,0 % | 82 % | 0,0 % | 1,18 |
| mGA | v2 + miera | D | 95,6 % | 0,0 % | 87 % | 0,0 % | 1,22 |
| mGA | v2 + miera | spolu | 98,1 % | 0,0 % | 84 % | 0,0 % | 1,20 |

Wilcoxon (mediány Δ na inštanciu, S a D spolu): plná verzia v2 + miera proti ostatným kombináciám, Holmova korekcia cez 3 porovnania na metódu.

| metóda | porovnanie | lepšia / horšia | p_Holm | v2 + miera významne lepšia |
|---|---|---|---|---|
| ILS | v2 + miera vs. v1 + pocet | 25 / 0 | 3,7e-05 | áno |
| ILS | v2 + miera vs. v1 + miera | 25 / 0 | 3,7e-05 | áno |
| ILS | v2 + miera vs. v2 + pocet | 4 / 3 | 0,87 | nie |
| mGA | v2 + miera vs. v1 + pocet | 24 / 0 | 5,5e-05 | áno |
| mGA | v2 + miera vs. v1 + miera | 23 / 0 | 5,5e-05 | áno |
| mGA | v2 + miera vs. v2 + pocet | 1 / 3 | 0,14 | nie |

## 3. Citlivosť na rozpočet

Náhodné hľadanie (generátor v2), ILS a mGA, 42 inštancií S a D, 10 seedov.

| metóda | rozpočet | skupina | prípustné | medián Δ | úspešnosť | medián času [s] |
|---|---|---|---|---|---|---|
| náhodné | 250 | S | 100,0 % | 0,0 % | 54 % | 0,29 |
| náhodné | 250 | D | 93,3 % | 7,2 % | 36 % | 0,31 |
| náhodné | 1000 | S | 100,0 % | 0,0 % | 69 % | 0,74 |
| náhodné | 1000 | D | 96,1 % | 0,0 % | 59 % | 0,87 |
| náhodné | 4000 | S | 100,0 % | 0,0 % | 80 % | 1,97 |
| náhodné | 4000 | D | 100,0 % | 0,0 % | 76 % | 1,85 |
| ILS | 250 | S | 100,0 % | 0,0 % | 59 % | 1,03 |
| ILS | 250 | D | 92,8 % | 0,0 % | 56 % | 1,15 |
| ILS | 1000 | S | 100,0 % | 0,0 % | 74 % | 3,92 |
| ILS | 1000 | D | 93,9 % | 0,0 % | 78 % | 5,15 |
| ILS | 4000 | S | 100,0 % | 0,0 % | 89 % | 14,06 |
| ILS | 4000 | D | 95,0 % | 0,0 % | 83 % | 19,22 |
| mGA | 250 | S | 100,0 % | 0,0 % | 75 % | 0,41 |
| mGA | 250 | D | 95,0 % | 0,0 % | 67 % | 0,42 |
| mGA | 1000 | S | 100,0 % | 0,0 % | 82 % | 1,15 |
| mGA | 1000 | D | 95,6 % | 0,0 % | 87 % | 1,36 |
| mGA | 4000 | S | 100,0 % | 0,0 % | 90 % | 3,58 |
| mGA | 4000 | D | 99,4 % | 0,0 % | 96 % | 3,60 |

Poradie metód podľa Friedmana (priemerné poradie, S a D spolu):

| rozpočet | p | náhodné | ILS | mGA |
|---|---|---|---|---|
| 250 | 1,3e-05 | 2,31 | 2,11 | 1,58 |
| 1000 | 0,0075 | 2,20 | 2,00 | 1,80 |
| 4000 | 0,029 | 2,11 | 2,04 | 1,86 |

## 4. Citlivosť na penalizáciu prestupu α

Greedy, ILS a mGA, 60 inštancií, 10 seedov; Δ voči referencii prepočítanej pre každé α. Prestupy a čas cesty (bez penalizácie) sú priemery cez prípustné behy; pre referenciu cez inštancie.

| α [min] | metóda | prípustné | medián Δ | priem. prestupy | priem. čas cesty [min] |
|---|---|---|---|---|---|
| 0 | referencia | 100 % | 0,0 % | 0,93 | 38,9 |
| 0 | greedy | 90,0 % | 7,8 % | 0,54 | 45,8 |
| 0 | ILS | 98,3 % | 0,0 % | 0,85 | 41,8 |
| 0 | mGA | 98,8 % | 0,0 % | 0,91 | 39,9 |
| 3 | referencia | 100 % | 0,0 % | 0,80 | 39,1 |
| 3 | greedy | 90,0 % | 2,3 % | 0,54 | 45,8 |
| 3 | ILS | 98,2 % | 0,0 % | 0,76 | 41,3 |
| 3 | mGA | 98,7 % | 0,0 % | 0,77 | 39,9 |
| 5 | referencia | 100 % | 0,0 % | 0,73 | 39,4 |
| 5 | greedy | 90,0 % | 0,0 % | 0,52 | 45,9 |
| 5 | ILS | 98,2 % | 0,0 % | 0,72 | 41,5 |
| 5 | mGA | 98,7 % | 0,0 % | 0,74 | 40,3 |
| 10 | referencia | 100 % | 0,0 % | 0,62 | 40,2 |
| 10 | greedy | 90,0 % | 0,0 % | 0,48 | 46,3 |
| 10 | ILS | 98,3 % | 0,0 % | 0,63 | 42,3 |
| 10 | mGA | 98,7 % | 0,0 % | 0,62 | 41,1 |

## Grafy

- `odchylka_box.png` – Δ prípustných behov podľa metódy a skupiny (hlavné porovnanie)
- `konvergencia.png` – medián Δ podľa počtu vyhodnotení (hlavné porovnanie)
- `ablacia.png` – prípustné behy a úspešnosť pre kombinácie operátorov a pokuty
- `citlivost_rozpocet.png` – úspešnosť pri rozpočte 250 / 1 000 / 4 000
- `citlivost_alfa.png` – počet prestupov a úspešnosť pre α ∈ {0, 3, 5, 10}
