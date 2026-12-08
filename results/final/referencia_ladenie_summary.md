# Presná referencia optima (RAPTOR)

Inštancie `data/instances_ladenie.json`, α = 5 min. Vygenerované skriptom `scripts/run_referencia.py`. Pre každú inštanciu je overené, že `Hodnotitel.ohodnot` ohodnotí optimálneho kandidáta presne na f_opt a že greedy nie je lepší ako f_opt. Δ greedy sa počíta iba pri prípustnom greedy riešení.

## Podľa skupiny

| výber | inštancií | s prípustnou trasou | medián f_opt [min] | rozsah f_opt [min] | optimum iba pešo | optimum s 0 / 1 / 2 / 3 prestupmi | greedy optimálny (Δ ≤ 0,01 min) | medián Δ greedy [min] | čas výpočtu medián / max [s] |
|---|---|---|---|---|---|---|---|---|---|
| K | 4 | 4 | 29,6 | 17,8 – 33,0 | 3 | 1 / 0 / 0 / 0 | 4 z 4 | 0,0 | 0,31 / 0,36 |
| S | 4 | 4 | 44,2 | 25,0 – 57,9 | 0 | 1 / 2 / 1 / 0 | 1 z 4 | 15,5 | 0,28 / 0,32 |
| D | 4 | 4 | 57,7 | 41,3 – 62,0 | 0 | 1 / 3 / 0 / 0 | 1 z 4 | 35,7 | 0,32 / 0,35 |
| spolu | 12 | 12 | 42,3 | 17,8 – 62,0 | 3 | 3 / 5 / 1 / 0 | 6 z 12 | 3,6 | 0,31 / 0,36 |

## Podľa skupiny a času odchodu

| výber | inštancií | s prípustnou trasou | medián f_opt [min] | rozsah f_opt [min] | optimum iba pešo | optimum s 0 / 1 / 2 / 3 prestupmi | greedy optimálny (Δ ≤ 0,01 min) | medián Δ greedy [min] | čas výpočtu medián / max [s] |
|---|---|---|---|---|---|---|---|---|---|
| K ut0730 | 2 | 2 | 23,8 | 17,8 – 29,8 | 2 | 0 / 0 / 0 / 0 | 2 z 2 | 0,0 | 0,33 / 0,36 |
| K ut1300 | 1 | 1 | 29,5 | 29,5 – 29,5 | 1 | 0 / 0 / 0 / 0 | 1 z 1 | 0,0 | 0,31 / 0,31 |
| K so2200 | 1 | 1 | 33,0 | 33,0 – 33,0 | 0 | 1 / 0 / 0 / 0 | 1 z 1 | 0,0 | 0,23 / 0,23 |
| S ut0730 | 1 | 1 | 43,2 | 43,2 – 43,2 | 0 | 0 / 1 / 0 / 0 | 0 z 1 | 23,7 | 0,27 / 0,27 |
| S ut1300 | 2 | 2 | 51,5 | 45,1 – 57,9 | 0 | 0 / 1 / 1 / 0 | 0 z 2 | 18,8 | 0,30 / 0,32 |
| S so2200 | 1 | 1 | 25,0 | 25,0 – 25,0 | 0 | 1 / 0 / 0 / 0 | 1 z 1 | 0,0 | 0,24 / 0,24 |
| D ut0730 | 1 | 1 | 41,3 | 41,3 – 41,3 | 0 | 0 / 1 / 0 / 0 | 0 z 1 | 10,0 | 0,32 / 0,32 |
| D ut1300 | 1 | 1 | 60,4 | 60,4 – 60,4 | 0 | 0 / 1 / 0 / 0 | 0 z 1 | 61,3 | 0,35 / 0,35 |
| D so2200 | 2 | 2 | 58,5 | 55,1 – 62,0 | 0 | 1 / 1 / 0 / 0 | 1 z 2 | 43,5 | 0,31 / 0,33 |
