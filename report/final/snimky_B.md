# Snímky a príprava na obhajobu – osoba B

<!-- Obsah 3 snímok, ktoré B prezentuje; C ich zloží do prezentácie. Pod každou
snímkou sú poznámky na prednes. Čísla z results/ladenie_ils.md a ladenie_mga.md. -->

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

*Prednes:* Rozhodujú časté perturbácie. Pri stagnácii 50 je priemer mediánov Δ 8,5 %,
pri stagnácii 10 je 2,5 – 3,8 %. Z perturbácie pochádza najlepšie riešenie v 20 zo 60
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

**Ako sa počíta rozpočet, keď operátory v2 pýtajú cestovný poriadok?**
Dotaz na cestovný poriadok nie je vyhodnotenie kandidáta (rovnako ako v greedy).
Rozpočet ho preto nemíňa, ale čas behu áno. Preto uvádzame aj čas.
