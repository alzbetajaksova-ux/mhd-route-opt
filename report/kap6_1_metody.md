# 6.1 Implementácia metód

<!-- Odseky: A – rozhranie a IV-R; B – GA; C – referencia. Každý najviac pol strany. -->

**Spoločné rozhranie a rozpočet** (`src/mhd/metody/`). Všetky štyri metódy majú
rovnaký podpis `spusti(hodnotitel, cp, p, par, rozpocet=1000, seed=0, **nastavenia)` a
vracajú `VysledokMetody`. Ten obsahuje najlepšieho kandidáta podľa g, počet vyhodnotení,
čas behu, poradie vyhodnotenia, ktoré našlo najlepšie riešenie, históriu zlepšení
(na grafy konvergencie), počty prípustných, neprípustných a nedekódovateľných kandidátov
a údaje špecifické pre metódu. Vyhodnotenia nepočíta metóda, ale spoločný obal `Rozpocet`.
Každé volanie `ohodnot` vrátane štartovacích kandidátov ide cez neho a po 1 000
vyhodnoteniach vyhodí `RozpocetMinuty`. Porovnanie metód je preto férové. Greedy a náhodné
hľadanie z kapitoly 5 sú do rozhrania zapojené adaptérmi bez zmeny kódu. Pri rovnakom
seede dávajú rovnaké výsledky ako v kapitole 5 (overené testom).

**Iteratívne vylepšovanie s reštartmi (IV-R)** (`src/mhd/metody/ivr.py`). Prvý beh začne
z výsledku greedy, ďalšie z kandidáta `nahodny_kandidat`. Nedekódovateľný štart sa nahradí
novým, najviac 20 pokusov. V každom kroku metóda vygeneruje vzorku 15 rôznych susedov cez
operátory okolia (náhodný operátor, pri None ďalší), ohodnotí ich a presunie sa k
najlepšiemu, ak má g ≤ g aktuálneho. Rovnako dobrý sused sa prijme, aby metóda prešla
cez plošiny. Po 100 vyhodnoteniach bez zlepšenia alebo pri prázdnom okolí nasleduje
reštart. Vráti sa najlepšie riešenie zo všetkých behov. Parametre (vzorka 15,
stagnácia 100, 20 pokusov o štart) sa dajú meniť cez `**nastavenia`. Na testovacej sieti
IV-R s rozpočtom 300 našlo presné optimum (overené úplným prehľadávaním) pre všetkých
72 dvojíc zastávok v troch kombináciách dňa a času odchodu (pondelok 7:00 a 7:30,
sobota 7:00).

*Odchýlky od návrhu v 5.6.*

- Parametre zatiaľ nie sú ladené: majú pevné hodnoty zo stredu navrhnutých rozsahov
  a operátory sa vyberajú rovnomerne. Ladenie patrí do 4. fázy.
- Ak je najlepší sused zo vzorky horší, metóda ostane na mieste a vyberie novú vzorku.
  Reštart rozhoduje iba počítadlo stagnácie, takže sa nereštartuje po jednej
  nevydarenej vzorke.
- Reštart nastane aj pri prázdnom okolí. Trasa iba pešo, ktorú greedy vráti v polovici
  krátkych inštancií, nemá žiadneho suseda.
- Ak ani jeden z 20 štartovacích pokusov nie je dekódovateľný, metóda začne z posledného,
  aby nestratila zvyšok rozpočtu.

<!-- B: odsek o GA -->

**Presná referencia optima** (`src/mhd/referencia.py`). Pre každú inštanciu počítame
presné optimum f_opt algoritmom po kolách RAPTOR [3]. Vďaka nemu vieme, ako ďaleko sú
metódy od najlepšej možnej trasy. Kolo k zodpovedá k jazdám a prebieha takto:

- Zo zastávok, na ktorých sa v predošlom kole zlepšil čas pripravenosti na nástup, sa
  skúsia všetky linky a všetky zastávky za nástupom.
- Príchod určí tá istá funkcia `najblizsi_odchod` ako v dekóderi.
- Prestup je chôdza do 400 m a τ = 60 s.
- Na každej zastávke sa ponechá iba najskorší príchod.

Optimum je minimum z (príchod_k − t₀)/60 + α · (k − 1) cez k = 1 … 4 a z trasy iba pešo.
Optimálna trasa sa prepíše na kandidáta. Dekóder ho na všetkých 60 inštanciách ohodnotí
presne na f_opt. Na testovacej sieti sa f_opt zhoduje s úplným prehľadávaním všetkých
kandidátov do 4 úsekov: pre 72 dvojíc zastávok v 7 kombináciách dňa a času odchodu a pri
4 iných nastaveniach parametrov. Výpočet trvá v mediáne 0,39 s na inštanciu
(`results/referencia.csv`). Jedna inštancia (D04, sobota 22:00) nemá žiadnu prípustnú
trasu. Referencia predpokladá, že skorší príchod na zastávku nikdy nevedie k neskoršiemu
príchodu do cieľa (spoje sa nepredbiehajú). Správnosť preto kontroluje aj experiment:
žiadny beh nesmie mať f < f_opt.
