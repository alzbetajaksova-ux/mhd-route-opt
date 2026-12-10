# Porovnanie generátora v3 a pokút – instances_ladenie_tazke.json, 12 inštancií × 5 seedov, rozpočet 1000

Δ = (f − f_opt) / f_opt · 100 %; neprípustný beh má Δ = ∞ (do mediánu sa počíta). Úspešnosť = podiel behov s f − f_opt ≤ 0,01 min. Vygenerované skriptom `scripts/porovnanie_v3.py`.

| konfigurácia | behov | prípustné | medián Δ [%] | priem. Δ prípustných [%] | úspešnosť | medián času [s] |
|---|---|---|---|---|---|---|
| nahodne v2 pocet | 60 | 100,0 % | 0,3 | 15,1 | 48,3 % | 1,00 |
| nahodne v3 pocet | 60 | 100,0 % | 0,0 | 2,7 | 85,0 % | 2,03 |
| ils v2 pocet | 60 | 90,0 % | 0,0 | 16,9 | 55,0 % | 6,10 |
| ils v2 miera100 | 60 | 93,3 % | 0,0 | 20,0 | 51,7 % | 6,80 |
| ils v3 pocet | 60 | 100,0 % | 0,0 | 0,1 | 96,7 % | 5,67 |
| ils v3 miera100 | 60 | 100,0 % | 0,0 | 0,8 | 93,3 % | 5,64 |
| ils v3 log10 | 60 | 100,0 % | 0,0 | 0,1 | 96,7 % | 4,85 |
| ils v3 log30 | 60 | 100,0 % | 0,0 | 0,5 | 95,0 % | 4,61 |
| ils v3 log100 | 60 | 100,0 % | 0,0 | 0,5 | 95,0 % | 4,72 |
| mga v2 pocet | 60 | 100,0 % | 0,0 | 5,3 | 80,0 % | 1,71 |
| mga v2 miera100 | 60 | 100,0 % | 0,0 | 4,4 | 80,0 % | 1,57 |
| mga v3 pocet | 60 | 100,0 % | 0,0 | 0,0 | 100,0 % | 1,70 |
| mga v3 miera100 | 60 | 100,0 % | 0,0 | 0,0 | 100,0 % | 1,70 |
| mga v3 log10 | 60 | 100,0 % | 0,0 | 0,0 | 100,0 % | 1,65 |
| mga v3 log30 | 60 | 100,0 % | 0,0 | 0,0 | 100,0 % | 1,54 |
| mga v3 log100 | 60 | 100,0 % | 0,0 | 0,0 | 100,0 % | 1,45 |
