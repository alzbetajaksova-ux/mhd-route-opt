# Ladenie MGA (12 ladiacich inštancií)

24 kombinácií × 12 inštancií × 5 seedov, rozpočet 1 000 vyhodnotení, pokuta miera. Poradie = priemer poradí mediánu Δ cez inštancie (menšie je lepšie); priemer mediánov Δ oreže Δ = ∞ na 1 000 %. Vygenerované skriptom `scripts/ladenie.py`.

## Najlepších 10 kombinácií

| # | parametre | priem. poradie | medián Δ K / S / D [%] | priemer mediánov Δ [%] | prípustné D | úspešnosť | čas [s] |
|---|---|---|---|---|---|---|---|
| 1 | `{"velkost_populacie": 20, "p_ls": "najlepsi", "ls_krokov": 10, "p_mutacie": 0.5}` | 11,29 | 0,00 / 0,00 / 0,00 | 0,00 | 100,0 % | 95,0 % | 0,546 |
| 2 | `{"velkost_populacie": 40, "p_ls": "najlepsi", "ls_krokov": 5, "p_mutacie": 0.25}` | 11,29 | 0,00 / 0,00 / 0,00 | 0,00 | 100,0 % | 93,3 % | 0,516 |
| 3 | `{"velkost_populacie": 40, "p_ls": "najlepsi", "ls_krokov": 5, "p_mutacie": 0.5}` | 11,29 | 0,00 / 0,00 / 0,00 | 0,00 | 100,0 % | 93,3 % | 0,493 |
| 4 | `{"velkost_populacie": 40, "p_ls": 0.1, "ls_krokov": 10, "p_mutacie": 0.5}` | 11,58 | 0,00 / 0,00 / 0,00 | 0,38 | 100,0 % | 91,7 % | 0,707 |
| 5 | `{"velkost_populacie": 40, "p_ls": "najlepsi", "ls_krokov": 10, "p_mutacie": 0.25}` | 11,75 | 0,00 / 0,00 / 0,00 | 0,69 | 100,0 % | 95,0 % | 0,511 |
| 6 | `{"velkost_populacie": 20, "p_ls": 0.3, "ls_krokov": 10, "p_mutacie": 0.25}` | 11,83 | 0,00 / 0,00 / 0,00 | 1,38 | 100,0 % | 90,0 % | 0,764 |
| 7 | `{"velkost_populacie": 40, "p_ls": 0.1, "ls_krokov": 10, "p_mutacie": 0.25}` | 12,33 | 0,00 / 0,00 / 0,00 | 0,56 | 100,0 % | 90,0 % | 0,639 |
| 8 | `{"velkost_populacie": 20, "p_ls": 0.1, "ls_krokov": 10, "p_mutacie": 0.5}` | 12,33 | 0,00 / 0,00 / 0,00 | 0,56 | 100,0 % | 90,0 % | 0,686 |
| 9 | `{"velkost_populacie": 20, "p_ls": 0.1, "ls_krokov": 5, "p_mutacie": 0.25}` | 12,50 | 0,00 / 0,00 / 0,00 | 1,38 | 100,0 % | 90,0 % | 0,660 |
| 10 | `{"velkost_populacie": 20, "p_ls": 0.1, "ls_krokov": 5, "p_mutacie": 0.5}` | 12,50 | 0,00 / 0,00 / 0,00 | 1,38 | 100,0 % | 91,7 % | 0,625 |

Najhoršia kombinácia: `{"velkost_populacie": 40, "p_ls": "najlepsi", "ls_krokov": 10, "p_mutacie": 0.5}` (priemerné poradie 13,83, priemer mediánov Δ 3,54 %).

Baseline na tých istých inštanciách (greedy 1 beh, náhodné hľadanie s generátorom v2 rovnaké seedy):

- greedy: medián Δ K / S / D = 0,00 / 34,32 / 62,88 %, prípustné 100,0 %, úspešnosť 50,0 %
- nahodne: medián Δ K / S / D = 0,00 / 0,00 / 0,00 %, prípustné 100,0 %, úspešnosť 83,3 %

## Najlepšia kombinácia vs. baseline

| porovnanie (S a D, 8 inštancií) | lepšia / horšia | medián Δ | priemer mediánov Δ | p (Wilcoxon) |
|---|---|---|---|---|
| mga vs. greedy | 6 / 0 | 0,00 vs. 38,36 % | 0,00 vs. 48,71 % | 0,031 |
| mga vs. nahodne | 2 / 0 | 0,00 vs. 0,00 % | 0,00 vs. 2,98 % | 0,500 |

Pri 8 inštanciách má Wilcoxonov test malú silu; rozhoduje priemer mediánov Δ a počet lepších / horších inštancií. Štatistické porovnanie robí finálny experiment na 60 testovacích inštanciách (osoba C).
