# Ablácia: operátory v2, pokuta miera

42 inštancií, metódy ILS, mGA; greedy 1 beh, ostatné 10 behov (seedy 0 – 9) s rozpočtom 1000 vyhodnotení. Pokuta v g: miera; α = 5 min. Vygenerované skriptom `scripts/run_experiments.py`.

Odchýlka Δ = (f − f_ref) / f_ref · 100 %, kde f_ref je presné optimum f_opt z referencie (RAPTOR, súbor `--referencia`). Neprípustný beh má Δ = ∞ (počíta sa do mediánu aj IQR). Úspech = prípustný beh s f − f_ref ≤ 0,01 min. σ f = priemer cez inštancie zo smerodajnej odchýlky f prípustných behov cez seedy. Podiel prípustných behov sa počíta iba na riešiteľných inštanciách (konečné f_ref).

## Kvalita, náklady a stabilita podľa metódy a skupiny

| metóda | skupina | behov | prípustné | medián Δ | IQR Δ [%] | úspešnosť | σ f [min] | medián času [s] | medián vyhodnotenia s najlepším |
|---|---|---|---|---|---|---|---|---|---|
| ILS | S | 240 | 100 % | 0,0 % | 0,0 – 1,1 | 74 % | 2,6 | 3,916 | 2 |
| ILS | D | 180 | 94 % | 0,0 % | 0,0 – 0,0 | 78 % | 2,3 | 4,989 | 40 |
| ILS | spolu | 420 | 97 % | 0,0 % | 0,0 – 0,0 | 76 % | 2,5 | 4,427 | 24 |
| mGA | S | 240 | 100 % | 0,0 % | 0,0 – 0,0 | 82 % | 0,8 | 1,176 | 2 |
| mGA | D | 180 | 96 % | 0,0 % | 0,0 – 0,0 | 87 % | 1,9 | 1,222 | 87 |
| mGA | spolu | 420 | 98 % | 0,0 % | 0,0 – 0,0 | 84 % | 1,3 | 1,196 | 43 |

## Podľa času odchodu

| metóda | skupina | čas | prípustné | medián Δ | úspešnosť | σ f [min] |
|---|---|---|---|---|---|---|
| ILS | S | ut0730 | 100 % | 0,0 % | 65 % | 4,3 |
| ILS | S | ut1300 | 100 % | 0,0 % | 79 % | 2,8 |
| ILS | S | so2200 | 100 % | 0,0 % | 79 % | 0,8 |
| ILS | D | ut0730 | 98 % | 0,0 % | 72 % | 3,1 |
| ILS | D | ut1300 | 100 % | 0,0 % | 82 % | 2,5 |
| ILS | D | so2200 | 83 % | 0,0 % | 80 % | 1,1 |
| mGA | S | ut0730 | 100 % | 0,0 % | 81 % | 0,7 |
| mGA | S | ut1300 | 100 % | 0,0 % | 88 % | 0,0 |
| mGA | S | so2200 | 100 % | 0,0 % | 79 % | 1,6 |
| mGA | D | ut0730 | 100 % | 0,0 % | 93 % | 0,5 |
| mGA | D | ut1300 | 100 % | 0,0 % | 97 % | 0,3 |
| mGA | D | so2200 | 87 % | 0,0 % | 70 % | 4,9 |

## Wilcoxonov párový test s Holmovou korekciou

Medián Δ [%] cez behy pre každú inštanciu, párovo medzi metódami. „lepšia / horšia“ = počet inštancií, kde má prvá metóda menší / väčší medián Δ. p_Holm = p upravené Holmovou korekciou cez všetky dvojice metód v danej skupine. Významne lepšia: p_Holm < 0,05 a viac inštancií „lepšia“ ako „horšia“.

| dvojica | skupina | inštancií | lepšia | horšia | p | p_Holm | významne lepšia |
|---|---|---|---|---|---|---|---|
| mGA vs. ILS | S | 24 | 5 | 2 | 0,24 | 0,24 | nie |
| mGA vs. ILS | D | 18 | 2 | 1 | 0,28 | 0,28 | nie |
| mGA vs. ILS | spolu | 42 | 7 | 3 | 0,14 | 0,14 | nie |

## Kritériá vhodnosti

| metóda | kritérium | hodnota | splnené |
|---|---|---|---|
| ILS | 1. K a S prípustné v ≥ 95 % behov | K –, S 100 % | – |
| ILS | 2. medián Δ ≤ 5 % | 0,00 % | áno |
| ILS | 3. významne lepšia ako greedy aj náhodné (Wilcoxon + Holm) v S a D |  | áno |
| ILS | 4. σ f na D < 19 min | 2,3 min (náhodné v tomto experimente –) | áno |
| ILS | 5. riešiteľné D prípustné v ≥ 95 % behov | 93,9 % | nie |
| mGA | 1. K a S prípustné v ≥ 95 % behov | K –, S 100 % | – |
| mGA | 2. medián Δ ≤ 5 % | 0,00 % | áno |
| mGA | 3. významne lepšia ako greedy aj náhodné (Wilcoxon + Holm) v S a D |  | áno |
| mGA | 4. σ f na D < 19 min | 1,9 min (náhodné v tomto experimente –) | áno |
| mGA | 5. riešiteľné D prípustné v ≥ 95 % behov | 95,6 % | áno |

## Správanie metód (priemer na beh)

| metóda | prípustní kandidáti | neprípustní | nedekódovateľní |
|---|---|---|---|
| ILS | 30,4 % | 69,6 % | 0,0 % |
| mGA | 49,5 % | 50,5 % | 0,0 % |

- ILS – porušenia kandidátov: O1 69,5 %, O6 24,4 %
- mGA – porušenia kandidátov: O1 50,1 %, O6 18,6 %
- ILS: štart greedy 73 %, generator 27 %; perturbácie 39,3, kroky 79,4 (zlepšujúce 59,6, horšie prijaté 0,0), prázdne okolia 0,4; pôvod najlepšieho riešenia: greedy 42 %, perturbacia 39 %, lokalne 16 %, generator 3 %; None z operátorov 38,4 % (`odober_prestup` 76,5 %, `oprav_o1` 61,7 %, `vymen_linku` 60,1 %).
- mGA: generácie 38,4 (najlepšie riešenie v priemere v 4,5. generácii), potomkovia lepší ako oba rodičia 16,4 z 367,2 vyhodnotených, lokálne hľadanie 38,8× (376,1 vyhodnotení, 26,9 zlepšení), obnovy populácie 6,8, nahradené duplicity 167,9; pôvod najlepšieho riešenia: ls 43 %, greedy 40 %, potomok 11 %, novy 3 %, populacia 3 %; None z operátorov 46,4 % (`odober_prestup` 94,9 %, `oprav_o1` 82,9 %, `vymen_linku` 64,6 %).

## Konvergencia – medián Δ [%] po n vyhodnoteniach

| metóda | skupina | 10 | 20 | 50 | 100 | 200 | 500 | 1000 |
|---|---|---|---|---|---|---|---|---|
| ILS | S | 1,1 | 1,1 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| ILS | D | 32,6 | 29,1 | 8,5 | 3,3 | 0,0 | 0,0 | 0,0 |
| mGA | S | 1,1 | 1,1 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| mGA | D | 32,0 | 28,8 | 12,9 | 3,1 | 0,0 | 0,0 | 0,0 |
