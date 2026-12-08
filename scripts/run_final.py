"""Finálny experiment 4. fázy jedným príkazom (osoba C).

Spustí scripts/run_experiments.py v štyroch častiach a z ich výsledkov zostaví
súhrn results/final/summary.md a grafy:

  hlavne    greedy, náhodné (generátor v2), ILS, mGA, IV-R a GA verzie 3;
            60 testovacích inštancií, 20 seedov, 1 000 vyhodnotení, pokuta podľa miery
  ablacia   ILS a mGA s operátormi v1 / v2 × pokutou pocet / miera; inštancie S a D, 10 seedov
  rozpocet  náhodné, ILS, mGA s rozpočtom 250 / 1 000 / 4 000; S a D, 10 seedov
  alfa      greedy, ILS, mGA pre α ∈ {0, 3, 5, 10} min; 60 inštancií, 10 seedov,
            referencia prepočítaná pre každé α (results/final/referencia_alfa*.csv)

Parametre ILS a mGA sú z config/parametre_final.json (ladenie B). Každá časť
kontroluje, že žiadny beh nemá f < f_opt (inak skončí s chybou).

Výstupy:
    results/final/<časť>/...         experimenty.csv, konvergencia.csv, experimenty_summary.md, grafy
    results/final/summary.md         súhrn všetkých častí a päť kritérií vhodnosti
    results/final/odchylka_box.png, konvergencia.png       (hlavné porovnanie)
    results/final/ablacia.png, citlivost_rozpocet.png, citlivost_alfa.png

Spustenie (z koreňa repozitára):
    python scripts/run_final.py --procesy 6               # celý experiment (~1 h)
    python scripts/run_final.py --casti hlavne --procesy 6
    python scripts/run_final.py --iba-suhrn               # iba súhrn a grafy z hotových CSV
"""

import argparse
import importlib.util
import math
import shutil
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

KOREN = Path(__file__).resolve().parent.parent
VYSTUP = KOREN / "results" / "final"
PARAMETRE = KOREN / "config" / "parametre_final.json"
INSTANCIE = KOREN / "data" / "instances.json"
REFERENCIA = VYSTUP / "referencia.csv"

ABLACIA = [("v1", "pocet"), ("v1", "miera"), ("v2", "pocet"), ("v2", "miera")]
ROZPOCTY = [250, 1000, 4000]
ALFY = [0, 3, 5, 10]
CASTI = ["hlavne", "ablacia", "rozpocet", "alfa"]


def _modul_experimentov():
    """scripts/run_experiments.py ako modul (súhrnné funkcie a formátovanie)."""
    spec = importlib.util.spec_from_file_location("run_experiments", KOREN / "scripts" / "run_experiments.py")
    modul = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modul)
    return modul


RE = _modul_experimentov()


# ---------------------------------------------------------------- spúšťanie častí

def behy(a) -> list[tuple[str, Path, list[str]]]:
    """(popis, priečinok, argumenty run_experiments.py) pre všetky behy vybraných častí."""
    spolocne = ["--parametre", str(PARAMETRE), "--subor-instancii", str(INSTANCIE),
                "--procesy", str(a.procesy)]
    out = []
    if "hlavne" in a.casti:
        out.append(("hlavné porovnanie", VYSTUP / "hlavne", [
            "--metody", "greedy,nahodne,ils,mga,ivr,ga", "--generator", "v2",
            "--penalizacia", "miera", "--seedy", f"0-{a.behy - 1}", "--rozpocet", "1000",
            "--referencia", str(REFERENCIA), "--nadpis", "Hlavné porovnanie (4. fáza)"]))
    if "ablacia" in a.casti:
        for op, pen in ABLACIA:
            out.append((f"ablácia {op} + {pen}", VYSTUP / "ablacia" / f"{op}_{pen}", [
                "--metody", "ils,mga", "--operatory", op, "--penalizacia", pen,
                "--skupiny", "S,D", "--seedy", f"0-{a.behy_doplnkove - 1}", "--rozpocet", "1000",
                "--referencia", str(REFERENCIA), "--nadpis", f"Ablácia: operátory {op}, pokuta {pen}"]))
    if "rozpocet" in a.casti:
        for b in ROZPOCTY:
            out.append((f"rozpočet {b}", VYSTUP / "rozpocet" / f"b{b}", [
                "--metody", "nahodne,ils,mga", "--generator", "v2", "--penalizacia", "miera",
                "--skupiny", "S,D", "--seedy", f"0-{a.behy_doplnkove - 1}", "--rozpocet", str(b),
                "--referencia", str(REFERENCIA), "--nadpis", f"Citlivosť na rozpočet: {b} vyhodnotení"]))
    if "alfa" in a.casti:
        for al in ALFY:
            out.append((f"α = {al}", VYSTUP / "alfa" / f"a{al}", [
                "--metody", "greedy,ils,mga", "--penalizacia", "miera", "--alfa", str(al),
                "--seedy", f"0-{a.behy_doplnkove - 1}", "--rozpocet", "1000",
                "--referencia", str(VYSTUP / f"referencia_alfa{al}.csv"),
                "--nadpis", f"Citlivosť na α = {al} min"]))
    return [(p, d, args + spolocne) for p, d, args in out]


def spusti(a) -> None:
    t = time.perf_counter()
    for popis, priecinok, args in behy(a):
        print(f"\n=== {popis} → {priecinok} ({time.perf_counter() - t:.0f} s)", flush=True)
        prikaz = [sys.executable, str(KOREN / "scripts" / "run_experiments.py"),
                  "--vystup", str(priecinok)] + args
        if subprocess.run(prikaz, cwd=KOREN).returncode != 0:
            raise SystemExit(f"časť „{popis}“ skončila s chybou")
    print(f"\nVšetky časti hotové za {time.perf_counter() - t:.0f} s", flush=True)


# ---------------------------------------------------------------- súhrn

def _nacitaj(priecinok: Path) -> pd.DataFrame | None:
    if not (priecinok / "experimenty.csv").is_file():
        return None
    df, _ = RE.nacitaj_vysledky(priecinok)
    return df


def _riadok_kvality(x: pd.DataFrame, nahodna: bool) -> list[str]:
    b = RE._blok(x, nahodna)
    return [RE._fmt(b["pripustne"], 0, True), RE._fmt(b["median"], 1, True),
            f"{RE._fmt(b['q1'], 1)} – {RE._fmt(b['q3'], 1)}", RE._fmt(b["uspesnost"], 0, True),
            RE._fmt(b["sigma"]), RE._fmt(b["cas"], 2)]


def suhrn_hlavne(df: pd.DataFrame) -> list[str]:
    metody = [m for m in RE.PORADIE_METOD if m in set(df.metoda)]
    poradie = ["greedy", "nahodne", "ils", "mga", "ivr", "ga"]
    metody = [m for m in poradie if m in metody]
    seedy = df[df.metoda != "greedy"].seed.nunique()
    md = ["## 1. Hlavné porovnanie", "",
          f"{df.instancia.nunique()} testovacích inštancií (všetky riešiteľné), greedy 1 beh, "
          f"ostatné metódy {seedy} behov, 1 000 vyhodnotení, pokuta podľa miery porušenia "
          "(μ = 100 min). Náhodné hľadanie používa generátor v2; IV-R a GA sú verzie 3 "
          "(operátory v1). Úplné tabuľky: `results/final/hlavne/experimenty_summary.md`.", "",
          "### Kvalita, stabilita a čas", ""]
    riadky = []
    for m in metody:
        for sk in RE.SKUPINY + ["spolu"]:
            x = df[df.metoda == m] if sk == "spolu" else df[(df.metoda == m) & (df.skupina == sk)]
            riadky.append([RE.NAZVY[m], sk] + _riadok_kvality(x, m != "greedy"))
    md += [RE._tabulka(["metóda", "skupina", "prípustné", "medián Δ", "IQR Δ [%]", "úspešnosť",
                        "σ f [min]", "medián času [s]"], riadky), ""]

    md += ["### Friedmanov test (priemerné poradie, 1 = najlepšia)", ""]
    riadky = []
    for sk in RE.SKUPINY + [None]:
        fr = RE.friedman(df, metody, sk)
        riadky.append([sk or "spolu", str(fr["n"]), RE._fmt(fr["chi2"], 1), RE._p(fr["p"])]
                      + [RE._fmt(fr["poradie"].get(m, math.nan), 2) for m in metody])
    md += [RE._tabulka(["skupina", "inštancií", "χ²", "p"] + [RE.NAZVY[m] for m in metody], riadky), ""]

    w_holm = {sk or "spolu": RE.wilcoxon_holm(df, metody, sk) for sk in RE.SKUPINY + [None]}
    md += ["### Wilcoxon s Holmovou korekciou – vlastné prístupy proti ostatným", "",
           "Lepšia / horšia = počet inštancií s menším / väčším mediánom Δ; p_Holm cez všetkých "
           "15 dvojíc metód v skupine.", ""]
    riadky = []
    dvojice = [("ils", r) for r in ("greedy", "nahodne", "ivr", "ga")] + \
              [("mga", r) for r in ("greedy", "nahodne", "ivr", "ga", "ils")]
    for m, ref_m in dvojice:
        if m in metody and ref_m in metody:
            for sk in RE.SKUPINY + ["spolu"]:
                w = w_holm[sk][(m, ref_m)]
                riadky.append([f"{RE.NAZVY[m]} vs. {RE.NAZVY[ref_m]}", sk, f"{w['lepsia']} / {w['horsia']}",
                               RE._p(w["p_holm"]), "áno" if w["vyznamne_lepsia"] else "nie"])
    md += [RE._tabulka(["dvojica", "skupina", "lepšia / horšia", "p_Holm", "významne lepšia"], riadky), ""]

    md += ["### Kritériá vhodnosti (stanovené vopred)", ""]
    krit = RE.kriteria(df, metody, w_holm)
    md += [RE._tabulka(["metóda", "kritérium", "hodnota", "splnené"],
                       [[RE.NAZVY[k["metoda"]], k["kriterium"], k["hodnota"],
                         "–" if k["splnene"] is None else ("áno" if k["splnene"] else "nie")]
                        for k in krit]), ""]
    md += ["### Správanie metód", ""] + RE._spravanie_v4(df, metody) + [""]
    return md


def suhrn_ablacia() -> tuple[list[str], pd.DataFrame | None]:
    casti = []
    for op, pen in ABLACIA:
        df = _nacitaj(VYSTUP / "ablacia" / f"{op}_{pen}")
        if df is not None:
            casti.append(df.assign(konfig=f"{op} + {pen}"))
    if not casti:
        return [], None
    ab = pd.concat(casti, ignore_index=True)
    md = ["## 2. Ablácia: operátory a generátor (v1 / v2) × pokuta (počet / miera)", "",
          f"ILS a mGA, {ab.instancia.nunique()} inštancií S a D, "
          f"{ab.seed.nunique()} seedov, 1 000 vyhodnotení. v1 = operátory a generátor 3. fázy, "
          "v2 = iba dekódovateľné úseky (kap. 4.3); pocet = g = f + λ·V, miera = navyše μ·M.", ""]
    riadky = []
    for m in ("ils", "mga"):
        for op, pen in ABLACIA:
            for sk in ("S", "D", "spolu"):
                x = ab[(ab.metoda == m) & (ab.konfig == f"{op} + {pen}")]
                if sk != "spolu":
                    x = x[x.skupina == sk]
                if len(x):
                    b = RE._blok(x, True)
                    riadky.append([RE.NAZVY[m], f"{op} + {pen}", sk, RE._fmt(b["pripustne"], 1, True),
                                   RE._fmt(b["median"], 1, True), RE._fmt(b["uspesnost"], 0, True),
                                   RE._fmt(100 * x.podiel_nedekodovatelnych.mean(), 1, True),
                                   RE._fmt(b["cas"], 2)])
    md += [RE._tabulka(["metóda", "operátory + pokuta", "skupina", "prípustné", "medián Δ",
                        "úspešnosť", "nedekódovateľní kandidáti", "medián času [s]"], riadky), ""]
    # párové porovnanie s plnou verziou (v2 + miera)
    md += ["Wilcoxon (mediány Δ na inštanciu, S a D spolu): plná verzia v2 + miera proti "
           "ostatným kombináciám, Holmova korekcia cez 3 porovnania na metódu.", ""]
    riadky = []
    for m in ("ils", "mga"):
        x = ab[ab.metoda == m]
        vys = []
        for op, pen in ABLACIA[:-1]:
            y = pd.concat([x[x.konfig == "v2 + miera"].assign(metoda="plna"),
                           x[x.konfig == f"{op} + {pen}"].assign(metoda="ina")])
            vys.append((f"{op} + {pen}", RE.wilcoxon(y, "plna", "ina")))
        for (k, w), ph in zip(vys, RE.holm([w["p"] for _, w in vys])):
            riadky.append([RE.NAZVY[m], f"v2 + miera vs. {k}", f"{w['lepsia']} / {w['horsia']}",
                           RE._p(ph), "áno" if ph < RE.ALFA and w["lepsia"] > w["horsia"] else "nie"])
    md += [RE._tabulka(["metóda", "porovnanie", "lepšia / horšia", "p_Holm", "v2 + miera významne lepšia"],
                       riadky), ""]
    return md, ab


def suhrn_rozpocet() -> tuple[list[str], pd.DataFrame | None]:
    casti = []
    for b in ROZPOCTY:
        df = _nacitaj(VYSTUP / "rozpocet" / f"b{b}")
        if df is not None:
            casti.append(df.assign(rozpocet_behu=b))
    if not casti:
        return [], None
    rz = pd.concat(casti, ignore_index=True)
    md = ["## 3. Citlivosť na rozpočet", "",
          f"Náhodné hľadanie (generátor v2), ILS a mGA, {rz.instancia.nunique()} inštancií S a D, "
          f"{rz.seed.nunique()} seedov.", ""]
    riadky = []
    for m in ("nahodne", "ils", "mga"):
        for b in ROZPOCTY:
            for sk in ("S", "D"):
                x = rz[(rz.metoda == m) & (rz.rozpocet_behu == b) & (rz.skupina == sk)]
                if len(x):
                    bl = RE._blok(x, True)
                    riadky.append([RE.NAZVY[m], str(b), sk, RE._fmt(bl["pripustne"], 1, True),
                                   RE._fmt(bl["median"], 1, True), RE._fmt(bl["uspesnost"], 0, True),
                                   RE._fmt(bl["cas"], 2)])
    md += [RE._tabulka(["metóda", "rozpočet", "skupina", "prípustné", "medián Δ", "úspešnosť",
                        "medián času [s]"], riadky), ""]
    md += ["Poradie metód podľa Friedmana (priemerné poradie, S a D spolu):", ""]
    riadky = []
    for b in ROZPOCTY:
        x = rz[rz.rozpocet_behu == b]
        fr = RE.friedman(x, ["nahodne", "ils", "mga"])
        riadky.append([str(b), RE._p(fr["p"])] + [RE._fmt(fr["poradie"].get(m, math.nan), 2)
                                                  for m in ("nahodne", "ils", "mga")])
    md += [RE._tabulka(["rozpočet", "p", "náhodné", "ILS", "mGA"], riadky), ""]
    return md, rz


def suhrn_alfa() -> tuple[list[str], pd.DataFrame | None]:
    casti = []
    for al in ALFY:
        df = _nacitaj(VYSTUP / "alfa" / f"a{al}")
        if df is not None:
            casti.append(df.assign(alfa_behu=al))
    if not casti:
        return [], None
    af = pd.concat(casti, ignore_index=True)
    md = ["## 4. Citlivosť na penalizáciu prestupu α", "",
          f"Greedy, ILS a mGA, {af.instancia.nunique()} inštancií, {af[af.metoda != 'greedy'].seed.nunique()} "
          "seedov; Δ voči referencii prepočítanej pre každé α. Prestupy a čas cesty (bez penalizácie) sú "
          "priemery cez prípustné behy; pre referenciu cez inštancie.", ""]
    riadky = []
    for al in ALFY:
        ref = pd.read_csv(VYSTUP / f"referencia_alfa{al}.csv")
        ref_f = pd.to_numeric(ref.f_opt, errors="coerce")
        ok = np.isfinite(ref_f)
        cas_ref = (ref_f - al * ref.prestupy)[ok].mean()
        riadky.append([str(al), "referencia", "100 %", "0,0 %", RE._fmt(ref.prestupy[ok].mean(), 2),
                       RE._fmt(cas_ref, 1)])
        for m in ("greedy", "ils", "mga"):
            x = af[(af.metoda == m) & (af.alfa_behu == al)]
            if len(x):
                bl = RE._blok(x, m != "greedy")
                pr = x[x.pripustny == 1]
                cas = (pr.f - al * pr.prestupy).mean()
                riadky.append([str(al), RE.NAZVY[m], RE._fmt(bl["pripustne"], 1, True),
                               RE._fmt(bl["median"], 1, True), RE._fmt(pr.prestupy.mean(), 2),
                               RE._fmt(cas, 1)])
    md += [RE._tabulka(["α [min]", "metóda", "prípustné", "medián Δ", "priem. prestupy",
                        "priem. čas cesty [min]"], riadky), ""]
    return md, af


def grafy(ab, rz, af) -> None:
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib nie je nainštalovaný – grafy sa preskočia")
        return

    if ab is not None:
        fig, axy = plt.subplots(1, 2, figsize=(10, 4.2))
        konfigy = [f"{op} + {pen}" for op, pen in ABLACIA]
        sirka = 0.2
        for ax, (stlpec, nazov) in zip(axy, [("pripustne", "prípustné behy [%]"),
                                             ("uspesnost", "úspešnosť – nájdené optimum [%]")]):
            for i, k in enumerate(konfigy):
                hodnoty = []
                for m in ("ils", "mga"):
                    for sk in ("S", "D"):
                        x = ab[(ab.metoda == m) & (ab.konfig == k) & (ab.skupina == sk)]
                        hodnoty.append(RE._blok(x, True)[stlpec] if len(x) else math.nan)
                ax.bar(np.arange(4) + (i - 1.5) * sirka, hodnoty, sirka, label=k)
            ax.set_xticks(range(4), ["ILS S", "ILS D", "mGA S", "mGA D"])
            ax.set_ylabel(nazov)
            ax.set_ylim(0, 105)
            ax.grid(axis="y", alpha=0.3)
        h, l = axy[0].get_legend_handles_labels()
        fig.legend(h, l, loc="lower center", ncol=4, fontsize=8, title="operátory + pokuta",
                   title_fontsize=8)
        fig.suptitle("Ablácia: prínos operátorov v2 a pokuty podľa miery porušenia")
        fig.tight_layout(rect=(0, 0.1, 1, 1))
        fig.savefig(VYSTUP / "ablacia.png", dpi=150)
        plt.close(fig)

    if rz is not None:
        fig, axy = plt.subplots(1, 2, figsize=(10, 3.8), sharey=True)
        for ax, sk in zip(axy, ("S", "D")):
            for m in ("nahodne", "ils", "mga"):
                y = [RE._blok(rz[(rz.metoda == m) & (rz.rozpocet_behu == b) & (rz.skupina == sk)], True)["uspesnost"]
                     for b in ROZPOCTY]
                ax.plot(ROZPOCTY, y, marker="o", label=RE.NAZVY[m])
            ax.set_xscale("log")
            ax.set_xticks(ROZPOCTY, [str(b) for b in ROZPOCTY])
            ax.minorticks_off()
            ax.set_title(sk)
            ax.set_xlabel("rozpočet vyhodnotení")
            ax.grid(alpha=0.3)
        axy[0].set_ylabel("úspešnosť – nájdené optimum [%]"); axy[0].set_ylim(0, 105)
        axy[-1].legend()
        fig.suptitle("Citlivosť na rozpočet")
        fig.tight_layout()
        fig.savefig(VYSTUP / "citlivost_rozpocet.png", dpi=150)
        plt.close(fig)

    if af is not None:
        fig, axy = plt.subplots(1, 2, figsize=(10, 3.8))
        for m in ("greedy", "ils", "mga"):
            pr = [af[(af.metoda == m) & (af.alfa_behu == al) & (af.pripustny == 1)].prestupy.mean() for al in ALFY]
            usp = [RE._blok(af[(af.metoda == m) & (af.alfa_behu == al)], m != "greedy")["uspesnost"]
                   for al in ALFY]
            axy[0].plot(ALFY, pr, marker="o", label=RE.NAZVY[m])
            axy[1].plot(ALFY, usp, marker="o", label=RE.NAZVY[m])
        ref_pr = []
        for al in ALFY:
            ref = pd.read_csv(VYSTUP / f"referencia_alfa{al}.csv")
            ok = np.isfinite(pd.to_numeric(ref.f_opt, errors="coerce"))
            ref_pr.append(ref.prestupy[ok].mean())
        axy[0].plot(ALFY, ref_pr, marker="s", linestyle="--", color="black", label="optimum")
        axy[0].set_ylabel("priemerný počet prestupov")
        axy[1].set_ylabel("úspešnosť – nájdené optimum [%]")
        axy[1].set_ylim(0, 105)
        for ax in axy:
            ax.set_xlabel("α [min]")
            ax.set_xticks(ALFY)
            ax.grid(alpha=0.3)
        axy[0].legend()
        fig.suptitle("Citlivosť na penalizáciu prestupu α")
        fig.tight_layout()
        fig.savefig(VYSTUP / "citlivost_alfa.png", dpi=150)
        plt.close(fig)


def suhrn() -> None:
    md = ["# Finálny experiment (4. fáza)", "",
          "Vygenerované skriptom `scripts/run_final.py` z výsledkov v `results/final/<časť>/`. "
          "Δ = (f − f_opt) / f_opt · 100 % voči presnému optimu (RAPTOR); neprípustný beh má Δ = ∞. "
          "Úspešnosť = podiel behov s f − f_opt ≤ 0,01 min. Podiel prípustných iba na riešiteľných "
          "inštanciách. Vo všetkých častiach skontrolované, že žiadny beh nemá f < f_opt.", ""]
    hl = _nacitaj(VYSTUP / "hlavne")
    if hl is not None:
        md += suhrn_hlavne(hl)
        for g in ("odchylka_box.png", "konvergencia.png"):
            if (VYSTUP / "hlavne" / g).is_file():
                shutil.copyfile(VYSTUP / "hlavne" / g, VYSTUP / g)
    md_ab, ab = suhrn_ablacia()
    md_rz, rz = suhrn_rozpocet()
    md_af, af = suhrn_alfa()
    md += md_ab + md_rz + md_af
    md += ["## Grafy", "",
           "- `odchylka_box.png` – Δ prípustných behov podľa metódy a skupiny (hlavné porovnanie)",
           "- `konvergencia.png` – medián Δ podľa počtu vyhodnotení (hlavné porovnanie)",
           "- `ablacia.png` – prípustné behy a úspešnosť pre kombinácie operátorov a pokuty",
           "- `citlivost_rozpocet.png` – úspešnosť pri rozpočte 250 / 1 000 / 4 000",
           "- `citlivost_alfa.png` – počet prestupov a úspešnosť pre α ∈ {0, 3, 5, 10}", ""]
    (VYSTUP / "summary.md").write_text("\n".join(md), encoding="utf-8", newline="\n")
    grafy(ab, rz, af)
    print(f"Uložené: {VYSTUP / 'summary.md'} a grafy v {VYSTUP}")


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--casti", default=",".join(CASTI), help="čiarkou oddelené časti: " + ", ".join(CASTI))
    ap.add_argument("--procesy", type=int, default=1, help="počet paralelných procesov")
    ap.add_argument("--behy", type=int, default=20, help="seedy hlavného porovnania (0 .. n−1)")
    ap.add_argument("--behy-doplnkove", type=int, default=10, help="seedy ablácie a citlivosti")
    ap.add_argument("--iba-suhrn", action="store_true", help="iba súhrn a grafy z hotových CSV")
    a = ap.parse_args()
    a.casti = [c.strip() for c in a.casti.split(",") if c.strip()]
    nezname = set(a.casti) - set(CASTI)
    if nezname:
        raise SystemExit(f"neznáme časti {sorted(nezname)}; dostupné: {CASTI}")
    if a.iba_suhrn:
        obnov_suhrny_casti(a)
    else:
        spusti(a)
    suhrn()
    return 0


def obnov_suhrny_casti(a) -> None:
    """Pri --iba-suhrn prepočíta aj experimenty_summary.md a grafy každej hotovej časti."""
    for popis, priecinok, args in behy(a):
        if (priecinok / "experimenty.csv").is_file():
            ref = Path(args[args.index("--referencia") + 1])
            nadpis = args[args.index("--nadpis") + 1]
            print(f"súhrn: {popis}", flush=True)
            RE.suhrn(priecinok, ref, nadpis)


if __name__ == "__main__":
    sys.exit(main())
