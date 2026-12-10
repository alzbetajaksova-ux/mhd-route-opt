# Hlavné porovnanie s generátorom v3 (4. fáza, vylepšenie)

60 inštancií, metódy greedy, náhodné, ILS, mGA; greedy 1 beh, ostatné 20 behov (seedy 0 – 19) s rozpočtom 1000 vyhodnotení. Pokuta v g: miera; α = 5 min. Vygenerované skriptom `scripts/run_experiments.py`.

Odchýlka Δ = (f − f_ref) / f_ref · 100 %, kde f_ref je presné optimum f_opt z referencie (RAPTOR, súbor `--referencia`). Neprípustný beh má Δ = ∞ (počíta sa do mediánu aj IQR). Úspech = prípustný beh s f − f_ref ≤ 0,01 min. σ f = priemer cez inštancie zo smerodajnej odchýlky f prípustných behov cez seedy. Podiel prípustných behov sa počíta iba na riešiteľných inštanciách (konečné f_ref).

## Kvalita, náklady a stabilita podľa metódy a skupiny

| metóda | skupina | behov | prípustné | medián Δ | IQR Δ [%] | úspešnosť | σ f [min] | medián času [s] | medián vyhodnotenia s najlepším |
|---|---|---|---|---|---|---|---|---|---|
| greedy | K | 18 | 100 % | 0,0 % | 0,0 – 0,0 | 89 % | – | 0,011 | 1 |
| greedy | S | 24 | 100 % | 1,1 % | 0,0 – 22,1 | 46 % | – | 0,011 | 1 |
| greedy | D | 18 | 67 % | 45,1 % | 11,7 – ∞ | 22 % | – | 0,009 | 1 |
| greedy | spolu | 60 | 90 % | 0,0 % | 0,0 – 32,3 | 52 % | – | 0,010 | 1 |
| náhodné | K | 360 | 100 % | 0,0 % | 0,0 – 0,0 | 100 % | 0,0 | 0,859 | 12 |
| náhodné | S | 480 | 100 % | 0,0 % | 0,0 – 7,7 | 71 % | 1,3 | 1,372 | 70 |
| náhodné | D | 360 | 100 % | 0,0 % | 0,0 – 0,0 | 78 % | 1,6 | 1,131 | 146 |
| náhodné | spolu | 1200 | 100 % | 0,0 % | 0,0 – 0,0 | 82 % | 1,0 | 1,218 | 39 |
| ILS | K | 360 | 100 % | 0,0 % | 0,0 – 0,0 | 100 % | 0,0 | 2,776 | 1 |
| ILS | S | 480 | 100 % | 0,0 % | 0,0 – 0,0 | 87 % | 1,4 | 3,431 | 18 |
| ILS | D | 360 | 96 % | 0,0 % | 0,0 – 0,0 | 84 % | 0,9 | 3,722 | 34 |
| ILS | spolu | 1200 | 99 % | 0,0 % | 0,0 – 0,0 | 90 % | 0,8 | 3,407 | 2 |
| mGA | K | 360 | 100 % | 0,0 % | 0,0 – 0,0 | 100 % | 0,0 | 1,519 | 1 |
| mGA | S | 480 | 100 % | 0,0 % | 0,0 – 0,0 | 87 % | 0,9 | 1,575 | 2 |
| mGA | D | 360 | 100 % | 0,0 % | 0,0 – 0,0 | 87 % | 1,0 | 1,416 | 44 |
| mGA | spolu | 1200 | 100 % | 0,0 % | 0,0 – 0,0 | 91 % | 0,6 | 1,515 | 2 |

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
| náhodné | S | ut0730 | 100 % | 0,0 % | 61 % | 1,9 |
| náhodné | S | ut1300 | 100 % | 0,0 % | 74 % | 0,2 |
| náhodné | S | so2200 | 100 % | 0,0 % | 78 % | 1,7 |
| náhodné | D | ut0730 | 100 % | 0,0 % | 78 % | 1,0 |
| náhodné | D | ut1300 | 100 % | 0,0 % | 80 % | 1,2 |
| náhodné | D | so2200 | 100 % | 0,0 % | 74 % | 2,6 |
| ILS | K | ut0730 | 100 % | 0,0 % | 100 % | 0,0 |
| ILS | K | ut1300 | 100 % | 0,0 % | 100 % | 0,0 |
| ILS | K | so2200 | 100 % | 0,0 % | 100 % | 0,0 |
| ILS | S | ut0730 | 100 % | 0,0 % | 87 % | 1,8 |
| ILS | S | ut1300 | 100 % | 0,0 % | 87 % | 0,7 |
| ILS | S | so2200 | 100 % | 0,0 % | 88 % | 1,8 |
| ILS | D | ut0730 | 100 % | 0,0 % | 87 % | 0,6 |
| ILS | D | ut1300 | 100 % | 0,0 % | 87 % | 0,9 |
| ILS | D | so2200 | 88 % | 0,0 % | 79 % | 1,1 |
| mGA | K | ut0730 | 100 % | 0,0 % | 100 % | 0,0 |
| mGA | K | ut1300 | 100 % | 0,0 % | 100 % | 0,0 |
| mGA | K | so2200 | 100 % | 0,0 % | 100 % | 0,0 |
| mGA | S | ut0730 | 100 % | 0,0 % | 81 % | 1,0 |
| mGA | S | ut1300 | 100 % | 0,0 % | 90 % | 0,6 |
| mGA | S | so2200 | 100 % | 0,0 % | 91 % | 1,0 |
| mGA | D | ut0730 | 100 % | 0,0 % | 89 % | 0,5 |
| mGA | D | ut1300 | 100 % | 0,0 % | 93 % | 0,4 |
| mGA | D | so2200 | 100 % | 0,0 % | 79 % | 2,1 |

## Friedmanov test

Mediány Δ [%] na inštanciu cez všetky metódy; menšie priemerné poradie = lepšia metóda (1 = najlepšia).

| skupina | inštancií | χ² | p | poradie greedy | poradie náhodné | poradie ILS | poradie mGA |
|---|---|---|---|---|---|---|---|
| K | 18 | 6,0 | 0,11 | 2,67 | 2,44 | 2,44 | 2,44 |
| S | 24 | 25,1 | 1,5e-05 | 3,19 | 2,54 | 2,15 | 2,12 |
| D | 18 | 37,4 | 3,8e-08 | 3,64 | 2,14 | 2,25 | 1,97 |
| spolu | 60 | 64,6 | 6,1e-14 | 3,17 | 2,39 | 2,27 | 2,17 |

## Wilcoxonov párový test s Holmovou korekciou

Medián Δ [%] cez behy pre každú inštanciu, párovo medzi metódami. „lepšia / horšia“ = počet inštancií, kde má prvá metóda menší / väčší medián Δ. p_Holm = p upravené Holmovou korekciou cez všetky dvojice metód v danej skupine. Významne lepšia: p_Holm < 0,05 a viac inštancií „lepšia“ ako „horšia“.

| dvojica | skupina | inštancií | lepšia | horšia | p | p_Holm | významne lepšia |
|---|---|---|---|---|---|---|---|
| mGA vs. ILS | K | 18 | 0 | 0 | 1 | 1 | nie |
| mGA vs. ILS | S | 24 | 1 | 1 | 0,65 | 0,69 | nie |
| mGA vs. ILS | D | 18 | 3 | 0 | 0,11 | 0,33 | nie |
| mGA vs. ILS | spolu | 60 | 4 | 1 | 0,22 | 0,45 | nie |
| mGA vs. náhodné | K | 18 | 0 | 0 | 1 | 1 | nie |
| mGA vs. náhodné | S | 24 | 6 | 0 | 0,028 | 0,083 | nie |
| mGA vs. náhodné | D | 18 | 2 | 0 | 0,18 | 0,36 | nie |
| mGA vs. náhodné | spolu | 60 | 8 | 0 | 0,012 | 0,035 | áno |
| mGA vs. greedy | K | 18 | 2 | 0 | 0,18 | 1 | nie |
| mGA vs. greedy | S | 24 | 12 | 0 | 0,0022 | 0,011 | áno |
| mGA vs. greedy | D | 18 | 14 | 0 | 0,00098 | 0,0059 | áno |
| mGA vs. greedy | spolu | 60 | 28 | 0 | 3,8e-06 | 2,3e-05 | áno |
| ILS vs. náhodné | K | 18 | 0 | 0 | 1 | 1 | nie |
| ILS vs. náhodné | S | 24 | 5 | 1 | 0,35 | 0,69 | nie |
| ILS vs. náhodné | D | 18 | 0 | 1 | 0,32 | 0,36 | nie |
| ILS vs. náhodné | spolu | 60 | 5 | 2 | 0,87 | 0,87 | nie |
| ILS vs. greedy | K | 18 | 2 | 0 | 0,18 | 1 | nie |
| ILS vs. greedy | S | 24 | 13 | 0 | 0,0015 | 0,0088 | áno |
| ILS vs. greedy | D | 18 | 13 | 0 | 0,0015 | 0,0059 | áno |
| ILS vs. greedy | spolu | 60 | 28 | 0 | 3,8e-06 | 2,3e-05 | áno |
| náhodné vs. greedy | K | 18 | 2 | 0 | 0,18 | 1 | nie |
| náhodné vs. greedy | S | 24 | 11 | 3 | 0,016 | 0,063 | nie |
| náhodné vs. greedy | D | 18 | 14 | 0 | 0,00098 | 0,0059 | áno |
| náhodné vs. greedy | spolu | 60 | 27 | 3 | 9,3e-06 | 3,7e-05 | áno |

## Kritériá vhodnosti

| metóda | kritérium | hodnota | splnené |
|---|---|---|---|
| ILS | 1. K a S prípustné v ≥ 95 % behov | K 100 %, S 100 % | áno |
| ILS | 2. medián Δ ≤ 5 % | 0,00 % | áno |
| ILS | 3. významne lepšia ako greedy aj náhodné (Wilcoxon + Holm) v S a D | S vs. greedy: 13/0, p_Holm = 0,0088; S vs. náhodné: 5/1, p_Holm = 0,69; D vs. greedy: 13/0, p_Holm = 0,0059; D vs. náhodné: 0/1, p_Holm = 0,36 | nie |
| ILS | 4. σ f na D < 19 min | 0,9 min (náhodné v tomto experimente 1,6) | áno |
| ILS | 5. riešiteľné D prípustné v ≥ 95 % behov | 95,8 % | áno |
| mGA | 1. K a S prípustné v ≥ 95 % behov | K 100 %, S 100 % | áno |
| mGA | 2. medián Δ ≤ 5 % | 0,00 % | áno |
| mGA | 3. významne lepšia ako greedy aj náhodné (Wilcoxon + Holm) v S a D | S vs. greedy: 12/0, p_Holm = 0,011; S vs. náhodné: 6/0, p_Holm = 0,083; D vs. greedy: 14/0, p_Holm = 0,0059; D vs. náhodné: 2/0, p_Holm = 0,36 | nie |
| mGA | 4. σ f na D < 19 min | 1,0 min (náhodné v tomto experimente 1,6) | áno |
| mGA | 5. riešiteľné D prípustné v ≥ 95 % behov | 100,0 % | áno |

## Správanie metód (priemer na beh)

| metóda | prípustní kandidáti | neprípustní | nedekódovateľní |
|---|---|---|---|
| greedy | 75,8 % | 24,2 % | 0,0 % |
| náhodné | 78,6 % | 21,4 % | 0,0 % |
| ILS | 72,4 % | 27,6 % | 0,0 % |
| mGA | 83,9 % | 16,1 % | 0,0 % |

- greedy – porušenia kandidátov: O1 14,2 %, O6 12,5 %
- náhodné – porušenia kandidátov: O1 19,9 %, O6 10,4 %
- ILS – porušenia kandidátov: O1 27,4 %, O6 8,3 %
- mGA – porušenia kandidátov: O1 15,7 %, O6 5,9 %
- ILS: štart greedy 72 %, generator 28 %; perturbácie 58,7, kroky 90,6 (zlepšujúce 57,3, horšie prijaté 0,0), prázdne okolia 17,2; pôvod najlepšieho riešenia: greedy 53 %, perturbacia 31 %, lokalne 11 %, generator 6 %; None z operátorov 44,9 % (`pridaj_prvy_usek` 94,4 %, `odober_prestup` 84,5 %, `vymen_linku` 69,7 %).
- mGA: generácie 38,5 (najlepšie riešenie v priemere v 2,4. generácii), potomkovia lepší ako oba rodičia 15,1 z 333,7 vyhodnotených, lokálne hľadanie 38,1× (366,1 vyhodnotení, 25,9 zlepšení), obnovy populácie 7,0, nahradené duplicity 209,7; pôvod najlepšieho riešenia: greedy 54 %, ls 29 %, potomok 9 %, populacia 6 %, novy 2 %; None z operátorov 47,4 % (`pridaj_prvy_usek` 99,2 %, `odober_prestup` 93,9 %, `oprav_o1` 79,5 %).

## Konvergencia – medián Δ [%] po n vyhodnoteniach

| metóda | skupina | 10 | 20 | 50 | 100 | 200 | 500 | 1000 |
|---|---|---|---|---|---|---|---|---|
| greedy | K | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| greedy | S | 1,1 | 1,1 | 1,1 | 1,1 | 1,1 | 1,1 | 1,1 |
| greedy | D | 45,1 | 45,1 | 45,1 | 45,1 | 45,1 | 45,1 | 45,1 |
| náhodné | K | 3,2 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| náhodné | S | 27,6 | 13,8 | 6,7 | 1,1 | 0,0 | 0,0 | 0,0 |
| náhodné | D | 31,6 | 21,0 | 9,6 | 7,2 | 0,0 | 0,0 | 0,0 |
| ILS | K | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| ILS | S | 1,1 | 1,1 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| ILS | D | 21,2 | 12,7 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| mGA | K | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| mGA | S | 1,1 | 1,1 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| mGA | D | 21,2 | 12,3 | 3,5 | 0,0 | 0,0 | 0,0 | 0,0 |
