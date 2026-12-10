# Čo sa zmenilo od odovzdávky 3

<!-- Finálny report (cieľ najviac 2 strany): iba zmeny od odovzdávky 3 a celkové výsledky.
Podľa pokynu z Teams. Podrobnosti sú v Zadanie2_Finalna_odovzdavka.pdf. Čísla sú
z results/final/. Zloží ho `python scripts/zloz_report.py --final`. -->

Odovzdávka 3 mala hodnotenie C. Všetky tri poznámky cvičiaceho mierili na jedno: metódy
na dlhých trasách často nenájdu prípustnú trasu a my sme to len opísali. Vo 4. fáze sme
príčiny opravili a zmerali.

Tab: Poznámky k odovzdávke 3, naše zmeny a ich výsledok

| poznámka | čo sme zmenili | výsledok |
|---|---|---|
| „Prečo testujete na inštancii bez riešenia?“ (D04 v sobotu o 22:00) | Generátor inštancií prijme inštanciu iba vtedy, keď ju presný algoritmus RAPTOR vie vyriešiť. D04 nahradila D07, ostatných 59 inštancií je rovnakých. Pôvodná ostala iba v teste. | všetkých 60 testovacích inštancií je riešiteľných |
| „Prípustné [%] – prečo?“ (na dlhých trasách 57 – 77 %) | IV-R a GA nahradili ILS (zlepšuje najlepšie riešenie a po uviaznutí ho trochu pokazí) a memetický GA (GA s krátkym zlepšením potomkov). Navyše generátor v3 nepustí trasu, z ktorej sa už nedá dostať k cieľu. | prípustné behy na dlhých trasách 100 % (ILS aj mGA, nové inštancie) |
| „Asi nevhodná implementácia“ (45 – 59 % volaní operátorov bez výsledku, veľa nedekódovateľných kandidátov) | Operátory a generátor tvoria iba trasy, ktoré dekóder vie dekódovať (spoj v časovom okne, nástup do 800 m). | volania bez výsledku 75 → 35 %, nedekódovateľní susedia 11 → 0 %, dekódovateľní kandidáti generátora 33 → 100 % |

Pokuta podľa miery porušenia (g = f + λ · V + μ · M) a jej normalizovaná verzia
nepomohli: ablácia ukázala, že zlepšenie priniesli operátory a generátor. Presný
algoritmus RAPTOR v metódach nepoužívame, slúži iba na meranie odchýlky od optima.

# Celkové výsledky

Porovnanie je na **60 nových inštanciách** (iný seed ako testovacia sada, pri návrhu
sme ich nepoznali, všetky riešiteľné), 20 behov na metódu a inštanciu (greedy 1 beh),
všetky metódy majú rovnaké inštancie a rozpočet 1 000 vyhodnotení. Parametre sa ladili
na samostatných 12 inštanciách. Operátory a generátor overujú spoje dotazmi na cestovný
poriadok, nie vyhodnotením, preto uvádzame aj čas behu. Výsledky na pôvodných 60
testovacích inštanciách (18 240 behov) sú v zip súbore, `results/final/`.

Tab: Výsledky na nových inštanciách; K / S / D = krátke, stredné, dlhé trasy; v2 = bez
orezávania trás, v3 = s orezávaním trás podľa dosiahnuteľnosti cieľa

| metóda | prípustné na D [%] | úspešnosť K / S / D [%] | medián Δ na D [%] | σ f na D [min] | čas behu [s] |
|---|---|---|---|---|---|
| greedy | 89 | 72 / 54 / 22 | 60,5 | – | 0,01 |
| IV-R (3. fáza) | 89 | 73 / 65 / 22 | 52,7 | 1,7 | 0,46 |
| GA (3. fáza) | 90 | 74 / 68 / 29 | 21,7 | 13,0 | 0,44 |
| náhodné (v2) | 96 | 82 / 71 / 49 | 0,9 | 2,8 | 0,48 |
| ILS (v2) | 92 | 86 / 80 / 61 | 0,0 | 5,3 | 2,82 |
| mGA (v2) | 99 | 88 / 82 / 75 | 0,0 | 1,8 | 0,79 |
| náhodné (v3) | 100 | 80 / 69 / 63 | 0,0 | 1,4 | 1,00 |
| ILS (v3) | **100** | 89 / 83 / 77 | 0,0 | 3,0 | 2,75 |
| mGA (v3) | **100** | 88 / 82 / **85** | 0,0 | **1,0** | 1,23 |

Δ je odchýlka od optima v %, úspešnosť je podiel behov, ktoré optimum našli.

- **Posun oproti 3. fáze.** Na dlhých trasách vzrástli prípustné behy z 89 % (IV-R) a
  90 % (GA) na 100 % (ILS, mGA) a úspešnosť z 22 % a 29 % na 77 % a 85 %. Medián Δ
  klesol z 52,7 % a 21,7 % na 0 %. ILS aj mGA sú významne lepšie ako greedy na stredných
  aj dlhých trasách (Wilcoxonov test s Holmovou korekciou, p ≤ 0,03).
- **Silná baseline.** Náhodné hľadanie s tým istým generátorom v3 dosiahlo 100 %
  prípustných behov aj na D. Preto kritérium „významne lepšie ako náhodné hľadanie na
  S a D“ nevychádza (p 0,054 – 0,086); cez všetkých 60 inštancií je významné (p = 0,003).
  Veľká časť zlepšenia je teda zásluha generátora, nie algoritmu. Metaheuristiky pridávajú
  istotu: mGA nájde na D optimum v 85 % behov, náhodné hľadanie v 63 %.
- **Najlepšia je mGA:** najvyššia úspešnosť na D, najmenší rozptyl a 1,2 s na beh. ILS
  je pomalší (2,8 s) a na testovacej sade zlyháva na jednej inštancii (D01 v sobotu o 22:00).
- **Kritériá vhodnosti** (stanovené vopred): ILS aj mGA spĺňajú 4 z 5. Kritérium 5
  (aspoň 95 % prípustných behov na D) je nové a obe ho splnili. IV-R a GA z 3. fázy
  splnili 3 z 5. Kritérium 3 ostáva nesplnené.

**Obmedzenia záverov.** Pracujeme so statickým cestovným poriadkom bez meškaní, chôdzu
odhadujeme ako vzdušnú čiaru krát 1,3 a inštancie sú len z Bratislavy. Generátor v3 sme
navrhli po tom, čo sme videli zlyhania na testovacej sade, preto sú čestné čísla z nových
inštancií. Doplnkové porovnanie úspešností (podrobne v dokumentácii) vzniklo až po
výsledkoch. Optimalizujeme jedno kritérium a rozpočet počítame vo vyhodnoteniach, nie
v čase.

# Spätná väzba a rozdelenie práce

**Spätná väzba.** K odovzdávke 1: spresnili sme, že prestup tvorí chôdza a časová rezerva
(d_tr a τ), zvýšili λ zo 60 na 200 min a do V(x) rátame iba O1, O5 a O6. K odovzdávke 3:
tri poznámky sú v tabuľke vyššie.

Tab: Rozdelenie práce vo 4. fáze (skoršie fázy sú v dokumentácii)

| člen | práca |
|---|---|
| A – Alžbeta Jakšová | riešiteľné a ladiace inštancie, pokuta podľa miery porušenia, operátory a generátor v2 a v3, štatistika operátorov, referencia pre nové sady, README, spätná väzba, obmedzenia |
| B – Adam Paľo | ILS a memetický GA s testami, ladenie parametrov, rozhodnutie ILS alebo žíhanie, návrh experimentu |
| C – Martin Nový | finálny experiment (hlavné porovnanie, ablácia, citlivosť na rozpočet a α), štatistika, výsledky, diskusia, zloženie správy |

Kód, inštancie, výsledky a úplná dokumentácia (23 strán, vrátane všetkých kapitol
1 – 10, návodu na spustenie a slovníčka pojmov) sú v priloženom zip súbore.
