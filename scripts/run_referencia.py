"""Presné optimum (RAPTOR) pre všetky inštancie z data/instances.json.

Implementuje osoba C. Pre každú inštanciu vypočíta referenciu
(mhd.referencia.optimum), overí, že dekóder ohodnotí optimálneho kandidáta
presne na f_opt, a porovná ju s greedy (f_opt nesmie byť horšie).

Vytvorí:
    results/final/referencia.csv         – riadok za inštanciu (používa run_experiments.py)
    results/final/referencia_summary.md  – súhrn podľa skupín a časov odchodu

Stĺpce CSV: instancia, skupina, cas, f_opt, prestupy, kandidat (JSON zoznam
[linka, nástup, výstup]), cas_s, iba_pesho, f_po_kolach (JSON {počet jázd: f}),
volani_najblizsi_odchod, f_greedy, greedy_optimalny.

Spustenie:  python scripts/run_referencia.py [--instancie data/instances.json] [--vystup results]
            [--alfa 5] [--subor referencia.csv]

4. fáza (výstupy v results/final/):
    python scripts/run_referencia.py --vystup results/final
    python scripts/run_referencia.py --instancie data/instances_ladenie.json \
        --vystup results/final --subor referencia_ladenie.csv
    python scripts/run_referencia.py --alfa 0 --vystup results/final --subor referencia_alfa0.csv
--alfa mení penalizáciu prestupu α [min] (citlivosť na α); --subor je názov CSV,
súhrn sa uloží vedľa neho ako <názov>_summary.md.
"""

import argparse
import csv
import json
import math
import statistics
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

from mhd.baselines.greedy import greedy
from mhd.evaluate import Hodnotitel
from mhd.gtfs import CestovnyPoriadok
from mhd.instances import kod_casu, nacitaj_instancie, skupina
from mhd.params import Parametre
from mhd.referencia import optimum

KOREN = Path(__file__).resolve().parents[1]
STLPCE = ["instancia", "skupina", "cas", "f_opt", "prestupy", "kandidat", "cas_s", "iba_pesho",
          "f_po_kolach", "volani_najblizsi_odchod", "f_greedy", "greedy_optimalny"]
TOLERANCIA = 1e-9
SKUPINY, CASY = ["K", "S", "D"], ["ut0730", "ut1300", "so2200"]


def num(x: float, d: int = 1) -> str:
    return "∞" if math.isinf(x) else f"{x:.{d}f}".replace(".", ",")


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--gtfs", default=str(KOREN / "data" / "gtfs"))
    ap.add_argument("--instancie", default=str(KOREN / "data" / "instances.json"))
    ap.add_argument("--vystup", default=str(KOREN / "results" / "final"))
    ap.add_argument("--alfa", type=float, default=Parametre().penalizacia_prestupu,
                    help="penalizácia prestupu α [min] (predvolene 5)")
    ap.add_argument("--subor", default="referencia.csv", help="názov výstupného CSV")
    args = ap.parse_args()

    t = time.perf_counter()
    cp = CestovnyPoriadok.nacitaj(args.gtfs)
    par = Parametre(penalizacia_prestupu=args.alfa)
    hod = Hodnotitel(cp, par)
    instancie = nacitaj_instancie(args.instancie)
    print(f"GTFS načítané za {time.perf_counter() - t:.1f} s; {len(instancie)} inštancií, "
          f"α = {args.alfa:g} min")

    riadky = []
    for p in instancie:
        r = optimum(cp, p, par)
        h = hod.ohodnot(r.kandidat, p)
        if math.isfinite(r.f_opt) and (not h.pripustny or abs(h.f - r.f_opt) > TOLERANCIA):
            raise SystemExit(f"{p.id}: ohodnot(kandidat) = {h.f} (prípustný {h.pripustny}) "
                             f"≠ f_opt = {r.f_opt} – rozdiel v pravidlách referencie a dekódera")
        g, _ = greedy(hod, cp, p, par)
        f_greedy = g.hodnotenie.f if g.hodnotenie.pripustny else math.inf
        if f_greedy < r.f_opt - TOLERANCIA:
            raise SystemExit(f"{p.id}: greedy f = {f_greedy} < f_opt = {r.f_opt} – chyba v referencii")
        riadky.append({
            "instancia": p.id, "skupina": skupina(p.id), "cas": kod_casu(p.id),
            "f_opt": round(r.f_opt, 6) if math.isfinite(r.f_opt) else "inf",
            "prestupy": r.prestupy,
            "kandidat": json.dumps([[u.linka, u.nastup, u.vystup] for u in r.kandidat.useky]),
            "cas_s": round(r.cas_s, 4),
            "iba_pesho": int(not r.kandidat.useky and math.isfinite(r.f_opt)),
            "f_po_kolach": json.dumps({k: (round(f, 6) if math.isfinite(f) else None)
                                       for k, f in r.info["f_po_kolach"].items()}),
            "volani_najblizsi_odchod": r.info["volani_najblizsi_odchod"],
            "f_greedy": round(f_greedy, 6) if math.isfinite(f_greedy) else "inf",
            "greedy_optimalny": int(abs(f_greedy - r.f_opt) <= 0.01) if math.isfinite(r.f_opt) else "",
        })
        print(f"{p.id:12s} f_opt = {num(r.f_opt, 2):>7s} min  prestupy {r.prestupy}  "
              f"greedy {num(f_greedy, 2):>7s}  {r.cas_s:.2f} s")

    out = Path(args.vystup)
    out.mkdir(parents=True, exist_ok=True)
    csv_cesta = out / args.subor
    md_cesta = out / f"{Path(args.subor).stem}_summary.md"
    with open(csv_cesta, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=STLPCE, lineterminator="\n")
        w.writeheader()
        w.writerows(riadky)
    md_cesta.write_text(suhrn(riadky, args.alfa, Path(args.instancie).name),
                        encoding="utf-8", newline="\n")
    print(f"Uložené: {csv_cesta}, {md_cesta}")


def suhrn(riadky: list[dict], alfa: float = 5.0, instancie: str = "instances.json") -> str:
    """Markdown súhrn referencie podľa skupín a časov odchodu."""
    def tab(vyber: list[dict], nazov: str) -> str:
        fo = [float(r["f_opt"]) for r in vyber]
        kon = [x for x in fo if math.isfinite(x)]
        pr = Counter(r["prestupy"] for r in vyber if r["kandidat"] != "[]")
        ga = [r for r in vyber if r["greedy_optimalny"] != ""]
        gd = [float(r["f_greedy"]) - float(r["f_opt"]) for r in ga if r["f_greedy"] != "inf"]
        casy = [r["cas_s"] for r in vyber]
        return (f"| {nazov} | {len(vyber)} | {len(kon)} | "
                f"{num(statistics.median(kon)) if kon else '–'} | "
                f"{num(min(kon)) if kon else '–'} – {num(max(kon)) if kon else '–'} | "
                f"{sum(r['iba_pesho'] for r in vyber)} | "
                f"{pr.get(0, 0)} / {pr.get(1, 0)} / {pr.get(2, 0)} / {pr.get(3, 0)} | "
                f"{sum(r['greedy_optimalny'] == 1 for r in ga)} z {len(ga)} | "
                f"{num(statistics.median(gd)) if gd else '–'} | "
                f"{num(statistics.median(casy), 2)} / {num(max(casy), 2)} |")

    hlav = ("| výber | inštancií | s prípustnou trasou | medián f_opt [min] | rozsah f_opt [min] | "
            "optimum iba pešo | optimum s 0 / 1 / 2 / 3 prestupmi | greedy optimálny (Δ ≤ 0,01 min) | "
            "medián Δ greedy [min] | čas výpočtu medián / max [s] |")
    md = ["# Presná referencia optima (RAPTOR)", "",
          f"Inštancie `data/{instancie}`, α = {alfa:g} min. "
          "Vygenerované skriptom `scripts/run_referencia.py`. Pre každú inštanciu je overené, "
          "že `Hodnotitel.ohodnot` ohodnotí optimálneho kandidáta presne na f_opt a že greedy "
          "nie je lepší ako f_opt. Δ greedy sa počíta iba pri prípustnom greedy riešení.", "",
          "## Podľa skupiny", "", hlav, "|" + "---|" * 10]
    po_sk = defaultdict(list)
    for r in riadky:
        po_sk[r["skupina"]].append(r)
    md += [tab(po_sk[s], s) for s in SKUPINY if po_sk[s]] + [tab(riadky, "spolu"), ""]
    md += ["## Podľa skupiny a času odchodu", "", hlav, "|" + "---|" * 10]
    for s in SKUPINY:
        for c in CASY:
            v = [r for r in po_sk[s] if r["cas"] == c]
            if v:
                md.append(tab(v, f"{s} {c}"))
    return "\n".join(md) + "\n"


if __name__ == "__main__":
    main()
