# Ablácia: operátory v2, pokuta pocet

42 inštancií, metódy ILS, mGA; greedy 1 beh, ostatné 10 behov (seedy 0 – 9) s rozpočtom 1000 vyhodnotení. Pokuta v g: pocet; α = 5 min. Vygenerované skriptom `scripts/run_experiments.py`.

Odchýlka Δ = (f − f_ref) / f_ref · 100 %, kde f_ref je presné optimum f_opt z referencie (RAPTOR, súbor `--referencia`). Neprípustný beh má Δ = ∞ (počíta sa do mediánu aj IQR). Úspech = prípustný beh s f − f_ref ≤ 0,01 min. σ f = priemer cez inštancie zo smerodajnej odchýlky f prípustných behov cez seedy. Podiel prípustných behov sa počíta iba na riešiteľných inštanciách (konečné f_ref).

## Kvalita, náklady a stabilita podľa metódy a skupiny

| metóda | skupina | behov | prípustné | medián Δ | IQR Δ [%] | úspešnosť | σ f [min] | medián času [s] | medián vyhodnotenia s najlepším |
|---|---|---|---|---|---|---|---|---|---|
| ILS | S | 240 | 100 % | 0,0 % | 0,0 – 1,1 | 73 % | 3,0 | 3,919 | 2 |
| ILS | D | 180 | 94 % | 0,0 % | 0,0 – 0,0 | 79 % | 4,4 | 4,549 | 46 |
| ILS | spolu | 420 | 98 % | 0,0 % | 0,0 – 0,0 | 76 % | 3,6 | 4,298 | 23 |
| mGA | S | 240 | 100 % | 0,0 % | 0,0 – 0,0 | 83 % | 0,8 | 1,198 | 2 |
| mGA | D | 180 | 98 % | 0,0 % | 0,0 – 0,0 | 90 % | 1,5 | 1,248 | 98 |
| mGA | spolu | 420 | 99 % | 0,0 % | 0,0 – 0,0 | 86 % | 1,1 | 1,215 | 54 |

## Podľa času odchodu

| metóda | skupina | čas | prípustné | medián Δ | úspešnosť | σ f [min] |
|---|---|---|---|---|---|---|
| ILS | S | ut0730 | 100 % | 0,0 % | 65 % | 4,5 |
| ILS | S | ut1300 | 100 % | 0,0 % | 78 % | 3,1 |
| ILS | S | so2200 | 100 % | 0,0 % | 78 % | 1,3 |
| ILS | D | ut0730 | 100 % | 0,0 % | 80 % | 5,2 |
| ILS | D | ut1300 | 100 % | 0,0 % | 77 % | 6,5 |
| ILS | D | so2200 | 83 % | 0,0 % | 80 % | 1,1 |
| mGA | S | ut0730 | 100 % | 0,0 % | 81 % | 0,7 |
| mGA | S | ut1300 | 100 % | 0,0 % | 88 % | 0,0 |
| mGA | S | so2200 | 100 % | 0,0 % | 81 % | 1,7 |
| mGA | D | ut0730 | 100 % | 0,0 % | 97 % | 0,4 |
| mGA | D | ut1300 | 100 % | 0,0 % | 97 % | 0,3 |
| mGA | D | so2200 | 93 % | 0,0 % | 77 % | 3,7 |

## Wilcoxonov párový test s Holmovou korekciou

Medián Δ [%] cez behy pre každú inštanciu, párovo medzi metódami. „lepšia / horšia“ = počet inštancií, kde má prvá metóda menší / väčší medián Δ. p_Holm = p upravené Holmovou korekciou cez všetky dvojice metód v danej skupine. Významne lepšia: p_Holm < 0,05 a viac inštancií „lepšia“ ako „horšia“.

| dvojica | skupina | inštancií | lepšia | horšia | p | p_Holm | významne lepšia |
|---|---|---|---|---|---|---|---|
| mGA vs. ILS | S | 24 | 5 | 1 | 0,11 | 0,11 | nie |
| mGA vs. ILS | D | 18 | 3 | 1 | 0,14 | 0,14 | nie |
| mGA vs. ILS | spolu | 42 | 8 | 2 | 0,028 | 0,028 | áno |

## Kritériá vhodnosti

| metóda | kritérium | hodnota | splnené |
|---|---|---|---|
| ILS | 1. K a S prípustné v ≥ 95 % behov | K –, S 100 % | – |
| ILS | 2. medián Δ ≤ 5 % | 0,00 % | áno |
| ILS | 3. významne lepšia ako greedy aj náhodné (Wilcoxon + Holm) v S a D |  | áno |
| ILS | 4. σ f na D < 19 min | 4,4 min (náhodné v tomto experimente –) | áno |
| ILS | 5. riešiteľné D prípustné v ≥ 95 % behov | 94,4 % | nie |
| mGA | 1. K a S prípustné v ≥ 95 % behov | K –, S 100 % | – |
| mGA | 2. medián Δ ≤ 5 % | 0,00 % | áno |
| mGA | 3. významne lepšia ako greedy aj náhodné (Wilcoxon + Holm) v S a D |  | áno |
| mGA | 4. σ f na D < 19 min | 1,5 min (náhodné v tomto experimente –) | áno |
| mGA | 5. riešiteľné D prípustné v ≥ 95 % behov | 97,8 % | áno |

## Správanie metód (priemer na beh)

| metóda | prípustní kandidáti | neprípustní | nedekódovateľní |
|---|---|---|---|
| ILS | 30,2 % | 69,8 % | 0,0 % |
| mGA | 49,3 % | 50,7 % | 0,0 % |

- ILS – porušenia kandidátov: O1 69,7 %, O6 23,6 %
- mGA – porušenia kandidátov: O1 50,3 %, O6 18,3 %
- ILS: štart greedy 74 %, generator 26 %; perturbácie 38,1, kroky 79,8 (zlepšujúce 59,5, horšie prijaté 0,0), prázdne okolia 0,4; pôvod najlepšieho riešenia: greedy 43 %, perturbacia 38 %, lokalne 15 %, generator 4 %; None z operátorov 38,3 % (`odober_prestup` 78,1 %, `vymen_linku` 60,8 %, `oprav_o1` 57,2 %).
- mGA: generácie 38,3 (najlepšie riešenie v priemere v 5,0. generácii), potomkovia lepší ako oba rodičia 17,1 z 369,0 vyhodnotených, lokálne hľadanie 38,7× (375,7 vyhodnotení, 26,7 zlepšení), obnovy populácie 6,8, nahradené duplicity 167,0; pôvod najlepšieho riešenia: ls 43 %, greedy 39 %, potomok 10 %, novy 5 %, populacia 3 %; None z operátorov 46,3 % (`odober_prestup` 94,7 %, `oprav_o1` 82,2 %, `nahrad_dva_prestupy` 65,6 %).

## Konvergencia – medián Δ [%] po n vyhodnoteniach

| metóda | skupina | 10 | 20 | 50 | 100 | 200 | 500 | 1000 |
|---|---|---|---|---|---|---|---|---|
| ILS | S | 1,1 | 1,1 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| ILS | D | 32,6 | 29,1 | 8,5 | 6,0 | 0,0 | 0,0 | 0,0 |
| mGA | S | 1,1 | 1,1 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| mGA | D | 32,0 | 28,8 | 12,8 | 2,7 | 0,0 | 0,0 | 0,0 |
