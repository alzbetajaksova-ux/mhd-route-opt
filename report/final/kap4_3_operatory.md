# 4.3 Spoločné operátory, generátor kandidátov a presná referencia

<!-- Píše A. Čísla sú z results/final/operatory.md (scripts/statistika_operatorov.py)
a results/final/referencia*.csv (scripts/run_referencia.py). -->

Obe finálne metódy (ILS aj memetický GA) používajú rovnaké operátory okolia, rovnaký
generátor náhodných kandidátov a pokutu podľa miery porušenia (kap. 1.3). V 3. fáze
sme zistili, že pôvodné operátory často vytvárajú kandidátov, ktorí nemôžu byť dobrí:
nedodržia pravidlá dekódera a zbytočne míňajú rozpočet. Preto sme ich prepísali.

**Operátory v2.** Každý operátor vráti iba suseda, ktorého dekóder vie dekódovať:

- nástup prvého úseku je najviac 800 m od štartu, prestup najviac 400 m pešo,
- výstup leží za nástupom na tej istej linke,
- pre každý úsek existuje spoj v časovom okne.

Spoj overujú rovnakou funkciou ako dekóder (`najblizsi_odchod`). Sú to iba dotazy na
cestovný poriadok, hodnota g sa pri tom nepočíta, takže rozpočet vyhodnotení sa
nemíňa. Robí to aj greedy, preto je porovnanie metód stále férové. Pribudli tri nové
operátory:

- **oprav_o1** posunie posledný výstup na zastávku tej istej linky bližšie k cieľu,
- **pridaj_prvy_usek** pridá trase iba pešo prvý úsek (taká trasa doteraz nemala
  žiadneho suseda),
- **nahrad_dva_prestupy** nahradí tri úseky dvoma, teda dva prestupy jedným (optimum
  dlhých trás má väčšinou 1 prestup, riešenia z 3. fázy často 2 – 3).

Metóda vyberá náhodný operátor iba spomedzi tých, ktoré sa dajú na kandidáta použiť
(napr. pridanie prestupu nie pri 4 úsekoch).

**Generátor v2.** Nový generátor stavia trasu od štartu po úsekoch a ku každému
úseku overí spoj v časovom okne. Skončí do 800 m od cieľa alebo po 4 úsekoch.
V 70 % krokov vyberie jednu z piatich liniek, ktoré sa dostanú najbližšie k cieľu,
inak úplne náhodný úsek. Vytvorí tak rozmanité, ale použiteľné trasy. Náhodné
hľadanie ho vo finálnom experimente používa tiež: silnejšia baseline je presvedčivejšia.

Tab. X: Operátory a generátor pred (3. fáza) a po úprave (rovnaká vzorka 1 800
kandidátov na 60 testovacích inštanciách, generátory po 12 000 kandidátov)

| metrika | pred (v1) | po (v2) |
|---|---|---|
| volania operátorov bez výsledku | 75,4 % | 35,4 % |
| žiadny sused ani po 10 pokusoch | 19,7 % | 2,7 % |
| nedekódovateľní susedia | 11,0 % | 0,0 % |
| neprípustný kandidát → sused bližšie k prípustnosti (menšie M) | 22,2 % | 37,0 % |
| susedia s menším g ako kandidát | 30,8 % | 44,8 % |
| generátor: dekódovateľní kandidáti | 33,4 % | 100,0 % |
| generátor: prípustní kandidáti | 7,1 % | 44,5 % |
| generátor: O1 medzi dekódovateľnými | 75,5 % | 54,3 % |
| čas jedného náhodného suseda [ms] | 0,06 | 0,69 |

Úprava odstránila nedekódovateľných susedov a kandidátov úplne. Podiel volaní bez
výsledku klesol na polovicu a generátor vytvára šesťkrát viac prípustných kandidátov.
Porušenie O1 medzi susedmi však ostáva okolo 90 %. Jeden malý krok len zriedka posunie
koniec trasy na menej ako 800 m od cieľa. Sused bližšie k prípustnosti vznikne v 37 %
prípadov namiesto 22 %. Ablácia v kap. 6.3 ukázala, že hlavný prínos majú nové operátory
a generátor, nie pokuta podľa miery. Cena je čas: overenie spojov urobí z jedného
suseda 0,7 ms namiesto 0,06 ms, preto vo výsledkoch uvádzame aj čas behu.

**Presná referencia.** Presné optimum f_opt každej inštancie počíta algoritmus RAPTOR
s rovnakými pravidlami ako dekóder (kap. 6.1 odovzdávky 3). Vo finálnom riešení ho
používame iba na meranie odchýlky metód od optima a na kontrolu inštancií. Vo vnútri
metód sa nepoužíva. Referencia je vypočítaná pre 60 testovacích a 12 ladiacich
inštancií a pre penalizáciu prestupu α ∈ {0, 3, 5, 10} min. Všetky inštancie majú
konečné f_opt. Pri vyššom α má optimum menej prestupov: priemerne 0,93 pri α = 0 a 0,62
pri α = 10 (`results/final/referencia_alfa*.csv`).

**Generátor v3 (dodatočné vylepšenie).** Po finálnom experimente sme videli, kde metódy
ešte zlyhávajú: na dlhých nočných trasách (napríklad D01 v sobotu o 22:00). Generátor v2
tam nájde prípustnú trasu iba v 0,05 % pokusov. Trasa totiž väčšinou skončí ďaleko od
cieľa a už nezostane úsek, ktorým by sa tam dalo dostať.

Generátor v3 preto raz na začiatku zistí, koľko jázd treba po výstupe na každej
zastávke, aby sa cestujúci dostal do 800 m od cieľa (modul `src/mhd/dosah.py`).
Pozerá sa len na to, ktoré linky kam idú, nie na časy. Potom ponúka iba úseky, po
ktorých sa dá cieľ dosiahnuť v zostávajúcom počte úsekov, a uprednostní tie s najmenším
počtom zostávajúcich jázd. Tento výpočet trvá 0,05 – 0,5 s na inštanciu a nemíňa
rozpočet vyhodnotení. RAPTOR sa v metódach nepoužíva. Nie je to presné riešenie: spoj
v čase nemusí existovať, takže trasa môže byť aj tak neprípustná.

Zapína sa nastavením `operatory="v3"` (ILS a memetický GA) alebo `generator="v3"`
(náhodné hľadanie). Verzie v1 a v2 ostali bez zmeny, takže výsledky sa dajú zopakovať a
porovnať. Vyskúšali sme aj normalizovanú pokutu (`penalizacia="miera_log"`), v ktorej sa
prekročenia meria v rovnakej mierke. Nepomohla, preto ju nepoužívame (kap. 6.6).
