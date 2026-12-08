# Ablácia: operátory v1, pokuta pocet

42 inštancií, metódy ILS, mGA; greedy 1 beh, ostatné 10 behov (seedy 0 – 9) s rozpočtom 1000 vyhodnotení. Pokuta v g: pocet; α = 5 min. Vygenerované skriptom `scripts/run_experiments.py`.

Odchýlka Δ = (f − f_ref) / f_ref · 100 %, kde f_ref je presné optimum f_opt z referencie (RAPTOR, súbor `--referencia`). Neprípustný beh má Δ = ∞ (počíta sa do mediánu aj IQR). Úspech = prípustný beh s f − f_ref ≤ 0,01 min. σ f = priemer cez inštancie zo smerodajnej odchýlky f prípustných behov cez seedy. Podiel prípustných behov sa počíta iba na riešiteľných inštanciách (konečné f_ref).

## Kvalita, náklady a stabilita podľa metódy a skupiny

| metóda | skupina | behov | prípustné | medián Δ | IQR Δ [%] | úspešnosť | σ f [min] | medián času [s] | medián vyhodnotenia s najlepším |
|---|---|---|---|---|---|---|---|---|---|
| ILS | S | 240 | 100 % | 1,1 % | 0,0 – 22,1 | 46 % | 0,1 | 0,747 | 1 |
| ILS | D | 180 | 77 % | 29,5 % | 5,3 – 100,1 | 23 % | 2,8 | 0,942 | 1 |
| ILS | spolu | 420 | 90 % | 13,6 % | 0,0 – 57,0 | 36 % | 1,2 | 0,803 | 1 |
| mGA | S | 240 | 100 % | 1,1 % | 0,0 – 21,4 | 48 % | 1,9 | 0,645 | 1 |
| mGA | D | 180 | 77 % | 30,6 % | 0,0 – 100,1 | 27 % | 6,1 | 0,631 | 1 |
| mGA | spolu | 420 | 90 % | 11,5 % | 0,0 – 33,9 | 39 % | 3,6 | 0,639 | 1 |

## Podľa času odchodu

| metóda | skupina | čas | prípustné | medián Δ | úspešnosť | σ f [min] |
|---|---|---|---|---|---|---|
| ILS | S | ut0730 | 100 % | 8,4 % | 38 % | 0,0 |
| ILS | S | ut1300 | 100 % | 0,6 % | 50 % | 0,0 |
| ILS | S | so2200 | 100 % | 5,2 % | 50 % | 0,2 |
| ILS | D | ut0730 | 67 % | 28,4 % | 17 % | 0,6 |
| ILS | D | ut1300 | 80 % | 57,0 % | 18 % | 8,2 |
| ILS | D | so2200 | 85 % | 17,4 % | 33 % | 0,3 |
| mGA | S | ut0730 | 100 % | 8,4 % | 39 % | 3,0 |
| mGA | S | ut1300 | 100 % | 0,6 % | 50 % | 1,9 |
| mGA | S | so2200 | 100 % | 0,0 % | 54 % | 0,8 |
| mGA | D | ut0730 | 62 % | 30,6 % | 25 % | 3,5 |
| mGA | D | ut1300 | 85 % | 57,0 % | 22 % | 13,6 |
| mGA | D | so2200 | 85 % | 17,4 % | 33 % | 0,3 |

## Wilcoxonov párový test s Holmovou korekciou

Medián Δ [%] cez behy pre každú inštanciu, párovo medzi metódami. „lepšia / horšia“ = počet inštancií, kde má prvá metóda menší / väčší medián Δ. p_Holm = p upravené Holmovou korekciou cez všetky dvojice metód v danej skupine. Významne lepšia: p_Holm < 0,05 a viac inštancií „lepšia“ ako „horšia“.

| dvojica | skupina | inštancií | lepšia | horšia | p | p_Holm | významne lepšia |
|---|---|---|---|---|---|---|---|
| mGA vs. ILS | S | 24 | 1 | 0 | 0,32 | 0,32 | nie |
| mGA vs. ILS | D | 18 | 1 | 1 | 0,65 | 0,65 | nie |
| mGA vs. ILS | spolu | 42 | 2 | 1 | 0,59 | 0,59 | nie |

## Kritériá vhodnosti

| metóda | kritérium | hodnota | splnené |
|---|---|---|---|
| ILS | 1. K a S prípustné v ≥ 95 % behov | K –, S 100 % | – |
| ILS | 2. medián Δ ≤ 5 % | 13,60 % | nie |
| ILS | 3. významne lepšia ako greedy aj náhodné (Wilcoxon + Holm) v S a D |  | áno |
| ILS | 4. σ f na D < 19 min | 2,8 min (náhodné v tomto experimente –) | áno |
| ILS | 5. riešiteľné D prípustné v ≥ 95 % behov | 77,2 % | nie |
| mGA | 1. K a S prípustné v ≥ 95 % behov | K –, S 100 % | – |
| mGA | 2. medián Δ ≤ 5 % | 11,53 % | nie |
| mGA | 3. významne lepšia ako greedy aj náhodné (Wilcoxon + Holm) v S a D |  | áno |
| mGA | 4. σ f na D < 19 min | 6,1 min (náhodné v tomto experimente –) | áno |
| mGA | 5. riešiteľné D prípustné v ≥ 95 % behov | 77,2 % | nie |

## Správanie metód (priemer na beh)

| metóda | prípustní kandidáti | neprípustní | nedekódovateľní |
|---|---|---|---|
| ILS | 29,8 % | 38,1 % | 32,1 % |
| mGA | 28,2 % | 38,3 % | 33,5 % |

- ILS – porušenia kandidátov: O1 38,0 %, O3 32,1 %, O6 11,7 %
- mGA – porušenia kandidátov: O1 38,0 %, O3 33,5 %, O6 11,3 %
- ILS: štart greedy 99 %, generator 1 %; perturbácie 46,0, kroky 88,1 (zlepšujúce 48,1, horšie prijaté 0,0), prázdne okolia 1,1; pôvod najlepšieho riešenia: greedy 86 %, perturbacia 12 %, lokalne 2 %, generator 0 %; None z operátorov 46,3 % (`odober_prestup` 81,8 %, `vymen_linku` 59,3 %, `posun_prestupu` 53,6 %).
- mGA: generácie 37,9 (najlepšie riešenie v priemere v 3,7. generácii), potomkovia lepší ako oba rodičia 13,6 z 299,6 vyhodnotených, lokálne hľadanie 38,3× (374,8 vyhodnotení, 19,6 zlepšení), obnovy populácie 6,9, nahradené duplicity 236,6; pôvod najlepšieho riešenia: greedy 77 %, ls 15 %, potomok 7 %, novy 2 %, populacia 0 %; None z operátorov 52,1 % (`odober_prestup` 90,0 %, `vymen_linku` 65,6 %, `pridaj_prestup` 57,2 %).

## Konvergencia – medián Δ [%] po n vyhodnoteniach

| metóda | skupina | 10 | 20 | 50 | 100 | 200 | 500 | 1000 |
|---|---|---|---|---|---|---|---|---|
| ILS | S | 1,1 | 1,1 | 1,1 | 1,1 | 1,1 | 1,1 | 1,1 |
| ILS | D | 45,1 | 45,1 | 33,2 | 32,0 | 32,0 | 32,0 | 29,5 |
| mGA | S | 1,1 | 1,1 | 1,1 | 1,1 | 1,1 | 1,1 | 1,1 |
| mGA | D | 45,1 | 45,1 | 33,2 | 33,2 | 32,0 | 31,3 | 30,6 |
