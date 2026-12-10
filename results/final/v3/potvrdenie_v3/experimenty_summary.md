# Potvrdzujúca sada: generátor v3

60 inštancií, metódy greedy, náhodné, ILS, mGA; greedy 1 beh, ostatné 20 behov (seedy 0 – 19) s rozpočtom 1000 vyhodnotení. Pokuta v g: miera; α = 5 min. Vygenerované skriptom `scripts/run_experiments.py`.

Odchýlka Δ = (f − f_ref) / f_ref · 100 %, kde f_ref je presné optimum f_opt z referencie (RAPTOR, súbor `--referencia`). Neprípustný beh má Δ = ∞ (počíta sa do mediánu aj IQR). Úspech = prípustný beh s f − f_ref ≤ 0,01 min. σ f = priemer cez inštancie zo smerodajnej odchýlky f prípustných behov cez seedy. Podiel prípustných behov sa počíta iba na riešiteľných inštanciách (konečné f_ref).

## Kvalita, náklady a stabilita podľa metódy a skupiny

| metóda | skupina | behov | prípustné | medián Δ | IQR Δ [%] | úspešnosť | σ f [min] | medián času [s] | medián vyhodnotenia s najlepším |
|---|---|---|---|---|---|---|---|---|---|
| greedy | K | 18 | 100 % | 0,0 % | 0,0 – 2,1 | 72 % | – | 0,013 | 1 |
| greedy | S | 24 | 100 % | 0,0 % | 0,0 – 21,7 | 54 % | – | 0,008 | 1 |
| greedy | D | 18 | 89 % | 60,5 % | 5,2 – 167,0 | 22 % | – | 0,007 | 2 |
| greedy | spolu | 60 | 97 % | 0,9 % | 0,0 – 43,7 | 50 % | – | 0,008 | 1 |
| náhodné | K | 360 | 100 % | 0,0 % | 0,0 – 0,0 | 80 % | 0,1 | 1,017 | 10 |
| náhodné | S | 480 | 100 % | 0,0 % | 0,0 – 4,4 | 69 % | 0,9 | 0,998 | 26 |
| náhodné | D | 360 | 100 % | 0,0 % | 0,0 – 9,0 | 63 % | 1,3 | 0,983 | 80 |
| náhodné | spolu | 1200 | 100 % | 0,0 % | 0,0 – 3,3 | 70 % | 0,8 | 0,999 | 26 |
| ILS | K | 360 | 100 % | 0,0 % | 0,0 – 0,0 | 89 % | 0,1 | 2,307 | 1 |
| ILS | S | 480 | 100 % | 0,0 % | 0,0 – 0,0 | 83 % | 0,5 | 3,031 | 1 |
| ILS | D | 360 | 100 % | 0,0 % | 0,0 – 0,0 | 77 % | 3,0 | 3,065 | 25 |
| ILS | spolu | 1200 | 100 % | 0,0 % | 0,0 – 0,0 | 83 % | 1,1 | 2,751 | 2 |
| mGA | K | 360 | 100 % | 0,0 % | 0,0 – 0,0 | 88 % | 0,1 | 1,175 | 1 |
| mGA | S | 480 | 100 % | 0,0 % | 0,0 – 0,0 | 82 % | 0,4 | 1,352 | 1 |
| mGA | D | 360 | 100 % | 0,0 % | 0,0 – 0,0 | 85 % | 0,9 | 1,155 | 38 |
| mGA | spolu | 1200 | 100 % | 0,0 % | 0,0 – 0,0 | 85 % | 0,5 | 1,225 | 2 |

## Podľa času odchodu

| metóda | skupina | čas | prípustné | medián Δ | úspešnosť | σ f [min] |
|---|---|---|---|---|---|---|
| greedy | K | ut0730 | 100 % | 0,0 % | 83 % | – |
| greedy | K | ut1300 | 100 % | 0,0 % | 67 % | – |
| greedy | K | so2200 | 100 % | 0,0 % | 67 % | – |
| greedy | S | ut0730 | 100 % | 4,3 % | 50 % | – |
| greedy | S | ut1300 | 100 % | 0,9 % | 50 % | – |
| greedy | S | so2200 | 100 % | 0,0 % | 62 % | – |
| greedy | D | ut0730 | 83 % | 92,0 % | 17 % | – |
| greedy | D | ut1300 | 83 % | 82,1 % | 17 % | – |
| greedy | D | so2200 | 100 % | 30,9 % | 33 % | – |
| náhodné | K | ut0730 | 100 % | 0,0 % | 100 % | 0,0 |
| náhodné | K | ut1300 | 100 % | 0,0 % | 84 % | 0,1 |
| náhodné | K | so2200 | 100 % | 0,0 % | 55 % | 0,1 |
| náhodné | S | ut0730 | 100 % | 0,0 % | 75 % | 0,5 |
| náhodné | S | ut1300 | 100 % | 0,0 % | 58 % | 1,1 |
| náhodné | S | so2200 | 100 % | 0,0 % | 74 % | 1,2 |
| náhodné | D | ut0730 | 100 % | 0,0 % | 53 % | 1,3 |
| náhodné | D | ut1300 | 100 % | 0,0 % | 52 % | 2,3 |
| náhodné | D | so2200 | 100 % | 0,0 % | 84 % | 0,5 |
| ILS | K | ut0730 | 100 % | 0,0 % | 100 % | 0,0 |
| ILS | K | ut1300 | 100 % | 0,0 % | 92 % | 0,2 |
| ILS | K | so2200 | 100 % | 0,0 % | 76 % | 0,1 |
| ILS | S | ut0730 | 100 % | 0,0 % | 89 % | 0,4 |
| ILS | S | ut1300 | 100 % | 0,0 % | 76 % | 0,4 |
| ILS | S | so2200 | 100 % | 0,0 % | 84 % | 0,8 |
| ILS | D | ut0730 | 100 % | 0,0 % | 75 % | 0,5 |
| ILS | D | ut1300 | 100 % | 0,0 % | 75 % | 2,4 |
| ILS | D | so2200 | 100 % | 0,0 % | 82 % | 5,9 |
| mGA | K | ut0730 | 100 % | 0,0 % | 100 % | 0,0 |
| mGA | K | ut1300 | 100 % | 0,0 % | 87 % | 0,1 |
| mGA | K | so2200 | 100 % | 0,0 % | 78 % | 0,1 |
| mGA | S | ut0730 | 100 % | 0,0 % | 91 % | 0,2 |
| mGA | S | ut1300 | 100 % | 0,0 % | 71 % | 0,4 |
| mGA | S | so2200 | 100 % | 0,0 % | 84 % | 0,6 |
| mGA | D | ut0730 | 100 % | 0,0 % | 89 % | 0,2 |
| mGA | D | ut1300 | 100 % | 0,0 % | 79 % | 2,0 |
| mGA | D | so2200 | 100 % | 0,0 % | 88 % | 0,6 |

## Friedmanov test

Mediány Δ [%] na inštanciu cez všetky metódy; menšie priemerné poradie = lepšia metóda (1 = najlepšia).

| skupina | inštancií | χ² | p | poradie greedy | poradie náhodné | poradie ILS | poradie mGA |
|---|---|---|---|---|---|---|---|
| K | 18 | 6,6 | 0,084 | 2,75 | 2,56 | 2,33 | 2,36 |
| S | 24 | 26,7 | 7e-06 | 3,12 | 2,52 | 2,15 | 2,21 |
| D | 18 | 32,1 | 4,9e-07 | 3,56 | 2,53 | 1,97 | 1,94 |
| spolu | 60 | 64,7 | 5,8e-14 | 3,14 | 2,53 | 2,15 | 2,17 |

## Wilcoxonov párový test s Holmovou korekciou

Medián Δ [%] cez behy pre každú inštanciu, párovo medzi metódami. „lepšia / horšia“ = počet inštancií, kde má prvá metóda menší / väčší medián Δ. p_Holm = p upravené Holmovou korekciou cez všetky dvojice metód v danej skupine. Významne lepšia: p_Holm < 0,05 a viac inštancií „lepšia“ ako „horšia“.

| dvojica | skupina | inštancií | lepšia | horšia | p | p_Holm | významne lepšia |
|---|---|---|---|---|---|---|---|
| mGA vs. ILS | K | 18 | 1 | 1 | 0,65 | 0,65 | nie |
| mGA vs. ILS | S | 24 | 0 | 1 | 0,32 | 0,32 | nie |
| mGA vs. ILS | D | 18 | 1 | 1 | 0,65 | 0,65 | nie |
| mGA vs. ILS | spolu | 60 | 2 | 3 | 0,35 | 0,35 | nie |
| mGA vs. náhodné | K | 18 | 2 | 0 | 0,18 | 0,58 | nie |
| mGA vs. náhodné | S | 24 | 5 | 0 | 0,043 | 0,086 | nie |
| mGA vs. náhodné | D | 18 | 7 | 0 | 0,018 | 0,054 | nie |
| mGA vs. náhodné | spolu | 60 | 14 | 0 | 0,00098 | 0,0029 | áno |
| mGA vs. greedy | K | 18 | 3 | 0 | 0,11 | 0,54 | nie |
| mGA vs. greedy | S | 24 | 10 | 0 | 0,005 | 0,03 | áno |
| mGA vs. greedy | D | 18 | 13 | 0 | 0,0015 | 0,0088 | áno |
| mGA vs. greedy | spolu | 60 | 26 | 0 | 8,3e-06 | 4,1e-05 | áno |
| ILS vs. náhodné | K | 18 | 2 | 0 | 0,18 | 0,58 | nie |
| ILS vs. náhodné | S | 24 | 6 | 0 | 0,028 | 0,083 | nie |
| ILS vs. náhodné | D | 18 | 6 | 0 | 0,028 | 0,055 | nie |
| ILS vs. náhodné | spolu | 60 | 14 | 0 | 0,00098 | 0,0029 | áno |
| ILS vs. greedy | K | 18 | 4 | 0 | 0,068 | 0,41 | nie |
| ILS vs. greedy | S | 24 | 10 | 0 | 0,005 | 0,03 | áno |
| ILS vs. greedy | D | 18 | 13 | 0 | 0,0015 | 0,0088 | áno |
| ILS vs. greedy | spolu | 60 | 27 | 0 | 5,6e-06 | 3,4e-05 | áno |
| náhodné vs. greedy | K | 18 | 3 | 1 | 0,14 | 0,58 | nie |
| náhodné vs. greedy | S | 24 | 10 | 0 | 0,0051 | 0,03 | áno |
| náhodné vs. greedy | D | 18 | 13 | 1 | 0,0019 | 0,0088 | áno |
| náhodné vs. greedy | spolu | 60 | 26 | 2 | 9e-06 | 4,1e-05 | áno |

## Kritériá vhodnosti

| metóda | kritérium | hodnota | splnené |
|---|---|---|---|
| ILS | 1. K a S prípustné v ≥ 95 % behov | K 100 %, S 100 % | áno |
| ILS | 2. medián Δ ≤ 5 % | 0,00 % | áno |
| ILS | 3. významne lepšia ako greedy aj náhodné (Wilcoxon + Holm) v S a D | S vs. greedy: 10/0, p_Holm = 0,03; S vs. náhodné: 6/0, p_Holm = 0,083; D vs. greedy: 13/0, p_Holm = 0,0088; D vs. náhodné: 6/0, p_Holm = 0,055 | nie |
| ILS | 4. σ f na D < 19 min | 3,0 min (náhodné v tomto experimente 1,3) | áno |
| ILS | 5. riešiteľné D prípustné v ≥ 95 % behov | 100,0 % | áno |
| mGA | 1. K a S prípustné v ≥ 95 % behov | K 100 %, S 100 % | áno |
| mGA | 2. medián Δ ≤ 5 % | 0,00 % | áno |
| mGA | 3. významne lepšia ako greedy aj náhodné (Wilcoxon + Holm) v S a D | S vs. greedy: 10/0, p_Holm = 0,03; S vs. náhodné: 5/0, p_Holm = 0,086; D vs. greedy: 13/0, p_Holm = 0,0088; D vs. náhodné: 7/0, p_Holm = 0,054 | nie |
| mGA | 4. σ f na D < 19 min | 0,9 min (náhodné v tomto experimente 1,3) | áno |
| mGA | 5. riešiteľné D prípustné v ≥ 95 % behov | 100,0 % | áno |

## Správanie metód (priemer na beh)

| metóda | prípustní kandidáti | neprípustní | nedekódovateľní |
|---|---|---|---|
| greedy | 77,5 % | 22,5 % | 0,0 % |
| náhodné | 80,4 % | 19,6 % | 0,0 % |
| ILS | 75,0 % | 25,0 % | 0,0 % |
| mGA | 85,2 % | 14,8 % | 0,0 % |

- greedy – porušenia kandidátov: O1 17,5 %, O6 6,7 %
- náhodné – porušenia kandidátov: O1 18,4 %, O6 10,2 %
- ILS – porušenia kandidátov: O1 24,6 %, O6 8,1 %
- mGA – porušenia kandidátov: O1 14,3 %, O6 5,9 %
- ILS: štart greedy 72 %, generator 28 %; perturbácie 58,2, kroky 91,0 (zlepšujúce 56,9, horšie prijaté 0,0), prázdne okolia 16,6; pôvod najlepšieho riešenia: greedy 56 %, perturbacia 25 %, lokalne 15 %, generator 4 %; None z operátorov 42,3 % (`pridaj_prvy_usek` 97,6 %, `odober_prestup` 85,1 %, `oprav_o1` 67,5 %).
- mGA: generácie 38,2 (najlepšie riešenie v priemere v 2,9. generácii), potomkovia lepší ako oba rodičia 14,7 z 330,1 vyhodnotených, lokálne hľadanie 37,7× (369,9 vyhodnotení, 25,3 zlepšení), obnovy populácie 6,9, nahradené duplicity 210,2; pôvod najlepšieho riešenia: greedy 56 %, ls 28 %, potomok 9 %, populacia 4 %, novy 3 %; None z operátorov 44,6 % (`odober_prestup` 94,2 %, `oprav_o1` 82,5 %, `nahrad_dva_prestupy` 68,2 %).

## Konvergencia – medián Δ [%] po n vyhodnoteniach

| metóda | skupina | 10 | 20 | 50 | 100 | 200 | 500 | 1000 |
|---|---|---|---|---|---|---|---|---|
| greedy | K | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| greedy | S | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| greedy | D | 60,5 | 60,5 | 60,5 | 60,5 | 60,5 | 60,5 | 60,5 |
| náhodné | K | 5,1 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| náhodné | S | 10,3 | 2,5 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| náhodné | D | 28,2 | 14,1 | 7,4 | 4,3 | 0,0 | 0,0 | 0,0 |
| ILS | K | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| ILS | S | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| ILS | D | 9,1 | 8,5 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| mGA | K | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| mGA | S | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| mGA | D | 9,1 | 8,5 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
