# Citlivosť na α = 0 min

60 inštancií, metódy greedy, ILS, mGA; greedy 1 beh, ostatné 10 behov (seedy 0 – 9) s rozpočtom 1000 vyhodnotení. Pokuta v g: miera; α = 0 min. Vygenerované skriptom `scripts/run_experiments.py`.

Odchýlka Δ = (f − f_ref) / f_ref · 100 %, kde f_ref je presné optimum f_opt z referencie (RAPTOR, súbor `--referencia`). Neprípustný beh má Δ = ∞ (počíta sa do mediánu aj IQR). Úspech = prípustný beh s f − f_ref ≤ 0,01 min. σ f = priemer cez inštancie zo smerodajnej odchýlky f prípustných behov cez seedy. Podiel prípustných behov sa počíta iba na riešiteľných inštanciách (konečné f_ref).

## Kvalita, náklady a stabilita podľa metódy a skupiny

| metóda | skupina | behov | prípustné | medián Δ | IQR Δ [%] | úspešnosť | σ f [min] | medián času [s] | medián vyhodnotenia s najlepším |
|---|---|---|---|---|---|---|---|---|---|
| greedy | K | 18 | 100 % | 0,0 % | 0,0 – 0,0 | 78 % | – | 0,033 | 1 |
| greedy | S | 24 | 100 % | 16,0 % | 0,0 – 30,1 | 46 % | – | 0,011 | 1 |
| greedy | D | 18 | 67 % | 45,8 % | 13,9 – ∞ | 11 % | – | 0,010 | 1 |
| greedy | spolu | 60 | 90 % | 7,8 % | 0,0 – 35,0 | 45 % | – | 0,010 | 1 |
| ILS | K | 180 | 100 % | 0,0 % | 0,0 – 0,0 | 90 % | 0,1 | 3,243 | 1 |
| ILS | S | 240 | 100 % | 0,0 % | 0,0 – 6,4 | 74 % | 2,9 | 3,693 | 1 |
| ILS | D | 180 | 94 % | 0,0 % | 0,0 – 9,7 | 54 % | 5,2 | 4,691 | 32 |
| ILS | spolu | 600 | 98 % | 0,0 % | 0,0 – 2,1 | 73 % | 2,7 | 3,923 | 2 |
| mGA | K | 180 | 100 % | 0,0 % | 0,0 – 0,0 | 96 % | 0,0 | 0,911 | 1 |
| mGA | S | 240 | 100 % | 0,0 % | 0,0 – 0,0 | 85 % | 1,2 | 1,116 | 2 |
| mGA | D | 180 | 96 % | 0,0 % | 0,0 – 4,1 | 66 % | 1,0 | 1,511 | 100 |
| mGA | spolu | 600 | 99 % | 0,0 % | 0,0 – 0,0 | 82 % | 0,8 | 1,116 | 2 |

## Podľa času odchodu

| metóda | skupina | čas | prípustné | medián Δ | úspešnosť | σ f [min] |
|---|---|---|---|---|---|---|
| greedy | K | ut0730 | 100 % | 0,0 % | 67 % | – |
| greedy | K | ut1300 | 100 % | 0,0 % | 83 % | – |
| greedy | K | so2200 | 100 % | 0,0 % | 83 % | – |
| greedy | S | ut0730 | 100 % | 19,1 % | 38 % | – |
| greedy | S | ut1300 | 100 % | 6,8 % | 50 % | – |
| greedy | S | so2200 | 100 % | 9,2 % | 50 % | – |
| greedy | D | ut0730 | 50 % | ∞ | 0 % | – |
| greedy | D | ut1300 | 67 % | 93,3 % | 0 % | – |
| greedy | D | so2200 | 83 % | 18,3 % | 33 % | – |
| ILS | K | ut0730 | 100 % | 0,0 % | 88 % | 0,0 |
| ILS | K | ut1300 | 100 % | 0,0 % | 98 % | 0,2 |
| ILS | K | so2200 | 100 % | 0,0 % | 83 % | 0,0 |
| ILS | S | ut0730 | 100 % | 0,0 % | 65 % | 3,9 |
| ILS | S | ut1300 | 100 % | 0,0 % | 76 % | 3,4 |
| ILS | S | so2200 | 100 % | 0,0 % | 80 % | 1,3 |
| ILS | D | ut0730 | 100 % | 1,1 % | 50 % | 6,0 |
| ILS | D | ut1300 | 100 % | 4,1 % | 35 % | 7,6 |
| ILS | D | so2200 | 83 % | 0,0 % | 78 % | 1,2 |
| mGA | K | ut0730 | 100 % | 0,0 % | 100 % | 0,0 |
| mGA | K | ut1300 | 100 % | 0,0 % | 100 % | 0,0 |
| mGA | K | so2200 | 100 % | 0,0 % | 87 % | 0,1 |
| mGA | S | ut0730 | 100 % | 0,0 % | 81 % | 0,7 |
| mGA | S | ut1300 | 100 % | 0,0 % | 89 % | 0,4 |
| mGA | S | so2200 | 100 % | 0,0 % | 85 % | 2,4 |
| mGA | D | ut0730 | 100 % | 0,0 % | 65 % | 0,1 |
| mGA | D | ut1300 | 100 % | 0,0 % | 62 % | 0,3 |
| mGA | D | so2200 | 88 % | 0,0 % | 72 % | 2,6 |

## Friedmanov test

Mediány Δ [%] na inštanciu cez všetky metódy; menšie priemerné poradie = lepšia metóda (1 = najlepšia).

| skupina | inštancií | χ² | p | poradie greedy | poradie ILS | poradie mGA |
|---|---|---|---|---|---|---|
| K | 18 | 5,6 | 0,061 | 2,17 | 1,94 | 1,89 |
| S | 24 | 17,1 | 0,00019 | 2,42 | 1,90 | 1,69 |
| D | 18 | 26,0 | 2,2e-06 | 2,81 | 1,72 | 1,47 |
| spolu | 60 | 48,6 | 2,9e-11 | 2,46 | 1,86 | 1,68 |

## Wilcoxonov párový test s Holmovou korekciou

Medián Δ [%] cez behy pre každú inštanciu, párovo medzi metódami. „lepšia / horšia“ = počet inštancií, kde má prvá metóda menší / väčší medián Δ. p_Holm = p upravené Holmovou korekciou cez všetky dvojice metód v danej skupine. Významne lepšia: p_Holm < 0,05 a viac inštancií „lepšia“ ako „horšia“.

| dvojica | skupina | inštancií | lepšia | horšia | p | p_Holm | významne lepšia |
|---|---|---|---|---|---|---|---|
| mGA vs. ILS | K | 18 | 1 | 0 | 0,32 | 0,33 | nie |
| mGA vs. ILS | S | 24 | 5 | 1 | 0,11 | 0,11 | nie |
| mGA vs. ILS | D | 18 | 5 | 1 | 0,25 | 0,25 | nie |
| mGA vs. ILS | spolu | 60 | 11 | 2 | 0,046 | 0,046 | áno |
| mGA vs. greedy | K | 18 | 3 | 0 | 0,11 | 0,33 | nie |
| mGA vs. greedy | S | 24 | 11 | 0 | 0,0033 | 0,01 | áno |
| mGA vs. greedy | D | 18 | 15 | 0 | 0,00065 | 0,002 | áno |
| mGA vs. greedy | spolu | 60 | 29 | 0 | 2,6e-06 | 7,7e-06 | áno |
| ILS vs. greedy | K | 18 | 3 | 0 | 0,11 | 0,33 | nie |
| ILS vs. greedy | S | 24 | 9 | 0 | 0,0077 | 0,015 | áno |
| ILS vs. greedy | D | 18 | 14 | 0 | 0,00098 | 0,002 | áno |
| ILS vs. greedy | spolu | 60 | 26 | 0 | 8,3e-06 | 1,7e-05 | áno |

## Kritériá vhodnosti

| metóda | kritérium | hodnota | splnené |
|---|---|---|---|
| ILS | 1. K a S prípustné v ≥ 95 % behov | K 100 %, S 100 % | áno |
| ILS | 2. medián Δ ≤ 5 % | 0,00 % | áno |
| ILS | 3. významne lepšia ako greedy aj náhodné (Wilcoxon + Holm) v S a D | S vs. greedy: 9/0, p_Holm = 0,015; D vs. greedy: 14/0, p_Holm = 0,002 | áno |
| ILS | 4. σ f na D < 19 min | 5,2 min (náhodné v tomto experimente –) | áno |
| ILS | 5. riešiteľné D prípustné v ≥ 95 % behov | 94,4 % | nie |
| mGA | 1. K a S prípustné v ≥ 95 % behov | K 100 %, S 100 % | áno |
| mGA | 2. medián Δ ≤ 5 % | 0,00 % | áno |
| mGA | 3. významne lepšia ako greedy aj náhodné (Wilcoxon + Holm) v S a D | S vs. greedy: 11/0, p_Holm = 0,01; D vs. greedy: 15/0, p_Holm = 0,002 | áno |
| mGA | 4. σ f na D < 19 min | 1,0 min (náhodné v tomto experimente –) | áno |
| mGA | 5. riešiteľné D prípustné v ≥ 95 % behov | 96,1 % | áno |

## Správanie metód (priemer na beh)

| metóda | prípustní kandidáti | neprípustní | nedekódovateľní |
|---|---|---|---|
| greedy | 75,8 % | 24,2 % | 0,0 % |
| ILS | 39,5 % | 60,5 % | 0,0 % |
| mGA | 57,4 % | 42,6 % | 0,0 % |

- greedy – porušenia kandidátov: O1 14,2 %, O6 12,5 %
- ILS – porušenia kandidátov: O1 60,4 %, O6 18,5 %
- mGA – porušenia kandidátov: O1 42,3 %, O6 14,3 %
- ILS: štart greedy 77 %, generator 23 %; perturbácie 57,8, kroky 85,3 (zlepšujúce 56,5, horšie prijaté 0,0), prázdne okolia 17,0; pôvod najlepšieho riešenia: greedy 55 %, perturbacia 28 %, lokalne 12 %, generator 5 %; None z operátorov 42,5 % (`pridaj_prvy_usek` 94,4 %, `odober_prestup` 73,9 %, `vymen_linku` 67,4 %).
- mGA: generácie 38,4 (najlepšie riešenie v priemere v 3,3. generácii), potomkovia lepší ako oba rodičia 14,5 z 338,6 vyhodnotených, lokálne hľadanie 37,9× (367,0 vyhodnotení, 24,5 zlepšení), obnovy populácie 6,9, nahradené duplicity 204,7; pôvod najlepšieho riešenia: greedy 51 %, ls 36 %, potomok 8 %, populacia 3 %, novy 2 %; None z operátorov 45,5 % (`odober_prestup` 88,3 %, `oprav_o1` 80,2 %, `pridaj_prvy_usek` 78,6 %).

## Konvergencia – medián Δ [%] po n vyhodnoteniach

| metóda | skupina | 10 | 20 | 50 | 100 | 200 | 500 | 1000 |
|---|---|---|---|---|---|---|---|---|
| greedy | K | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| greedy | S | 16,0 | 16,0 | 16,0 | 16,0 | 16,0 | 16,0 | 16,0 |
| greedy | D | 45,8 | 45,8 | 45,8 | 45,8 | 45,8 | 45,8 | 45,8 |
| ILS | K | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| ILS | S | 13,7 | 4,8 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| ILS | D | 29,4 | 27,2 | 9,5 | 6,0 | 4,4 | 0,0 | 0,0 |
| mGA | K | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| mGA | S | 13,7 | 4,3 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| mGA | D | 29,4 | 27,2 | 17,6 | 6,0 | 2,1 | 0,0 | 0,0 |
