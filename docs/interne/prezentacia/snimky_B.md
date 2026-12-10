# Snímky a príprava na obhajobu – osoba B

<!-- Obsah 3 snímok, ktoré B prezentuje; C ich zloží do prezentácie. Pod každou
snímkou sú poznámky na prednes. Čísla z results/final/ladenie/ladenie_ils.md a ladenie_mga.md. -->

## Snímka 1 – ILS (iterované lokálne hľadanie)

- IV-R z 3. fázy: v 96 % behov skončilo pri riešení greedy (reštart z náhodného
  kandidáta).
- ILS mení najlepšie doteraz nájdené riešenie. Krok „rozbi a dostavaj“ odoberie posledné
  1 – 3 úseky a koniec trasy dostavia generátorom v2.
- Štart z greedy a 20 kandidátov generátora. Greedy často vráti trasu iba pešo
  (D01L-so2200: 149 min pri optime 62 min).
- Ladenie (96 kombinácií): vzorka 15, perturbácia po 10 vyhodnoteniach bez
  zlepšenia, prijatie `lepsi`.
- Rozhodnutie ILS vs. žíhanie: ILS je lepší ako greedy, preto ostáva ILS. Žíhanie
  má rovnaký výsledok.

| na S a D (8 ladiacich inštancií) | lepšia / horšia | priemer mediánov Δ |
|---|---|---|
| ILS vs. greedy | 6 / 0 | 3,80 vs. 48,71 % |
| ILS vs. náhodné hľadanie v2 | 0 / 1 | 3,80 vs. 2,98 % |

*Prednes:* Rozhodujú časté perturbácie. Priemer mediánov Δ cez kombinácie je pri
stagnácii 10 4,1 %, pri stagnácii 50 5,6 %. Z perturbácie pochádza najlepšie riešenie v 20 zo 60
behov. Proti náhodnému hľadaniu s novým generátorom ILS na ladiacich inštanciách
nevyhral. Lepšie je to vidieť z finálneho experimentu.

## Snímka 2 – Memetický GA

- GA z 3. fázy: najlepšie riešenie v 2,8. generácii z 21, 524 vyhodnotení na
  nedekódovateľných jedincov, iba 9 % potomkov lepších ako rodičia.
- mGA: populácia z generátora v2 (0 nedekódovateľných), mutácia „rozbi a dostavaj“.
- Memetická časť: najlepší potomok generácie dostane 10 krokov lokálneho vylepšenia,
  ktoré ho zlepšia v 72 % prípadov.
- Po 5 generáciách bez zlepšenia sa nahradí najhoršia polovica populácie.
- Ladenie (24 kombinácií, 12 ladiacich inštancií × 5 seedov): populácia 20, vylepšuje
  sa iba najlepší potomok, p_mutácie 0,5. Medián Δ 0 % vo všetkých skupinách,
  úspešnosť 95 %.

| na S a D (8 ladiacich inštancií) | lepšia / horšia | priemer mediánov Δ |
|---|---|---|
| mGA vs. greedy | 6 / 0 | 0,00 vs. 48,71 % |
| mGA vs. náhodné hľadanie v2 | 2 / 0 | 0,00 vs. 2,98 % |

*Prednes:* Rozpočet sa už nemíňa na neplatných jedincov. Kríženie a mutácia samé
zriedka vytvoria lepšieho potomka, zlepšenie robí hlavne lokálne vylepšenie najlepšieho
potomka. Najlepšie riešenie pochádza z lokálneho vylepšenia v 18 zo 60 behov.

## Snímka 3 – Férové porovnanie

- Rovnaký rozpočet 1 000 vyhodnotení pre všetky metódy, počíta ho spoločný `Rozpocet`.
- Parametre sa ladia iba na 12 ladiacich inštanciách, test beží na 60 iných.
- RAPTOR (presné optimum) slúži iba na meranie Δ, metódy ho nevidia.
- Kritériá vhodnosti sme stanovili pred experimentom, nové kritérium je ≥ 95 %
  prípustných behov na D.
- Okrem vyhodnotení uvádzame aj čas, pretože operátory v2 overujú spoje v cestovnom
  poriadku.

*Prednes:* Keby sme ladili na testovacích inštanciách, metódy by sme prispôsobili
testu. Náhodné hľadanie dostalo nový generátor, takže porovnávame so silnou baseline.

---

## Otázky na obhajobe – odpovede B

**Prečo ILS a nie IV-R?**
IV-R po stagnácii začínalo z náhodného kandidáta, ktorý bol takmer vždy horší ako
greedy, takže v 96 % behov skončilo pri greedy. ILS mení najlepšie doteraz nájdené
riešenie. Ostáva v dobrej oblasti a z lokálneho optima sa dostane.

**Prečo ILS začína aj z generátora, keď greedy vráti prípustnú trasu?**
Greedy často vráti trasu iba pešo (D01L-so2200: 149 min pri optime 62 min). Každá
trasa s jedným úsekom v jej okolí porušuje O1, takže lokálne hľadanie z nej neodíde.

**Prečo memetický GA nemíňa rozpočet na kópie?**
Dekóder je deterministický. Nezmenená kópia rodiča prevezme jeho hodnotenie bez
vyhodnotenia a duplicitu nahradí nový jedinec.

**Ako presne funguje perturbácia a kritérium prijatia v ILS?**
Po 10 vyhodnoteniach bez zlepšenia v aktuálnom behu vezmeme najlepšie doteraz nájdené
riešenie. Odoberieme z neho posledných r úsekov (r náhodne z 1 – 3) a koniec trasy
dostaviame ako generátor v2: iba úseky, ktoré dekóder vie prejsť, smerom k cieľu.
Začiatok trasy ostane, takže hľadanie ostáva v dobrej oblasti, ale z lokálneho optima
sa dostane. Kritérium `lepsi` prijme najlepšieho suseda zo vzorky, ak nie je horší.
Rovnako dobrého prijme kvôli plošinám, napríklad keď iná linka dá rovnaký čas.
Kritérium `metropolis` prijme aj horšieho suseda s pravdepodobnosťou exp(−Δg / T).
Pri ladení dali obe kritériá rovnaký výsledok, preto ostalo jednoduchšie `lepsi`.

**Prečo perturbácia namiesto náhodného reštartu?**
Náhodný kandidát býva oveľa horší ako riešenie greedy a lokálne hľadanie z neho
v zostávajúcom rozpočte greedy zriedka prekoná. Preto IV-R v 96 % behov skončilo pri
greedy. Perturbácia začína z najlepšieho riešenia a mení iba jeho časť, takže nový beh
lokálneho hľadania začína blízko dobrého riešenia. Z perturbácie pochádza najlepšie
riešenie ILS v 20 zo 60 behov ladenia.

**Ako funguje kríženie a oprava v memetickom GA?**
Kríženie v prestupnom bode hľadá dvojicu (i, j), kde výstup úseku i prvého rodiča je
do vzdialenosti prestupu (d_prestup) od nástupu úseku j druhého rodiča. Potomok je
začiatok prvého rodiča po úsek i a koniec druhého rodiča od úseku j, teda zmysluplná
trasa s prestupom. Ak má potomok viac ako 4 úseky, oprava odoberá prestupy operátorom
`odober_prestup`, kým ich nie je najviac 4. Ak to nejde, potomok ostane kópiou rodiča 1.
Pri operátoroch v2 sa ešte bez vyhodnotenia overí, či je potomok dekódovateľný. Ak nie
je, zahodí sa. Prestupný bod sa často nenájde (na ladiacich inštanciách v 31 % krížení
áno, v 69 % nie). Preto sa vo väčšine generácie potomok mení hlavne mutáciou.

**Prečo sa lokálne vylepšenie ráta do rozpočtu?**
Každý krok lokálneho vylepšenia je vyhodnotenie kandidáta dekóderom, rovnako ako
vyhodnotenie potomka. Keby sa nerátalo, mGA by dostal viac vyhodnotení ako ostatné
metódy a porovnanie by nebolo férové (kap. 5). Pri víťazných parametroch ide na
lokálne vylepšenie asi 377 z 1 000 vyhodnotení. Najlepší potomok generácie ho dostane
v 10 krokoch a v 72 % spustení sa zlepší.

**Prečo ste ladili na samostatných inštanciách?**
Keby sme parametre vyberali podľa výsledkov na testovacích inštanciách, metódy by boli
prispôsobené testu a ich výsledok by bol príliš optimistický, podobne ako pri
pretrénovaní. 12 ladiacich inštancií (4 K, 4 S, 4 D) má iný seed a nemá spoločnú
zastávku štartu ani cieľa s testovacími.

**Ako vyzerali výsledky ladenia?**
- **ILS (96 kombinácií):** najviac rozhoduje stagnácia. Priemer mediánov Δ cez
  kombinácie je pri stagnácii 10 4,1 %, pri 50 5,6 %. Pri vzorke 5 – 25 je to
  4,4 – 4,8 % a pri sile 2 – 4 je to 4,4 – 4,9 %.
- **mGA (24 kombinácií):** kombinácie sa líšia málo, medián Δ je 0 % vo všetkých
  skupinách. Vyhralo vylepšovanie iba najlepšieho potomka.
- **Oproti greedy na S a D:** obe metódy sú lepšie na 6 z 8 inštancií.
- **Oproti náhodnému hľadaniu v2:** mGA je lepší na 2 inštanciách a horší na žiadnej,
  ILS je horší na 1. Všetky kombinácie oboch metód boli prípustné na všetkých
  behoch D.

**Ako sa počíta rozpočet, keď operátory v2 pýtajú cestovný poriadok?**
Dotaz na cestovný poriadok nie je vyhodnotenie kandidáta (rovnako ako v greedy).
Rozpočet ho preto nemíňa, ale čas behu áno. Preto uvádzame aj čas.
