## 4.1 Iterované lokálne hľadanie (ILS)

<!-- Píše B. Kód src/mhd/metody/ils.py (kľúč "ils"), testy tests/test_ils.py,
ladenie results/final/ladenie/ladenie_ils.md. -->

**Prečo.** IV-R z 3. fázy po stagnácii začínalo z náhodného kandidáta. Ten bol takmer
vždy horší ako greedy, takže v 96 % behov pochádzalo najlepšie riešenie z prvého behu.
Medián Δ IV-R sa zhodoval s greedy na 58 z 59 inštancií. ILS preto nezačína znova
od náhodného kandidáta, ale mení najlepšie doteraz nájdené riešenie. Hľadanie
ostáva v dobrej oblasti a z lokálneho optima sa dostane. Pôvodný `ivr.py` ostáva
bez zmeny ako „verzia 3“.

**Princíp.**

1. **Štart:** vyhodnotí sa greedy a 20 kandidátov generátora v2 (kap. 4.3) a hľadanie
   začne z najlepšieho podľa g. Generátor sa používa vždy, nielen pri neprípustnom
   greedy. Greedy totiž často vráti prípustnú trasu iba pešo (napr. D01L-so2200:
   149 min pri optime 62 min) a každý jej sused s jedným úsekom porušuje O1 (g ≥ 450).
   Z takej trasy by lokálne hľadanie neodišlo.
2. **Lokálne hľadanie:** z aktuálneho riešenia sa vyhodnotí vzorka najviac `vzorka`
   rôznych susedov z operátorov v2. Presun k najlepšiemu z nich určuje kritérium
   prijatia:
   - `lepsi`: ak nie je horší. Rovnako dobrý sused sa prijme, aby hľadanie prešlo
     cez plošiny,
   - `metropolis` (simulované žíhanie): horší sused sa prijme s pravdepodobnosťou
     exp(−Δg / T). Teplota klesá geometricky z T0 = 10 na T0 / 100 na konci rozpočtu.
3. **Perturbácia:** po `stagnacia` vyhodnoteniach bez zlepšenia v aktuálnom behu sa
   najlepšie riešenie zmení krokom „rozbi a dostavaj“. Krok odoberie posledných
   r úsekov (r náhodne z 1 … `sila`) a koniec trasy postaví znova ako generátor v2.
   Pôvodne navrhnuté 2 – 3 náhodné operátory (dostupné ako `perturbacia='operatory'`)
   menia vždy iba jeden úsek, a tak zriedka posunú koniec trasy bližšie k cieľu.
4. **Koniec:** po vyčerpaní 1 000 vyhodnotení metóda vráti najlepšie vyhodnotené riešenie.

Každé vyhodnotenie ide cez `Rozpocet`: greedy, štarty, susedia aj perturbácie.

**Ladenie.** Mriežka má 96 kombinácií:

- vzorka {5, 10, 15, 25},
- stagnácia {10, 20, 30, 50} vyhodnotení,
- sila {2, 3, 4},
- prijatie {lepsi, metropolis}.

Každá kombinácia beží na 12 ladiacich inštanciách s 5 seedmi. Mriežka je väčšia ako
v pláne, pretože v prvej skúške bol ILS slabší ako náhodné hľadanie. Pridali sme preto
menšiu vzorku a kratšiu stagnáciu. Ukázalo sa, že rozhoduje hlavne krátka stagnácia
(10 vyhodnotení), teda časté perturbácie:

- najlepšie kombinácie majú priemer mediánov Δ 2,5 – 3,9 %, najhoršia podľa poradia
  (stagnácia 50) má 8,5 %,
- priemer cez kombinácie je pri stagnácii 10 4,1 %, pri stagnácii 50 5,6 %. Pri
  vzorke 5 – 25 je to 4,4 – 4,8 % a pri sile 2 – 4 je to 4,4 – 4,9 %,
- všetkých 96 kombinácií nájde prípustné riešenie vo všetkých behoch na D.

**Rozhodnutie ILS vs. žíhanie.** Plán určil pravidlo vopred: ak ILS s prijatím `lepsi`
nie je na ladiacich inštanciách S a D lepší ako greedy, finálnou metódou bude žíhanie.
Najlepšia kombinácia s `lepsi` (vzorka 15, stagnácia 10, sila 3) je lepšia ako greedy
na 6 z 8 inštancií a horšia na žiadnej. Priemer mediánov Δ je 3,80 % oproti 48,71 %
(Wilcoxon p = 0,031). Finálnou metódou je preto **ILS s prijatím `lepsi`**.
Najlepšia kombinácia so žíhaním má rovnaké priemerné poradie (40,6) aj rovnaký priemer
mediánov Δ na S a D. Prijímanie horších susedov teda pri tomto rozpočte nič nepridáva.

| na 8 ladiacich inštanciách S a D | lepšia / horšia | priemer mediánov Δ | p (Wilcoxon) |
|---|---|---|---|
| ILS vs. greedy | 6 / 0 | 3,80 vs. 48,71 % | 0,031 |
| ILS vs. náhodné hľadanie (generátor v2) | 0 / 1 | 3,80 vs. 2,98 % | 1,000 |
| ILS (lepsi) vs. ILS (metropolis) | 0 / 0 | 3,80 vs. 3,80 % | 1,000 |

Proti náhodnému hľadaniu s novým generátorom ILS na ladiacich inštanciách nevyhral.
Na 7 z 8 inštancií S a D sú rovnako dobré, na jednej je náhodné hľadanie lepšie.
Úspešnosť je 85,0 % proti 83,3 %. Čas behu je 2,4 s, lebo operátory v2 overujú spoje
v cestovnom poriadku. Či je rozdiel na 60 testovacích inštanciách významný, ukáže
finálny experiment (kap. 6).

**Čo sa zmenilo oproti IV-R** (12 ladiacich inštancií × 5 seedov, priemer na beh):

- **Perturbácie:** 39,2 perturbácií na beh. Najlepšie riešenie z perturbácie pochádza
  v 20 zo 60 behov, z lokálneho hľadania pred prvou perturbáciou v 7, zo štartu
  z generátora v 3.
- **Greedy:** zo štartu greedy pochádza najlepšie riešenie v 30 behoch. Sú to hlavne
  krátke trasy, kde greedy nájde optimum (K: medián Δ greedy 0 %).
- **Zlepšujúce kroky:** 59,6 z 81,7 presunov.
- **Prázdne okolie:** takmer nikdy (0,3 krát na beh).
