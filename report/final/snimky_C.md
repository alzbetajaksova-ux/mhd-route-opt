# Snímky a príprava na obhajobu – osoba C

<!-- Obsah 4 snímok, ktoré C prezentuje, a odpovede na otázky z plánu. Čísla
z results/final/summary.md. -->

## Snímka 1 – Experiment

- 6 metód: greedy, náhodné hľadanie (generátor v2), ILS, mGA a IV-R a GA z 3. fázy.
- 60 testovacích inštancií × 20 seedov, 1 000 vyhodnotení na beh.
- Ďalšie časti: ablácia (operátory v1 / v2 × pokuta počet / miera), citlivosť na
  rozpočet (250 / 1 000 / 4 000) a na α (0, 3, 5, 10 min).
- Spolu 18 240 behov jedným príkazom `python scripts/run_final.py` (75 min). Žiadny beh
  nemá f < f_opt.
- Štatistika: Friedmanov test cez metódy, párový Wilcoxon s Holmovou korekciou.

*Prednes:* Friedman povie, či sa metódy vôbec líšia. Wilcoxon porovnáva dvojice
na tých istých inštanciách (párovo, cez poradia, bez predpokladu normality). Holmova
korekcia zabráni tomu, aby sme pri 15 dvojiciach našli „významný“ rozdiel náhodou.

## Snímka 2 – Výsledky

| na dlhých trasách (D) | prípustné | úspešnosť (optimum) | medián Δ |
|---|---|---|---|
| greedy | 67 % | 22 % | 45,1 % |
| IV-R / GA (3. fáza) | 69 / 83 % | 24 / 35 % | 32,0 / 21,2 % |
| náhodné (generátor v2) | 97 % | 57 % | 0,0 % |
| **ILS** | 93 % | 74 % | 0,0 % |
| **mGA** | 96 % | **86 %** | 0,0 % |

- Friedman: najlepšie poradie mGA, potom ILS a náhodné (S aj D, p < 10⁻⁶).
- ILS aj mGA významne lepšie ako greedy, IV-R a GA na S aj D (p_Holm ≤ 0,05).
- Graf: `results/final/odchylka_box.png` (box ploty Δ).

*Prednes:* Na krátkych trasách sú všetky metódy rovnaké, greedy tam nájde optimum
v 89 % inštancií. Rozdiely sú na stredných a dlhých trasách.

## Snímka 3 – Čo priniesli opravy (ablácia)

| ILS / mGA na D | v1 + počet | v2 + počet | v2 + miera |
|---|---|---|---|
| prípustné behy | 77 / 77 % | 94 / 98 % | 94 / 96 % |
| úspešnosť | 23 / 27 % | 79 / 90 % | 78 / 87 % |

- Hlavná oprava: operátory a generátor v2 (iba dekódovateľné úseky): 23 – 25 inštancií
  lepších, žiadna horšia (p_Holm ≤ 5,5 · 10⁻⁵).
- Pokuta podľa miery proti pokute podľa počtu: bez významného rozdielu.
- Graf: `results/final/ablacia.png`.

*Prednes:* Toto je priama odpoveď na pripomienku „nevhodná implementácia“. Prínos
prišiel z operátorov, nie z pokuty. Pokuta podľa miery neškodí (f nemení) a pri starých
operátoroch mGA pomohla, preto ju ponechávame.

## Snímka 4 – Diskusia a kritériá

- mGA splnil 4 z 5 vopred stanovených kritérií, ILS 3 z 5.
- Nesplnené kritérium 3: proti náhodnému hľadaniu s generátorom v2 nie sú na S ani D
  významne lepšie (mGA 5 / 0 a 8 / 0 inštancií, p_Holm 0,26 a 0,07). Cez všetkých
  60 inštancií je mGA významne lepší (p_Holm = 0,0088).
- ILS má na D 93,1 % prípustných behov (kritérium ≥ 95 %). Zlyhania sú takmer všetky
  na jednej inštancii D01-so2200.
- Citlivosť: pri každom rozpočte je poradie mGA > ILS > náhodné. ILS a mGA sledujú
  pokles prestupov v optime pri rastúcom α, greedy nie.
- Odporúčanie: krátke trasy greedy, stredné a dlhé mGA (1 s na beh).

*Prednes:* RAPTOR je presná referencia, vďaka ktorej vieme kvalitu odmerať presne. Bez
neho by sme nevedeli, že greedy je na stredných trasách optimálny iba v polovici
inštancií.

---

## Otázky na obhajobe – odpovede C

**Prečo je porovnanie férové?** Všetky metódy majú rovnaký rozpočet 1 000 vyhodnotení
a ráta ho spoločný `Rozpocet`, aj štart, perturbáciu a lokálne vylepšenie. Bežia na
tých istých 60 inštanciách s tými istými seedmi. Parametre sa ladili na 12 iných
inštanciách. Náhodné hľadanie dostalo nový generátor, takže baseline nie je slabá.
Kritériá sme stanovili pred experimentom. Ako druhé meradlo uvádzame čas behu.

**Čo znamenajú Friedman, Wilcoxon a Holmova korekcia?**

- *Friedman* je neparametrický test pre viac metód na tých istých inštanciách. Na každej
  inštancii metódy zoradí podľa mediánu Δ a overí, či sú priemerné poradia rôzne.
- *Wilcoxonov párový test* porovná dve metódy na tých istých inštanciách. Pracuje
  s poradím rozdielov, takže nepredpokladá normálne rozdelenie a zvládne aj neprípustné
  behy (Δ = ∞).
- *Holmova korekcia:* pri 15 dvojiciach by sme pri hladine 0,05 našli náhodný „rozdiel“
  často. Holm zoradí p-hodnoty a najmenšiu násobí 15, ďalšiu 14 atď. Je menej prísny
  ako Bonferroni, ale stále drží celkovú chybu pod 5 %.

**Čo ukazuje ablácia?** Ktorá oprava pomohla koľko. Operátory a generátor v2 zvýšili
prípustné behy na D zo 71 – 80 % na 94 – 98 % a úspešnosť na D z 23 – 33 % na
78 – 90 %. Pokuta podľa miery porušenia sa od pokuty podľa počtu významne nelíši.

**Ktorá metóda je najlepšia, kde a prečo?** mGA: najlepšie priemerné poradie, najvyššia
úspešnosť (na D 86 %), najmenší rozptyl (σ f na D 1,8 min) a 1 s na beh. Na krátkych
trasách stačí greedy. ILS je podobne dobrý, ale 3,5-krát pomalší.

**Prečo metaheuristiky, keď RAPTOR nájde optimum za 0,3 s?** RAPTOR rieši presne iba
túto formuláciu s jedným kritériom a pevným cestovným poriadkom. Používame ho ako
meradlo kvality. Metaheuristiky pracujú s reprezentáciou a ohodnotením, ktoré by
fungovali aj pri ďalších kritériách alebo obmedzeniach, kde jednoduchý algoritmus po
kolách nestačí.

**Aké obmedzenia majú závery?** Statický cestovný poriadok, chôdza odhadnutá vzdušnou
čiarou × 1,3, jedno mesto a 60 inštancií (18 – 24 v skupine, preto má test malú silu),
jedno kritérium a rozpočet vo vyhodnoteniach, nie v čase (kap. 8).
