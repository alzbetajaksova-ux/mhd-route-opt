## 4.2 Memetický genetický algoritmus

<!-- Píše B. Kód src/mhd/metody/mga.py (kľúč "mga"), testy tests/test_mga.py,
ladenie results/final/ladenie/ladenie_mga.md. -->

**Prečo.** GA z 3. fázy predčasne konvergoval:

- najlepšie riešenie našiel v priemere v 2,8. generácii z 21,
- iba 9 % potomkov bolo lepších ako oba rodičia,
- 524 vyhodnotení na beh minul na nedekódovateľných nových jedincov.

Memetický GA (mGA) preto pridáva lokálne vylepšenie potomkov a obnovu rozmanitosti.
Pôvodný `ga.py` ostáva bez zmeny ako „verzia 3“.

**Princíp.** Jedinec je kandidát s 0 – 4 úsekmi, fitnes je g (menšie je lepšie).

1. **Populácia:** výsledok greedy a ďalší jedinci z generátora v2 (kap. 4.3). Generátor
   tvorí iba dekódovateľné trasy smerom k cieľu. Genotyp, ktorý už v populácii je, sa
   vylosuje znova bez vyhodnotenia.
2. **Generácia:**
   - elita (2 jedinci) prejde bez zmeny,
   - rodičov vyberá turnaj veľkosti 3,
   - kríženie v prestupnom bode (0,8) je rovnaké ako v GA. Nedekódovateľný potomok sa
     zahodí ešte pred vyhodnotením,
   - mutácia „rozbi a dostavaj“ ponechá prvých j úsekov a zvyšok trasy postaví znova
     ako generátor v2. Náhodný operátor (mutácia v GA) zmení iba jeden úsek, takže
     koniec trasy zriedka dostane bližšie k cieľu (O1).
3. **Lokálne vylepšenie (memetická časť):** potomok dostane `ls_krokov` krokov prvého
   zlepšenia. V každom kroku sa vyhodnotí náhodný sused z operátorov v2 a pri menšom g sa
   naň potomok presunie. Pri `p_ls = 'najlepsi'` sa vylepšuje iba najlepší potomok
   generácie, inak každý potomok s pravdepodobnosťou `p_ls`.
4. **Rozmanitosť:** duplicitného potomka nahradí nový jedinec z generátora. Po 5
   generáciách bez zlepšenia sa najhoršia polovica populácie nahradí novými jedincami.

Potomok, ktorý je nezmenenou kópiou rodiča, prevezme jeho hodnotenie bez vyhodnotenia,
pretože dekóder je deterministický. Každé ďalšie vyhodnotenie ide cez `Rozpocet`:
greedy, populácia, potomkovia, kroky lokálneho vylepšenia aj noví jedinci.

**Ladenie.** Mriežka má 24 kombinácií:

- veľkosť populácie {20, 40},
- p_ls {0,1; 0,3; 'najlepsi'},
- ls_krokov {5, 10},
- p_mutácie {0,25; 0,5}.

Každá kombinácia beží na 12 ladiacich inštanciách s 5 seedmi a 1 000 vyhodnoteniami.
Turnaj, kríženie a elitu sme prevzali z GA. Kombinácie sa líšia málo, priemerné poradie
je 11,3 – 13,8 a vo všetkých je medián Δ v K, S aj D 0 %. Víťazom je kombinácia
**populácia 20, lokálne vylepšenie iba najlepšieho potomka, 10 krokov, p_mutácie
0,5**:

- úspešnosť 95 % behov,
- prípustné riešenie vo všetkých behoch na D,
- čas 0,55 s na beh.

| na 8 ladiacich inštanciách S a D | lepšia / horšia | priemer mediánov Δ | p (Wilcoxon) |
|---|---|---|---|
| mGA vs. greedy | 6 / 0 | 0,00 vs. 48,71 % | 0,031 |
| mGA vs. náhodné hľadanie (generátor v2) | 2 / 0 | 0,00 vs. 2,98 % | 0,500 |

Pri 8 inštanciách má test malú silu. Štatistické porovnanie robí finálny experiment
(kap. 6).

**Čo sa zmenilo oproti GA** (12 ladiacich inštancií × 5 seedov, priemer na beh):

| | GA (verzia 3) | mGA |
|---|---|---|
| generácie | 20,8 | 38,2 |
| nedekódovateľní noví jedinci | 543,9 | 0 (generátor v2) |
| nahradené duplicity | 292,2 | 178,2 |
| potomkovia lepší ako oba rodičia | 24,0 z 256 (9,4 %) | 17,4 z 356 (4,9 %) |
| lokálne vylepšenie: spustenia / zlepšený potomok | – | 38,6 / 27,8 (72 %) |
| generácia najlepšieho riešenia | 4,2 | 3,4 |

Najlepšie riešenie mGA pochádza:

- v 30 zo 60 behov z greedy. Sú to hlavne krátke trasy, kde greedy nájde optimum,
- v 18 z lokálneho vylepšenia,
- v 5 z potomka,
- v 4 z nového jedinca,
- v 3 z počiatočnej populácie.

Rozpočet sa teda nemíňa na neplatných jedincov. Kríženie a mutácia samé zriedka
vytvoria lepšieho potomka (pri mutácii „rozbi a dostavaj“ ešte zriedkavejšie ako v GA).
Zlepšenie robí hlavne lokálne vylepšenie najlepšieho potomka. Konvergencia ostáva
rýchla, rozdiel je v tom, že mGA na S a D konverguje k optimu, nie k riešeniu greedy.
