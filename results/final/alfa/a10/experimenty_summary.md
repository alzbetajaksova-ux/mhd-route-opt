# Citlivosť na α = 10 min

60 inštancií, metódy greedy, ILS, mGA; greedy 1 beh, ostatné 10 behov (seedy 0 – 9) s rozpočtom 1000 vyhodnotení. Pokuta v g: miera; α = 10 min. Vygenerované skriptom `scripts/run_experiments.py`.

Odchýlka Δ = (f − f_ref) / f_ref · 100 %, kde f_ref je presné optimum f_opt z referencie (RAPTOR, súbor `--referencia`). Neprípustný beh má Δ = ∞ (počíta sa do mediánu aj IQR). Úspech = prípustný beh s f − f_ref ≤ 0,01 min. σ f = priemer cez inštancie zo smerodajnej odchýlky f prípustných behov cez seedy. Podiel prípustných behov sa počíta iba na riešiteľných inštanciách (konečné f_ref).

## Kvalita, náklady a stabilita podľa metódy a skupiny

| metóda | skupina | behov | prípustné | medián Δ | IQR Δ [%] | úspešnosť | σ f [min] | medián času [s] | medián vyhodnotenia s najlepším |
|---|---|---|---|---|---|---|---|---|---|
| greedy | K | 18 | 100 % | 0,0 % | 0,0 – 0,0 | 94 % | – | 0,030 | 1 |
| greedy | S | 24 | 100 % | 0,0 % | 0,0 – 15,1 | 58 % | – | 0,010 | 1 |
| greedy | D | 18 | 67 % | 47,3 % | 10,7 – ∞ | 22 % | – | 0,008 | 1 |
| greedy | spolu | 60 | 90 % | 0,0 % | 0,0 – 34,6 | 58 % | – | 0,010 | 1 |
| ILS | K | 180 | 100 % | 0,0 % | 0,0 – 0,0 | 100 % | 0,0 | 2,753 | 1 |
| ILS | S | 240 | 100 % | 0,0 % | 0,0 – 0,0 | 80 % | 2,1 | 2,966 | 2 |
| ILS | D | 180 | 94 % | 0,0 % | 0,0 – 0,0 | 76 % | 3,8 | 3,665 | 38 |
| ILS | spolu | 600 | 98 % | 0,0 % | 0,0 – 0,0 | 85 % | 1,9 | 3,104 | 2 |
| mGA | K | 180 | 100 % | 0,0 % | 0,0 – 0,0 | 100 % | 0,0 | 0,748 | 1 |
| mGA | S | 240 | 100 % | 0,0 % | 0,0 – 0,0 | 82 % | 1,0 | 0,858 | 2 |
| mGA | D | 180 | 96 % | 0,0 % | 0,0 – 0,0 | 88 % | 2,4 | 1,041 | 93 |
| mGA | spolu | 600 | 99 % | 0,0 % | 0,0 – 0,0 | 90 % | 1,1 | 0,856 | 2 |

## Podľa času odchodu

| metóda | skupina | čas | prípustné | medián Δ | úspešnosť | σ f [min] |
|---|---|---|---|---|---|---|
| greedy | K | ut0730 | 100 % | 0,0 % | 83 % | – |
| greedy | K | ut1300 | 100 % | 0,0 % | 100 % | – |
| greedy | K | so2200 | 100 % | 0,0 % | 100 % | – |
| greedy | S | ut0730 | 100 % | 6,6 % | 50 % | – |
| greedy | S | ut1300 | 100 % | 0,0 % | 62 % | – |
| greedy | S | so2200 | 100 % | 0,0 % | 62 % | – |
| greedy | D | ut0730 | 50 % | ∞ | 17 % | – |
| greedy | D | ut1300 | 67 % | 64,9 % | 17 % | – |
| greedy | D | so2200 | 83 % | 20,9 % | 33 % | – |
| ILS | K | ut0730 | 100 % | 0,0 % | 100 % | 0,0 |
| ILS | K | ut1300 | 100 % | 0,0 % | 100 % | 0,0 |
| ILS | K | so2200 | 100 % | 0,0 % | 100 % | 0,0 |
| ILS | S | ut0730 | 100 % | 0,0 % | 74 % | 4,2 |
| ILS | S | ut1300 | 100 % | 0,0 % | 88 % | 1,8 |
| ILS | S | so2200 | 100 % | 0,0 % | 78 % | 0,3 |
| ILS | D | ut0730 | 100 % | 0,0 % | 73 % | 2,7 |
| ILS | D | ut1300 | 100 % | 0,0 % | 80 % | 6,6 |
| ILS | D | so2200 | 83 % | 0,0 % | 75 % | 1,7 |
| mGA | K | ut0730 | 100 % | 0,0 % | 100 % | 0,0 |
| mGA | K | ut1300 | 100 % | 0,0 % | 100 % | 0,0 |
| mGA | K | so2200 | 100 % | 0,0 % | 100 % | 0,0 |
| mGA | S | ut0730 | 100 % | 0,0 % | 79 % | 1,3 |
| mGA | S | ut1300 | 100 % | 0,0 % | 88 % | 0,0 |
| mGA | S | so2200 | 100 % | 0,0 % | 81 % | 1,7 |
| mGA | D | ut0730 | 100 % | 0,0 % | 97 % | 0,9 |
| mGA | D | ut1300 | 100 % | 0,0 % | 97 % | 0,6 |
| mGA | D | so2200 | 87 % | 0,0 % | 72 % | 5,6 |

## Friedmanov test

Mediány Δ [%] na inštanciu cez všetky metódy; menšie priemerné poradie = lepšia metóda (1 = najlepšia).

| skupina | inštancií | χ² | p | poradie greedy | poradie ILS | poradie mGA |
|---|---|---|---|---|---|---|
| K | 18 | 2,0 | 0,37 | 2,06 | 1,97 | 1,97 |
| S | 24 | 15,0 | 0,00056 | 2,35 | 1,83 | 1,81 |
| D | 18 | 24,2 | 5,6e-06 | 2,72 | 1,67 | 1,61 |
| spolu | 60 | 41,1 | 1,2e-09 | 2,38 | 1,82 | 1,80 |

## Wilcoxonov párový test s Holmovou korekciou

Medián Δ [%] cez behy pre každú inštanciu, párovo medzi metódami. „lepšia / horšia“ = počet inštancií, kde má prvá metóda menší / väčší medián Δ. p_Holm = p upravené Holmovou korekciou cez všetky dvojice metód v danej skupine. Významne lepšia: p_Holm < 0,05 a viac inštancií „lepšia“ ako „horšia“.

| dvojica | skupina | inštancií | lepšia | horšia | p | p_Holm | významne lepšia |
|---|---|---|---|---|---|---|---|
| mGA vs. ILS | K | 18 | 0 | 0 | 1 | 1 | nie |
| mGA vs. ILS | S | 24 | 2 | 1 | 0,59 | 0,59 | nie |
| mGA vs. ILS | D | 18 | 2 | 1 | 0,29 | 0,29 | nie |
| mGA vs. ILS | spolu | 60 | 4 | 2 | 0,25 | 0,25 | nie |
| mGA vs. greedy | K | 18 | 1 | 0 | 0,32 | 0,95 | nie |
| mGA vs. greedy | S | 24 | 8 | 0 | 0,012 | 0,023 | áno |
| mGA vs. greedy | D | 18 | 13 | 0 | 0,0015 | 0,0044 | áno |
| mGA vs. greedy | spolu | 60 | 22 | 0 | 4e-05 | 8,1e-05 | áno |
| ILS vs. greedy | K | 18 | 1 | 0 | 0,32 | 0,95 | nie |
| ILS vs. greedy | S | 24 | 9 | 0 | 0,0077 | 0,023 | áno |
| ILS vs. greedy | D | 18 | 13 | 0 | 0,0015 | 0,0044 | áno |
| ILS vs. greedy | spolu | 60 | 23 | 0 | 2,7e-05 | 8,1e-05 | áno |

## Kritériá vhodnosti

| metóda | kritérium | hodnota | splnené |
|---|---|---|---|
| ILS | 1. K a S prípustné v ≥ 95 % behov | K 100 %, S 100 % | áno |
| ILS | 2. medián Δ ≤ 5 % | 0,00 % | áno |
| ILS | 3. významne lepšia ako greedy aj náhodné (Wilcoxon + Holm) v S a D | S vs. greedy: 9/0, p_Holm = 0,023; D vs. greedy: 13/0, p_Holm = 0,0044 | áno |
| ILS | 4. σ f na D < 19 min | 3,8 min (náhodné v tomto experimente –) | áno |
| ILS | 5. riešiteľné D prípustné v ≥ 95 % behov | 94,4 % | nie |
| mGA | 1. K a S prípustné v ≥ 95 % behov | K 100 %, S 100 % | áno |
| mGA | 2. medián Δ ≤ 5 % | 0,00 % | áno |
| mGA | 3. významne lepšia ako greedy aj náhodné (Wilcoxon + Holm) v S a D | S vs. greedy: 8/0, p_Holm = 0,023; D vs. greedy: 13/0, p_Holm = 0,0044 | áno |
| mGA | 4. σ f na D < 19 min | 2,4 min (náhodné v tomto experimente –) | áno |
| mGA | 5. riešiteľné D prípustné v ≥ 95 % behov | 95,6 % | áno |

## Správanie metód (priemer na beh)

| metóda | prípustní kandidáti | neprípustní | nedekódovateľní |
|---|---|---|---|
| greedy | 75,8 % | 24,2 % | 0,0 % |
| ILS | 39,0 % | 61,0 % | 0,0 % |
| mGA | 56,9 % | 43,1 % | 0,0 % |

- greedy – porušenia kandidátov: O1 14,2 %, O6 12,5 %
- ILS – porušenia kandidátov: O1 61,0 %, O6 18,9 %
- mGA – porušenia kandidátov: O1 42,8 %, O6 14,6 %
- ILS: štart greedy 82 %, generator 18 %; perturbácie 56,6, kroky 85,9 (zlepšujúce 58,9, horšie prijaté 0,0), prázdne okolia 17,0; pôvod najlepšieho riešenia: greedy 62 %, perturbacia 24 %, lokalne 11 %, generator 3 %; None z operátorov 43,2 % (`pridaj_prvy_usek` 93,8 %, `odober_prestup` 76,6 %, `vymen_linku` 68,9 %).
- mGA: generácie 38,4 (najlepšie riešenie v priemere v 3,2. generácii), potomkovia lepší ako oba rodičia 14,9 z 335,4 vyhodnotených, lokálne hľadanie 38,0× (366,5 vyhodnotení, 26,8 zlepšení), obnovy populácie 7,0, nahradené duplicity 207,9; pôvod najlepšieho riešenia: greedy 61 %, ls 25 %, potomok 8 %, novy 3 %, populacia 3 %; None z operátorov 47,6 % (`odober_prestup` 93,9 %, `oprav_o1` 80,3 %, `vymen_linku` 72,4 %).

## Konvergencia – medián Δ [%] po n vyhodnoteniach

| metóda | skupina | 10 | 20 | 50 | 100 | 200 | 500 | 1000 |
|---|---|---|---|---|---|---|---|---|
| greedy | K | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| greedy | S | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| greedy | D | 47,3 | 47,3 | 47,3 | 47,3 | 47,3 | 47,3 | 47,3 |
| ILS | K | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| ILS | S | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| ILS | D | 36,5 | 34,0 | 7,7 | 2,9 | 0,0 | 0,0 | 0,0 |
| mGA | K | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| mGA | S | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| mGA | D | 34,6 | 33,6 | 14,9 | 2,9 | 0,0 | 0,0 | 0,0 |
