# 6.6 – 6.8 Zhodnotenie, problémy a plán

<!-- Podklad. Finálny zjednodušený text kapitoly 6 je report/kap6.md (ten ide do dokumentu). -->

<!-- Píše C. Čísla sú z results/experimenty_summary.md, results/experimenty.csv
(stĺpec info) a results/referencia_summary.md. -->

## 6.6 Zhodnotenie vhodnosti metód

| kritérium (stanovené vopred) | IV-R | GA |
|---|---|---|
| 1. K a S: prípustné riešenie v ≥ 95 % behov | splnené (K 100 %, S 100 %) | splnené (K 100 %, S 100 %) |
| 2. medián Δ ≤ 5 % | splnené (0,0 %) | splnené (0,0 %) |
| 3. štatisticky lepšia ako greedy aj náhodné hľadanie v S a D | **nesplnené**: oproti greedy sa medián líši na 0 z 24 inštancií S a na 1 zo 17 inštancií D (p = 0,32) | **nesplnené**: oproti greedy D áno (lepšia na 8, horšia na 0 inštancií, p = 0,012), S nie (1 / 0, p = 0,32) |
| 4. σ f na D < 19 min | splnené (2,7 min) | splnené (9,2 min) |

Obe metódy sú v skupinách S a D významne lepšie ako náhodné hľadanie (p ≤ 0,0093).
Kritérium 3 však zlyháva na porovnaní s greedy. Medián Δ = 0,0 % cez všetky inštancie
je zavádzajúci: greedy je podľa referencie optimálny v 30 z 59 inštancií s prípustnou
trasou (`results/referencia_summary.md`), takže polovica inštancií je pre všetky metódy
ľahká. Rozdiely sa ukážu až na dlhých trasách. Tam má medián Δ greedy 57,0 %, IV-R
33,2 % a GA 24,9 %. Prípustné riešenie nájde greedy v 61 %, IV-R v 63 % a GA v 77 %
behov.

**GA je pre úlohu vhodný na dlhých trasách.** Nájde viac prípustných riešení a je
bližšie k optimu ako ostatné metódy. Na krátkych a stredných trasách však oproti
greedy nepridá nič podstatné.

**IV-R v súčasnej podobe nie je vhodné.** V 96 % behov pochádza najlepšie riešenie
z prvého behu, ktorý štartuje z greedy. Lokálne hľadanie sa teda z greedy riešenia
takmer nepohne. Nie je to tým, že by sa nedalo zlepšiť: v skupine S je greedy
optimálny iba v 11 z 24 inštancií a IQR jeho Δ siaha po 22,1 %.

## 6.7 Problémy, vylepšenia a plán

| problém | dôkaz (results/) | vylepšenie | overenie vo 4. fáze |
|---|---|---|---|
| IV-R uviazne v štarte z greedy | najlepšie riešenie z 1. behu v 96 % behov; medián Δ IV-R = greedy na 58 z 59 inštancií | perturbácia namiesto reštartu: z najlepšieho riešenia 2 – 3 náhodné operátory naraz (iterované lokálne hľadanie) | Wilcoxon IV-R vs. greedy v S a D |
| susedia IV-R porušujú O1 | 73,4 % kandidátov IV-R je neprípustných, všetky s O1; neprípustné behy IV-R v D (bez D04-so2200, ktorá prípustnú trasu nemá): 77× O1, 35× O6 | `zmen_vystup` a `zmen_nastup` vyberať iba do d_max (nie „prednostne“); nový operátor, ktorý z výstupu dokončí trasu greedy krokom | podiel O1 medzi kandidátmi IV-R |
| nedekódovateľní kandidáti z generátora | náhodné hľadanie 66,9 % nedekódovateľných (O3); IV-R 20,5 nedekódovateľných štartov na beh; GA 523,5 nedekódovateľných nových jedincov na beh | generátor, ktorý pri stavbe úseku overí `najblizsi_odchod` v časovom okne a končí skôr (kratšie trasy) | podiel nedekódovateľných, minutý rozpočet |
| trasa iba pešo nemá susedov | IV-R v K: 63,5 reštartov a 58,0 prázdnych okolí na beh | operátor „pridaj prvý úsek“ pre kandidáta bez úsekov | počet prázdnych okolí |
| operátory často vracajú None | IV-R 45,0 % (`odober_prestup` 90,7 %, `pridaj_prestup` 61,0 %, `vymen_linku` 57,4 %), GA 58,5 % | adaptívne pravdepodobnosti operátorov podľa úspešnosti | podiel None, zlepšujúce kroky |
| GA predčasne konverguje | 310,2 nahradených duplicít na beh; najlepšie riešenie v priemere v 2,8. generácii z 21,2; lepších potomkov ako oba rodičia 23,2 z 249 vyhodnotených (9 %); kríženie nájde bod iba v 40,4 % | lokálne vylepšenie potomkov (memetický GA), imigranti z nového generátora namiesto duplicít | potomkovia lepší ako rodičia, Δ v D |
| dlhé trasy ďaleko od optima | D: medián Δ GA 24,9 %, úspešnosť GA 29 %; v 4 zo 17 inštancií D nenašla optimum žiadna metóda v žiadnom behu; optimum má v 14 zo 17 inštancií D 1 prestup, kým 107 z 277 prípustných riešení GA v D má 2 – 3 prestupy | cielený operátor „vymeň dvojicu úsekov za jeden prestup“ medzi okolím štartu a cieľa | úspešnosť v D |
| náklady | IV-R 0,42 s a GA 0,38 s na beh (medián), presná referencia 0,39 s na inštanciu | – (náklady sú nízke; pozri 6.8) | čas behu po úpravách |

Do plánu 4. fázy patria aj body presunuté z 3. fázy:

- citlivosť výsledkov na α ∈ {0, 3, 5, 10} min, sľúbená v analýze,
- ladenie parametrov (vzorka a stagnácia IV-R, populácia a p_m GA),
- úprava generátora kandidátov (riadok 3 tabuľky),
- grafické rozhranie s mapou.

Každé vylepšenie overíme tým istým experimentom (60 inštancií, 20 behov, rozpočet 1 000)
a porovnáme s výsledkami tejto fázy.

## 6.8 Rozhodnutie o metódach

<!-- Návrh C – odsúhlasí celý tím. -->

- **GA ponecháme a upravíme.** Splnil 3 zo 4 kritérií a na dlhých trasách je
  významne lepší ako greedy aj náhodné hľadanie. Úpravy: lokálne vylepšenie potomkov a
  dekódovateľný generátor (riadky 3 a 6 tabuľky v 6.7).
- **IV-R upravíme.** Nesplnilo kritérium 3: prakticky vždy vráti riešenie greedy.
  Príčina je v štarte a okolí, nie v rozpočte. Preto nahradíme reštart z náhodného
  kandidáta perturbáciou najlepšieho riešenia a doplníme operátory (riadky 1 – 4 v 6.7).
  Ak ani potom nebude vo 4. fáze významne lepšie ako greedy v S a D, nahradíme ho
  metódou, ktorá prijíma aj horšie kroky (simulované žíhanie s tými istými operátormi).
- **Poznámka k úlohe.** Presné optimum pri jednom kritériu (čas + α · prestupy) vypočíta
  RAPTOR za 0,39 s, teda za podobný čas ako jeden beh metaheuristiky. Metaheuristiky preto
  slúžia hlavne na štúdium metód v rámci zadania. Referenciu ďalej používame ako meradlo
  kvality.
