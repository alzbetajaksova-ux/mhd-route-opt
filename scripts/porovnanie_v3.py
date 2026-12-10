"""Porovnanie generátora v3 a pokút na ladiacich inštanciách (4. fáza, osoba A).

Na ťažkých ladiacich inštanciách (data/instances_ladenie_tazke.json) a voliteľne
na ďalšej sade porovná varianty:
    - generátor / sada operátorov: v2 (4. fáza, pôvodné) a v3 (orezávanie podľa
      dosiahnuteľnosti, mhd.dosah),
    - pokutu: pocet, miera (μ = 100) a miera_log (normalizovaná, μ ∈ {10, 30, 100}),
pre náhodné hľadanie, ILS a mGA s parametrami z config/parametre_final.json.
Každá kombinácia beží na všetkých inštanciách so seedmi 0 … seedy−1 a rozpočtom
1 000 vyhodnotení; paralelne po inštanciách.

Výstup (--vystup, predvolene results/final/v3):
    <meno>.csv  – riadok za beh (konfigurácia, inštancia, seed, f, g, prípustný, Δ, čas)
    <meno>.md   – súhrn: prípustné [%], medián Δ [%], úspešnosť, čas

Používa sa iba na ladiacich inštanciách. Testovacie inštancie sa tu nepoužívajú
na rozhodovanie (pozri README).

Spustenie (z koreňa repozitára):
    python scripts/porovnanie_v3.py --procesy 6 --seedy 5
"""

import argparse
import csv
import json
import math
import statistics
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

KOREN = Path(__file__).resolve().parent.parent

# (názov, metóda, nastavenia metódy, penalizácia, μ)
KONFIGURACIE = [
    ("nahodne v2 pocet", "nahodne", {"generator": "v2"}, "pocet", 0.0),
    ("nahodne v3 pocet", "nahodne", {"generator": "v3"}, "pocet", 0.0),
    ("ils v2 pocet", "ils", {"operatory": "v2"}, "pocet", 0.0),
    ("ils v2 miera100", "ils", {"operatory": "v2"}, "miera", 100.0),
    ("ils v3 pocet", "ils", {"operatory": "v3"}, "pocet", 0.0),
    ("ils v3 miera100", "ils", {"operatory": "v3"}, "miera", 100.0),
    ("ils v3 log10", "ils", {"operatory": "v3"}, "miera_log", 10.0),
    ("ils v3 log30", "ils", {"operatory": "v3"}, "miera_log", 30.0),
    ("ils v3 log100", "ils", {"operatory": "v3"}, "miera_log", 100.0),
    ("mga v2 pocet", "mga", {"operatory": "v2"}, "pocet", 0.0),
    ("mga v2 miera100", "mga", {"operatory": "v2"}, "miera", 100.0),
    ("mga v3 pocet", "mga", {"operatory": "v3"}, "pocet", 0.0),
    ("mga v3 miera100", "mga", {"operatory": "v3"}, "miera", 100.0),
    ("mga v3 log10", "mga", {"operatory": "v3"}, "miera_log", 10.0),
    ("mga v3 log30", "mga", {"operatory": "v3"}, "miera_log", 30.0),
    ("mga v3 log100", "mga", {"operatory": "v3"}, "miera_log", 100.0),
]


def _beh(args: tuple) -> list[dict]:
    """Všetky konfigurácie a seedy na jednej inštancii (beh v pracovnom procese)."""
    gtfs, instancie_json, iid, f_opt, seedy, rozpocet, parametre, nazvy = args
    from mhd.evaluate import Hodnotitel
    from mhd.gtfs import CestovnyPoriadok
    from mhd.instances import nacitaj_instancie
    from mhd.metody import METODY
    from mhd.params import Parametre

    cp = CestovnyPoriadok.nacitaj(gtfs)
    p = next(q for q in nacitaj_instancie(instancie_json) if q.id == iid)
    riadky = []
    for nazov, metoda, nast, pen, mu in KONFIGURACIE:
        if nazvy and nazov not in nazvy:
            continue
        par = Parametre(penalizacia=pen, mu=mu) if pen != "pocet" else Parametre()
        nastavenia = {**parametre.get(metoda, {}), **nast}
        for seed in range(seedy):
            t = time.perf_counter()
            v = METODY[metoda](Hodnotitel(cp, par), cp, p, par, rozpocet=rozpocet, seed=seed,
                               **nastavenia)
            h = v.hodnotenie
            if v.pripustny and h.f < f_opt - 0.01:
                raise SystemExit(f"{iid} {nazov} seed {seed}: f = {h.f} < f_opt = {f_opt}")
            riadky.append({
                "konfiguracia": nazov, "metoda": metoda, "instancia": iid, "seed": seed,
                "f": round(h.f, 4), "g": round(h.g, 4), "pripustny": int(v.pripustny),
                "f_opt": f_opt,
                "delta_pct": round(100 * (h.f - f_opt) / f_opt, 4) if v.pripustny else "inf",
                "uspech": int(v.pripustny and h.f - f_opt <= 0.01),
                "cas_s": round(time.perf_counter() - t, 3),
                "dosah_s": v.info.get("cas_dosah_s", ""),
            })
    return riadky


def _median(x: list[float]) -> float:
    return statistics.median(x) if x else math.nan


def suhrn(riadky: list[dict], popis: str) -> str:
    md = [f"# Porovnanie generátora v3 a pokút – {popis}", "",
          "Δ = (f − f_opt) / f_opt · 100 %; neprípustný beh má Δ = ∞ (do mediánu sa počíta). "
          "Úspešnosť = podiel behov s f − f_opt ≤ 0,01 min. Vygenerované skriptom "
          "`scripts/porovnanie_v3.py`.", "",
          "| konfigurácia | behov | prípustné | medián Δ [%] | priem. Δ prípustných [%] | "
          "úspešnosť | medián času [s] |", "|---|---|---|---|---|---|---|"]
    nazvy = [k[0] for k in KONFIGURACIE if any(r["konfiguracia"] == k[0] for r in riadky)]
    for nazov in nazvy:
        r = [x for x in riadky if x["konfiguracia"] == nazov]
        prip = [x for x in r if x["pripustny"]]
        delty = sorted([float(x["delta_pct"]) if x["pripustny"] else math.inf for x in r])
        med = statistics.median(delty)
        md.append(f"| {nazov} | {len(r)} | {100 * len(prip) / len(r):.1f} % | "
                  f"{'∞' if math.isinf(med) else f'{med:.1f}'.replace('.', ',')} | "
                  f"{statistics.mean(float(x['delta_pct']) for x in prip):.1f} | "
                  f"{100 * sum(x['uspech'] for x in r) / len(r):.1f} % | "
                  f"{_median([x['cas_s'] for x in r]):.2f} |".replace(".", ",")
                  if prip else f"| {nazov} | {len(r)} | 0 % | ∞ | – | 0 % | "
                  f"{_median([x['cas_s'] for x in r]):.2f} |")
    return "\n".join(md) + "\n"


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--instancie", default=str(KOREN / "data" / "instances_ladenie_tazke.json"))
    ap.add_argument("--referencia", default=str(KOREN / "results" / "final" /
                                                "referencia_ladenie_tazke.csv"))
    ap.add_argument("--gtfs", default=str(KOREN / "data" / "gtfs"))
    ap.add_argument("--parametre", default=str(KOREN / "config" / "parametre_final.json"))
    ap.add_argument("--seedy", type=int, default=5)
    ap.add_argument("--rozpocet", type=int, default=1000)
    ap.add_argument("--procesy", type=int, default=4)
    ap.add_argument("--konfiguracie", default="", help="čiarkou oddelené názvy (predvolene všetky)")
    ap.add_argument("--meno", default="ladenie_tazke")
    ap.add_argument("--vystup", default=str(KOREN / "results" / "final" / "v3"))
    a = ap.parse_args()

    with open(a.referencia, encoding="utf-8") as f:
        f_opt = {r["instancia"]: float(r["f_opt"]) for r in csv.DictReader(f)}
    parametre = json.loads(Path(a.parametre).read_text(encoding="utf-8"))
    nazvy = [x for x in a.konfiguracie.split(",") if x]
    ulohy = [(a.gtfs, a.instancie, iid, fo, a.seedy, a.rozpocet, parametre, nazvy)
             for iid, fo in f_opt.items()]
    t = time.perf_counter()
    riadky = []
    with ProcessPoolExecutor(max_workers=a.procesy) as ex:
        for i, r in enumerate(ex.map(_beh, ulohy), start=1):
            riadky += r
            print(f"  [{i}/{len(ulohy)}] {r[0]['instancia']}  ({time.perf_counter() - t:.0f} s)")
    riadky.sort(key=lambda r: ([k[0] for k in KONFIGURACIE].index(r["konfiguracia"]),
                               r["instancia"], r["seed"]))
    out = Path(a.vystup)
    out.mkdir(parents=True, exist_ok=True)
    with open(out / f"{a.meno}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(riadky[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(riadky)
    popis = f"{Path(a.instancie).name}, {len(f_opt)} inštancií × {a.seedy} seedov, rozpočet {a.rozpocet}"
    (out / f"{a.meno}.md").write_text(suhrn(riadky, popis), encoding="utf-8", newline="\n")
    print(f"Hotovo za {time.perf_counter() - t:.0f} s: {out / (a.meno + '.csv')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
