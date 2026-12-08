# Operátory a generátory kandidátov: pred (v1) a po (v2)

Vygenerované skriptom `scripts/statistika_operatorov.py`. Vzorka: 1800 kandidátov na 60 testovacích inštanciách (riešenie greedy a dekódovateľní kandidáti generátora v1, 30 na inštanciu). Každý operátor sa na každom kandidátovi zavolal raz s rovnakým seedom. Podiely susedov sú z volaní, ktoré suseda vrátili.

## Súhrn pred / po

Operátory tak, ako ich volajú metódy: `nahodny_sused` vyberie náhodný operátor, pri None skúsi ďalší (najviac 10-krát). Operátory v2 sa ponúknu iba kandidátovi, na ktorého sa dajú použiť. O1 sa udáva iba spomedzi dekódovateľných kandidátov – pri nedekódovateľnom kandidátovi dekóder skončí skôr a O1 nezistí. „Bližšie k prípustnosti“ = dekódovateľný sused neprípustného kandidáta s menšou mierou porušenia M (súčet pomerných prekročení limitov, pozri pokutu 'miera').

| metrika | pred (v1) | po (v2) |
|---|---|---|
| volania operátorov bez výsledku (None) | 75,4 % | 35,4 % |
| žiadny sused ani po 10 pokusoch | 19,7 % | 2,7 % |
| nedekódovateľní susedia | 11,0 % | 0,0 % |
| susedia s porušením O1 (z dekódovateľných) | 91,3 % | 90,5 % |
| oprava O1: kandidát s O1 → sused bez O1 | 1,4 % | 2,2 % |
| neprípustný kandidát → sused s menšou mierou porušenia M | 22,2 % | 37,0 % |
| prípustní susedia | 7,7 % | 9,5 % |
| susedia s menším g ako kandidát | 30,8 % | 44,8 % |
| generátor: dekódovateľní kandidáti | 33,4 % | 100,0 % |
| generátor: prípustní kandidáti | 7,1 % | 44,5 % |
| generátor: porušenie O1 (z dekódovateľných) | 75,5 % | 54,3 % |
| generátor: priemerný počet úsekov | 3,69 | 2,92 |
| generátor: čas na kandidáta [ms] | 0,04 | 0,23 |

Operátory: 1800 volaní `nahodny_sused` pre každú verziu; generátory: 12000 kandidátov každého (200 na inštanciu, rovnaký seed).

## Operátory v1 (OPERATORY, 3. fáza)

| operátor | volaní | bez výsledku (None) | nedekódovateľní susedia | O1 (z dekódovateľných) | bližšie k prípustnosti | prípustní susedia | susedia s menším g | čas [ms] |
|---|---|---|---|---|---|---|---|---|
| odober_prestup | 1800 | 54,7 % | 3,6 % | 98,2 % | 38,7 % | 1,7 % | 95,8 % | 0,01 |
| posun_prestupu | 1800 | 24,1 % | 3,5 % | 96,1 % | 3,8 % | 3,8 % | 6,9 % | 0,06 |
| pridaj_prestup | 1800 | 96,1 % | 42,3 % | 0,0 % | 0,0 % | 57,7 % | 0,0 % | 0,00 |
| vymen_linku | 1800 | 51,2 % | 39,4 % | 94,9 % | 11,3 % | 3,1 % | 18,7 % | 0,02 |
| zmen_nastup | 1800 | 36,1 % | 10,8 % | 90,8 % | 3,5 % | 8,1 % | 6,5 % | 0,12 |
| zmen_vystup | 1800 | 24,8 % | 2,1 % | 88,5 % | 53,4 % | 11,2 % | 50,8 % | 0,02 |
| náhodný sused | 1800 | 19,7 % | 11,0 % | 91,3 % | 22,2 % | 7,7 % | 30,8 % | 0,06 |

## Operátory v2 (OPERATORY_V2, 4. fáza)

| operátor | volaní | bez výsledku (None) | nedekódovateľní susedia | O1 (z dekódovateľných) | bližšie k prípustnosti | prípustní susedia | susedia s menším g | čas [ms] |
|---|---|---|---|---|---|---|---|---|
| nahrad_dva_prestupy | 1800 | 29,5 % | 0,0 % | 97,6 % | 39,5 % | 2,4 % | 91,1 % | 1,73 |
| odober_prestup | 1800 | 55,6 % | 0,0 % | 98,1 % | 40,3 % | 1,9 % | 99,4 % | 0,03 |
| oprav_o1 | 1800 | 37,3 % | 0,0 % | 90,1 % | 99,9 % | 9,8 % | 95,7 % | 0,05 |
| posun_prestupu | 1800 | 24,3 % | 0,0 % | 96,0 % | 4,7 % | 4,0 % | 8,1 % | 0,18 |
| pridaj_prestup | 1800 | 96,9 % | 0,0 % | 0,0 % | – | 100,0 % | 1,8 % | 0,02 |
| pridaj_prvy_usek | 1800 | 83,1 % | 0,0 % | 87,5 % | 0,0 % | 12,5 % | 6,6 % | 0,30 |
| vymen_linku | 1800 | 60,1 % | 0,0 % | 95,8 % | 19,6 % | 4,2 % | 32,3 % | 0,04 |
| zmen_nastup | 1800 | 37,8 % | 0,0 % | 91,4 % | 6,5 % | 8,5 % | 9,5 % | 0,18 |
| zmen_vystup | 1800 | 24,9 % | 0,0 % | 88,4 % | 54,8 % | 11,5 % | 52,7 % | 0,06 |
| náhodný sused | 1800 | 2,7 % | 0,0 % | 90,5 % | 37,0 % | 9,5 % | 44,8 % | 0,69 |

