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
   (seed 42), 12 ladiacich (seed 4242) a neriešiteľnú D04-so2200. Inštanciu prijme iba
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
