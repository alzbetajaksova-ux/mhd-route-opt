# 6.2 – 6.5 Výsledky experimentu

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

<!-- B: doplní po plnom behu s results/referencia.csv – tabuľka metóda × skupina
(% prípustných, medián Δ, úspešnosť), Wilcoxon, boxplot odchylka_box.png. -->

## 6.4 Výpočtové náklady a konvergencia

<!-- B: čas behu, vyhodnotenie s najlepším riešením, graf konvergencia.png, čas referencie (od C). -->

## 6.5 Stabilita

<!-- B: IQR Δ a σ f cez behy, kde metódy kolíšu najviac. -->
