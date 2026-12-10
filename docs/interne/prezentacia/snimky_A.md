# Snímky a príprava na obhajobu – osoba A

<!-- Obsah 4 snímok, ktoré A prezentuje; C ich zloží do prezentácie. Pod každou
snímkou sú poznámky na prednes. -->

## Snímka 1 – Úloha a model

- Hľadáme trasu MHD v Bratislave pre štart, cieľ a čas odchodu: 0 – 4 jazdy + chôdza.
- Kandidát = zoznam úsekov (linka, nástupná, výstupná zastávka). Spoje, čakanie a
  chôdzu dopočíta dekóder z cestovného poriadku.
- f = čas cesty + 5 min za prestup; g = f + 200 · V + μ · M (pokuta za porušenia).
- Dáta: GTFS DPB, 90 liniek, 1 375 zastávok, 35 932 spojov.

*Prednes:* Reprezentácia je krátka a vždy zmysluplná: metóda vyberá iba linky a
zastávky, konkrétny spoj nájde dekóder ako prvý odchádzajúci. Preto je dekóder
deterministický a vieme výsledok presne porovnať s optimom.

## Snímka 2 – Inštancie

- 60 testovacích inštancií: krátke, stredné a dlhé trasy, tri časy odchodu.
- Nové: inštancia sa prijme, iba ak existuje prípustná trasa (overí presný RAPTOR).
- D04 v sobotu o 22:00 nemala riešenie → nahradená D07, ostatných 59 bez zmeny.
- 12 samostatných ladiacich inštancií – parametre ladíme mimo testovacej sady.

*Prednes:* Inštancie vznikli v 2. fáze, keď sme ešte nemali presnú referenciu. Test
„metóda ohlási, že trasa neexistuje“ má zmysel, preto D04-so2200 ostala v testoch, ale
do porovnania metód nepatrí.

## Snímka 3 – Operátory a oprava implementácie

Tabuľka z `results/final/operatory.md`:

| | pred | po |
|---|---|---|
| volania operátorov bez výsledku | 75 % | 35 % |
| nedekódovateľní susedia | 11 % | 0 % |
| generátor: dekódovateľní kandidáti | 33 % | 100 % |
| generátor: prípustní kandidáti | 7 % | 45 % |

- Operátory v2 tvoria iba dekódovateľné úseky (nástup do 800 m, spoj v časovom okne).
- Nové operátory: oprav_o1, pridaj_prvy_usek, nahrad_dva_prestupy.
- Pokuta podľa miery porušenia: trasa bližšie k cieľu má menšiu pokutu.

*Prednes:* Pôvodné operátory míňali rozpočet na kandidátov, ktorí nemohli byť dobrí.
Pôvodná pokuta dala trase 900 m aj 3,7 km od cieľa rovnakú hodnotu, takže metóda
nevedela, kam ísť.

## Snímka 4 – Spätná väzba

- Odovzdávka 1: d_tr a τ, λ = 200 min, V(x) iba z O1, O5, O6.
- Odovzdávka 3: inštancia bez riešenia → opravené inštancie; nízky podiel prípustných →
  pokuta podľa miery a nový štart; nevhodná implementácia → operátory v2.
- Výsledok: prípustné behy na D – ILS 93 %, mGA 96 % (3. fáza: IV-R 63 %, GA 77 %);
  ablácia: zlepšenie prinieslo hlavne prepnutie operátorov a generátora na v2.

---

## Otázky na obhajobe – odpovede A

**Prečo táto reprezentácia kandidáta a čo robí dekóder?**
Kandidát obsahuje iba rozhodnutia cestujúceho: ktorou linkou, odkiaľ a kam. Časy si
nevyberá, tie sú dané cestovným poriadkom. Dekóder pre každý úsek dopočíta chôdzu,
čas na prestup (1 min) a nájde prvý spoj, ktorý stihne. Potom spočíta f, porušenia a g.
Je deterministický, takže rovnaký kandidát má vždy rovnakú hodnotu. Vďaka tomu sa dá
výsledok presne porovnať s optimom z RAPTOR.

**Prečo bola v sade inštancia bez riešenia a ako ste to opravili?**
Generátor v 2. fáze overoval iba, či je pri štarte aj cieli zastávka do 800 m. Presnú
referenciu sme mali až v 3. fáze. Teraz generátor inštanciu prijme, iba ak RAPTOR
nájde prípustnú trasu. D04-so2200 sme nahradili, ostatné inštancie sú rovnaké, aby sa
dali výsledky porovnať.

**Prečo pokuta podľa počtu porušení nevedie k prípustnosti a čo zmenila miera?**
Počet porušení nerozlíši „trochu ďaleko“ od „veľmi ďaleko“: obe trasy dostanú +200.
Metóda v neprípustnej oblasti nevidí smer. Miera porušenia pripočíta μ za každých 100 %
prekročenia limitu, takže trasa bližšie k cieľu má menšie g. Pri prípustnej trase je
miera 0, f sa nemení. V štatistike: sused bližšie k prípustnosti 37 % namiesto 22 %.

**Čo zmenili nové operátory?**
Vracajú iba suseda, ktorého dekóder vie dekódovať. Nedekódovateľných susedov je 0 %
(predtým 11 %) a volaní bez výsledku 35 % (predtým 75 %). Nový generátor dá 100 %
dekódovateľných a 45 % prípustných kandidátov (predtým 33 % a 7 %). Spoje overujú
v cestovnom poriadku bez výpočtu g, rovnako ako greedy, takže rozpočet vyhodnotení
sa nemíňa; za to sú pomalšie, preto uvádzame aj čas.

**Prečo metaheuristiky, keď RAPTOR nájde optimum za 0,39 s?**
Zadanie je porovnať metaheuristiky na reálnej úlohe. RAPTOR nám dáva presné meradlo,
ako ďaleko sú od optima, čo pri väčšine úloh nemáme. Pri viacerých kritériách alebo
neistých časoch by presný výpočet nebol taký jednoduchý.

**Čo platí iba pre Bratislavu a tieto inštancie?** Pozri kap. 8: statický cestovný
poriadok, odhad chôdze, jedno mesto, 60 inštancií, jedno kritérium.
