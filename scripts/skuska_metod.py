"""Krátka skúška metód cez spoločné rozhranie na reálnych dátach (iba kontrola).

Pre vybrané inštancie a seedy spustí metódy z mhd.metody.METODY a vypíše f, g,
prípustnosť, čas behu, vyhodnotenie s najlepším riešením a info metódy. Overí
aj kontrakt: každý beh minie najviac rozpočet, história g klesá a adaptér
'nahodne' dá to isté ako pôvodné nahodne_hladanie.

Výsledky experimentu (všetky inštancie × 20 behov) robí scripts/run_experiments.py
(osoba B); tento skript je iba rýchla kontrola pred ním.

Spustenie (z koreňa repozitára):
    python scripts/skuska_metod.py
    python scripts/skuska_metod.py --metody greedy,nahodne,ivr --seedy 3 \
        --instancie K01-ut0730,S01-ut0730,D01-ut0730 --rozpocet 1000
"""

import argparse
import json
import sys
import time
from pathlib import Path

from mhd.baselines.random_search import nahodne_hladanie
from mhd.evaluate import Hodnotitel
from mhd.gtfs import CestovnyPoriadok
from mhd.instances import nacitaj_instancie
from mhd.metody import METODY
from mhd.params import Parametre

KOREN = Path(__file__).resolve().parent.parent
INFO_IVR = ["restarty", "kroky", "rovnake_kroky", "zlepsujuce_kroky", "prazdne_okolia",
            "volania_operatorov", "none_z_operatorov", "nedekodovatelne_starty",
            "beh_najlepsieho"]


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--metody", default="greedy,nahodne,ivr")
    ap.add_argument("--instancie", default="K01-ut0730,S01-ut0730,D01-ut0730")
    ap.add_argument("--seedy", type=int, default=3)
    ap.add_argument("--rozpocet", type=int, default=1000)
    ap.add_argument("--gtfs", default=str(KOREN / "data" / "gtfs"))
    ap.add_argument("--instancie-json", default=str(KOREN / "data" / "instances.json"))
    a = ap.parse_args()

    cp = CestovnyPoriadok.nacitaj(a.gtfs)
    par = Parametre()
    hod = Hodnotitel(cp, par)
    vsetky = {p.id: p for p in nacitaj_instancie(a.instancie_json)}
    instancie = [vsetky[i] for i in a.instancie.split(",")]
    metody = a.metody.split(",")
    chyby: list[str] = []

    for p in instancie:
        print(f"\n=== {p.id} ===")
        print(f"{'metóda':8} {'seed':>4} {'f':>7} {'g':>7} {'príp.':>5} {'P':>2} "
              f"{'vyhodn.':>7} {'najl.':>5} {'čas [s]':>8}  info")
        for m in metody:
            for seed in ([0] if m == "greedy" else range(a.seedy)):
                pred = hod.pocet_vyhodnoteni
                v = METODY[m](hod, cp, p, par, rozpocet=a.rozpocet, seed=seed)
                h = v.hodnotenie
                info = {k: v.info[k] for k in INFO_IVR if k in v.info} or v.info
                print(f"{m:8} {seed:>4} {h.f:7.2f} {h.g:7.2f} {('áno' if h.pripustny else 'nie'):>5} "
                      f"{h.prestupy:>2} {v.pocet_vyhodnoteni:>7} {v.vyhodnotenie_najlepsieho:>5} "
                      f"{v.cas_behu_s:8.3f}  {json.dumps(info, ensure_ascii=False)}")
                # kontrola kontraktu
                if v.pocet_vyhodnoteni > a.rozpocet or \
                        hod.pocet_vyhodnoteni - pred != v.pocet_vyhodnoteni:
                    chyby.append(f"{p.id} {m} {seed}: rozpočet")
                if any(x[1] <= y[1] for x, y in zip(v.historia, v.historia[1:])) or \
                        v.historia[-1] != (v.vyhodnotenie_najlepsieho, h.g):
                    chyby.append(f"{p.id} {m} {seed}: história")
                if m == "nahodne":
                    r = nahodne_hladanie(Hodnotitel(cp, par), cp, p, par, a.rozpocet, seed)
                    if r.kandidat != v.kandidat or r.hodnotenie.g != h.g:
                        chyby.append(f"{p.id} nahodne {seed}: nezhoda s nahodne_hladanie")

    print("\nKontrola kontraktu:", "OK" if not chyby else "CHYBY")
    for c in chyby:
        print("  ", c)
    sys.exit(1 if chyby else 0)


if __name__ == "__main__":
    t = time.perf_counter()
    try:
        main()
    finally:
        print(f"Celkový čas: {time.perf_counter() - t:.1f} s")
