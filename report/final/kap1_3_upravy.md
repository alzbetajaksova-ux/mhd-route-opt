# Úpravy kapitol 1 – 3 pre finálnu správu (osoba A)

<!-- Kapitoly 1 – 3 finálnej správy = kap. 1 – 5 dokumentu odovzdávky 3
(Zadanie2_Odovzdavka3_Prve_vysledky.docx). Tu sú hotové odseky na vloženie alebo
náhradu. Súlad s kódom skontrolovaný 8. 12. 2026: tabuľka parametrov (Tab. 1) sedí
so src/mhd/params.py. -->

## Kap. 1.1 Vstupy – oprava verzie cestovného poriadku

*Nahradiť vetu o verzii GTFS (teraz „platnosť 2. 11. – 31. 12. 2026 … 36 354 spojov“):*

Použije sa oficiálny GTFS cestovný poriadok Dopravného podniku Bratislava (licencia
CC BY 4.0) [2] v jednej zafixovanej verzii (feed zo 6. 11. 2026, platnosť od 16. 11. 2026
do 31. 12. 2027). Obsahuje 90 liniek, 1 375 zastávok a 35 932 spojov. Verzia je uložená
v repozitári, takže experimenty sa dajú zopakovať.

*(V kap. 5.1 potom vypustiť zátvorku „analýza v kap. 1.1 počítala so staršou verziou“.)*

## Kap. 1.3 Cieľ optimalizácie – pokuta podľa miery porušenia

*Doplniť za odsek s ohodnocovacou funkciou (3):*

**Pokuta podľa miery porušenia.** Pokuta λ · V(x) iba počíta porušené obmedzenia.
Trasa, ktorá končí 900 m od cieľa, a trasa, ktorá končí 3,7 km od cieľa, tak majú
rovnakú pokutu. V neprípustnej časti priestoru je potom g ploché a metóda nevie, ktorým
smerom sa blíži k prípustnej trase. V 3. fáze preto metódy na dlhých trasách často
skončili s neprípustným riešením, hoci prípustná trasa existovala. Vo finálnom riešení
preto používame

g(x) = f(x) + λ · V(x) + μ · M(x),

kde M(x) je súčet pomerných prekročení limitov:

- chôdza od štartu a do cieľa: (d − d_max) / d_max,
- peší prestup: (d − d_tr) / d_tr pre každý prestup,
- príchod: (príchod − (t₀ + H)) / H,
- prestupy: (P − K_max) / K_max.

Parameter μ = 100 min znamená, že prekročenie limitu o 100 % (napr. chôdza 1 600 m pri
d_max = 800 m) stojí 100 min navyše. Prípustný kandidát má M(x) = 0, takže hodnota f aj
poradie prípustných kandidátov sa nemenia a výsledky sa dajú porovnať s 3. fázou.
Prípustný kandidát je stále lepší ako každý neprípustný, lebo μ · M(x) ≥ 0. Pôvodnú
pokutu (iba λ · V) ponechávame ako voliteľnú (`Parametre(penalizacia="pocet")`), aby sa
dal odmerať prínos zmeny (ablačná štúdia v kap. 6).

## Kap. 3 (doteraz 5.2) Inštancie – oprava

*Nahradiť poslednú vetu prvého odseku („… takže O1 je vždy splniteľné“) a doplniť odsek:*

Bod sa prijme iba vtedy, ak má zastávku do 800 m. To však nestačí na existenciu
prípustnej trasy: v sobotu o 22:00 na dvojici D04 v časovom okne 3 h žiadny spoj
nevedie k cieľu. Vo finálnom riešení preto generátor prijme inštanciu, iba ak presná
referencia (RAPTOR, kap. 4.3) nájde prípustnú trasu. Inštanciu D04 v sobotu o 22:00
nahradila nová dlhá dvojica D07 v rovnakom čase. Ostatných 59 inštancií je rovnakých
ako v 3. fáze, takže výsledky sa dajú porovnať. Všetkých 60 testovacích inštancií má
prípustnú trasu.

Pôvodná inštancia D04-so2200 neslúži na porovnanie metód. Používame ju v teste, ktorý
overuje, že každá metóda na nej vráti neprípustný výsledok s príznakom a nespadne.

Parametre metód ladíme na 12 samostatných **ladiacich inštanciách** (4 K, 4 S, 4 D,
každá v jednom z troch časov odchodu, iný seed 4242). Nemajú s testovacími inštanciami
spoločný štart ani cieľ. Metódy sa tak neprispôsobia testovacej sade.

Súbory: `data/instances.json` (60 testovacích), `data/instances_ladenie.json`
(12 ladiacich), `data/instances_nepripustne.json` (D04-so2200). Všetky tri vytvorí
príkaz `python scripts/make_instances.py`.
