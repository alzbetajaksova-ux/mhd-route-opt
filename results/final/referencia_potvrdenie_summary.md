# Presná referencia optima (RAPTOR)

Inštancie `data/instances_potvrdenie.json`, α = 5 min. Vygenerované skriptom `scripts/run_referencia.py`. Pre každú inštanciu je overené, že `Hodnotitel.ohodnot` ohodnotí optimálneho kandidáta presne na f_opt a že greedy nie je lepší ako f_opt. Δ greedy sa počíta iba pri prípustnom greedy riešení.

## Podľa skupiny

| výber | inštancií | s prípustnou trasou | medián f_opt [min] | rozsah f_opt [min] | optimum iba pešo | optimum s 0 / 1 / 2 / 3 prestupmi | greedy optimálny (Δ ≤ 0,01 min) | medián Δ greedy [min] | čas výpočtu medián / max [s] |
|---|---|---|---|---|---|---|---|---|---|
| K | 18 | 18 | 26,8 | 13,9 – 37,4 | 3 | 9 / 6 / 0 / 0 | 13 z 18 | 0,0 | 1,31 / 2,70 |
| S | 24 | 24 | 43,0 | 23,3 – 90,6 | 2 | 11 / 5 / 6 / 0 | 13 z 24 | 0,0 | 0,98 / 1,23 |
| D | 18 | 18 | 69,2 | 46,0 – 144,1 | 1 | 0 / 10 / 6 / 1 | 4 z 18 | 31,8 | 0,91 / 1,12 |
| spolu | 60 | 60 | 43,0 | 13,9 – 144,1 | 6 | 20 / 21 / 12 / 1 | 30 z 60 | 0,0 | 0,99 / 2,70 |

## Podľa skupiny a času odchodu

| výber | inštancií | s prípustnou trasou | medián f_opt [min] | rozsah f_opt [min] | optimum iba pešo | optimum s 0 / 1 / 2 / 3 prestupmi | greedy optimálny (Δ ≤ 0,01 min) | medián Δ greedy [min] | čas výpočtu medián / max [s] |
|---|---|---|---|---|---|---|---|---|---|
| K ut0730 | 6 | 6 | 25,4 | 14,6 – 31,3 | 1 | 4 / 1 / 0 / 0 | 5 z 6 | 0,0 | 1,31 / 2,33 |
| K ut1300 | 6 | 6 | 26,9 | 17,1 – 37,4 | 1 | 3 / 2 / 0 / 0 | 4 z 6 | 0,0 | 1,33 / 2,70 |
| K so2200 | 6 | 6 | 28,6 | 13,9 – 35,8 | 1 | 2 / 3 / 0 / 0 | 4 z 6 | 0,0 | 1,20 / 1,53 |
| S ut0730 | 8 | 8 | 41,6 | 23,3 – 64,4 | 0 | 4 / 2 / 2 / 0 | 4 z 8 | 2,5 | 0,96 / 1,23 |
| S ut1300 | 8 | 8 | 42,1 | 25,7 – 90,6 | 1 | 3 / 2 / 2 / 0 | 4 z 8 | 0,4 | 1,02 / 1,12 |
| S so2200 | 8 | 8 | 43,1 | 25,3 – 90,6 | 1 | 4 / 1 / 2 / 0 | 5 z 8 | 0,0 | 0,94 / 1,09 |
| D ut0730 | 6 | 6 | 72,8 | 47,0 – 144,1 | 0 | 0 / 3 / 3 / 0 | 1 z 6 | 38,6 | 0,92 / 1,12 |
| D ut1300 | 6 | 6 | 80,6 | 46,0 – 118,1 | 0 | 0 / 3 / 2 / 1 | 1 z 6 | 64,7 | 0,94 / 0,99 |
| D so2200 | 6 | 6 | 66,2 | 47,4 – 140,0 | 1 | 0 / 4 / 1 / 0 | 2 z 6 | 16,6 | 0,87 / 0,94 |
