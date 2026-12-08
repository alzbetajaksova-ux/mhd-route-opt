# Presná referencia optima (RAPTOR)

Inštancie `data/instances.json`, α = 3 min. Vygenerované skriptom `scripts/run_referencia.py`. Pre každú inštanciu je overené, že `Hodnotitel.ohodnot` ohodnotí optimálneho kandidáta presne na f_opt a že greedy nie je lepší ako f_opt. Δ greedy sa počíta iba pri prípustnom greedy riešení.

## Podľa skupiny

| výber | inštancií | s prípustnou trasou | medián f_opt [min] | rozsah f_opt [min] | optimum iba pešo | optimum s 0 / 1 / 2 / 3 prestupmi | greedy optimálny (Δ ≤ 0,01 min) | medián Δ greedy [min] | čas výpočtu medián / max [s] |
|---|---|---|---|---|---|---|---|---|---|
| K | 18 | 18 | 22,7 | 10,3 – 41,0 | 5 | 9 / 4 / 0 / 0 | 15 z 18 | 0,0 | 0,30 / 0,33 |
| S | 24 | 24 | 29,9 | 20,1 – 70,5 | 1 | 9 / 6 / 8 / 0 | 11 z 24 | 4,0 | 0,30 / 0,37 |
| D | 18 | 18 | 61,8 | 32,2 – 92,9 | 0 | 1 / 13 / 3 / 1 | 4 z 18 | 14,2 | 0,29 / 0,34 |
| spolu | 60 | 60 | 34,4 | 10,3 – 92,9 | 6 | 19 / 23 / 11 / 1 | 30 z 60 | 0,0 | 0,29 / 0,37 |

## Podľa skupiny a času odchodu

| výber | inštancií | s prípustnou trasou | medián f_opt [min] | rozsah f_opt [min] | optimum iba pešo | optimum s 0 / 1 / 2 / 3 prestupmi | greedy optimálny (Δ ≤ 0,01 min) | medián Δ greedy [min] | čas výpočtu medián / max [s] |
|---|---|---|---|---|---|---|---|---|---|
| K ut0730 | 6 | 6 | 22,7 | 11,3 – 30,9 | 1 | 3 / 2 / 0 / 0 | 4 z 6 | 0,0 | 0,31 / 0,33 |
| K ut1300 | 6 | 6 | 22,7 | 12,3 – 40,7 | 2 | 3 / 1 / 0 / 0 | 5 z 6 | 0,0 | 0,31 / 0,33 |
| K so2200 | 6 | 6 | 21,2 | 10,3 – 41,0 | 2 | 3 / 1 / 0 / 0 | 6 z 6 | 0,0 | 0,29 / 0,29 |
| S ut0730 | 8 | 8 | 29,5 | 20,1 – 62,2 | 0 | 3 / 2 / 3 / 0 | 3 z 8 | 4,6 | 0,32 / 0,37 |
| S ut1300 | 8 | 8 | 29,6 | 26,1 – 62,2 | 0 | 3 / 2 / 3 / 0 | 4 z 8 | 1,8 | 0,31 / 0,32 |
| S so2200 | 8 | 8 | 39,1 | 25,1 – 70,5 | 1 | 3 / 2 / 2 / 0 | 4 z 8 | 3,1 | 0,27 / 0,31 |
| D ut0730 | 6 | 6 | 62,4 | 50,8 – 92,9 | 0 | 0 / 5 / 1 / 0 | 1 z 6 | 15,0 | 0,30 / 0,34 |
| D ut1300 | 6 | 6 | 64,0 | 61,8 – 75,0 | 0 | 0 / 4 / 1 / 1 | 1 z 6 | 28,2 | 0,30 / 0,34 |
| D so2200 | 6 | 6 | 54,8 | 32,2 – 74,0 | 0 | 1 / 4 / 1 / 0 | 2 z 6 | 4,0 | 0,26 / 0,29 |
