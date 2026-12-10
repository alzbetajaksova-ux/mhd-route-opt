# Presná referencia optima (RAPTOR)

Inštancie `data/instances_ladenie_tazke.json`, α = 5 min. Vygenerované skriptom `scripts/run_referencia.py`. Pre každú inštanciu je overené, že `Hodnotitel.ohodnot` ohodnotí optimálneho kandidáta presne na f_opt a že greedy nie je lepší ako f_opt. Δ greedy sa počíta iba pri prípustnom greedy riešení.

## Podľa skupiny

| výber | inštancií | s prípustnou trasou | medián f_opt [min] | rozsah f_opt [min] | optimum iba pešo | optimum s 0 / 1 / 2 / 3 prestupmi | greedy optimálny (Δ ≤ 0,01 min) | medián Δ greedy [min] | čas výpočtu medián / max [s] |
|---|---|---|---|---|---|---|---|---|---|
| D | 12 | 12 | 74,1 | 50,0 – 171,4 | 0 | 0 / 8 / 3 / 1 | 1 z 12 | 18,1 | 0,93 / 1,01 |
| spolu | 12 | 12 | 74,1 | 50,0 – 171,4 | 0 | 0 / 8 / 3 / 1 | 1 z 12 | 18,1 | 0,93 / 1,01 |

## Podľa skupiny a času odchodu

| výber | inštancií | s prípustnou trasou | medián f_opt [min] | rozsah f_opt [min] | optimum iba pešo | optimum s 0 / 1 / 2 / 3 prestupmi | greedy optimálny (Δ ≤ 0,01 min) | medián Δ greedy [min] | čas výpočtu medián / max [s] |
|---|---|---|---|---|---|---|---|---|---|
| D ut0730 | 4 | 4 | 93,9 | 81,4 – 171,4 | 0 | 0 / 3 / 1 / 0 | 0 z 4 | 12,5 | 0,99 / 1,01 |
| D ut1300 | 4 | 4 | 58,8 | 50,0 – 126,2 | 0 | 0 / 2 / 2 / 0 | 0 z 4 | 18,1 | 0,98 / 1,00 |
| D so2200 | 4 | 4 | 58,6 | 50,9 – 114,2 | 0 | 0 / 3 / 0 / 1 | 1 z 4 | 25,0 | 0,85 / 0,88 |
