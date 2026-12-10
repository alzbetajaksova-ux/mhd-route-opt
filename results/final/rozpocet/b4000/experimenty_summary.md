# Citlivosť na rozpočet: 4000 vyhodnotení

42 inštancií, metódy náhodné, ILS, mGA; greedy 1 beh, ostatné 10 behov (seedy 0 – 9) s rozpočtom 4000 vyhodnotení. Pokuta v g: miera; α = 5 min. Vygenerované skriptom `scripts/run_experiments.py`.

Odchýlka Δ = (f − f_ref) / f_ref · 100 %, kde f_ref je presné optimum f_opt z referencie (RAPTOR, súbor `--referencia`). Neprípustný beh má Δ = ∞ (počíta sa do mediánu aj IQR). Úspech = prípustný beh s f − f_ref ≤ 0,01 min. σ f = priemer cez inštancie zo smerodajnej odchýlky f prípustných behov cez seedy. Podiel prípustných behov sa počíta iba na riešiteľných inštanciách (konečné f_ref).

## Kvalita, náklady a stabilita podľa metódy a skupiny

| metóda | skupina | behov | prípustné | medián Δ | IQR Δ [%] | úspešnosť | σ f [min] | medián času [s] | medián vyhodnotenia s najlepším |
|---|---|---|---|---|---|---|---|---|---|
| náhodné | S | 240 | 100 % | 0,0 % | 0,0 – 0,0 | 80 % | 1,0 | 1,974 | 116 |
| náhodné | D | 180 | 100 % | 0,0 % | 0,0 – 0,0 | 76 % | 2,1 | 1,849 | 469 |
| náhodné | spolu | 420 | 100 % | 0,0 % | 0,0 – 0,0 | 78 % | 1,4 | 1,924 | 235 |
| ILS | S | 240 | 100 % | 0,0 % | 0,0 – 0,0 | 89 % | 1,8 | 14,061 | 14 |
| ILS | D | 180 | 95 % | 0,0 % | 0,0 – 0,0 | 83 % | 1,9 | 19,218 | 62 |
| ILS | spolu | 420 | 98 % | 0,0 % | 0,0 – 0,0 | 86 % | 1,8 | 15,535 | 29 |
| mGA | S | 240 | 100 % | 0,0 % | 0,0 – 0,0 | 90 % | 0,9 | 3,579 | 12 |
| mGA | D | 180 | 99 % | 0,0 % | 0,0 – 0,0 | 96 % | 1,3 | 3,599 | 120 |
| mGA | spolu | 420 | 100 % | 0,0 % | 0,0 – 0,0 | 93 % | 1,1 | 3,584 | 62 |

## Podľa času odchodu

| metóda | skupina | čas | prípustné | medián Δ | úspešnosť | σ f [min] |
|---|---|---|---|---|---|---|
| náhodné | S | ut0730 | 100 % | 0,0 % | 78 % | 0,8 |
| náhodné | S | ut1300 | 100 % | 0,0 % | 75 % | 0,1 |
| náhodné | S | so2200 | 100 % | 0,0 % | 86 % | 2,0 |
| náhodné | D | ut0730 | 100 % | 0,0 % | 88 % | 0,6 |
| náhodné | D | ut1300 | 100 % | 0,0 % | 75 % | 0,9 |
| náhodné | D | so2200 | 100 % | 0,0 % | 65 % | 4,8 |
| ILS | S | ut0730 | 100 % | 0,0 % | 89 % | 1,8 |
| ILS | S | ut1300 | 100 % | 0,0 % | 88 % | 1,9 |
| ILS | S | so2200 | 100 % | 0,0 % | 90 % | 1,6 |
| ILS | D | ut0730 | 100 % | 0,0 % | 82 % | 3,9 |
| ILS | D | ut1300 | 100 % | 0,0 % | 85 % | 1,9 |
| ILS | D | so2200 | 85 % | 0,0 % | 83 % | 0,0 |
| mGA | S | ut0730 | 100 % | 0,0 % | 90 % | 0,6 |
| mGA | S | ut1300 | 100 % | 0,0 % | 89 % | 0,4 |
| mGA | S | so2200 | 100 % | 0,0 % | 92 % | 1,8 |
| mGA | D | ut0730 | 100 % | 0,0 % | 100 % | 0,0 |
| mGA | D | ut1300 | 100 % | 0,0 % | 98 % | 0,2 |
| mGA | D | so2200 | 98 % | 0,0 % | 88 % | 3,6 |

## Friedmanov test

Mediány Δ [%] na inštanciu cez všetky metódy; menšie priemerné poradie = lepšia metóda (1 = najlepšia).

| skupina | inštancií | χ² | p | poradie náhodné | poradie ILS | poradie mGA |
|---|---|---|---|---|---|---|
| S | 24 | 2,5 | 0,29 | 2,08 | 2,00 | 1,92 |
| D | 18 | 4,9 | 0,086 | 2,14 | 2,08 | 1,78 |
| spolu | 42 | 7,1 | 0,029 | 2,11 | 2,04 | 1,86 |

## Wilcoxonov párový test s Holmovou korekciou

Medián Δ [%] cez behy pre každú inštanciu, párovo medzi metódami. „lepšia / horšia“ = počet inštancií, kde má prvá metóda menší / väčší medián Δ. p_Holm = p upravené Holmovou korekciou cez všetky dvojice metód v danej skupine. Významne lepšia: p_Holm < 0,05 a viac inštancií „lepšia“ ako „horšia“.

| dvojica | skupina | inštancií | lepšia | horšia | p | p_Holm | významne lepšia |
|---|---|---|---|---|---|---|---|
| mGA vs. ILS | S | 24 | 2 | 1 | 0,29 | 0,57 | nie |
| mGA vs. ILS | D | 18 | 3 | 0 | 0,11 | 0,22 | nie |
| mGA vs. ILS | spolu | 42 | 5 | 1 | 0,075 | 0,15 | nie |
| mGA vs. náhodné | S | 24 | 3 | 0 | 0,11 | 0,33 | nie |
| mGA vs. náhodné | D | 18 | 5 | 0 | 0,043 | 0,13 | nie |
| mGA vs. náhodné | spolu | 42 | 8 | 0 | 0,012 | 0,035 | áno |
| ILS vs. náhodné | S | 24 | 2 | 1 | 1 | 1 | nie |
| ILS vs. náhodné | D | 18 | 3 | 3 | 0,75 | 0,75 | nie |
| ILS vs. náhodné | spolu | 42 | 5 | 4 | 0,77 | 0,77 | nie |

## Kritériá vhodnosti

| metóda | kritérium | hodnota | splnené |
|---|---|---|---|
| ILS | 1. K a S prípustné v ≥ 95 % behov | K –, S 100 % | – |
| ILS | 2. medián Δ ≤ 5 % | 0,00 % | áno |
| ILS | 3. významne lepšia ako greedy aj náhodné (Wilcoxon + Holm) v S a D | S vs. náhodné: 2/1, p_Holm = 1; D vs. náhodné: 3/3, p_Holm = 0,75 | nie |
| ILS | 4. σ f na D < 19 min | 1,9 min (náhodné v tomto experimente 2,1) | áno |
| ILS | 5. riešiteľné D prípustné v ≥ 95 % behov | 95,0 % | áno |
| mGA | 1. K a S prípustné v ≥ 95 % behov | K –, S 100 % | – |
| mGA | 2. medián Δ ≤ 5 % | 0,00 % | áno |
| mGA | 3. významne lepšia ako greedy aj náhodné (Wilcoxon + Holm) v S a D | S vs. náhodné: 3/0, p_Holm = 0,33; D vs. náhodné: 5/0, p_Holm = 0,13 | nie |
| mGA | 4. σ f na D < 19 min | 1,3 min (náhodné v tomto experimente 2,1) | áno |
| mGA | 5. riešiteľné D prípustné v ≥ 95 % behov | 99,4 % | áno |

## Správanie metód (priemer na beh)

| metóda | prípustní kandidáti | neprípustní | nedekódovateľní |
|---|---|---|---|
| náhodné | 32,5 % | 67,5 % | 0,0 % |
| ILS | 30,1 % | 69,9 % | 0,0 % |
| mGA | 50,0 % | 50,0 % | 0,0 % |

- náhodné – porušenia kandidátov: O1 65,8 %, O6 32,0 %
- ILS – porušenia kandidátov: O1 69,9 %, O6 24,2 %
- mGA – porušenia kandidátov: O1 49,6 %, O6 18,5 %
- ILS: štart greedy 73 %, generator 27 %; perturbácie 159,5, kroky 323,7 (zlepšujúce 245,2, horšie prijaté 0,0), prázdne okolia 1,5; pôvod najlepšieho riešenia: perturbacia 46 %, greedy 37 %, lokalne 14 %, generator 3 %; None z operátorov 38,4 % (`odober_prestup` 76,2 %, `oprav_o1` 61,7 %, `vymen_linku` 59,1 %).
- mGA: generácie 156,2 (najlepšie riešenie v priemere v 12,3. generácii), potomkovia lepší ako oba rodičia 61,5 z 1473,2 vyhodnotených, lokálne hľadanie 156,6× (1524,6 vyhodnotení, 109,6 zlepšení), obnovy populácie 30,3, nahradené duplicity 678,3; pôvod najlepšieho riešenia: ls 45 %, greedy 37 %, potomok 12 %, novy 4 %, populacia 3 %; None z operátorov 46,7 % (`odober_prestup` 94,8 %, `oprav_o1` 82,9 %, `nahrad_dva_prestupy` 65,6 %).

## Konvergencia – medián Δ [%] po n vyhodnoteniach

| metóda | skupina | 10 | 20 | 50 | 100 | 200 | 500 | 1000 | 2000 | 4000 |
|---|---|---|---|---|---|---|---|---|---|---|
| náhodné | S | 49,7 | 25,0 | 7,5 | 1,1 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| náhodné | D | 81,7 | 40,0 | 21,8 | 13,1 | 8,7 | 1,7 | 0,0 | 0,0 | 0,0 |
| ILS | S | 1,1 | 1,1 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| ILS | D | 32,6 | 29,1 | 8,5 | 3,3 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| mGA | S | 1,1 | 1,1 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| mGA | D | 32,0 | 28,8 | 12,9 | 3,1 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
