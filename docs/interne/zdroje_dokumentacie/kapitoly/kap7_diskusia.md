# 7 Diskusia

<!-- Píše C. Čísla z results/final/summary.md (časti 1 – 4), results/final/hlavne/
experimenty_summary.md a results/faza3/experimenty_summary.md (3. fáza). -->

**Čo opravy priniesli oproti 3. fáze.** Na 59 inštanciách, ktoré sú v oboch fázach
rovnaké, sme porovnali metódy na dlhých trasách. Podiel prípustných behov stúpol:

- z IV-R (67,1 %) na ILS (92,6 %),
- z GA (81,5 %) na mGA (95,9 %).

Úspešnosť, teda podiel behov s nájdeným optimom, stúpla z 18,2 % na 72,4 % (ILS) a
z 31,2 % na 85,0 % (mGA). Ablácia (kap. 6.3) ukazuje, odkiaľ zlepšenie pochádza. Hlavnú
časť prinieslo prepnutie operátorov a generátora z v1 na v2: prípustné behy na D stúpli
zo 71 – 80 % na 94 – 98 % a nedekódovateľných kandidátov ubudlo z tretiny na nulu.
Metódy teda už neminú rozpočet na kandidátov, ktorí nemôžu byť dobrí. To bola podstata
pripomienky „asi nevhodná implementácia“.

**Pokuta podľa miery porušenia pomohla menej, ako sme čakali.** Pri operátoroch v2 sa
od pokuty podľa počtu porušení významne nelíši (ILS 4 / 3, mGA 1 / 3 inštancie,
p_Holm ≥ 0,14). Generátor a operátory v2 smerujú trasu k cieľu už pri jej stavbe, takže
plochú neprípustnú oblasť, pre ktorú sme mieru zaviedli, hľadanie takmer nenavštívi.
Pokutu podľa miery napriek tomu ponechávame: f ani poradie prípustných kandidátov
nemení a v ablácii s operátormi v1 zvýšila prípustnosť mGA na D zo 77,2 na 80,0 %.

**Prečo sú ILS a mGA lepšie ako greedy a metódy 3. fázy.** Greedy si úsek vyberá podľa
príchodu na najbližšiu zastávku a nevracia sa. Na dlhých trasách preto končí ďaleko
od cieľa alebo s príchodom po t₀ + 3 h a prípustný je iba v 67 % inštancií D. ILS aj
mGA začínajú z greedy a z kandidátov generátora v2 a prehľadávajú okolie. Najlepšie
riešenie na S a D pochádza mimo štartu greedy v 57 % behov ILS a v 60 % behov mGA. IV-R
v tom istom experimente iba v 2,4 % behov. Rozdiel medzi ILS a mGA významný nie je
(6 / 2 inštancie, p_Holm = 0,70). mGA má však vyššiu úspešnosť na D (86 proti 74 %),
menší rozptyl (σ f na D 1,8 proti 4,2 min) a je 3,5-krát rýchlejší. Lokálne vylepšenie
najlepšieho potomka je pri mGA najčastejším zdrojom najlepšieho riešenia na S a D
(43 % behov).

**Prečo nie sú významne lepšie ako náhodné hľadanie (kritérium 3).**

- **Silnejšia baseline.** Náhodné hľadanie dostalo, ako sme vopred určili, nový
  generátor v2. Ten tvorí iba dekódovateľné trasy smerom k cieľu, a tak samotný
  generátor nájde prípustnú trasu na D v 97 % behov. V 3. fáze náhodné hľadanie na tých
  istých 59 inštanciách nachádzalo optimum na D v 2,9 % behov, teraz v 54,7 %.
- **Malá sila testu.** Na S má náhodné hľadanie rovnaký medián Δ ako mGA na 19 z 24
  inštancií a na D na 10 z 18. Test sa teda opiera iba o 5, resp. 8 inštancií, kde sú
  všetky rozdiely v prospech mGA. Bez korekcie by boli významné (p = 0,043 a 0,012).
  Holmova korekcia cez 15 dvojíc ich však posunie nad hladinu (0,26 a 0,07).
- **Rozdiel je skôr v istote ako v mediáne.** Úspešnosť mGA je na S 84 % a na D 86 %,
  náhodného hľadania 70 % a 57 %. Pri každom rozpočte (250 / 1 000 / 4 000) má mGA
  najlepšie priemerné poradie (kap. 6.4).

Kritérium 3 preto pre ILS ani mGA nepovažujeme za splnené, ako sme ho vopred
stanovili. Pri 18 – 24 inštanciách v skupine test odhalí iba rozdiely na veľkej časti
inštancií. Spoľahlivejší záver dáva celkové porovnanie cez 60 inštancií: mGA je
významne lepší ako náhodné hľadanie (13 / 0, p_Holm = 0,0088), ILS nie (10 / 5).

**Kde metódy zlyhávajú.** Kritérium 5 (aspoň 95 % prípustných behov na D) splnil mGA
(96,1 %), ILS nie (93,1 %). Takmer všetky neprípustné behy sú na jednej inštancii,
D01-so2200 (sobota 22:00), a to 19 z 25 behov ILS a všetkých 14 behov mGA. Optimum
tam vedie električkou a autobusom s jedným prestupom. Večer premávajú spoje zriedka,
takže väčšina trás, ktoré tvorí generátor aj operátory, končí mimo 800 m od cieľa.
Z takej trasy sa jedným krokom nedá dostať do prípustnej oblasti. Ďalších 5 behov ILS
na D05-ut0730 skončí s príchodom po t₀ + 3 h. Väčší rozpočet pomáha: pri 4 000
vyhodnoteniach nájde mGA na D prípustnú trasu v 99,4 % behov. Tieto zlyhania sme
neskôr z veľkej časti opravili generátorom v3 (nižšie).

**Kedy sa ktorá metóda oplatí.**

- **Krátke trasy (do 3 km):** stačí greedy. Optimum nájde v 89 % inštancií za 0,01 s
  a metódy sa tu štatisticky nelíšia.
- **Stredné a dlhé trasy:** odporúčame mGA. Má najlepšie poradie, najvyššiu
  úspešnosť, najmenší rozptyl a potrebuje 1 s na beh.
- **ILS** dáva podobne dobré výsledky, ale je najpomalší (3,4 s na beh).
- **Náhodné hľadanie s generátorom v2** je prekvapivo silné. Kde stačí „takmer vždy
  dobrá“ trasa, je jednoduchou alternatívou.
- **α ∈ {0, 3, 5, 10} min:** odporúčanie platí pri každom α. ILS a mGA sledujú pokles
  počtu prestupov v optime (kap. 6.5), greedy nie.

**Úloha presnej referencie.** RAPTOR vypočíta optimum našej formulácie za 0,3 s na
inštanciu. Vďaka nemu vieme odmerať odchýlku každého behu od optima, a nie iba od
najlepšieho nájdeného riešenia. Bez referencie by sme nevedeli, že greedy na S je
optimálny iba v polovici inštancií. Nevedeli by sme ani, že prípustná trasa existuje
na všetkých 60 inštanciách. Referencia funguje, lebo úloha má jedno kritérium a
pevný cestovný poriadok. Metaheuristiky stoja na reprezentácii a ohodnotení, ktoré
nevyžadujú túto štruktúru. Rovnako pracujú aj pri ďalších kritériách alebo
obmedzeniach (pohodlie, cena, preferencie liniek), kde jednoduchý presný algoritmus
po kolách nestačí. Obmedzenia záverov sú v kap. 8.

**Čo priniesol generátor v3.** Generátor v3 ponúka iba úseky, po ktorých sa dá cieľ
dosiahnuť (kap. 4.3). Na nových inštanciách, ktoré sme pri návrhu nevideli, nájdu ILS aj
mGA prípustnú trasu na dlhých trasách v 100 % behov (predtým 92 % a 99 %) a úspešnosť
(nájdené optimum) vzrástla pri ILS zo 61 % na 77 % a pri mGA zo 75 % na 85 % (kap. 6.6).
Kritérium 5 teda splnili oba prístupy. Zlepšila sa ale aj náhodné hľadanie, ktoré
používa ten istý generátor: jeho úspešnosť na D vzrástla zo 49 % na 63 %. Rozdiel medzi
metaheuristikami a náhodným hľadaním preto ostal podobný ako predtým a kritérium 3
nevychádza (p_Holm 0,054 – 0,086). Je to dôležité zistenie: veľká časť prínosu je v lepšom
generátore trás, nie v samotnom algoritme. Metaheuristiky pridávajú hlavne istotu
(úspešnosť 85 % a 77 % oproti 63 %), čo sa v teste mediánov ukáže slabo.
