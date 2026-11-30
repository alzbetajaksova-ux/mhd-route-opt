"""Experiment 3. fázy: greedy, náhodné hľadanie, IV-R a GA na všetkých inštanciách.

Greedy beží raz, náhodné metódy so seedmi 0 .. behy−1, všetky s rovnakým rozpočtom
vyhodnotení. Odchýlka od optima Δ = f − f_opt sa počíta z results/referencia.csv
(osoba C). Ak súbor chýba, Δ sa v súhrne počíta od najlepšieho známeho riešenia
(najmenšie f prípustného behu ktorejkoľvek metódy) a súhrn to uvedie.

Vytvorí:
    results/experimenty.csv          – riadok za každý beh
    results/konvergencia.csv         – najlepšie g po 10, 20, 50, 100, 200, 500, 1 000 vyhodnoteniach
    results/experimenty_summary.md   – tabuľky, Wilcoxonov test, kritériá vhodnosti
    results/konvergencia.png         – medián Δ [%] podľa počtu vyhodnotení
    results/odchylka_box.png         – Δ [%] podľa metódy a skupiny

Spustenie (z koreňa repozitára):
    python scripts/run_experiments.py                       # plný experiment
    python scripts/run_experiments.py --procesy 4           # paralelne (časy behov sú hrubšie)
    python scripts/run_experiments.py --metody greedy,nahodne,ga --behy 3 \
        --instancie K01-ut0730,S01-ut0730,D01-ut0730        # rýchla skúška
    python scripts/run_experiments.py --iba-suhrn           # iba súhrn a grafy z CSV

Ak results/referencia.csv príde až po experimente, stačí --iba-suhrn: doplní f_opt,
delta_min, delta_pct a uspech do results/experimenty.csv (behy sú deterministické,
netreba ich opakovať), urobí kontrolu f < f_opt a prepočíta súhrn aj grafy.

Ak niektorý prípustný beh dá f < f_opt − 0,01, skript skončí s chybou
(chyba v referencii alebo v modeli).
"""

import argparse
import csv
import json
import math
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd

from mhd.evaluate import Hodnotitel
from mhd.gtfs import CestovnyPoriadok
from mhd.instances import kod_casu, nacitaj_instancie, skupina
from mhd.metody import METODY
from mhd.metody.zaklad import VysledokMetody
from mhd.model import Poziadavka
from mhd.params import Parametre

KOREN = Path(__file__).resolve().parent.parent
SKUPINY = ["K", "S", "D"]
CASY = ["ut0730", "ut1300", "so2200"]
PORADIE_METOD = ["greedy", "nahodne", "ivr", "ga"]
NAZVY = {"greedy": "greedy", "nahodne": "náhodné", "ivr": "IV-R", "ga": "GA"}
BODY_KONVERGENCIE = [10, 20, 50, 100, 200, 500, 1000]
TOLERANCIA = 0.01   # [min] – úspech aj kontrola f < f_opt
ALFA = 0.05         # hladina Wilcoxonovho testu
SIGMA_NAHODNE_D = 19.0  # [min] – σ f náhodného hľadania na D z 2. fázy (kritérium 4)

STLPCE = [
    "instancia", "skupina", "cas", "metoda", "seed", "f", "g", "pripustny", "prestupy",
    "chodza_m", "pocet_vyhodnoteni", "vyhodnotenie_najlepsieho", "cas_behu_s",
    "podiel_pripustnych", "podiel_nedekodovatelnych", "porusenia", "info",
    "f_opt", "delta_min", "delta_pct", "uspech",
    "kandidat", "podiel_nepripustnych", "porusenia_kandidatov",
]
STLPCE_KONV = ["instancia", "skupina", "cas", "metoda", "seed"] + [f"g_{n}" for n in BODY_KONVERGENCIE]


# ---------------------------------------------------------------- behy

def _json(x) -> str:
    """JSON s inf/nan → None (štandardný JSON nepozná nekonečno)."""
    def cisti(v):
        if isinstance(v, float) and not math.isfinite(v):
            return None
        if isinstance(v, dict):
            return {str(k): cisti(w) for k, w in v.items()}
        if isinstance(v, (list, tuple)):
            return [cisti(w) for w in v]
        return v
    return json.dumps(cisti(x), ensure_ascii=False, sort_keys=True)


def najlepsie_g_po(historia: list[tuple[int, float]], n: int) -> float:
    """Najlepšie g po n vyhodnoteniach z histórie (inf, ak ešte nebolo žiadne)."""
    g = math.inf
    for poradie, hodnota in historia:
        if poradie > n:
            break
        g = hodnota
    return g


def nacitaj_referenciu(cesta: Path) -> dict[str, float] | None:
    """{instancia: f_opt} z results/referencia.csv alebo None, ak súbor nie je."""
    if not cesta.is_file():
        return None
    ref = pd.read_csv(cesta)
    if not {"instancia", "f_opt"} <= set(ref.columns):
        raise SystemExit(f"{cesta}: chýba stĺpec instancia alebo f_opt")
    return {i: float(f) for i, f in zip(ref.instancia, pd.to_numeric(ref.f_opt, errors="coerce"))}


def delta(f: float, pripustny: bool, f_opt: float | None) -> tuple:
    """(delta_min, delta_pct, uspech) prípustného behu; pri neprípustnom ('', '', 0).

    Bez referencie (f_opt None) alebo bez prípustnej trasy (f_opt = inf) sú
    všetky tri hodnoty prázdne.
    """
    if f_opt is None or not math.isfinite(f_opt):
        return "", "", ""
    if not pripustny:
        return "", "", 0
    d = f - f_opt
    pct = 100 * d / f_opt if f_opt > 0 else (0.0 if abs(d) <= TOLERANCIA else math.inf)
    return round(d, 4), round(pct, 4), int(d <= TOLERANCIA)


def riadok(p: Poziadavka, v: VysledokMetody, seed, f_opt: float | None) -> dict:
    h = v.hodnotenie
    n = v.pocet_vyhodnoteni
    d_min, d_pct, uspech = delta(h.f, h.pripustny, f_opt)
    return {
        "instancia": p.id, "skupina": skupina(p.id), "cas": kod_casu(p.id),
        "metoda": v.metoda, "seed": seed,
        "f": round(h.f, 4), "g": round(h.g, 4), "pripustny": int(h.pripustny),
        "prestupy": h.prestupy, "chodza_m": round(h.chodza_m, 1),
        "pocet_vyhodnoteni": n, "vyhodnotenie_najlepsieho": v.vyhodnotenie_najlepsieho,
        "cas_behu_s": round(v.cas_behu_s, 4),
        "podiel_pripustnych": round(v.pocet_pripustnych / n, 4),
        "podiel_nedekodovatelnych": round(v.pocet_nedekodovatelnych / n, 4),
        "porusenia": ";".join(h.porusenia),
        "info": _json(v.info),
        "f_opt": "" if f_opt is None else f_opt,
        "delta_min": d_min, "delta_pct": d_pct, "uspech": uspech,
        "kandidat": _json([[u.linka, u.nastup, u.vystup] for u in v.kandidat.useky]),
        "podiel_nepripustnych": round(v.pocet_nepripustnych / n, 4),
        "porusenia_kandidatov": ";".join(f"{k}:{c}" for k, c in sorted(v.porusenia.items())),
    }


def riadok_konvergencie(p: Poziadavka, v: VysledokMetody, seed) -> dict:
    r = {"instancia": p.id, "skupina": skupina(p.id), "cas": kod_casu(p.id),
         "metoda": v.metoda, "seed": seed}
    for n in BODY_KONVERGENCIE:
        r[f"g_{n}"] = round(najlepsie_g_po(v.historia, n), 4)
    return r


# stav procesu (pri paralelnom behu má každý proces vlastný cestovný poriadok)
_CP: CestovnyPoriadok | None = None


def _inicializuj(gtfs: str) -> None:
    global _CP
    _CP = CestovnyPoriadok.nacitaj(gtfs)


def behy_instancie(p: Poziadavka, metody: list[str], behy: int, rozpocet: int,
                   f_opt: float | None) -> tuple[list[dict], list[dict]]:
    """Všetky behy všetkých metód na jednej inštancii (greedy raz, ostatné `behy`-krát)."""
    par = Parametre()
    hod = Hodnotitel(_CP, par)
    riadky, konv = [], []
    for m in metody:
        seedy = [""] if m == "greedy" else range(behy)
        for seed in seedy:
            v = METODY[m](hod, _CP, p, par, rozpocet=rozpocet, seed=0 if seed == "" else seed)
            riadky.append(riadok(p, v, seed, f_opt))
            konv.append(riadok_konvergencie(p, v, seed))
    return riadky, konv


def skontroluj_optimum(riadky: list[dict]) -> None:
    """Skončí s chybou, ak má prípustný beh f menšie ako f_opt − TOLERANCIA."""
    zle = [r for r in riadky
           if r["pripustny"] and r["f_opt"] != "" and math.isfinite(float(r["f_opt"]))
           and r["f"] < float(r["f_opt"]) - TOLERANCIA]
    if zle:
        for r in zle[:10]:
            print(f"  CHYBA: {r['instancia']} {r['metoda']} seed {r['seed']}: "
                  f"f = {r['f']} < f_opt = {r['f_opt']}; kandidát {r['kandidat']}")
        raise SystemExit("Experiment zastavený: metóda našla f < f_opt "
                         "(chyba v referencii alebo v modeli).")


def spusti(a, vystup: Path) -> None:
    t = time.perf_counter()
    metody = [m.strip() for m in a.metody.split(",") if m.strip()]
    nezname = [m for m in metody if m not in METODY]
    if nezname:
        raise SystemExit(f"neznáme metódy {nezname}; dostupné: {sorted(METODY)}")
    instancie = nacitaj_instancie(a.subor_instancii)
    if a.instancie:
        vyber = {i.strip() for i in a.instancie.split(",")}
        instancie = [p for p in instancie if p.id in vyber]
        if len(instancie) != len(vyber):
            raise SystemExit(f"nenašli sa inštancie: {sorted(vyber - {p.id for p in instancie})}")
    ref = nacitaj_referenciu(Path(a.referencia))
    if ref is None:
        print(f"Referencia {a.referencia} neexistuje – Δ sa v súhrne počíta od najlepšieho "
              "známeho riešenia, kontrola f < f_opt sa nerobí.")
    else:
        chyba = [p.id for p in instancie if p.id not in ref]
        if chyba:
            raise SystemExit(f"referencia nemá inštancie {chyba}")

    print(f"{len(instancie)} inštancií, metódy {metody}, behy {a.behy}, rozpočet {a.rozpocet}, "
          f"procesy {a.procesy}", flush=True)
    vystup.mkdir(parents=True, exist_ok=True)
    csv_cesta, konv_cesta = vystup / "experimenty.csv", vystup / "konvergencia.csv"
    ulohy = [(p, metody, a.behy, a.rozpocet, None if ref is None else ref[p.id]) for p in instancie]

    with open(csv_cesta, "w", newline="", encoding="utf-8") as f1, \
         open(konv_cesta, "w", newline="", encoding="utf-8") as f2:
        w1 = csv.DictWriter(f1, fieldnames=STLPCE)
        w2 = csv.DictWriter(f2, fieldnames=STLPCE_KONV)
        w1.writeheader()
        w2.writeheader()

        def zapis(i, p, vysledok):
            riadky, konv = vysledok
            w1.writerows(riadky)
            w2.writerows(konv)
            f1.flush()
            f2.flush()
            print(f"  [{i:2d}/{len(instancie)}] {p.id}  ({time.perf_counter() - t:.0f} s)", flush=True)
            skontroluj_optimum(riadky)

        if a.procesy <= 1:
            _inicializuj(a.gtfs)
            for i, u in enumerate(ulohy, 1):
                zapis(i, u[0], behy_instancie(*u))
        else:
            with ProcessPoolExecutor(a.procesy, initializer=_inicializuj, initargs=(a.gtfs,)) as ex:
                buduce = [ex.submit(behy_instancie, *u) for u in ulohy]
                for i, (u, b) in enumerate(zip(ulohy, buduce), 1):  # zápis v poradí inštancií
                    zapis(i, u[0], b.result())
    print(f"Hotovo za {time.perf_counter() - t:.0f} s. Uložené: {csv_cesta}, {konv_cesta}")


# ---------------------------------------------------------------- súhrn

def _fmt(x, des=1, pct=False) -> str:
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "–"
    if isinstance(x, float) and math.isinf(x):
        return "∞"
    s = f"{x:.{des}f}"
    if s.startswith("-") and float(s) == 0:  # -0,0 z zaokrúhlenia f_opt na 6 desatinných miest
        s = s[1:]
    return s.replace(".", ",") + (" %" if pct else "")


def _tabulka(hlavicka: list[str], riadky: list[list[str]]) -> str:
    out = ["| " + " | ".join(hlavicka) + " |", "|" + "---|" * len(hlavicka)]
    out += ["| " + " | ".join(r) + " |" for r in riadky]
    return "\n".join(out)


def priprav(df: pd.DataFrame) -> tuple[pd.DataFrame, str]:
    """Doplní stĺpce ref (f_ref), d_pct (Δ [%], inf pri neprípustnom behu) a usp (úspech).

    Ak CSV nemá f_opt, f_ref je najlepšie známe f (minimum f prípustných
    behov ktorejkoľvek metódy na inštancii).
    """
    df = df.copy()
    for c in ("f", "g", "f_opt"):
        df[c] = pd.to_numeric(df[c], errors="coerce")
    if df.f_opt.notna().any():
        ref, zdroj = df.f_opt, "presné optimum f_opt z `results/referencia.csv` (RAPTOR)"
    else:
        best = df[df.pripustny == 1].groupby("instancia").f.min()
        ref = df.instancia.map(best).fillna(np.inf)
        zdroj = ("**najlepšie známe riešenie** (najmenšie f prípustného behu ktorejkoľvek "
                 "metódy) – `results/referencia.csv` ešte nebol k dispozícii")
    df["ref"] = ref
    d = df.f - df.ref
    with np.errstate(divide="ignore", invalid="ignore"):
        pct = np.where(df.ref > 0, 100 * d / df.ref, np.where(d.abs() <= TOLERANCIA, 0.0, np.inf))
    ok = (df.pripustny == 1) & np.isfinite(df.ref)
    df["d_pct"] = np.where(ok, pct, np.inf)
    df.loc[~np.isfinite(df.ref), "d_pct"] = np.nan  # pre inštanciu neexistuje prípustná trasa
    df["usp"] = ok & (d <= TOLERANCIA)
    return df, zdroj


def _sigma_cez_seedy(x: pd.DataFrame) -> float:
    pr = x[x.pripustny == 1]
    s = pr.groupby("instancia").f.std(ddof=0)
    return s.mean() if len(s) else math.nan


def kvantil(hodnoty, q: float) -> float:
    """Kvantil s lineárnou interpoláciou, ktorý zvládne aj inf (neprípustné behy).

    Ak kvantil padne medzi konečnú hodnotu a inf alebo medzi dve inf, je inf.
    """
    v = np.sort(np.asarray(hodnoty, dtype=float))
    if not len(v):
        return math.nan
    poz = q * (len(v) - 1)
    i, j = math.floor(poz), math.ceil(poz)
    if math.isinf(v[j]):  # v je zoradené, takže stačí horná hodnota
        return math.inf
    return float(v[i] + (v[j] - v[i]) * (poz - i))


def _blok(x: pd.DataFrame, nahodna: bool) -> dict:
    d = x.d_pct.dropna()
    return {
        "behov": len(x),
        "pripustne": 100 * x.pripustny.mean(),
        "median": kvantil(d, 0.5),
        "q1": kvantil(d, 0.25),
        "q3": kvantil(d, 0.75),
        "uspesnost": 100 * x.usp.mean(),
        "sigma": _sigma_cez_seedy(x) if nahodna else math.nan,
        "cas": x.cas_behu_s.median(),
        "najlepsie_v": x.vyhodnotenie_najlepsieho.median(),
    }


def _riadok_bloku(b: dict) -> list[str]:
    return [str(b["behov"]), _fmt(b["pripustne"], 0, True), _fmt(b["median"], 1, True),
            f"{_fmt(b['q1'], 1)} – {_fmt(b['q3'], 1)}", _fmt(b["uspesnost"], 0, True),
            _fmt(b["sigma"]), _fmt(b["cas"], 3), _fmt(b["najlepsie_v"], 0)]


HLAVICKA = ["behov", "prípustné", "medián Δ", "IQR Δ [%]", "úspešnosť", "σ f [min]",
            "medián času [s]", "medián vyhodnotenia s najlepším"]


def _median_na_instanciu(df: pd.DataFrame, m: str) -> pd.Series:
    return df[df.metoda == m].groupby("instancia").d_pct.apply(lambda d: kvantil(d.dropna(), 0.5))


def wilcoxon(df: pd.DataFrame, a: str, b: str, sk: str | None = None) -> dict:
    """Párový Wilcoxonov test mediánov Δ [%] na inštanciu medzi metódami a a b.

    Neprípustný beh má Δ = inf; pre test sa inf nahradí číslom väčším ako každé
    konečné Δ (test je poradový, takže na veľkosti nezáleží). Dvojice s rovnakým
    mediánom (aj oba inf) sa vynechajú (zero_method='wilcox').
    """
    from scipy.stats import wilcoxon as test

    x = df if sk is None else df[df.skupina == sk]
    ma, mb = _median_na_instanciu(x, a), _median_na_instanciu(x, b)
    spolu = pd.concat([ma, mb], axis=1, keys=["a", "b"]).dropna()
    hodnoty = spolu.to_numpy().ravel()
    konecne = hodnoty[np.isfinite(hodnoty)]
    velke = (np.abs(konecne).max() if len(konecne) else 0.0) * 10 + 1000
    va, vb = spolu.a.replace(np.inf, velke), spolu.b.replace(np.inf, velke)
    rozdiel = va - vb
    lepsia, horsia = int((rozdiel < -1e-9).sum()), int((rozdiel > 1e-9).sum())
    if lepsia + horsia == 0:
        p = 1.0
    else:
        p = float(test(va, vb, zero_method="wilcox").pvalue)
    return {"n": len(spolu), "lepsia": lepsia, "horsia": horsia, "p": p,
            "vyznamne_lepsia": p < ALFA and lepsia > horsia}


def _info_priemery(df: pd.DataFrame, m: str, kluce: list[str]) -> dict:
    x = df[df.metoda == m]
    infos = [json.loads(i) for i in x["info"].fillna("{}")]
    return {k: float(np.mean([i.get(k, 0) or 0 for i in infos])) if infos else 0.0 for k in kluce}


def _p(p: float) -> str:
    return f"{p:.2g}".replace(".", ",")


def doplnit_referenciu(csv_cesta: Path, referencia: Path) -> None:
    """Doplní f_opt, delta_min, delta_pct a uspech do hotového experimenty.csv.

    Behy sú deterministické, takže keď referencia príde až po experimente,
    netreba ich opakovať. Zároveň skontroluje, že žiadny prípustný beh nemá
    f < f_opt − TOLERANCIA (inak skončí s chybou a CSV nezmení).
    """
    ref = nacitaj_referenciu(referencia)
    if ref is None:
        return
    with open(csv_cesta, newline="", encoding="utf-8") as f:
        riadky = list(csv.DictReader(f))
    chyba = sorted({r["instancia"] for r in riadky} - set(ref))
    if chyba:
        raise SystemExit(f"referencia {referencia} nemá inštancie {chyba}")
    for r in riadky:
        f_opt = ref[r["instancia"]]
        pripustny = r["pripustny"] == "1"
        r["f"] = float(r["f"])
        r["pripustny"] = int(pripustny)
        r["f_opt"] = f_opt
        r["delta_min"], r["delta_pct"], r["uspech"] = delta(r["f"], pripustny, f_opt)
    skontroluj_optimum(riadky)
    with open(csv_cesta, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=STLPCE)
        w.writeheader()
        w.writerows(riadky)
    print(f"Referencia {referencia} doplnená do {csv_cesta}")


def suhrn(vystup: Path, referencia: Path | None = None) -> None:
    if referencia is not None:
        doplnit_referenciu(vystup / "experimenty.csv", referencia)
    df = pd.read_csv(vystup / "experimenty.csv", dtype={"seed": "Int64"})
    df, zdroj = priprav(df)
    metody = [m for m in PORADIE_METOD if m in set(df.metoda)]
    nahodne_metody = [m for m in metody if m != "greedy"]
    behy = df[df.metoda != "greedy"].seed.nunique() if nahodne_metody else 1
    rozpocet = int(df[df.metoda != "greedy"].pocet_vyhodnoteni.max()) if nahodne_metody else 0
    bez_trasy = sorted(df[~np.isfinite(df.ref)].instancia.unique())

    md = [
        "# Výsledky experimentu (3. fáza)", "",
        f"{df.instancia.nunique()} inštancií, metódy {', '.join(NAZVY[m] for m in metody)}; "
        f"greedy 1 beh, ostatné {behy} behov (seedy 0 – {behy - 1}) s rozpočtom {rozpocet} "
        "vyhodnotení. Vygenerované skriptom `scripts/run_experiments.py`.", "",
        f"Odchýlka Δ = (f − f_ref) / f_ref · 100 %, kde f_ref je {zdroj}. Neprípustný beh "
        f"má Δ = ∞ (počíta sa do mediánu aj IQR). Úspech = prípustný beh s f − f_ref ≤ "
        f"{_fmt(TOLERANCIA, 2)} min. σ f = priemer cez inštancie zo smerodajnej odchýlky f "
        "prípustných behov cez seedy.", "",
    ]
    if bez_trasy:
        md += [f"Inštancie bez prípustnej trasy (vynechané z Δ): {', '.join(bez_trasy)}.", ""]

    # 1. kvalita, náklady a stabilita podľa metódy a skupiny
    md += ["## Kvalita, náklady a stabilita podľa metódy a skupiny", ""]
    riadky = []
    for m in metody:
        for sk in SKUPINY + ["spolu"]:
            x = df[df.metoda == m] if sk == "spolu" else df[(df.metoda == m) & (df.skupina == sk)]
            if len(x):
                riadky.append([NAZVY[m], sk] + _riadok_bloku(_blok(x, m != "greedy")))
    md += [_tabulka(["metóda", "skupina"] + HLAVICKA, riadky), ""]

    # 2. podľa času odchodu
    md += ["## Podľa času odchodu", ""]
    riadky = []
    for m in metody:
        for sk in SKUPINY:
            for c in CASY:
                x = df[(df.metoda == m) & (df.skupina == sk) & (df.cas == c)]
                if len(x):
                    b = _blok(x, m != "greedy")
                    riadky.append([NAZVY[m], sk, c, _fmt(b["pripustne"], 0, True),
                                   _fmt(b["median"], 1, True), _fmt(b["uspesnost"], 0, True),
                                   _fmt(b["sigma"])])
    md += [_tabulka(["metóda", "skupina", "čas", "prípustné", "medián Δ", "úspešnosť", "σ f [min]"],
                    riadky), ""]

    # 3. Wilcoxonov test
    md += ["## Wilcoxonov párový test", "",
           "Medián Δ [%] cez behy pre každú inštanciu, párovo medzi metódami. „lepšia / horšia“ "
           f"= počet inštancií, kde má prvá metóda menší / väčší medián Δ. Významne lepšia: "
           f"p < {_fmt(ALFA, 2)} a viac inštancií „lepšia“ ako „horšia“.", ""]
    riadky = []
    for a, b in combinations(list(reversed(metody)), 2):
        for sk in SKUPINY + [None]:
            w = wilcoxon(df, a, b, sk)
            riadky.append([f"{NAZVY[a]} vs. {NAZVY[b]}", sk or "spolu", str(w["n"]),
                           str(w["lepsia"]), str(w["horsia"]), _p(w["p"]),
                           "áno" if w["vyznamne_lepsia"] else "nie"])
    md += [_tabulka(["dvojica", "skupina", "inštancií", "lepšia", "horšia", "p",
                     "významne lepšia"], riadky), ""]

    # 4. kritériá vhodnosti
    md += ["## Kritériá vhodnosti", ""]
    sigma_nahodne = _sigma_cez_seedy(df[(df.metoda == "nahodne") & (df.skupina == "D")]) \
        if "nahodne" in metody else math.nan
    riadky = []
    for m in [m for m in ("ivr", "ga") if m in metody]:
        x = df[df.metoda == m]
        pr_k = 100 * x[x.skupina == "K"].pripustny.mean()
        pr_s = 100 * x[x.skupina == "S"].pripustny.mean()
        med = kvantil(x.d_pct.dropna(), 0.5)
        k3, casti = True, []
        for sk in ("S", "D"):
            for ref_m in ("greedy", "nahodne"):
                if ref_m in metody:
                    w = wilcoxon(df, m, ref_m, sk)
                    k3 = k3 and w["vyznamne_lepsia"]
                    casti.append(f"{sk} vs. {NAZVY[ref_m]}: {w['lepsia']}/{w['horsia']}, p = {_p(w['p'])}")
        sig = _sigma_cez_seedy(x[x.skupina == "D"])
        riadky += [
            [NAZVY[m], "1. K a S prípustné v ≥ 95 % behov",
             f"K {_fmt(pr_k, 0, True)}, S {_fmt(pr_s, 0, True)}",
             "áno" if pr_k >= 95 and pr_s >= 95 else "nie"],
            [NAZVY[m], "2. medián Δ ≤ 5 %", _fmt(med, 2, True), "áno" if med <= 5 else "nie"],
            [NAZVY[m], "3. lepšia ako greedy aj náhodné (p < 0,05) v S a D", "; ".join(casti),
             "áno" if k3 else "nie"],
            [NAZVY[m], "4. σ f na D < 19 min",
             f"{_fmt(sig)} min (náhodné v tomto experimente {_fmt(sigma_nahodne)})",
             "áno" if sig < SIGMA_NAHODNE_D else "nie"],
        ]
    md += [_tabulka(["metóda", "kritérium", "hodnota", "splnené"], riadky), ""]

    # 5. správanie metód
    md += ["## Správanie metód (priemer na beh)", ""]
    riadky = []
    for m in metody:
        x = df[df.metoda == m]
        riadky.append([NAZVY[m], _fmt(100 * x.podiel_pripustnych.mean(), 1, True),
                       _fmt(100 * x.podiel_nepripustnych.mean(), 1, True),
                       _fmt(100 * x.podiel_nedekodovatelnych.mean(), 1, True)])
    md += [_tabulka(["metóda", "prípustní kandidáti", "neprípustní", "nedekódovateľní"], riadky), ""]
    for m in metody:
        spolu: dict[str, int] = {}
        for zaznam in df[df.metoda == m].porusenia_kandidatov.fillna(""):
            for kus in str(zaznam).split(";"):
                if kus:
                    k, c = kus.split(":")
                    spolu[k] = spolu.get(k, 0) + int(c)
        vsetkych = df[df.metoda == m].pocet_vyhodnoteni.sum()
        if vsetkych and spolu:
            md.append(f"- {NAZVY[m]} – porušenia kandidátov: " + ", ".join(
                f"{k} {_fmt(100 * v / vsetkych)} %" for k, v in sorted(spolu.items(), key=lambda t: -t[1])))
    if "ivr" in metody:
        i = _info_priemery(df, "ivr", ["restarty", "kroky", "zlepsujuce_kroky", "prazdne_okolia",
                                       "volania_operatorov", "none_z_operatorov",
                                       "nedekodovatelne_starty"])
        md.append(f"- IV-R: reštarty {_fmt(i['restarty'])}, kroky {_fmt(i['kroky'])} "
                  f"(zlepšujúce {_fmt(i['zlepsujuce_kroky'])}), prázdne okolia "
                  f"{_fmt(i['prazdne_okolia'])}, None z operátorov "
                  f"{_fmt(100 * i['none_z_operatorov'] / max(i['volania_operatorov'], 1))} %, "
                  f"nedekódovateľné štarty {_fmt(i['nedekodovatelne_starty'])}.")
    if "ga" in metody:
        i = _info_priemery(df, "ga", ["generacie", "generacia_najlepsieho", "krizenia_s_bodom",
                                      "krizenia_bez_bodu", "potomkovia_vyhodnoteni",
                                      "potomkovia_lepsi_ako_rodicia", "nahradene_duplicity",
                                      "nedekodovatelne_nove", "volania_operatorov",
                                      "none_z_operatorov", "kopie_bez_vyhodnotenia"])
        kriz = i["krizenia_s_bodom"] + i["krizenia_bez_bodu"]
        md.append(f"- GA: generácie {_fmt(i['generacie'])} (najlepšie riešenie v priemere v "
                  f"{_fmt(i['generacia_najlepsieho'])}. generácii), kríženia s bodom "
                  f"{_fmt(100 * i['krizenia_s_bodom'] / max(kriz, 1))} %, potomkovia lepší ako oba "
                  f"rodičia {_fmt(i['potomkovia_lepsi_ako_rodicia'])} z "
                  f"{_fmt(i['potomkovia_vyhodnoteni'])} vyhodnotených, kópie bez vyhodnotenia "
                  f"{_fmt(i['kopie_bez_vyhodnotenia'])}, nahradené duplicity "
                  f"{_fmt(i['nahradene_duplicity'])}, nedekódovateľní noví jedinci "
                  f"{_fmt(i['nedekodovatelne_nove'])}, None z operátorov "
                  f"{_fmt(100 * i['none_z_operatorov'] / max(i['volania_operatorov'], 1))} %.")
    md.append("")

    # 6. konvergencia
    konv = _konvergencia(vystup, df)
    if konv is not None:
        md += ["## Konvergencia – medián Δ [%] po n vyhodnoteniach", ""]
        riadky = []
        for m in metody:
            for sk in SKUPINY:
                x = konv[(konv.metoda == m) & (konv.skupina == sk)]
                if len(x):
                    riadky.append([NAZVY[m], sk] + [_fmt(kvantil(x[f"d_{n}"].dropna(), 0.5), 1)
                                                    for n in BODY_KONVERGENCIE])
        md += [_tabulka(["metóda", "skupina"] + [str(n) for n in BODY_KONVERGENCIE], riadky), ""]

    (vystup / "experimenty_summary.md").write_text("\n".join(md), encoding="utf-8")
    print(f"Uložené: {vystup / 'experimenty_summary.md'}")
    _grafy(df, konv, metody, vystup)


def _konvergencia(vystup: Path, df: pd.DataFrame) -> pd.DataFrame | None:
    """konvergencia.csv doplnená o Δ [%] po n vyhodnoteniach (g < λ → prípustné, f = g)."""
    cesta = vystup / "konvergencia.csv"
    if not cesta.is_file():
        return None
    konv = pd.read_csv(cesta, dtype={"seed": "Int64"})
    ref = df.drop_duplicates("instancia").set_index("instancia").ref
    r = konv.instancia.map(ref).astype(float)
    lam = Parametre().penalizacia_porusenia
    for n in BODY_KONVERGENCIE:
        g = pd.to_numeric(konv[f"g_{n}"], errors="coerce")
        with np.errstate(divide="ignore", invalid="ignore"):
            d = np.where(g < lam, 100 * (g - r) / r, np.inf)
        konv[f"d_{n}"] = np.where(np.isfinite(r) & (r > 0), d, np.nan)
    return konv


def _grafy(df: pd.DataFrame, konv: pd.DataFrame | None, metody: list[str], vystup: Path) -> None:
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib nie je nainštalovaný – grafy sa preskočia")
        return

    fig, axy = plt.subplots(1, 3, figsize=(11, 4), sharey=True)
    for ax, sk in zip(axy, SKUPINY):
        data = [df[(df.metoda == m) & (df.skupina == sk) & np.isfinite(df.d_pct)].d_pct.to_numpy()
                for m in metody]
        ax.boxplot(data, tick_labels=[NAZVY[m] for m in metody])
        pr = [100 * df[(df.metoda == m) & (df.skupina == sk)].pripustny.mean() for m in metody]
        ax.set_title(f"{sk} (prípustné: " + " / ".join(f"{x:.0f}" for x in pr) + " %)", fontsize=9)
        ax.grid(axis="y", alpha=0.3)
    axy[0].set_ylabel("Δ prípustných behov [%]")
    fig.suptitle("Odchýlka od referencie podľa metódy a skupiny")
    fig.tight_layout()
    fig.savefig(vystup / "odchylka_box.png", dpi=150)
    plt.close(fig)
    print(f"Uložené: {vystup / 'odchylka_box.png'}")

    if konv is None:
        return
    fig, axy = plt.subplots(1, 3, figsize=(11, 4), sharey=True)
    for ax, sk in zip(axy, SKUPINY):
        for m in metody:
            x = konv[(konv.metoda == m) & (konv.skupina == sk)]
            if len(x):
                y = [kvantil(x[f"d_{n}"].dropna(), 0.5) for n in BODY_KONVERGENCIE]
                ax.plot(BODY_KONVERGENCIE, y, marker="o", markersize=3, label=NAZVY[m])
        ax.set_xscale("log")
        ax.set_xlim(BODY_KONVERGENCIE[0] * 0.8, BODY_KONVERGENCIE[-1] * 1.25)
        ax.set_xticks(BODY_KONVERGENCIE, [str(n) for n in BODY_KONVERGENCIE])
        ax.minorticks_off()
        ax.set_title(sk)
        ax.set_xlabel("počet vyhodnotení")
        ax.grid(alpha=0.3)
    axy[0].set_ylabel("medián Δ [%] (∞ sa nezobrazí)")
    axy[-1].legend()
    fig.suptitle("Konvergencia: medián odchýlky najlepšieho riešenia")
    fig.tight_layout()
    fig.savefig(vystup / "konvergencia.png", dpi=150)
    plt.close(fig)
    print(f"Uložené: {vystup / 'konvergencia.png'}")


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")  # hlášky SystemExit s diakritikou
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--metody", default="greedy,nahodne,ivr,ga")
    ap.add_argument("--behy", type=int, default=20, help="počet behov náhodných metód (seedy 0..n-1)")
    ap.add_argument("--rozpocet", type=int, default=1000)
    ap.add_argument("--instancie", default="", help="čiarkou oddelené id (predvolene všetky)")
    ap.add_argument("--subor-instancii", default=str(KOREN / "data" / "instances.json"))
    ap.add_argument("--referencia", default=str(KOREN / "results" / "referencia.csv"))
    ap.add_argument("--gtfs", default=str(KOREN / "data" / "gtfs"))
    ap.add_argument("--vystup", default=str(KOREN / "results"))
    ap.add_argument("--procesy", type=int, default=1, help="počet paralelných procesov")
    ap.add_argument("--iba-suhrn", action="store_true", help="iba súhrn a grafy z existujúcich CSV")
    a = ap.parse_args()

    vystup = Path(a.vystup)
    if not a.iba_suhrn:
        spusti(a, vystup)
    suhrn(vystup, Path(a.referencia))
    return 0


if __name__ == "__main__":
    sys.exit(main())
