"""Porovná finálne riešenie (v2) a vylepšenie s generátorom v3 na jednej sade inštancií.

Vstup: dva experimenty.csv z run_experiments.py na tých istých inštanciách a
seedoch – v2 (operátory a generátor v2, metódy greedy, nahodne, ils, mga, ivr, ga)
a v3 (operátory v2 + generátor s orezávaním podľa dosiahnuteľnosti, metódy
greedy, nahodne, ils, mga). Výstup je Markdown s tabuľkami:

1. kvalita, stabilita a čas podľa metódy a skupiny pre v2 a v3,
2. párové porovnanie v3 proti v2 pre tú istú metódu (Wilcoxon na mediánoch Δ
   inštancií, Holmova korekcia cez metódy a skupiny),
3. v3: každá metóda proti ostatným (Wilcoxon + Holm cez všetky dvojice metód
   v skupine, zvlášť pre S, D a spolu),
4. kritériá vhodnosti (rovnaké ako vo finálnej správe) pre ILS a mGA vo v3.

Δ = (f − f_opt) / f_opt · 100 %, neprípustný beh má Δ = ∞.

Spustenie:
    python scripts/porovnaj_v2_v3.py --v2 results/final/hlavne/experimenty.csv \\
        --v3 results/final/v3/hlavne/experimenty.csv --nazov "testovacia sada" \\
        --vystup results/final/v3/porovnanie_testovacia.md
"""

import argparse
import itertools
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import wilcoxon

ALFA = 0.05
METODY_V3 = ["greedy", "nahodne", "ils", "mga"]
MENA = {"greedy": "greedy", "nahodne": "náhodné", "ils": "ILS", "mga": "mGA", "ivr": "IV-R", "ga": "GA"}


def nacitaj(cesta: str) -> pd.DataFrame:
    d = pd.read_csv(cesta)
    d = d[np.isfinite(pd.to_numeric(d["f_opt"], errors="coerce"))].copy()  # iba riešiteľné
    d["delta"] = np.where(d["pripustny"] == 1, pd.to_numeric(d["delta_pct"], errors="coerce"), np.inf)
    return d


def holm(p: list[float]) -> list[float]:
    """Holmova korekcia p-hodnôt (vráti upravené p v pôvodnom poradí)."""
    n = len(p)
    poradie = sorted(range(n), key=lambda i: p[i])
    uprav, max_p = [0.0] * n, 0.0
    for poz, i in enumerate(poradie):
        max_p = max(max_p, min(1.0, (n - poz) * p[i]))
        uprav[i] = max_p
    return uprav


def med_instancie(d: pd.DataFrame, metoda: str) -> pd.Series:
    return d[d.metoda == metoda].groupby("instancia")["delta"].median()


def wilcox(a: pd.Series, b: pd.Series) -> tuple[int, int, float]:
    """(a lepšie, a horšie, p): párový Wilcoxon na mediánoch Δ inštancií; ∞ sa nahradí veľkým číslom."""
    s = pd.concat([a, b], axis=1, keys=["a", "b"]).dropna()
    konecne = s.to_numpy().ravel()
    konecne = konecne[np.isfinite(konecne)]
    velke = (np.abs(konecne).max() if len(konecne) else 0.0) * 10 + 1000
    x, y = s.a.replace(np.inf, velke), s.b.replace(np.inf, velke)
    r = x - y
    lepsie, horsie = int((r < -1e-9).sum()), int((r > 1e-9).sum())
    p = 1.0 if lepsie + horsie == 0 else float(wilcoxon(x, y, zero_method="wilcox").pvalue)
    return lepsie, horsie, p


def pct(x: float) -> str:
    return f"{100 * x:.1f} %".replace(".", ",")


def cislo(x: float, d: int = 1) -> str:
    if math.isinf(x):
        return "∞"
    return f"{abs(x) if round(x, d) == 0 else x:.{d}f}".replace(".", ",")  # bez „-0,0“


def p_txt(p: float) -> str:
    return f"{p:.2g}".replace(".", ",")


def tabulka_kvality(d: pd.DataFrame, verzia: str, metody: list[str]) -> list[str]:
    riadky = []
    for m in metody:
        for sk in ["K", "S", "D", "spolu"]:
            x = d[(d.metoda == m) & ((d.skupina == sk) | (sk == "spolu"))]
            if x.empty:
                continue
            delty = np.sort(x["delta"].to_numpy())
            sigma = x[x.pripustny == 1].groupby("instancia")["f"].std().mean() if m != "greedy" else float("nan")
            riadky.append(
                f"| {MENA[m]} ({verzia}) | {sk} | {len(x)} | {pct(x.pripustny.mean())} | "
                f"{cislo(float(np.median(delty)))} | {pct(x.uspech.mean())} | "
                f"{'–' if math.isnan(sigma) else cislo(sigma)} | {cislo(float(x.cas_behu_s.median()), 2)} |")
    return riadky


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--v2", required=True)
    ap.add_argument("--v3", required=True)
    ap.add_argument("--nazov", default="")
    ap.add_argument("--doplnok-v3", default="",
                    help="ďalší experimenty.csv (v3) – doplnková analýza sa spočíta aj cez obe sady")
    ap.add_argument("--vystup", required=True)
    a = ap.parse_args()

    d2, d3 = nacitaj(a.v2), nacitaj(a.v3)
    n_inst = d3.instancia.nunique()
    md = [f"# Porovnanie v2 (finálne riešenie) a v3 (orezávanie podľa dosiahnuteľnosti) – {a.nazov}", "",
          f"{n_inst} riešiteľných inštancií, {d3.seed.nunique() if d3.seed.notna().any() else 1} seedov "
          "(greedy 1 beh), rozpočet 1 000 vyhodnotení. Δ = (f − f_opt) / f_opt, neprípustný beh má Δ = ∞. "
          "Vygenerované skriptom `scripts/porovnaj_v2_v3.py`.", ""]

    # 1. kvalita
    md += ["## 1. Kvalita, stabilita a čas", "",
           "| metóda | skupina | behov | prípustné | medián Δ [%] | úspešnosť | σ f [min] | medián času [s] |",
           "|---|---|---|---|---|---|---|---|"]
    md += tabulka_kvality(d2, "v2", ["greedy", "nahodne", "ils", "mga", "ivr", "ga"])
    md += tabulka_kvality(d3, "v3", ["nahodne", "ils", "mga"]) + [""]

    # 2. v3 vs v2 pre tú istú metódu
    md += ["## 2. v3 proti v2 (rovnaká metóda)", "",
           "Lepšie / horšie = počet inštancií, kde má v3 menší / väčší medián Δ. p_Holm cez 3 metódy × 3 skupiny.", "",
           "| metóda | skupina | lepšie / horšie | p | p_Holm | významne |", "|---|---|---|---|---|---|"]
    zaznamy = []
    for m in ["nahodne", "ils", "mga"]:
        for sk in ["S", "D", "spolu"]:
            x2 = d2[(d2.skupina == sk) | (sk == "spolu")]
            x3 = d3[(d3.skupina == sk) | (sk == "spolu")]
            zaznamy.append((m, sk, *wilcox(med_instancie(x3, m), med_instancie(x2, m))))
    ph = holm([z[4] for z in zaznamy])
    for z, p_h in zip(zaznamy, ph):
        md.append(f"| {MENA[z[0]]} | {z[1]} | {z[2]} / {z[3]} | {p_txt(z[4])} | {p_txt(p_h)} | "
                  f"{'áno' if p_h < ALFA and z[2] > z[3] else 'nie'} |")
    md.append("")

    # 3. v3 – každá metóda proti ostatným
    md += ["## 3. v3: Wilcoxon s Holmovou korekciou (6 dvojíc metód v skupine)", "",
           "| dvojica | skupina | lepšia / horšia | p_Holm | významne lepšia |", "|---|---|---|---|---|"]
    vysl = {}
    for sk in ["S", "D", "spolu"]:
        x = d3[(d3.skupina == sk) | (sk == "spolu")]
        dvojice = list(itertools.permutations(METODY_V3, 2))
        # p-hodnoty sa počítajú iba pre neusporiadané dvojice, Holm cez 6
        neusp = list(itertools.combinations(METODY_V3, 2))
        pp = {(u, v): wilcox(med_instancie(x, u), med_instancie(x, v)) for u, v in neusp}
        pr = holm([pp[k][2] for k in neusp])
        for k, p_h in zip(neusp, pr):
            l, h, _ = pp[k]
            vysl[(k[0], k[1], sk)] = (l, h, p_h)
            vysl[(k[1], k[0], sk)] = (h, l, p_h)
    for vlastna in ["ils", "mga"]:
        for iny in ["greedy", "nahodne"] + (["mga"] if vlastna == "ils" else ["ils"]):
            for sk in ["S", "D", "spolu"]:
                l, h, p_h = vysl[(vlastna, iny, sk)]
                md.append(f"| {MENA[vlastna]} vs. {MENA[iny]} | {sk} | {l} / {h} | {p_txt(p_h)} | "
                          f"{'áno' if p_h < ALFA and l > h else 'nie'} |")
    md.append("")

    # 4. kritériá
    md += ["## 4. Kritériá vhodnosti (stanovené vopred) – v3", "",
           "Kritérium 3: významne lepšia ako greedy aj náhodné (v3) v S a D (Holm cez 6 dvojíc v skupine).", "",
           "| metóda | kritérium | hodnota | splnené |", "|---|---|---|---|"]
    for m in ["ils", "mga"]:
        x = d3[d3.metoda == m]
        ks = x[x.skupina.isin(["K", "S"])].pripustny.mean()
        med = float(np.median(x["delta"]))
        sig = x[(x.skupina == "D") & (x.pripustny == 1)].groupby("instancia")["f"].std().mean()
        nah = d3[(d3.metoda == "nahodne") & (d3.skupina == "D") & (d3.pripustny == 1)].groupby("instancia")["f"].std().mean()
        pd_ = x[x.skupina == "D"].pripustny.mean()
        k3 = []
        ok3 = True
        for sk in ["S", "D"]:
            for iny in ["greedy", "nahodne"]:
                l, h, p_h = vysl[(m, iny, sk)]
                k3.append(f"{sk} vs. {MENA[iny]}: {l}/{h}, p_Holm = {p_txt(p_h)}")
                ok3 &= p_h < ALFA and l > h
        md += [f"| {MENA[m]} | 1. K a S prípustné ≥ 95 % | {pct(ks)} | {'áno' if ks >= 0.95 else 'nie'} |",
               f"| {MENA[m]} | 2. medián Δ ≤ 5 % | {cislo(med)} % | {'áno' if med <= 5 else 'nie'} |",
               f"| {MENA[m]} | 3. významne lepšia ako greedy aj náhodné v S a D | {'; '.join(k3)} | {'áno' if ok3 else 'nie'} |",
               f"| {MENA[m]} | 4. σ f na D < 19 min | {cislo(sig)} min (náhodné {cislo(nah)}) | {'áno' if sig < 19 else 'nie'} |",
               f"| {MENA[m]} | 5. riešiteľné D prípustné ≥ 95 % | {pct(pd_)} | {'áno' if pd_ >= 0.95 else 'nie'} |"]
    md.append("")

    # 5. doplnková analýza
    md += ["## 5. Doplnková analýza k bodu 3 (nie je to kritérium, iba vysvetlenie)", "",
           "Mediánový test v bode 3 rozhoduje iba o inštanciách, kde sa mediány metód líšia; na väčšine",
           "inštancií je medián oboch metód 0 %. Doplnok porovnáva **úspešnosť na inštanciu** (podiel behov, "
           "ktoré našli optimum) proti náhodnému hľadaniu (v3), párový Wilcoxon. p bez korekcie a p_Holm "
           "cez 4 testy (ILS a mGA × S a D) v danej sade.", ""]
    sady = [("táto sada", d3)]
    if a.doplnok_v3:
        d_b = nacitaj(a.doplnok_v3)
        spolu = pd.concat([d3.assign(instancia="A" + d3.instancia), d_b.assign(instancia="B" + d_b.instancia)])
        sady.append(("obe sady spolu", spolu))
    md += ["| sada | metóda | skupina | úspešnosť metódy / náhodné | lepšia / horšia | p | p_Holm |",
           "|---|---|---|---|---|---|---|"]
    for nazov, x in sady:
        riadky = []
        for m in ["ils", "mga"]:
            for sk in ["S", "D"]:
                y = x[x.skupina == sk]
                u = lambda met: y[y.metoda == met].groupby("instancia").uspech.mean()
                s_ = pd.concat([u(m), u("nahodne")], axis=1, keys=["a", "b"]).dropna()
                r = s_.a - s_.b
                l, h = int((r > 1e-9).sum()), int((r < -1e-9).sum())
                pv = 1.0 if l + h == 0 else float(wilcoxon(s_.a, s_.b, zero_method="wilcox").pvalue)
                riadky.append((m, sk, s_.a.mean(), s_.b.mean(), l, h, pv))
        ph = holm([r_[6] for r_ in riadky])
        for r_, p_h in zip(riadky, ph):
            md.append(f"| {nazov} | {MENA[r_[0]]} | {r_[1]} | {pct(r_[2])} / {pct(r_[3])} | {r_[4]} / {r_[5]} | "
                      f"{p_txt(r_[6])} | {p_txt(p_h)} |")
    md.append("")

    # kontrola f >= f_opt
    for nazov, d in (("v2", d2), ("v3", d3)):
        zle = d[(d.pripustny == 1) & (d.f < d.f_opt - 0.01)]
        md.append(f"Kontrola f ≥ f_opt ({nazov}): {'v poriadku' if zle.empty else f'PORUŠENÁ v {len(zle)} behoch'} "
                  f"({len(d)} behov).")
    out = Path(a.vystup)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(md) + "\n", encoding="utf-8", newline="\n")
    print(f"Uložené: {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
