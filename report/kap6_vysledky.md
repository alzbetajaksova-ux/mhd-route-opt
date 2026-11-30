# 6.2 – 6.5 Výsledky experimentu

<!-- Podklad. Finálny zjednodušený text kapitoly 6 je report/kap6.md (ten ide do dokumentu). -->

<!-- Píše B. Iba fakty a čísla z results/; zhodnotenie, problémy a plán sú v
kap6_zhodnotenie.md (C). 6.2 – 6.5 spolu najviac 1,5 strany. -->

## 6.2 Návrh experimentu

Experiment porovnáva štyri metódy: greedy, náhodné hľadanie, IV-R a GA. Všetky bežia
na tej istej sade 60 inštancií z kapitoly 3: 20 dvojíc štart–cieľ (K, S, D) v troch
časoch odchodu (utorok 7:30 a 13:00, sobota 22:00). Každá metóda má rozpočet 1 000
vyhodnotení. Počíta ich spoločný obal `Rozpocet` vrátane štartovacích kandidátov, takže
porovnanie je férové. Greedy je deterministický, beží raz a použije iba 2 vyhodnotenia.
Náhodné hľadanie, IV-R a GA bežia na každej inštancii 20-krát so seedmi 0 – 19. Spolu
s greedy je to 3 660 behov a približne 3,6 milióna vyhodnotení. Pre každú inštanciu poznáme presné optimum f_opt z algoritmu RAPTOR
(kapitola 6.1) a žiadny prípustný beh nesmie mať f < f_opt.

**Metriky.**

- **Kvalita:** podiel prípustných riešení, odchýlka od optima Δ = (f − f_opt) / f_opt
  v percentách a úspešnosť, teda podiel behov s f − f_opt ≤ 0,01 min.
- **Náklady:** čas behu, poradie vyhodnotenia, ktoré našlo najlepšie riešenie, a
  najlepšie g po 10, 20, 50, 100, 200, 500 a 1 000 vyhodnoteniach (konvergencia).
- **Stabilita:** medián a medzikvartilové rozpätie Δ cez behy a σ f, teda priemer cez
  inštancie zo smerodajnej odchýlky f prípustných behov cez 20 seedov.
- **Správanie metód** (podklad pre rozbor problémov): podiel nedekódovateľných a
  neprípustných kandidátov počas behu, porušenia podľa obmedzení, podiel None
  z operátorov okolia, počet reštartov IV-R, počet generácií GA a počet potomkov
  lepších ako oba rodičia.

Neprípustný beh nemá zmysluplnú odchýlku, preto mu priradíme Δ = ∞. Počíta sa do
mediánu aj IQR, takže metóda, ktorá často skončí neprípustne, má horší medián.

**Štatistické porovnanie.** Pre každú metódu a inštanciu vezmeme medián Δ cez behy.
Dvojice metód porovnávame párovým Wilcoxonovým testom cez inštancie, spolu aj zvlášť
pre K, S a D, na hladine p < 0,05. Pri teste sa Δ = ∞ nahradí hodnotou väčšou ako
každá konečná, čo test zvládne, lebo pracuje s poradím. Inštancie, na ktorých majú
obe metódy rovnaký medián, sa vynechajú.

**Kritériá vhodnosti** sme stanovili vopred. Metóda je vhodná, ak:

1. v skupinách K a S nájde prípustné riešenie aspoň v 95 % behov,
2. medián Δ je najviac 5 %,
3. je štatisticky lepšia ako greedy aj náhodné hľadanie aspoň v skupinách S a D,
4. σ f na dlhých trasách je menšia ako pri náhodnom hľadaní v 2. fáze (19 min).

**Prostredie a reprodukovateľnosť.** Experiment spúšťa jeden príkaz
`python scripts/run_experiments.py --procesy 4`. Behy sú rozdelené po inštanciách do
štyroch procesov. Výsledky sú pri rovnakých seedoch totožné ako pri behu v jednom
procese, líšia sa iba namerané časy. Merali sme na notebooku s procesorom AMD Ryzen 5
7535HS (6 jadier), Python 3.12, pandas 3.1, NumPy 2.5 a SciPy 1.18. Výstupy sú
v `results/`: `experimenty.csv` (riadok za beh), `konvergencia.csv`,
`experimenty_summary.md` a grafy `konvergencia.png` a `odchylka_box.png`.

## 6.3 Kvalita riešení

Inštancia D04-so2200 nemá podľa referencie žiadnu prípustnú trasu (f_opt = ∞). Žiadna
metóda ju nenašla a z výpočtu Δ je vynechaná. Tabuľka 6.1 uvádza výsledky po skupinách,
rozdelenie Δ zobrazuje graf `odchylka_box.png`.

| metóda | prípustné K / S / D | medián Δ K / S / D | úspešnosť K / S / D | úspešnosť spolu |
|---|---|---|---|---|
| greedy | 100 / 100 / 61 % | 0,0 / 1,1 / 57,0 % | 89 / 46 / 17 % | 50 % |
| náhodné | 100 / 100 / 57 % | 0,0 / 49,7 / 99,8 % | 72 / 20 / 3 % | 31 % |
| IV-R | 100 / 100 / 63 % | 0,0 / 1,1 / 33,2 % | 90 / 46 / 17 % | 50 % |
| GA | 100 / 100 / **77 %** | 0,0 / **0,6** / **24,9 %** | **94 / 50 / 29 %** | **57 %** |

*Tabuľka 6.1: Kvalita podľa skupín (greedy 1 beh, ostatné 20 behov na inštanciu).*

- **Greedy je silný baseline.** Optimum nájde na 30 z 59 inštancií s prípustnou trasou, a to už prvým
  vyhodnotením.
- **IV-R v kvalite greedy prakticky neprekoná.** Je lepší iba na 1 inštancii, rozdiel nie
  je významný.
- **GA je najlepšia metóda.** Optimum nájde aspoň raz na 49 inštanciách (IV-R na 35) a
  na 30 inštanciách vo všetkých 20 behoch.

**Wilcoxonov test (medián Δ na inštanciu):**

- **GA vs. IV-R a GA vs. greedy:** na D je GA lepší na 8 inštanciách a horší na žiadnej
  (p = 0,012). Spolu je lepší na 10 a horší na žiadnej (p = 0,005).
- **GA vs. náhodné hľadanie:** GA je lepší na S (14/0, p < 0,001) aj na D (14/0, p < 0,001).
- **Na K a S sa GA, IV-R a greedy významne nelíšia,** na S je to 1/0 alebo 0/0 inštancií
  (p ≥ 0,32).

Kritériá 1, 2 a 4 z kapitoly 6.2 spĺňa GA aj IV-R. Kritérium 3 nesplní ani jedna metóda,
lebo na S nie je významne lepšia ako greedy.

## 6.4 Výpočtové náklady a konvergencia

**Čas behu.** Medián času jedného behu s 1 000 vyhodnoteniami je:

| metóda | medián času behu |
|---|---|
| náhodné hľadanie | 0,27 s |
| GA | 0,38 s |
| IV-R | 0,42 s |
| greedy (2 vyhodnotenia) | 0,007 s |

Celý experiment trval 352 s na 4 procesoch. Referencia RAPTOR potrebuje 0,39 s na
inštanciu (medián), čo je porovnateľné s jedným behom metaheuristiky.

**Kedy metódy nájdu najlepšie riešenie** (medián poradia vyhodnotenia):

- IV-R a GA nájdu na K a S najlepšie riešenie hneď vo vyhodnotení 1, teda je to
  štartovací greedy.
- Na D sa GA zlepšuje až neskôr, medián je 307. vyhodnotenie.
- Náhodné hľadanie potrebuje na S 51 vyhodnotení a na D 378.

**Konvergencia na D** (medián Δ, graf `konvergencia.png`):

| metóda | po 10 | po 100 | po 200 | po 500 | po 1 000 |
|---|---|---|---|---|---|
| IV-R | 40,7 % | 33,2 % | 33,2 % | 33,2 % | 33,2 % |
| GA | 57,0 % | 57,0 % | 39,0 % | 32,0 % | 24,9 % |
| náhodné hľadanie | ∞ | ∞ | ∞ | 128,6 % | 99,8 % |

- IV-R sa ustáli po 20 vyhodnoteniach a ďalší rozpočet už nevyužije.
- GA sa do 100 vyhodnotení nezlepší, potom klesá až do konca rozpočtu.
- Náhodné hľadanie má medián Δ konečný až po 500 vyhodnoteniach.

Za jeden beh GA v priemere:

- prejde 21 generácií,
- vygeneruje 524 nedekódovateľných nových jedincov,
- vytvorí 249 vyhodnotených potomkov, z toho 23 lepších ako oba rodičia.

## 6.5 Stabilita

| metóda | σ f na D | IQR Δ na D |
|---|---|---|
| IV-R | 2,7 min | 18,5 – ∞ % |
| GA | 9,2 min | 0,0 – 58,2 % |
| náhodné hľadanie | 17,0 min | 37,0 – ∞ % |

Na K a S majú GA aj IV-R σ f najviac 3,1 min.

**Prečo má IV-R menší rozptyl.** Väčšinou skončí v tom istom lokálnom optime ako greedy.
Hornú hranicu IQR má ∞, lebo na D býva často neprípustný.

**Kde GA kolíše.** Rozptyl GA je sústredený na niekoľko dlhých trás. Najväčšiu σ f má na
D04-ut1300 (31,5 min) a D03-ut1300 (23,3 min). Na šiestich inštanciách D nájde prípustné
riešenie iba v časti behov (od 20 do 90 %), napríklad D01-so2200 a D05-ut0730 len v 20 %.
IV-R na nich nenájde prípustné riešenie nikdy, alebo len v 5 – 20 % behov.

Všetky metódy kolíšu najviac na trasách D01, D04 a D05. Ich optimum má 1 – 2 prestupy,
rovnako ako ostatné trasy D.
