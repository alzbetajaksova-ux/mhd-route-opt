# Ladenie ILS (12 ladiacich inštancií)

96 kombinácií × 12 inštancií × 5 seedov, rozpočet 1 000 vyhodnotení, pokuta miera. Poradie = priemer poradí mediánu Δ cez inštancie (menšie je lepšie); priemer mediánov Δ oreže Δ = ∞ na 1 000 %. Vygenerované skriptom `scripts/ladenie.py`.

## Najlepších 10 kombinácií

| # | parametre | priem. poradie | medián Δ K / S / D [%] | priemer mediánov Δ [%] | prípustné D | úspešnosť | čas [s] |
|---|---|---|---|---|---|---|---|
| 1 | `{"vzorka": 5, "stagnacia": 10, "sila": 3, "prijatie": "metropolis"}` | 40,62 | 0,00 / 0,00 / 0,00 | 2,53 | 100,0 % | 81,7 % | 1,113 |
| 2 | `{"vzorka": 15, "stagnacia": 10, "sila": 3, "prijatie": "lepsi"}` | 40,62 | 0,00 / 0,00 / 0,00 | 2,53 | 100,0 % | 85,0 % | 2,369 |
| 3 | `{"vzorka": 5, "stagnacia": 30, "sila": 4, "prijatie": "metropolis"}` | 40,79 | 0,00 / 0,00 / 0,00 | 3,25 | 100,0 % | 81,7 % | 1,034 |
| 4 | `{"vzorka": 10, "stagnacia": 20, "sila": 2, "prijatie": "lepsi"}` | 42,50 | 0,00 / 0,00 / 0,00 | 3,54 | 100,0 % | 76,7 % | 1,941 |
| 5 | `{"vzorka": 5, "stagnacia": 10, "sila": 4, "prijatie": "lepsi"}` | 42,50 | 0,00 / 0,00 / 0,00 | 3,54 | 100,0 % | 83,3 % | 0,998 |
| 6 | `{"vzorka": 15, "stagnacia": 10, "sila": 2, "prijatie": "lepsi"}` | 42,50 | 0,00 / 0,00 / 0,00 | 3,54 | 100,0 % | 83,3 % | 2,600 |
| 7 | `{"vzorka": 15, "stagnacia": 10, "sila": 3, "prijatie": "metropolis"}` | 42,50 | 0,00 / 0,00 / 0,00 | 3,54 | 100,0 % | 83,3 % | 2,507 |
| 8 | `{"vzorka": 15, "stagnacia": 30, "sila": 3, "prijatie": "metropolis"}` | 42,50 | 0,00 / 0,00 / 0,00 | 3,54 | 100,0 % | 81,7 % | 1,719 |
| 9 | `{"vzorka": 10, "stagnacia": 20, "sila": 2, "prijatie": "metropolis"}` | 43,25 | 0,00 / 0,00 / 0,00 | 3,46 | 100,0 % | 80,0 % | 1,944 |
| 10 | `{"vzorka": 25, "stagnacia": 10, "sila": 4, "prijatie": "lepsi"}` | 43,29 | 0,00 / 0,00 / 0,00 | 3,88 | 100,0 % | 76,7 % | 2,579 |

Najhoršia kombinácia: `{"vzorka": 10, "stagnacia": 50, "sila": 2, "prijatie": "lepsi"}` (priemerné poradie 56,58, priemer mediánov Δ 8,54 %).

Baseline na tých istých inštanciách (greedy 1 beh, náhodné hľadanie s generátorom v2 rovnaké seedy):

- greedy: medián Δ K / S / D = 0,00 / 34,32 / 62,88 %, prípustné 100,0 %, úspešnosť 50,0 %
- nahodne: medián Δ K / S / D = 0,00 / 0,00 / 0,00 %, prípustné 100,0 %, úspešnosť 83,3 %

## Rozhodnutie ILS vs. simulované žíhanie

Pravidlo z plánu: ak ILS s prijatím 'lepsi' nie je na ladiacich inštanciách S a D lepší ako greedy, finálnou metódou je simulované žíhanie ('metropolis'). „Lepší“ = menší priemer mediánov Δ a viac lepších ako horších inštancií. Najlepšia kombinácia s 'lepsi': `{"vzorka": 15, "stagnacia": 10, "sila": 3, "prijatie": "lepsi"}`, s 'metropolis': `{"vzorka": 5, "stagnacia": 10, "sila": 3, "prijatie": "metropolis"}`.

| porovnanie (S a D, 8 inštancií) | lepšia / horšia | medián Δ | priemer mediánov Δ | p (Wilcoxon) |
|---|---|---|---|---|
| ILS lepsi vs. greedy | 6 / 0 | 0,00 vs. 38,36 % | 3,80 vs. 48,71 % | 0,031 |
| ILS lepsi vs. nahodne | 0 / 1 | 0,00 vs. 0,00 % | 3,80 vs. 2,98 % | 1,000 |
| ILS metropolis vs. greedy | 6 / 0 | 0,00 vs. 38,36 % | 3,80 vs. 48,71 % | 0,031 |
| ILS metropolis vs. nahodne | 0 / 1 | 0,00 vs. 0,00 % | 3,80 vs. 2,98 % | 1,000 |
| ILS lepsi vs. ILS metropolis | 0 / 0 | 0,00 vs. 0,00 % | 3,80 vs. 3,80 % | 1,000 |

**Rozhodnutie:** ILS s 'lepsi' je na ladiacich S a D lepší ako greedy (6 / 0 inštancií, priemer mediánov Δ 3,80 vs. 48,71 %) → finálna metóda **ILS (lepsi)** s parametrami `{"vzorka": 15, "stagnacia": 10, "sila": 3, "prijatie": "lepsi"}`.

Pri 8 inštanciách má Wilcoxonov test malú silu; rozhoduje priemer mediánov Δ a počet lepších / horších inštancií. Štatistické porovnanie robí finálny experiment na 60 testovacích inštanciách (osoba C).
