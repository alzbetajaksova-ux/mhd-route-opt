# 5 Návrh experimentu a pravidlá férového porovnania

<!-- Píše B. Pravidlá platia pre finálny experiment (C, kap. 6); čísla z ladenia sú
v results/ladenie_ils.md a results/ladenie_mga.md (scripts/ladenie.py). -->

Experiment má odpovedať na otázku, či sú dva vlastné prístupy (ILS a memetický GA)
na stredných a dlhých trasách lepšie ako greedy a náhodné hľadanie. Aby bolo
porovnanie férové, pravidlá sme stanovili pred spustením finálneho experimentu a po
výsledkoch ich nemeníme.

**Metódy.** Porovnávame šesť metód:

- greedy (bez zmeny z 2. fázy),
- náhodné hľadanie s novým generátorom kandidátov (kap. 4.3). Silnejšia baseline je
  presvedčivejšia ako slabá,
- ILS a memetický GA (kap. 4.1 a 4.2) s parametrami z ladenia
  (`config/parametre_final.json`),
- IV-R a GA z 3. fázy ako „verzia 3“, aby bolo vidno, čo zmeny priniesli.

Všetky metódy používajú rovnaký model, dekóder a pokutu podľa miery porušenia
(μ = 100 min). Pokuta mení iba g neprípustných kandidátov, f a poradie prípustných
ostávajú rovnaké.

**Inštancie.** Testovacích inštancií je 60 (20 dvojíc štart–cieľ × 3 časy, skupiny K,
S, D). Všetky sú riešiteľné, pretože generátor prijme inštanciu iba vtedy, keď RAPTOR
nájde prípustnú trasu. Inštancia D04-so2200 bez riešenia sa presunula do testov.
Parametre sa ladia na **12 samostatných ladiacich inštanciách** (4 K, 4 S, 4 D,
iný seed a žiadna spoločná zastávka štartu ani cieľa s testovacími). Keby sme ladili na
testovacích inštanciách, metódy by sme prispôsobili testu.

**Rozpočet.** Každá metóda má na inštanciu **1 000 vyhodnotení** funkcie `ohodnot`.
Počíta ich spoločný obal `Rozpocet` a ráta sa každé vyhodnotenie:

- štart greedy,
- kandidáti generátora,
- perturbácia ILS,
- lokálne vylepšenie potomkov v memetickom GA.

Operátory v2 a nový generátor overujú spoje dotazmi na cestovný poriadok, nie
vyhodnotením. To isté robí greedy. Rozpočet preto nemíňajú, ale trvajú dlhšie. Ako
druhé meradlo nákladov preto uvádzame čas behu.

**Referencia.** Presné optimum f_opt každej inštancie počíta RAPTOR (kap. 4.3). Slúži
iba na meranie odchýlky Δ = (f − f_opt) / f_opt a na kontrolu, že žiadny beh nemá
f < f_opt. Vo vnútri metód sa nepoužíva.

**Ladenie.** Skript `scripts/ladenie.py` pre každú kombináciu z mriežky parametrov
spustí metódu na 12 ladiacich inštanciách s 5 seedmi. Pre každú inštanciu vezme medián
Δ cez seedy (neprípustný beh má Δ = ∞) a kombinácie zoradí. Víťazom je kombinácia
s najmenším priemerným poradím cez inštancie. Mriežky aj výsledky sú v kap. 4.1 a 4.2.

**Behy a štatistika.** Hlavné porovnanie spustí každú metódu na 60 testovacích
inštanciách s 20 seedmi (0 – 19), greedy raz. Pre každú metódu a inštanciu sa
vezme medián Δ cez behy. Metódy sa porovnávajú takto:

- Friedmanovým testom cez všetky metódy,
- párovým Wilcoxonovým testom s Holmovou korekciou (spolu aj po skupinách K, S, D,
  na hladine 0,05),
- počtom inštancií, kde je metóda lepšia a kde horšia.

Podiel prípustných behov sa počíta iba na riešiteľných inštanciách.

**Kritériá vhodnosti** sme stanovili vopred. Metóda je vhodná, ak:

1. v skupinách K a S nájde prípustné riešenie aspoň v 95 % behov,
2. medián Δ je najviac 5 %,
3. je štatisticky lepšia ako greedy aj náhodné hľadanie aspoň v skupinách S a D,
4. σ f na dlhých trasách je menšia ako pri náhodnom hľadaní v 2. fáze (19 min),
5. na riešiteľných inštanciách D nájde prípustné riešenie aspoň v 95 % behov (nové
   kritérium 4. fázy).

**Doplnkové časti experimentu** (spúšťa C, kap. 6):

- **ablácia:** ILS a memetický GA so starými alebo novými operátormi a generátorom
  (nastavenie `operatory` = `v1` / `v2`) a s pokutou podľa počtu alebo miery
  porušenia, na 35 inštanciách S a D s 10 seedmi,
- **citlivosť na rozpočet:** 250, 1 000 a 4 000 vyhodnotení,
- **citlivosť na α:** α ∈ {0, 3, 5, 10} min, referencia prepočítaná pre každé α.
