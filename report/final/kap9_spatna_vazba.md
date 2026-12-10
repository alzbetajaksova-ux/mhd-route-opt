# 9 Zapracovanie spätnej väzby

<!-- Píše A. Stĺpec „výsledok“ pri odovzdávke 3 doplní C z finálneho experimentu
(results/final/summary.md); miesta sú označené [C: …]. -->

Tab. X: Pripomienky z odovzdávok 1 a 3 a ich zapracovanie

| odovzdávka | pripomienka | čo sme zmenili | kde v správe | výsledok |
|---|---|---|---|---|
| 1 | d_tr a τ opisujú to isté? | Spresnili sme, že ide o dve časti jedného prestupu: pešiu časť (najviac d_tr = 400 m) a časovú rezervu τ = 1 min. Na tej istej zastávke sa ráta iba τ. Vzdialenosti sa porovnávajú so vzdialenosťou po uliciach (vzdušná × 1,3). | kap. 1.1, Tab. 1 | jednoznačná definícia, overená testami dekódera |
| 1 | λ = 60 min je príliš malé | λ sme zvýšili na 200 min. Najhoršia prípustná trasa má f ≤ H + α · K_max = 195 min, takže prípustný kandidát je vždy lepší ako neprípustný. | kap. 1.3 | prípustný kandidát vždy vyhrá |
| 1 | ktoré obmedzenia patria do V(x)? | Do V(x) rátame iba O1, O5 a O6. O2 zaručuje konštrukcia kandidáta, O3 a O4 dekóder; kandidát bez spoja je nedekódovateľný a má g = ∞. | kap. 1.3 | – |
| 3 | „Potom prečo na nej testujete?“ (inštancia D04 v sobotu o 22:00 nemá prípustnú trasu) | Generátor inštancií prijme inštanciu iba vtedy, keď presná referencia nájde prípustnú trasu. D04-so2200 nahradila D07-so2200, ostatných 59 inštancií je rovnakých. Pôvodnú inštanciu používame iba v teste, že metódy ohlásia neprípustný výsledok a nespadnú. | kap. 3, 4.3 | všetkých 60 testovacích inštancií má konečné f_opt |
| 3 | „Prípustné [%] – prečo?“ (na dlhých trasách 57 – 77 % prípustných behov) | Pokuta podľa miery porušenia (μ · M): trasa bližšie k cieľu má menšiu pokutu, takže hľadanie vie, kam ísť. V 3. fáze bolo porušené O1 v 60 zo 63 neprípustných behov GA a v 77 zo 112 behov IV-R na dlhých trasách. Nový štart nie je iba greedy a operátor oprav_o1 posúva koniec trasy k cieľu. | kap. 1.3, 4.1 – 4.3 | prípustné behy na D: ILS 93,1 %, mGA 96,1 % (3. fáza: IV-R 63 %, GA 77 %). Podľa ablácie zlepšenie prinieslo hlavne prepnutie operátorov a generátora na v2, pokuta podľa miery sa od pokuty podľa počtu významne nelíši (kap. 6.3). Zvyšné zlyhania na D01-so2200 sme opravili generátorom v3: na nových inštanciách 100 % prípustných behov pri ILS aj mGA, cieľ ≥ 95 % splnený (kap. 6.6) |
| 3 | „Asi nevhodná implementácia potom“ (45 – 59 % volaní operátorov bez výsledku, 524 nedekódovateľných jedincov GA na beh, 73 % susedov IV-R s O1) | Operátory v2 a generátor v2 tvoria iba dekódovateľné úseky. Na rovnakej vzorke klesli volania bez výsledku zo 75 % na 35 % a nedekódovateľní susedia z 11 % na 0 %. Generátor vytvára 100 % dekódovateľných kandidátov (predtým 33 %). Prínos každej opravy meria ablačná štúdia. | kap. 4.3, 6 (ablácia) | ablácia na 42 inštanciách S a D: verzia v2 + miera je lepšia ako verzie s v1 na 23 – 25 inštanciách a horšia na žiadnej (p_Holm ≤ 5,5 · 10⁻⁵); prípustné behy na D 71 – 80 % → 94 – 98 %, nedekódovateľní kandidáti 32 – 34 % → 0 % (kap. 6.3) |
| 3 | (vlastná) veta „metaheuristiky v praxi nie sú nutné“ spochybňovala celú prácu | RAPTOR predstavujeme ako presnú referenciu, vďaka ktorej vieme kvalitu metód odmerať presne. | kap. 4.3, 7, 8 | – |
