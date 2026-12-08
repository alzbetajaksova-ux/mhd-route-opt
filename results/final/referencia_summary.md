# Presná referencia optima (RAPTOR)

Inštancie `data/instances.json`, α = 5 min. Vygenerované skriptom `scripts/run_referencia.py`. Pre každú inštanciu je overené, že `Hodnotitel.ohodnot` ohodnotí optimálneho kandidáta presne na f_opt a že greedy nie je lepší ako f_opt. Δ greedy sa počíta iba pri prípustnom greedy riešení.

## Podľa skupiny

| výber | inštancií | s prípustnou trasou | medián f_opt [min] | rozsah f_opt [min] | optimum iba pešo | optimum s 0 / 1 / 2 / 3 prestupmi | greedy optimálny (Δ ≤ 0,01 min) | medián Δ greedy [min] | čas výpočtu medián / max [s] |
|---|---|---|---|---|---|---|---|---|---|
| K | 18 | 18 | 22,7 | 10,3 – 42,6 | 7 | 9 / 2 / 0 / 0 | 16 z 18 | 0,0 | 0,30 / 0,35 |
| S | 24 | 24 | 31,9 | 20,1 – 74,5 | 1 | 9 / 6 / 8 / 0 | 11 z 24 | 0,8 | 0,30 / 0,40 |
| D | 18 | 18 | 63,8 | 32,2 – 94,9 | 0 | 1 / 14 / 3 / 0 | 4 z 18 | 14,2 | 0,29 / 0,35 |
| spolu | 60 | 60 | 35,7 | 10,3 – 94,9 | 8 | 19 / 22 / 11 / 0 | 31 z 60 | 0,0 | 0,30 / 0,40 |

## Podľa skupiny a času odchodu

| výber | inštancií | s prípustnou trasou | medián f_opt [min] | rozsah f_opt [min] | optimum iba pešo | optimum s 0 / 1 / 2 / 3 prestupmi | greedy optimálny (Δ ≤ 0,01 min) | medián Δ greedy [min] | čas výpočtu medián / max [s] |
|---|---|---|---|---|---|---|---|---|---|
| K ut0730 | 6 | 6 | 22,7 | 11,3 – 32,9 | 1 | 3 / 2 / 0 / 0 | 4 z 6 | 0,0 | 0,30 / 0,35 |
| K ut1300 | 6 | 6 | 22,7 | 12,3 – 42,6 | 3 | 3 / 0 / 0 / 0 | 6 z 6 | 0,0 | 0,31 / 0,35 |
| K so2200 | 6 | 6 | 21,2 | 10,3 – 42,6 | 3 | 3 / 0 / 0 / 0 | 6 z 6 | 0,0 | 0,28 / 0,32 |
| S ut0730 | 8 | 8 | 30,5 | 20,1 – 66,2 | 0 | 3 / 2 / 3 / 0 | 3 z 8 | 2,6 | 0,32 / 0,40 |
| S ut1300 | 8 | 8 | 31,6 | 26,1 – 66,2 | 0 | 3 / 2 / 3 / 0 | 4 z 8 | 0,4 | 0,31 / 0,34 |
| S so2200 | 8 | 8 | 40,1 | 25,1 – 74,5 | 1 | 3 / 2 / 2 / 0 | 4 z 8 | 3,1 | 0,28 / 0,31 |
| D ut0730 | 6 | 6 | 64,4 | 52,8 – 94,9 | 0 | 0 / 5 / 1 / 0 | 1 z 6 | 15,0 | 0,30 / 0,33 |
| D ut1300 | 6 | 6 | 66,9 | 63,8 – 79,0 | 0 | 0 / 5 / 1 / 0 | 1 z 6 | 29,2 | 0,31 / 0,35 |
| D so2200 | 6 | 6 | 56,8 | 32,2 – 78,0 | 0 | 1 / 4 / 1 / 0 | 2 z 6 | 4,0 | 0,26 / 0,27 |
