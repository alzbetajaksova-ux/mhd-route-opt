# Presná referencia optima (RAPTOR)

Inštancie `data/instances.json`, α = 10 min. Vygenerované skriptom `scripts/run_referencia.py`. Pre každú inštanciu je overené, že `Hodnotitel.ohodnot` ohodnotí optimálneho kandidáta presne na f_opt a že greedy nie je lepší ako f_opt. Δ greedy sa počíta iba pri prípustnom greedy riešení.

## Podľa skupiny

| výber | inštancií | s prípustnou trasou | medián f_opt [min] | rozsah f_opt [min] | optimum iba pešo | optimum s 0 / 1 / 2 / 3 prestupmi | greedy optimálny (Δ ≤ 0,01 min) | medián Δ greedy [min] | čas výpočtu medián / max [s] |
|---|---|---|---|---|---|---|---|---|---|
| K | 18 | 18 | 22,7 | 10,3 – 42,6 | 8 | 9 / 1 / 0 / 0 | 17 z 18 | 0,0 | 0,29 / 0,46 |
| S | 24 | 24 | 37,0 | 20,1 – 82,2 | 4 | 9 / 6 / 5 / 0 | 14 z 24 | 0,0 | 0,31 / 0,36 |
| D | 18 | 18 | 68,8 | 32,2 – 99,9 | 0 | 1 / 14 / 3 / 0 | 4 z 18 | 14,2 | 0,29 / 0,35 |
| spolu | 60 | 60 | 39,8 | 10,3 – 99,9 | 12 | 19 / 21 / 8 / 0 | 35 z 60 | 0,0 | 0,30 / 0,46 |

## Podľa skupiny a času odchodu

| výber | inštancií | s prípustnou trasou | medián f_opt [min] | rozsah f_opt [min] | optimum iba pešo | optimum s 0 / 1 / 2 / 3 prestupmi | greedy optimálny (Δ ≤ 0,01 min) | medián Δ greedy [min] | čas výpočtu medián / max [s] |
|---|---|---|---|---|---|---|---|---|---|
| K ut0730 | 6 | 6 | 22,7 | 11,3 – 37,9 | 2 | 3 / 1 / 0 / 0 | 5 z 6 | 0,0 | 0,31 / 0,36 |
| K ut1300 | 6 | 6 | 22,7 | 12,3 – 42,6 | 3 | 3 / 0 / 0 / 0 | 6 z 6 | 0,0 | 0,29 / 0,46 |
| K so2200 | 6 | 6 | 21,2 | 10,3 – 42,6 | 3 | 3 / 0 / 0 / 0 | 6 z 6 | 0,0 | 0,28 / 0,30 |
| S ut0730 | 8 | 8 | 34,9 | 20,1 – 66,9 | 1 | 3 / 2 / 2 / 0 | 4 z 8 | 2,2 | 0,31 / 0,36 |
| S ut1300 | 8 | 8 | 36,6 | 26,1 – 75,5 | 1 | 3 / 2 / 2 / 0 | 5 z 8 | 0,0 | 0,34 / 0,36 |
| S so2200 | 8 | 8 | 42,6 | 25,1 – 82,2 | 2 | 3 / 2 / 1 / 0 | 5 z 8 | 0,0 | 0,28 / 0,32 |
| D ut0730 | 6 | 6 | 69,4 | 57,8 – 99,9 | 0 | 0 / 5 / 1 / 0 | 1 z 6 | 15,0 | 0,30 / 0,33 |
| D ut1300 | 6 | 6 | 71,9 | 68,8 – 89,0 | 0 | 0 / 5 / 1 / 0 | 1 z 6 | 31,8 | 0,30 / 0,35 |
| D so2200 | 6 | 6 | 61,8 | 32,2 – 88,0 | 0 | 1 / 4 / 1 / 0 | 2 z 6 | 4,0 | 0,26 / 0,28 |
