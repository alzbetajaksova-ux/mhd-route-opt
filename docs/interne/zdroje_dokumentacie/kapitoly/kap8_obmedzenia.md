# 8 Obmedzenia záverov

<!-- Píše A. -->

Výsledky platia za týchto podmienok:

- **Statický cestovný poriadok.** Počítame s cestovným poriadkom tak, ako je
  zverejnený. Meškania, výluky ani obsadenosť vozidiel nepoznáme. Skutočná cesta môže
  trvať dlhšie, najmä pri krátkych prestupoch.
- **Odhad chôdze.** Pešiu vzdialenosť počítame ako vzdušnú čiaru krát 1,3 a rýchlosť
  1,3 m/s. Skutočná trasa po uliciach (rieka, diaľnica, schody) môže byť dlhšia aj
  kratšia. Limity 800 m a 400 m sa porovnávajú s týmto odhadom.
- **Nepredbiehanie spojov.** Presná referencia predpokladá, že spoj tej istej linky
  nepredbehne skorší spoj. Ak by to neplatilo, referencia by mohla byť o niečo horšia
  ako skutočné optimum. Kontrolujeme to tak, že žiadna metóda nesmie nájsť f menšie ako
  f_opt. V 3. fáze to platilo vo všetkých 3 660 behoch a kontrola beží aj vo finálnom
  experimente, kde platilo vo všetkých 18 240 behoch (`results/final/`).
- **Jedno mesto a 60 inštancií.** Všetky inštancie sú z Bratislavy, v dvoch dňoch a
  troch časoch odchodu. Na iné mesto s inou hustotou siete sa závery nemusia preniesť.
  Pri 60 inštanciách (18 – 24 v skupine) štatistické testy odhalia iba výraznejšie
  rozdiely.
- **Jedno kritérium.** Optimalizujeme jedno číslo: čas cesty plus penalizácia α za
  prestup. Cestujúci môže chcieť aj menej chôdze alebo istotu prestupu. Výsledok závisí
  od α, preto uvádzame aj citlivosť na α ∈ {0, 3, 5, 10} min.
- **Rozpočet vo vyhodnoteniach.** Metódy porovnávame pri rovnakom počte vyhodnotení
  (1 000), nie pri rovnakom čase. Operátory v2 a generátor v2 overujú spoje v cestovnom
  poriadku bez vyhodnotenia, takže jedno vyhodnotenie je pri nich drahšie. Preto
  uvádzame aj čas behu.
- **Presné optimum je dostupné.** Pre túto úlohu s jedným kritériom vieme presné
  optimum vypočítať (RAPTOR). Vďaka tomu vieme kvalitu metód odmerať presne. Pri
  viacerých kritériách alebo pri neistých časoch by taký presný výpočet bol oveľa
  ťažší a tam majú metaheuristiky väčší význam.

- **Generátor v3 sme navrhovali podľa známych zlyhaní.** Navrhli sme ho po tom, čo sme
  videli, kde zlyháva testovacia sada. Preto ju berieme iba ako diagnostiku a čestné
  čísla sú z ťažkých ladiacich a z potvrdzujúcej sady (kap. 5 a 6.6).
- **Doplnková analýza vznikla po výsledkoch.** Porovnanie úspešnosti na inštanciu a
  spojenie dvoch sád sme pridali až po zistení, že kritérium 3 nevyšlo. Berieme ho ako
  vysvetlenie, nie ako dôkaz.
- **Dosiahnuteľnosť nepozná časy.** Generátor v3 zná iba to, ktoré linky kam idú. Trasa
  preto môže byť aj tak neprípustná, ak spoj v čase neexistuje.
