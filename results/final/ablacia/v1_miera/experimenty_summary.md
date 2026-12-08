# Ablácia: operátory v1, pokuta miera

42 inštancií, metódy ILS, mGA; greedy 1 beh, ostatné 10 behov (seedy 0 – 9) s rozpočtom 1000 vyhodnotení. Pokuta v g: miera; α = 5 min. Vygenerované skriptom `scripts/run_experiments.py`.

Odchýlka Δ = (f − f_ref) / f_ref · 100 %, kde f_ref je presné optimum f_opt z referencie (RAPTOR, súbor `--referencia`). Neprípustný beh má Δ = ∞ (počíta sa do mediánu aj IQR). Úspech = prípustný beh s f − f_ref ≤ 0,01 min. σ f = priemer cez inštancie zo smerodajnej odchýlky f prípustných behov cez seedy. Podiel prípustných behov sa počíta iba na riešiteľných inštanciách (konečné f_ref).

## Kvalita, náklady a stabilita podľa metódy a skupiny

| metóda | skupina | behov | prípustné | medián Δ | IQR Δ [%] | úspešnosť | σ f [min] | medián času [s] | medián vyhodnotenia s najlepším |
|---|---|---|---|---|---|---|---|---|---|
| ILS | S | 240 | 100 % | 1,1 % | 0,0 – 22,1 | 46 % | 0,3 | 0,764 | 1 |
| ILS | D | 180 | 71 % | 32,0 % | 8,5 – ∞ | 23 % | 3,4 | 0,967 | 1 |
| ILS | spolu | 420 | 87 % | 15,7 % | 0,0 – 57,0 | 36 % | 1,6 | 0,864 | 1 |
| mGA | S | 240 | 100 % | 1,1 % | 0,0 – 20,9 | 48 % | 2,4 | 0,647 | 1 |
| mGA | D | 180 | 80 % | 27,2 % | 0,0 – 72,5 | 33 % | 7,1 | 0,634 | 1 |
| mGA | spolu | 420 | 91 % | 8,5 % | 0,0 – 32,0 | 41 % | 4,4 | 0,642 | 1 |

## Podľa času odchodu

| metóda | skupina | čas | prípustné | medián Δ | úspešnosť | σ f [min] |
|---|---|---|---|---|---|---|
| ILS | S | ut0730 | 100 % | 8,4 % | 38 % | 0,7 |
| ILS | S | ut1300 | 100 % | 0,6 % | 50 % | 0,0 |
| ILS | S | so2200 | 100 % | 5,2 % | 50 % | 0,2 |
| ILS | D | ut0730 | 57 % | 30,6 % | 18 % | 0,9 |
| ILS | D | ut1300 | 70 % | 57,0 % | 18 % | 10,3 |
| ILS | D | so2200 | 85 % | 17,4 % | 33 % | 0,3 |
| mGA | S | ut0730 | 100 % | 1,1 % | 39 % | 3,1 |
| mGA | S | ut1300 | 100 % | 0,0 % | 54 % | 2,6 |
| mGA | S | so2200 | 100 % | 0,0 % | 51 % | 1,4 |
| mGA | D | ut0730 | 72 % | 28,4 % | 35 % | 6,3 |
| mGA | D | ut1300 | 83 % | 21,2 % | 30 % | 14,3 |
| mGA | D | so2200 | 85 % | 8,5 % | 33 % | 0,8 |

## Wilcoxonov párový test s Holmovou korekciou

Medián Δ [%] cez behy pre každú inštanciu, párovo medzi metódami. „lepšia / horšia“ = počet inštancií, kde má prvá metóda menší / väčší medián Δ. p_Holm = p upravené Holmovou korekciou cez všetky dvojice metód v danej skupine. Významne lepšia: p_Holm < 0,05 a viac inštancií „lepšia“ ako „horšia“.

| dvojica | skupina | inštancií | lepšia | horšia | p | p_Holm | významne lepšia |
|---|---|---|---|---|---|---|---|
| mGA vs. ILS | S | 24 | 1 | 0 | 0,32 | 0,32 | nie |
| mGA vs. ILS | D | 18 | 3 | 1 | 0,14 | 0,14 | nie |
| mGA vs. ILS | spolu | 42 | 4 | 1 | 0,08 | 0,08 | nie |

## Kritériá vhodnosti

| metóda | kritérium | hodnota | splnené |
|---|---|---|---|
| ILS | 1. K a S prípustné v ≥ 95 % behov | K –, S 100 % | – |
| ILS | 2. medián Δ ≤ 5 % | 15,68 % | nie |
| ILS | 3. významne lepšia ako greedy aj náhodné (Wilcoxon + Holm) v S a D |  | áno |
| ILS | 4. σ f na D < 19 min | 3,4 min (náhodné v tomto experimente –) | áno |
| ILS | 5. riešiteľné D prípustné v ≥ 95 % behov | 70,6 % | nie |
| mGA | 1. K a S prípustné v ≥ 95 % behov | K –, S 100 % | – |
| mGA | 2. medián Δ ≤ 5 % | 8,50 % | nie |
| mGA | 3. významne lepšia ako greedy aj náhodné (Wilcoxon + Holm) v S a D |  | áno |
| mGA | 4. σ f na D < 19 min | 7,1 min (náhodné v tomto experimente –) | áno |
| mGA | 5. riešiteľné D prípustné v ≥ 95 % behov | 80,0 % | nie |

## Správanie metód (priemer na beh)

| metóda | prípustní kandidáti | neprípustní | nedekódovateľní |
|---|---|---|---|
| ILS | 28,0 % | 38,9 % | 33,1 % |
| mGA | 29,1 % | 37,9 % | 33,0 % |

- ILS – porušenia kandidátov: O1 38,8 %, O3 33,1 %, O6 14,9 %
- mGA – porušenia kandidátov: O1 37,6 %, O3 33,0 %, O6 12,2 %
- ILS: štart greedy 100 %, generator 0 %; perturbácie 45,8, kroky 88,5 (zlepšujúce 48,4, horšie prijaté 0,0), prázdne okolia 1,3; pôvod najlepšieho riešenia: greedy 94 %, perturbacia 5 %, lokalne 1 %, generator 0 %; None z operátorov 47,7 % (`odober_prestup` 80,5 %, `vymen_linku` 61,8 %, `pridaj_prestup` 56,0 %).
- mGA: generácie 37,8 (najlepšie riešenie v priemere v 2,8. generácii), potomkovia lepší ako oba rodičia 13,7 z 300,9 vyhodnotených, lokálne hľadanie 38,2× (374,6 vyhodnotení, 19,0 zlepšení), obnovy populácie 6,9, nahradené duplicity 234,8; pôvod najlepšieho riešenia: greedy 83 %, ls 11 %, potomok 6 %, novy 1 %, populacia 0 %; None z operátorov 52,5 % (`odober_prestup` 89,7 %, `vymen_linku` 64,1 %, `pridaj_prestup` 60,7 %).

## Konvergencia – medián Δ [%] po n vyhodnoteniach

| metóda | skupina | 10 | 20 | 50 | 100 | 200 | 500 | 1000 |
|---|---|---|---|---|---|---|---|---|
| ILS | S | 1,1 | 1,1 | 1,1 | 1,1 | 1,1 | 1,1 | 1,1 |
| ILS | D | 45,1 | 45,1 | 33,2 | 32,0 | 32,0 | 32,0 | 32,0 |
| mGA | S | 1,1 | 1,1 | 1,1 | 1,1 | 1,1 | 1,1 | 1,1 |
| mGA | D | 45,1 | 45,1 | 33,2 | 32,6 | 31,3 | 30,6 | 27,2 |
