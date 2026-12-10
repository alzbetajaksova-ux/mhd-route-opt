# Príloha: návod na spustenie a získanie inštancií

<!-- Píše A; C doplní príkaz celého finálneho experimentu. Rovnaký postup je v
README.md v časti „Postup od čistého klonu“. -->

Všetky príkazy sa spúšťajú z koreňa rozbaleného repozitára. Pri rovnakom seede dajú
vždy rovnaké výsledky, líšia sa iba namerané časy.

1. **Inštalácia.** Python 3.11 alebo novší:

   ```
   python -m venv .venv
   .venv\Scripts\activate            (Linux/macOS: source .venv/bin/activate)
   pip install -r requirements.txt
   ```

2. **Cestovný poriadok.** Je v repozitári v `data/gtfs/`: GTFS Dopravného podniku
   Bratislava z otvorených dát mesta [2], feed zo 6. 11. 2026, platný od 16. 11. 2026.
   Netreba ho sťahovať. Novšia verzia by dala iné čísla. Kontrola:
   `python scripts/check_model.py` vypíše 90 liniek, 1 375 zastávok a 35 932 spojov.

3. **Inštancie.** `python scripts/make_instances.py` vytvorí 60 testovacích inštancií
   (seed 42), 12 ladiacich (seed 4242), neriešiteľnú D04-so2200, 12 ťažkých ladiacich
   (seed 777) a 60 potvrdzujúcich (seed 2027). Inštanciu prijme iba
   vtedy, keď presná referencia nájde prípustnú trasu. Súbory sú v `data/` a príkaz ich
   vytvorí rovnaké.

4. **Presné optimá.** `python scripts/run_referencia.py --vystup results/final`
   (testovacie inštancie). Pre ladiace inštancie a iné α pozri README.

5. **Testy.** `pytest` – testy modelu, operátorov, generátora, referencie a metód.

6. **Operátory pred / po.** `python scripts/statistika_operatorov.py` vytvorí
   `results/final/operatory.md`.

7. **Finálny experiment.** `python scripts/run_final.py --procesy 6` spustí hlavné
   porovnanie, abláciu a citlivosť na rozpočet a α (asi 1 – 1,5 h) a vytvorí
   `results/final/summary.md` a grafy. `python scripts/run_final.py --iba-suhrn` prepočíta
   iba súhrn a grafy z hotových CSV.

8. **Dodatočné vylepšenie (generátor v3).** Referencia pre nové sady, porovnanie pokút na
   ťažkých ladiacich inštanciách, beh v2 a v3 na potvrdzujúcej sade a ich porovnanie:

   ```
   python scripts/run_referencia.py --instancie data/instances_ladenie_tazke.json --vystup results/final --subor referencia_ladenie_tazke.csv
   python scripts/run_referencia.py --instancie data/instances_potvrdenie.json --vystup results/final --subor referencia_potvrdenie.csv
   python scripts/porovnanie_v3.py --procesy 6
   python scripts/run_experiments.py --metody greedy,nahodne,ils,mga --generator v3 --operatory v3 --penalizacia miera --seedy 0-19 --subor-instancii data/instances_potvrdenie.json --referencia results/final/referencia_potvrdenie.csv --parametre config/parametre_final.json --procesy 6 --vystup results/final/v3/potvrdenie_v3
   python scripts/porovnaj_v2_v3.py --v2 results/final/v3/potvrdenie_v2/experimenty.csv --v3 results/final/v3/potvrdenie_v3/experimenty.csv --doplnok-v3 results/final/v3/hlavne/experimenty.csv --vystup results/final/v3/porovnanie_potvrdenie.md
   ```

**Vysvetlenie pojmov**

- **Trasa a prípustnosť.** Trasa je zostava jázd a prestupov. Je *prípustná*, ak dodržuje
  limity: chôdza najviac 800 m, prestup najviac 400 m a 3 prestupy, príchod do 3 hodín.
- **f a g.** f je čas cesty plus 5 minút za každý prestup. g je f plus pokuta za porušenie
  limitov. Čím menšie, tým lepšie.
- **Δ (odchýlka od optima).** O koľko percent je nájdená trasa dlhšia ako najlepšia možná
  (podľa f). 0 % znamená, že metóda našla optimum.
- **Úspešnosť.** Podiel behov, ktoré našli optimum.
- **Greedy.** Jednoduchá metóda: vždy vyberie najlepší nasledujúci úsek a nevracia sa.
- **Náhodné hľadanie.** Vytvorí veľa náhodných trás a vyberie najlepšiu.
- **ILS.** Zlepšuje jednu trasu malými zmenami; keď uviazne, trochu ju pokazí a skúša
  ďalej.
- **mGA (memetický genetický algoritmus).** Udržuje skupinu trás, kríži ich a krátko
  zlepšuje potomkov.
- **RAPTOR.** Presný algoritmus, ktorý nájde najlepšiu trasu. Používame ho len na meranie,
  v metódach nie.
- **Wilcoxonov test a Holmova korekcia.** Test, či je jedna metóda na viacerých inštanciách
  naozaj lepšia, a prísnejšia hranica, keď robíme viac testov naraz.
