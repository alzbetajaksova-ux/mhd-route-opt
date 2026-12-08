# Presná referencia optima (RAPTOR)

Inštancie `data/instances.json`, α = 0 min. Vygenerované skriptom `scripts/run_referencia.py`. Pre každú inštanciu je overené, že `Hodnotitel.ohodnot` ohodnotí optimálneho kandidáta presne na f_opt a že greedy nie je lepší ako f_opt. Δ greedy sa počíta iba pri prípustnom greedy riešení.

## Podľa skupiny

| výber | inštancií | s prípustnou trasou | medián f_opt [min] | rozsah f_opt [min] | optimum iba pešo | optimum s 0 / 1 / 2 / 3 prestupmi | greedy optimálny (Δ ≤ 0,01 min) | medián Δ greedy [min] | čas výpočtu medián / max [s] |
|---|---|---|---|---|---|---|---|---|---|
| K | 18 | 18 | 22,7 | 10,3 – 37,7 | 5 | 8 / 4 / 1 / 0 | 14 z 18 | 0,0 | 0,30 / 0,41 |
| S | 24 | 24 | 29,1 | 20,1 – 66,9 | 1 | 9 / 6 / 8 / 0 | 11 z 24 | 4,0 | 0,31 / 0,40 |
| D | 18 | 18 | 56,2 | 32,2 – 89,9 | 0 | 1 / 8 / 7 / 2 | 2 z 18 | 15,4 | 0,30 / 0,36 |
| spolu | 60 | 60 | 32,9 | 10,3 – 89,9 | 6 | 18 / 18 / 16 / 2 | 27 z 60 | 0,6 | 0,30 / 0,41 |

## Podľa skupiny a času odchodu

| výber | inštancií | s prípustnou trasou | medián f_opt [min] | rozsah f_opt [min] | optimum iba pešo | optimum s 0 / 1 / 2 / 3 prestupmi | greedy optimálny (Δ ≤ 0,01 min) | medián Δ greedy [min] | čas výpočtu medián / max [s] |
|---|---|---|---|---|---|---|---|---|---|
| K ut0730 | 6 | 6 | 22,7 | 11,3 – 27,9 | 1 | 2 / 3 / 0 / 0 | 4 z 6 | 0,0 | 0,31 / 0,41 |
| K ut1300 | 6 | 6 | 22,7 | 12,3 – 37,7 | 2 | 3 / 1 / 0 / 0 | 5 z 6 | 0,0 | 0,31 / 0,35 |
| K so2200 | 6 | 6 | 21,2 | 10,3 – 36,7 | 2 | 3 / 0 / 1 / 0 | 5 z 6 | 0,0 | 0,28 / 0,30 |
| S ut0730 | 8 | 8 | 28,0 | 20,1 – 56,2 | 0 | 3 / 2 / 3 / 0 | 3 z 8 | 5,5 | 0,32 / 0,38 |
| S ut1300 | 8 | 8 | 28,9 | 26,1 – 56,2 | 0 | 3 / 2 / 3 / 0 | 4 z 8 | 1,8 | 0,32 / 0,40 |
| S so2200 | 8 | 8 | 37,6 | 25,1 – 66,9 | 1 | 3 / 2 / 2 / 0 | 4 z 8 | 3,1 | 0,28 / 0,34 |
| D ut0730 | 6 | 6 | 56,4 | 46,8 – 89,9 | 0 | 0 / 2 / 3 / 1 | 0 z 6 | 16,0 | 0,30 / 0,36 |
| D ut1300 | 6 | 6 | 58,2 | 56,1 – 69,0 | 0 | 0 / 2 / 3 / 1 | 0 z 6 | 27,9 | 0,30 / 0,35 |
| D so2200 | 6 | 6 | 51,8 | 32,2 – 68,0 | 0 | 1 / 4 / 1 / 0 | 2 z 6 | 4,0 | 0,27 / 0,33 |
