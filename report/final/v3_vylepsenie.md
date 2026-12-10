# Dodatočné vylepšenie: generátor v3 a potvrdzujúca sada (osoba A)

<!-- Text na vloženie do finálnej správy (kap. 4.3 a 6/7) po dohode tímu. Čísla:
results/final/v3/ (porovnanie_testovacia.md, porovnanie_potvrdenie.md, ladenie_tazke.md). -->

## Čo sme zmenili

Vo finálnom experimente zlyhávali metódy takmer iba na dlhých nočných trasách
(napr. D01 v sobotu o 22:00): generátor v2 nájde na nich prípustnú trasu v 0,05 %
pokusov, lebo trasa skončí ďaleko od cieľa. Generátor v3 preto pred behom raz spočíta,
koľko jázd treba po výstupe na každej zastávke, aby sa cestujúci dostal do 800 m od
cieľa (iba zoznamy liniek, bez časov a bez výpočtu g, `src/mhd/dosah.py`). Úsek
ponúkne, iba ak sa po ňom dá cieľ dosiahnuť v zostávajúcom počte úsekov, a
uprednostní výstupy s najmenším počtom zostávajúcich jázd. Výpočet trvá 0,05 – 0,5 s na
inštanciu a nemíňa rozpočet vyhodnotení. Presná referencia (RAPTOR) sa vo vnútri
metód stále nepoužíva. Dosiahnuteľnosť je len dolná hranica počtu jázd, takže
generátor aj tak môže vytvoriť neprípustnú trasu (spoj v čase nemusí existovať).

Druhý návrh, normalizovaná miera porušenia (`penalizacia="miera_log"`, každé
prekročenie relatívne k limitu a logaritmus), **nepomohol**: na ťažkých ladiacich
inštanciách dáva rovnakú úspešnosť ILS ako počet porušení (96,7 % oproti 96,7 %).
Pokutu preto nemeníme.

## Overenie bez prispôsobenia testovacej sade

Generátor v3 sme navrhli po tom, čo sme poznali zlyhania na testovacej sade, preto
ju berieme iba ako diagnostiku. Zlepšenie sme overili na dvoch sadách, ktoré sme pri
návrhu nevideli: 12 ťažkých ladiacich inštanciách (vybraných podľa obtiažnosti
generátora, nie podľa výsledkov metód) a na potvrdzujúcej sade 60 nových inštancií
(iný seed, všetky riešiteľné, bez spoločných bodov s ostatnými sadami).

Tab. X: Dlhé trasy (D), prípustné behy a úspešnosť (nájdené optimum), v2 → v3

| sada | metóda | prípustné | úspešnosť |
|---|---|---|---|
| ťažké ladiace (12 × 5) | náhodné | 100 % → 100 % | 48,3 % → 85,0 % |
| | ILS | 90,0 % → 100 % | 55,0 % → 96,7 % |
| | mGA | 100 % → 100 % | 80,0 % → 100 % |
| potvrdzujúca (18 × 20) | náhodné | 96,4 % → 100 % | 48,9 % → 63,1 % |
| | ILS | 92,2 % → 100 % | 61,1 % → 77,2 % |
| | mGA | 99,4 % → 100 % | 75,3 % → 85,3 % |
| testovacia (18 × 20) | náhodné | 97,2 % → 100 % | 57,2 % → 77,5 % |
| | ILS | 93,1 % → 95,8 % | 73,9 % → 84,2 % |
| | mGA | 96,1 % → 100 % | 85,8 % → 87,2 % |

Kritérium 5 (aspoň 95 % prípustných behov na riešiteľných D) teraz splnil ILS aj mGA
na oboch väčších sadách (100 % na potvrdzujúcej, 95,8 % a 100 % na testovacej).
Žiadny beh nemá f < f_opt (3 660 behov v3 na každej sade).

## Čo sa nezmenilo

- **Kritérium 3** (významne lepšia ako greedy aj náhodné hľadanie v S a D) ostáva
  nesplnené. Proti greedy sú ILS aj mGA významne lepšie v S aj D na oboch sadách
  (p_Holm ≤ 0,03). Proti náhodnému hľadaniu rozdiel nepresiahne hladinu: na
  potvrdzujúcej sade p_Holm = 0,083 (S) a 0,055 (D) pre ILS, 0,086 a 0,054 pre mGA. Cez
  všetkých 60 inštancií sú obe významne lepšie (14 / 0, p_Holm = 0,003). Náhodné
  hľadanie používa ten istý generátor, takže sa zlepšilo tiež (úspešnosť na D z 49 % na
  63 %). Veľká časť zlepšenia pochádza z generátora, nie z metaheuristík.
- **v3 proti v2 pre tú istú metódu** nie je po Holmovej korekcii významné (p_Holm ≥ 0,16),
  lebo medián Δ je už vo v2 väčšinou 0. Zlepšenie je v podiele prípustných behov a
  úspešnosti, nie v mediáne.
- **Čas:** mGA 1,0 → 1,5 s a náhodné 0,7 → 1,2 s na beh (testovacia sada), ILS bez
  zmeny (3,4 s).

## Ako to zopakovať

```
python scripts/make_instances.py                     # aj ťažké ladiace a potvrdzujúce
python scripts/run_referencia.py --instancie data/instances_potvrdenie.json \
    --vystup results/final --subor referencia_potvrdenie.csv
python scripts/porovnanie_v3.py --procesy 6          # ťažké ladiace, pokuty
python scripts/run_experiments.py --metody greedy,nahodne,ils,mga --generator v3 --operatory v3 \
    --penalizacia miera --seedy 0-19 --subor-instancii data/instances_potvrdenie.json \
    --referencia results/final/referencia_potvrdenie.csv --parametre config/parametre_final.json \
    --vystup results/final/v3/potvrdenie_v3
python scripts/porovnaj_v2_v3.py --v2 results/final/v3/potvrdenie_v2/experimenty.csv \
    --v3 results/final/v3/potvrdenie_v3/experimenty.csv --vystup results/final/v3/porovnanie_potvrdenie.md
```
