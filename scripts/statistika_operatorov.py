"""Štatistika operátorov okolia a generátorov kandidátov: pred (v1) a po (v2).

Odpovedá na pripomienku k 3. fáze „asi nevhodná implementácia“. Na rovnakej
vzorke kandidátov porovná operátory v1 (OPERATORY, 2. – 3. fáza) a v2
(OPERATORY_V2, 4. fáza) a generátory nahodny_kandidat (v1) a
nahodny_kandidat_v2.

Vzorka: na každej testovacej inštancii riešenie greedy a `--na-instanciu` − 1
dekódovateľných kandidátov z generátora v1 (operátory sa v metódach používajú
na dekódovateľné riešenia). Každý operátor sa na každom kandidátovi zavolá raz
s rovnakým seedom. Sused sa ohodnotí Hodnotitel.ohodnot (iba kvôli štatistike).

Metriky pre operátor: podiel volaní bez výsledku (None), podiel
nedekódovateľných susedov, podiel susedov s porušením O1, podiel prípustných
susedov, podiel susedov s menším g ako pôvodný kandidát a čas volania.
„Náhodný sused“ = nahodny_sused (náhodný operátor, pri None ďalší, najviac 10
pokusov) – tak operátory používajú metódy.

Vytvorí results/final/operatory.md (tabuľky do správy) a operatory.csv.

Spustenie (z koreňa repozitára):
    python scripts/statistika_operatorov.py                  # ~2 – 4 min
    python scripts/statistika_operatorov.py --na-instanciu 5 # rýchla skúška
"""

import argparse
import csv
import random
import statistics
import sys
import time
from collections import defaultdict
from pathlib import Path

from mhd.baselines.greedy import greedy
from mhd.baselines.random_search import PamatV2, nahodny_kandidat, nahodny_kandidat_v2
from mhd.evaluate import Hodnotitel
from mhd.gtfs import CestovnyPoriadok
from mhd.instances import nacitaj_instancie
from mhd.metody.zaklad import CestovnyPoriadokPamat
from mhd.neighborhood import OPERATORY, OPERATORY_V2, nahodny_sused
from mhd.params import Parametre

KOREN = Path(__file__).resolve().parent.parent
MAX_LOSOVANI = 2000  # poistka pri hľadaní dekódovateľných kandidátov v1


def vzorka(cp, p, par, hod, n: int, seed: int) -> list:
    """Riešenie greedy + n − 1 dekódovateľných kandidátov generátora v1."""
    g, _ = greedy(hod, cp, p, par)
    kandidati = [g.kandidat]
    rng, pamat = random.Random(seed), PamatV2(cp, p)
    for _ in range(MAX_LOSOVANI):
        if len(kandidati) >= n:
            break
        k = nahodny_kandidat(cp, p, par, rng, pamat)
        if hod.ohodnot(k, p).dekodovatelny:
            kandidati.append(k)
    return kandidati


def zaznam(stat: dict, kluc: tuple, sused, h_povodny, hod, p, cas_s: float) -> None:
    s = stat[kluc]
    s["volania"] += 1
    s["cas_s"] += cas_s
    if sused is None:
        s["none"] += 1
        return
    h = hod.ohodnot(sused, p)
    s["susedia"] += 1
    s["nedekodovatelne"] += not h.dekodovatelny
    s["dekodovatelne"] += h.dekodovatelny
    s["o1"] += "O1" in h.porusenia  # O1 zistí dekóder iba pri dekódovateľnom susedovi
    s["pripustne"] += h.pripustny
    s["lepsie"] += h.g < h_povodny.g
    if "O1" in h_povodny.porusenia:
        s["rodic_o1"] += 1
        s["opravene_o1"] += h.dekodovatelny and "O1" not in h.porusenia
    if not h_povodny.pripustny:
        s["rodic_neprip"] += 1
        s["blizsie"] += h.dekodovatelny and h.miera_porusenia < h_povodny.miera_porusenia


def pocitane(ops: dict, pocitadlo: dict) -> dict:
    """Obal operátorov, ktorý počíta volania a None (ako ich volá nahodny_sused)."""
    vysledok = {}
    for nazov, op in ops.items():
        def obal(k, p, cp, par, rng, op=op):
            pocitadlo["volania"] += 1
            r = op(k, p, cp, par, rng)
            pocitadlo["none"] += r is None
            return r
        if hasattr(op, "pouzitelny"):
            obal.pouzitelny = op.pouzitelny
        vysledok[nazov] = obal
    return vysledok


def pct(a: float, b: float) -> str:
    return "–" if b == 0 else f"{100 * a / b:.1f} %".replace(".", ",")


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--gtfs", default=str(KOREN / "data" / "gtfs"))
    ap.add_argument("--instancie", default=str(KOREN / "data" / "instances.json"))
    ap.add_argument("--na-instanciu", type=int, default=30, help="kandidátov na inštanciu")
    ap.add_argument("--generator-n", type=int, default=200, help="kandidátov generátora na inštanciu")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--vystup", default=str(KOREN / "results" / "final"))
    a = ap.parse_args()

    t_start = time.perf_counter()
    cp = CestovnyPoriadokPamat(CestovnyPoriadok.nacitaj(a.gtfs))
    par = Parametre()
    hod = Hodnotitel(cp, par)
    instancie = nacitaj_instancie(a.instancie)
    stat = defaultdict(lambda: defaultdict(float))  # (verzia, operátor) -> počty
    gen = defaultdict(lambda: defaultdict(float))   # verzia generátora -> počty
    volania = {"v1": defaultdict(int), "v2": defaultdict(int)}  # operátory v nahodny_sused
    obalene = {"v1": pocitane(OPERATORY, volania["v1"]), "v2": pocitane(OPERATORY_V2, volania["v2"])}
    pocet_kand = 0

    for ip, p in enumerate(instancie):
        kandidati = vzorka(cp, p, par, hod, a.na_instanciu, a.seed + ip)
        pocet_kand += len(kandidati)
        for ik, k in enumerate(kandidati):
            h = hod.ohodnot(k, p)
            for verzia, ops in (("v1", OPERATORY), ("v2", OPERATORY_V2)):
                for nazov, op in ops.items():
                    rng = random.Random(1_000_003 * ip + ik)
                    t = time.perf_counter()
                    s = op(k, p, cp, par, rng)
                    zaznam(stat, (verzia, nazov), s, h, hod, p, time.perf_counter() - t)
                rng = random.Random(1_000_003 * ip + ik)
                t = time.perf_counter()
                s = nahodny_sused(k, p, cp, par, rng, obalene[verzia])
                zaznam(stat, (verzia, "náhodný sused"), s, h, hod, p, time.perf_counter() - t)
        # generátory
        for verzia, g in (("v1", nahodny_kandidat), ("v2", nahodny_kandidat_v2)):
            rng, pamat = random.Random(a.seed + ip), PamatV2(cp, p)
            for _ in range(a.generator_n):
                t = time.perf_counter()
                k = g(cp, p, par, rng, pamat)
                gen[verzia]["cas_s"] += time.perf_counter() - t
                hk = hod.ohodnot(k, p)
                s = gen[verzia]
                s["n"] += 1
                s["dekodovatelne"] += hk.dekodovatelny
                s["pripustne"] += hk.pripustny
                s["o1"] += "O1" in hk.porusenia
                s["dek_o1"] += hk.dekodovatelny and "O1" in hk.porusenia
                s["useky"] += len(k.useky)
                s["pesho"] += not k.useky
        print(f"  [{ip + 1}/{len(instancie)}] {p.id}  ({time.perf_counter() - t_start:.0f} s)")

    out = Path(a.vystup)
    out.mkdir(parents=True, exist_ok=True)
    uloz_csv(out / "operatory.csv", stat, gen)
    md = suhrn(stat, gen, volania, pocet_kand, len(instancie), a)
    (out / "operatory.md").write_text(md, encoding="utf-8", newline="\n")
    print(f"Hotovo za {time.perf_counter() - t_start:.0f} s. Uložené: {out / 'operatory.md'}, "
          f"{out / 'operatory.csv'}")
    return 0


def uloz_csv(cesta: Path, stat, gen) -> None:
    with open(cesta, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["druh", "verzia", "nazov", "volania", "none", "susedia", "nedekodovatelne",
                    "o1", "pripustne", "lepsie", "cas_s"])
        for (verzia, nazov), s in sorted(stat.items()):
            w.writerow(["operator", verzia, nazov] + [int(s[x]) for x in (
                "volania", "none", "susedia", "nedekodovatelne", "o1", "pripustne", "lepsie")]
                + [round(s["cas_s"], 4)])
        for verzia, s in sorted(gen.items()):
            w.writerow(["generator", verzia, "", int(s["n"]), int(s["pesho"]), "",
                        int(s["n"] - s["dekodovatelne"]), int(s["o1"]), int(s["pripustne"]), "",
                        round(s["cas_s"], 4)])


def suhrn(stat, gen, volania, pocet_kand: int, pocet_inst: int, a) -> str:
    def riadok(nazov, s):
        n, m = s["volania"], s["susedia"]
        return (f"| {nazov} | {int(n)} | {pct(s['none'], n)} | {pct(s['nedekodovatelne'], m)} | "
                f"{pct(s['o1'], s['dekodovatelne'])} | {pct(s['blizsie'], s['rodic_neprip'])} | "
                f"{pct(s['pripustne'], m)} | {pct(s['lepsie'], m)} | "
                f"{1000 * s['cas_s'] / n:.2f} |".replace(".", ",", 1) if n else f"| {nazov} | 0 |")

    hlav = ("| operátor | volaní | bez výsledku (None) | nedekódovateľní susedia | "
            "O1 (z dekódovateľných) | bližšie k prípustnosti | prípustní susedia | susedia s menším g | čas [ms] |")
    md = ["# Operátory a generátory kandidátov: pred (v1) a po (v2)", "",
          f"Vygenerované skriptom `scripts/statistika_operatorov.py`. Vzorka: {pocet_kand} "
          f"kandidátov na {pocet_inst} testovacích inštanciách (riešenie greedy a dekódovateľní "
          f"kandidáti generátora v1, {a.na_instanciu} na inštanciu). Každý operátor sa na každom "
          "kandidátovi zavolal raz s rovnakým seedom. Podiely susedov sú z volaní, ktoré "
          "suseda vrátili.", ""]

    # hlavná tabuľka pred / po
    v1, v2 = stat[("v1", "náhodný sused")], stat[("v2", "náhodný sused")]
    o1, o2 = volania["v1"], volania["v2"]
    g1, g2 = gen["v1"], gen["v2"]

    def r(nazov, a1, b1, a2, b2):
        return f"| {nazov} | {pct(a1, b1)} | {pct(a2, b2)} |"

    md += ["## Súhrn pred / po", "",
           "Operátory tak, ako ich volajú metódy: `nahodny_sused` vyberie náhodný operátor, "
           "pri None skúsi ďalší (najviac 10-krát). Operátory v2 sa ponúknu iba kandidátovi, "
           "na ktorého sa dajú použiť. O1 sa udáva iba spomedzi dekódovateľných kandidátov – "
           "pri nedekódovateľnom kandidátovi dekóder skončí skôr a O1 nezistí. „Bližšie k "
           "prípustnosti“ = dekódovateľný sused neprípustného kandidáta s menšou mierou "
           "porušenia M (súčet pomerných prekročení limitov, pozri pokutu 'miera').", "",
           "| metrika | pred (v1) | po (v2) |", "|---|---|---|",
           r("volania operátorov bez výsledku (None)", o1["none"], o1["volania"], o2["none"], o2["volania"]),
           r("žiadny sused ani po 10 pokusoch", v1["none"], v1["volania"], v2["none"], v2["volania"]),
           r("nedekódovateľní susedia", v1["nedekodovatelne"], v1["susedia"],
             v2["nedekodovatelne"], v2["susedia"]),
           r("susedia s porušením O1 (z dekódovateľných)", v1["o1"], v1["dekodovatelne"],
             v2["o1"], v2["dekodovatelne"]),
           r("oprava O1: kandidát s O1 → sused bez O1", v1["opravene_o1"], v1["rodic_o1"],
             v2["opravene_o1"], v2["rodic_o1"]),
           r("neprípustný kandidát → sused s menšou mierou porušenia M", v1["blizsie"],
             v1["rodic_neprip"], v2["blizsie"], v2["rodic_neprip"]),
           r("prípustní susedia", v1["pripustne"], v1["susedia"], v2["pripustne"], v2["susedia"]),
           r("susedia s menším g ako kandidát", v1["lepsie"], v1["susedia"], v2["lepsie"], v2["susedia"]),
           r("generátor: dekódovateľní kandidáti", g1["dekodovatelne"], g1["n"], g2["dekodovatelne"], g2["n"]),
           r("generátor: prípustní kandidáti", g1["pripustne"], g1["n"], g2["pripustne"], g2["n"]),
           r("generátor: porušenie O1 (z dekódovateľných)", g1["dek_o1"], g1["dekodovatelne"],
             g2["dek_o1"], g2["dekodovatelne"]),
           f"| generátor: priemerný počet úsekov | {g1['useky'] / g1['n']:.2f} | "
           f"{g2['useky'] / g2['n']:.2f} |".replace(".", ","),
           f"| generátor: čas na kandidáta [ms] | {1000 * g1['cas_s'] / g1['n']:.2f} | "
           f"{1000 * g2['cas_s'] / g2['n']:.2f} |".replace(".", ","),
           "", f"Operátory: {int(v1['volania'])} volaní `nahodny_sused` pre každú verziu; "
           f"generátory: {int(g1['n'])} kandidátov každého ({a.generator_n} na inštanciu, "
           "rovnaký seed).", ""]

    for verzia, nazov_v in (("v1", "Operátory v1 (OPERATORY, 3. fáza)"),
                            ("v2", "Operátory v2 (OPERATORY_V2, 4. fáza)")):
        md += [f"## {nazov_v}", "", hlav, "|" + "---|" * 9]
        for (v, nazov), s in sorted(stat.items(), key=lambda x: (x[0][1] == "náhodný sused", x[0][1])):
            if v == verzia:
                md.append(riadok(nazov, s))
        md.append("")
    return "\n".join(md) + "\n"


if __name__ == "__main__":
    sys.exit(main())
