# Citlivosť na rozpočet: 250 vyhodnotení

42 inštancií, metódy náhodné, ILS, mGA; greedy 1 beh, ostatné 10 behov (seedy 0 – 9) s rozpočtom 250 vyhodnotení. Pokuta v g: miera; α = 5 min. Vygenerované skriptom `scripts/run_experiments.py`.

Odchýlka Δ = (f − f_ref) / f_ref · 100 %, kde f_ref je presné optimum f_opt z referencie (RAPTOR, súbor `--referencia`). Neprípustný beh má Δ = ∞ (počíta sa do mediánu aj IQR). Úspech = prípustný beh s f − f_ref ≤ 0,01 min. σ f = priemer cez inštancie zo smerodajnej odchýlky f prípustných behov cez seedy. Podiel prípustných behov sa počíta iba na riešiteľných inštanciách (konečné f_ref).

## Kvalita, náklady a stabilita podľa metódy a skupiny

| metóda | skupina | behov | prípustné | medián Δ | IQR Δ [%] | úspešnosť | σ f [min] | medián času [s] | medián vyhodnotenia s najlepším |
|---|---|---|---|---|---|---|---|---|---|
| náhodné | S | 240 | 100 % | 0,0 % | 0,0 – 13,8 | 54 % | 2,4 | 0,288 | 23 |
| náhodné | D | 180 | 93 % | 7,2 % | 0,0 – 25,3 | 36 % | 5,5 | 0,312 | 91 |
| náhodné | spolu | 420 | 97 % | 1,1 % | 0,0 – 19,7 | 46 % | 3,7 | 0,302 | 52 |
| ILS | S | 240 | 100 % | 0,0 % | 0,0 – 15,7 | 59 % | 3,3 | 1,025 | 1 |
| ILS | D | 180 | 93 % | 0,0 % | 0,0 – 18,3 | 56 % | 5,5 | 1,147 | 24 |
| ILS | spolu | 420 | 97 % | 0,0 % | 0,0 – 15,7 | 58 % | 4,2 | 1,088 | 2 |
| mGA | S | 240 | 100 % | 0,0 % | 0,0 – 0,3 | 75 % | 1,0 | 0,413 | 1 |
| mGA | D | 180 | 95 % | 0,0 % | 0,0 – 7,1 | 67 % | 3,5 | 0,417 | 60 |
| mGA | spolu | 420 | 98 % | 0,0 % | 0,0 – 3,5 | 71 % | 2,1 | 0,413 | 35 |

## Podľa času odchodu

| metóda | skupina | čas | prípustné | medián Δ | úspešnosť | σ f [min] |
|---|---|---|---|---|---|---|
| náhodné | S | ut0730 | 100 % | 13,8 % | 36 % | 3,5 |
| náhodné | S | ut1300 | 100 % | 0,0 % | 56 % | 1,3 |
| náhodné | S | so2200 | 100 % | 0,0 % | 69 % | 2,4 |
| náhodné | D | ut0730 | 100 % | 8,9 % | 33 % | 6,8 |
| náhodné | D | ut1300 | 100 % | 3,1 % | 35 % | 4,9 |
| náhodné | D | so2200 | 80 % | 8,8 % | 38 % | 4,7 |
| ILS | S | ut0730 | 100 % | 1,1 % | 46 % | 5,1 |
| ILS | S | ut1300 | 100 % | 0,0 % | 62 % | 3,8 |
| ILS | S | so2200 | 100 % | 0,0 % | 69 % | 1,1 |
| ILS | D | ut0730 | 95 % | 0,0 % | 52 % | 4,6 |
| ILS | D | ut1300 | 100 % | 0,0 % | 57 % | 9,6 |
| ILS | D | so2200 | 83 % | 0,0 % | 60 % | 1,8 |
| mGA | S | ut0730 | 100 % | 0,0 % | 66 % | 2,0 |
| mGA | S | ut1300 | 100 % | 0,0 % | 84 % | 0,3 |
| mGA | S | so2200 | 100 % | 0,0 % | 75 % | 0,7 |
| mGA | D | ut0730 | 100 % | 0,0 % | 73 % | 2,6 |
| mGA | D | ut1300 | 100 % | 0,0 % | 68 % | 5,1 |
| mGA | D | so2200 | 85 % | 0,0 % | 58 % | 2,7 |

## Friedmanov test

Mediány Δ [%] na inštanciu cez všetky metódy; menšie priemerné poradie = lepšia metóda (1 = najlepšia).

| skupina | inštancií | χ² | p | poradie náhodné | poradie ILS | poradie mGA |
|---|---|---|---|---|---|---|
| S | 24 | 13,2 | 0,0013 | 2,25 | 2,17 | 1,58 |
| D | 18 | 10,0 | 0,0066 | 2,39 | 2,03 | 1,58 |
| spolu | 42 | 22,5 | 1,3e-05 | 2,31 | 2,11 | 1,58 |

## Wilcoxonov párový test s Holmovou korekciou

Medián Δ [%] cez behy pre každú inštanciu, párovo medzi metódami. „lepšia / horšia“ = počet inštancií, kde má prvá metóda menší / väčší medián Δ. p_Holm = p upravené Holmovou korekciou cez všetky dvojice metód v danej skupine. Významne lepšia: p_Holm < 0,05 a viac inštancií „lepšia“ ako „horšia“.

| dvojica | skupina | inštancií | lepšia | horšia | p | p_Holm | významne lepšia |
|---|---|---|---|---|---|---|---|
| mGA vs. ILS | S | 24 | 8 | 0 | 0,012 | 0,023 | áno |
| mGA vs. ILS | D | 18 | 6 | 1 | 0,043 | 0,085 | nie |
| mGA vs. ILS | spolu | 42 | 14 | 1 | 0,0015 | 0,0029 | áno |
| mGA vs. náhodné | S | 24 | 12 | 0 | 0,0022 | 0,0066 | áno |
| mGA vs. náhodné | D | 18 | 10 | 0 | 0,0051 | 0,015 | áno |
| mGA vs. náhodné | spolu | 42 | 22 | 0 | 4e-05 | 0,00012 | áno |
| ILS vs. náhodné | S | 24 | 6 | 6 | 0,69 | 0,69 | nie |
| ILS vs. náhodné | D | 18 | 8 | 4 | 0,43 | 0,43 | nie |
| ILS vs. náhodné | spolu | 42 | 14 | 10 | 0,8 | 0,8 | nie |

## Kritériá vhodnosti

| metóda | kritérium | hodnota | splnené |
|---|---|---|---|
| ILS | 1. K a S prípustné v ≥ 95 % behov | K –, S 100 % | – |
| ILS | 2. medián Δ ≤ 5 % | 0,00 % | áno |
| ILS | 3. významne lepšia ako greedy aj náhodné (Wilcoxon + Holm) v S a D | S vs. náhodné: 6/6, p_Holm = 0,69; D vs. náhodné: 8/4, p_Holm = 0,43 | nie |
| ILS | 4. σ f na D < 19 min | 5,5 min (náhodné v tomto experimente 5,5) | áno |
| ILS | 5. riešiteľné D prípustné v ≥ 95 % behov | 92,8 % | nie |
| mGA | 1. K a S prípustné v ≥ 95 % behov | K –, S 100 % | – |
| mGA | 2. medián Δ ≤ 5 % | 0,00 % | áno |
| mGA | 3. významne lepšia ako greedy aj náhodné (Wilcoxon + Holm) v S a D | S vs. náhodné: 12/0, p_Holm = 0,0066; D vs. náhodné: 10/0, p_Holm = 0,015 | áno |
| mGA | 4. σ f na D < 19 min | 3,5 min (náhodné v tomto experimente 5,5) | áno |
| mGA | 5. riešiteľné D prípustné v ≥ 95 % behov | 95,0 % | áno |

## Správanie metód (priemer na beh)

| metóda | prípustní kandidáti | neprípustní | nedekódovateľní |
|---|---|---|---|
| náhodné | 32,6 % | 67,4 % | 0,0 % |
| ILS | 32,7 % | 67,3 % | 0,0 % |
| mGA | 47,7 % | 52,3 % | 0,0 % |

- náhodné – porušenia kandidátov: O1 65,7 %, O6 31,9 %
- ILS – porušenia kandidátov: O1 66,9 %, O6 23,7 %
- mGA – porušenia kandidátov: O1 51,8 %, O6 19,2 %
- ILS: štart greedy 73 %, generator 27 %; perturbácie 9,1, kroky 17,9 (zlepšujúce 13,2, horšie prijaté 0,0), prázdne okolia 0,1; pôvod najlepšieho riešenia: greedy 54 %, lokalne 21 %, perturbacia 20 %, generator 5 %; None z operátorov 38,5 % (`odober_prestup` 76,5 %, `oprav_o1` 63,0 %, `vymen_linku` 60,5 %).
- mGA: generácie 9,0 (najlepšie riešenie v priemere v 1,5. generácii), potomkovia lepší ako oba rodičia 5,3 z 90,7 vyhodnotených, lokálne hľadanie 9,3× (88,8 vyhodnotení, 6,4 zlepšení), obnovy populácie 0,9, nahradené duplicity 40,5; pôvod najlepšieho riešenia: greedy 43 %, ls 40 %, potomok 8 %, populacia 4 %, novy 4 %; None z operátorov 45,9 % (`odober_prestup` 94,4 %, `oprav_o1` 82,6 %, `vymen_linku` 65,1 %).

## Konvergencia – medián Δ [%] po n vyhodnoteniach

| metóda | skupina | 10 | 20 | 50 | 100 | 200 | 250 |
|---|---|---|---|---|---|---|---|
| náhodné | S | 49,7 | 25,0 | 7,5 | 1,1 | 0,0 | 0,0 |
| náhodné | D | 81,7 | 40,0 | 21,8 | 13,1 | 8,7 | 7,2 |
| ILS | S | 1,1 | 1,1 | 0,0 | 0,0 | 0,0 | 0,0 |
| ILS | D | 32,6 | 29,1 | 8,5 | 3,3 | 0,0 | 0,0 |
| mGA | S | 1,1 | 1,1 | 0,0 | 0,0 | 0,0 | 0,0 |
| mGA | D | 32,0 | 28,8 | 12,9 | 3,1 | 0,0 | 0,0 |
