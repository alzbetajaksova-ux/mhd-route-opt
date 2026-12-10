"""Ladenie parametrov ILS a memetického GA na 12 ladiacich inštanciách (4. fáza, osoba B).

Pre zadanú metódu prejde mriežku parametrov (karteziánsky súčin), každú
kombináciu spustí na ladiacich inštanciách (data/instances_ladenie.json, iné
dvojice ako 60 testovacích) s `--seedy` seedmi a rozpočtom 1 000 vyhodnotení.
Pre každú inštanciu a kombináciu spočíta medián Δ cez seedy (Δ = (f − f_opt) /
f_opt · 100 %, neprípustný beh Δ = ∞), kombinácie na inštancii zoradí (pri
zhode priemerné poradie) a výsledné poradie je priemer poradí cez inštancie.

Výstupy (results/final/ladenie/):
    ladenie_<metoda>.csv       – kombinácie zoradené podľa priemerného poradia:
                                 parametre, priemerné poradie, medián Δ spolu a
                                 po skupinách, % prípustných, úspešnosť, čas,
    ladenie_<metoda>_behy.csv  – každý beh (inštancia, seed, kombinácia, f, Δ …),
    ladenie_<metoda>.md        – súhrn: najlepšie kombinácie a porovnanie s
                                 greedy a náhodným hľadaním (generátor v2);
                                 pri ILS aj rozhodnutie ILS ('lepsi') vs.
                                 simulované žíhanie ('metropolis').
Najlepšie parametre zapíše do config/parametre_final.json (kľúč = metóda; pri
ILS vyhrá 'lepsi', ak je na ladiacich S a D lepší ako greedy, inak najlepšia
kombinácia s 'metropolis' – rozhodnutie z plánu 4. fázy).

Spustenie (z koreňa repozitára):
    python scripts/ladenie.py --metoda ils --procesy 6
    python scripts/ladenie.py --metoda mga --procesy 6
    python scripts/ladenie.py --metoda ils --mriezka '{"vzorka": [5, 15]}' --seedy 2
    python scripts/ladenie.py --metoda ils --iba-suhrn   # iba prepočíta súhrn z _behy.csv
"""

import argparse
import itertools
import json
import math
import statistics
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import pandas as pd
from scipy.stats import rankdata, wilcoxon

from mhd.evaluate import Hodnotitel
from mhd.gtfs import CestovnyPoriadok
from mhd.instances import nacitaj_instancie, skupina
from mhd.metody import METODY
from mhd.params import Parametre

KOREN = Path(__file__).resolve().parent.parent

# mriežky z plánu 4. fázy; ILS navyše menšia vzorka a stagnácia (krátke behy
# lokálneho hľadania s častejšou perturbáciou vychádzali v skúškach lepšie)
MRIEZKY = {
    "ils": {
        "vzorka": [5, 10, 15, 25],
        "stagnacia": [10, 20, 30, 50],
        "sila": [2, 3, 4],
        "prijatie": ["lepsi", "metropolis"],
    },
    "mga": {
        "velkost_populacie": [20, 40],
        "p_ls": [0.1, 0.3, "najlepsi"],
        "ls_krokov": [5, 10],
        "p_mutacie": [0.25, 0.5],
    },
}
BASELINE = {"greedy": {}, "nahodne": {"generator": "v2"}}
VELKA_DELTA = 1e9  # náhrada Δ = ∞ pre poradie a Wilcoxonov test

_CP = None


def _inicializuj(gtfs: str) -> None:
    global _CP
    _CP = CestovnyPoriadok.nacitaj(gtfs)


def _behy(uloha: tuple) -> list[dict]:
    """Všetky seedy jednej (metóda, kombinácia, inštancia)."""
    metoda, idx, nastavenia, p, seedy, rozpocet, par_kw, f_opt = uloha
    par = Parametre(**par_kw)
    out = []
    for seed in seedy:
        v = METODY[metoda](Hodnotitel(_CP, par), _CP, p, par, rozpocet=rozpocet, seed=seed,
                           **nastavenia)
        h = v.hodnotenie
        d = (h.f - f_opt) / f_opt * 100 if h.pripustny else math.inf
        out.append({
            "metoda": metoda, "kombinacia": idx, "parametre": json.dumps(nastavenia),
            "instancia": p.id, "skupina": skupina(p.id), "seed": seed,
            "f": h.f, "g": h.g, "pripustny": int(h.pripustny), "f_opt": f_opt,
            "delta_pct": d, "uspech": int(h.pripustny and h.f - f_opt <= 0.01),
            "cas_behu_s": round(v.cas_behu_s, 4),
            "vyhodnotenie_najlepsieho": v.vyhodnotenie_najlepsieho,
        })
    return out


def kombinacie(mriezka: dict) -> list[dict]:
    kluce = list(mriezka)
    return [dict(zip(kluce, hodnoty)) for hodnoty in itertools.product(*mriezka.values())]


def spusti_behy(ulohy: list[tuple], procesy: int, gtfs: str) -> list[dict]:
    riadky: list[dict] = []
    t = time.perf_counter()
    if procesy <= 1:
        _inicializuj(gtfs)
        vysledky = map(_behy, ulohy)
        ex = None
    else:
        ex = ProcessPoolExecutor(procesy, initializer=_inicializuj, initargs=(gtfs,))
        vysledky = ex.map(_behy, ulohy, chunksize=4)
    try:
        for i, r in enumerate(vysledky, 1):
            riadky += r
            if i % 100 == 0:
                print(f"  {i}/{len(ulohy)} ({time.perf_counter() - t:.0f} s)", flush=True)
    finally:
        if ex is not None:
            ex.shutdown()
    print(f"  hotovo za {time.perf_counter() - t:.0f} s", flush=True)
    return riadky


# ------------------------------------------------------------ vyhodnotenie
def _median(x) -> float:
    x = sorted(x)
    return statistics.median(x) if x else math.nan


def _medianny_delta(df: pd.DataFrame, kluc: str) -> pd.DataFrame:
    """Medián Δ cez seedy pre (kluc, inštancia); ∞ nahradené VELKA_DELTA."""
    return (df.assign(d=df.delta_pct.replace(math.inf, VELKA_DELTA))
            .groupby([kluc, "instancia"]).d.median().unstack("instancia"))


def poradie(df: pd.DataFrame) -> pd.DataFrame:
    """Súhrn po kombináciách zoradený podľa priemerného poradia mediánu Δ cez inštancie."""
    med = _medianny_delta(df, "kombinacia")
    rank = med.apply(lambda stlpec: pd.Series(rankdata(stlpec), index=stlpec.index), axis=0)
    out = []
    for k, g in df.groupby("kombinacia"):
        r = {"kombinacia": k, "parametre": g.parametre.iloc[0],
             "priemerne_poradie": round(rank.loc[k].mean(), 2),
             "median_delta": round(_median(g.delta_pct), 2),
             "priemer_medianov_delta": round(med.loc[k].clip(upper=1000).mean(), 2)}
        for sk in "KSD":
            r[f"median_delta_{sk}"] = round(_median(g[g.skupina == sk].delta_pct), 2)
        r["pripustne_pct"] = round(100 * g.pripustny.mean(), 1)
        r["pripustne_D_pct"] = round(100 * g[g.skupina == "D"].pripustny.mean(), 1)
        r["uspesnost_pct"] = round(100 * g.uspech.mean(), 1)
        r["median_cas_s"] = round(g.cas_behu_s.median(), 3)
        out.append(r)
    return pd.DataFrame(out).sort_values(["priemerne_poradie", "priemer_medianov_delta"]) \
        .reset_index(drop=True)


def porovnaj(df_a: pd.DataFrame, df_b: pd.DataFrame, skupiny: str) -> dict:
    """Párové porovnanie mediánov Δ na inštanciách skupín `skupiny` (a vs. b).

    priemer_* = priemer mediánov Δ cez inštancie (Δ = ∞ orezané na 1 000 %).
    """
    def med(df):
        d = df[df.skupina.isin(list(skupiny))]
        return d.assign(d=d.delta_pct.replace(math.inf, VELKA_DELTA)).groupby("instancia").d.median()
    a, b = med(df_a).align(med(df_b), join="inner")
    rozdiel = (a - b)[(a - b).abs() > 1e-9]
    p = float(wilcoxon(rozdiel).pvalue) if len(rozdiel) else 1.0
    return {"instancii": len(a), "lepsia": int((rozdiel < 0).sum()),
            "horsia": int((rozdiel > 0).sum()), "p": p,
            "median_a": _median(a.replace(VELKA_DELTA, math.inf)),
            "median_b": _median(b.replace(VELKA_DELTA, math.inf)),
            "priemer_a": float(a.clip(upper=1000).mean()),
            "priemer_b": float(b.clip(upper=1000).mean())}


def _f(x, des=2) -> str:
    if isinstance(x, float) and math.isinf(x):
        return "∞"
    if isinstance(x, float) and math.isnan(x):
        return "–"
    s = f"{x:.{des}f}"
    if s.startswith("-") and float(s) == 0:  # -0,00 zo zaokrúhlenia f_opt
        s = s[1:]
    return s.replace(".", ",")


def _riadok_porovnania(meno: str, c: dict) -> str:
    return (f"| {meno} | {c['lepsia']} / {c['horsia']} | {_f(c['median_a'])} vs. "
            f"{_f(c['median_b'])} % | {_f(c['priemer_a'])} vs. {_f(c['priemer_b'])} % | "
            f"{_f(c['p'], 3)} |")


def suhrn(metoda: str, vystup: Path, config: Path, pokuta: str) -> None:
    behy = pd.read_csv(vystup / f"ladenie_{metoda}_behy.csv")
    behy["delta_pct"] = pd.to_numeric(behy.delta_pct)  # „inf“ načíta pandas ako inf
    zak = behy[behy.metoda.isin(list(BASELINE))]
    met = behy[behy.metoda == metoda]
    tab = poradie(met)
    tab.to_csv(vystup / f"ladenie_{metoda}.csv", index=False)

    hlavicka = ["| porovnanie (S a D, 8 inštancií) | lepšia / horšia | medián Δ | "
                "priemer mediánov Δ | p (Wilcoxon) |", "|---|---|---|---|---|"]
    riadky = [f"# Ladenie {metoda.upper()} (12 ladiacich inštancií)", "",
              f"{met.kombinacia.nunique()} kombinácií × {met.instancia.nunique()} inštancií × "
              f"{met.seed.nunique()} seedov, rozpočet 1 000 vyhodnotení, pokuta {pokuta}. "
              "Poradie = priemer poradí mediánu Δ cez inštancie (menšie je lepšie); priemer "
              "mediánov Δ oreže Δ = ∞ na 1 000 %. Vygenerované skriptom `scripts/ladenie.py`.", "",
              "## Najlepších 10 kombinácií", "",
              "| # | parametre | priem. poradie | medián Δ K / S / D [%] | priemer mediánov Δ [%] | "
              "prípustné D | úspešnosť | čas [s] |", "|---|---|---|---|---|---|---|---|"]
    for i, r in tab.head(10).iterrows():
        riadky.append(f"| {i + 1} | `{r.parametre}` | {_f(r.priemerne_poradie)} | "
                      f"{_f(r.median_delta_K)} / {_f(r.median_delta_S)} / {_f(r.median_delta_D)} | "
                      f"{_f(r.priemer_medianov_delta)} | {_f(r.pripustne_D_pct, 1)} % | "
                      f"{_f(r.uspesnost_pct, 1)} % | {_f(r.median_cas_s, 3)} |")
    posl = tab.iloc[-1]
    riadky += ["", f"Najhoršia kombinácia: `{posl.parametre}` (priemerné poradie "
               f"{_f(posl.priemerne_poradie)}, priemer mediánov Δ {_f(posl.priemer_medianov_delta)} %).",
               "", "Baseline na tých istých inštanciách (greedy 1 beh, náhodné hľadanie s "
               "generátorom v2 rovnaké seedy):", ""]
    for zak_m in BASELINE:
        b = zak[zak.metoda == zak_m]
        riadky.append(f"- {zak_m}: medián Δ K / S / D = "
                      + " / ".join(_f(_median(b[b.skupina == s].delta_pct)) for s in "KSD")
                      + f" %, prípustné {_f(100 * b.pripustny.mean(), 1)} %, úspešnosť "
                      f"{_f(100 * b.uspech.mean(), 1)} %")
    riadky.append("")

    najlepsia = tab.iloc[0]
    if metoda == "ils":
        def najlepsia_s(prij):
            return tab[tab.parametre.map(lambda s: json.loads(s)["prijatie"] == prij)].iloc[0]
        lep, sa = najlepsia_s("lepsi"), najlepsia_s("metropolis")
        b_lep, b_sa = met[met.kombinacia == lep.kombinacia], met[met.kombinacia == sa.kombinacia]
        riadky += ["## Rozhodnutie ILS vs. simulované žíhanie", "",
                   "Pravidlo z plánu: ak ILS s prijatím 'lepsi' nie je na ladiacich inštanciách "
                   "S a D lepší ako greedy, finálnou metódou je simulované žíhanie ('metropolis'). "
                   "„Lepší“ = menší priemer mediánov Δ a viac lepších ako horších inštancií. "
                   f"Najlepšia kombinácia s 'lepsi': `{lep.parametre}`, s 'metropolis': "
                   f"`{sa.parametre}`.", ""] + hlavicka
        vysl = {}
        for meno, b in [("ILS lepsi", b_lep), ("ILS metropolis", b_sa)]:
            for zak_m in BASELINE:
                vysl[(meno, zak_m)] = c = porovnaj(b, zak[zak.metoda == zak_m], "SD")
                riadky.append(_riadok_porovnania(f"{meno} vs. {zak_m}", c))
        riadky.append(_riadok_porovnania("ILS lepsi vs. ILS metropolis", porovnaj(b_lep, b_sa, "SD")))
        g = vysl[("ILS lepsi", "greedy")]
        ok = g["priemer_a"] < g["priemer_b"] and g["lepsia"] > g["horsia"]
        najlepsia = lep if ok else sa
        riadky += ["", f"**Rozhodnutie:** ILS s 'lepsi' {'je' if ok else 'nie je'} na ladiacich "
                   f"S a D lepší ako greedy ({g['lepsia']} / {g['horsia']} inštancií, priemer "
                   f"mediánov Δ {_f(g['priemer_a'])} vs. {_f(g['priemer_b'])} %) → finálna metóda "
                   f"**{'ILS (lepsi)' if ok else 'simulované žíhanie (metropolis)'}** s parametrami "
                   f"`{najlepsia.parametre}`.", ""]
    else:
        b = met[met.kombinacia == najlepsia.kombinacia]
        riadky += ["## Najlepšia kombinácia vs. baseline", ""] + hlavicka
        for zak_m in BASELINE:
            riadky.append(_riadok_porovnania(f"{metoda} vs. {zak_m}",
                                             porovnaj(b, zak[zak.metoda == zak_m], "SD")))
        riadky.append("")
    riadky.append("Pri 8 inštanciách má Wilcoxonov test malú silu; rozhoduje priemer mediánov Δ a "
                  "počet lepších / horších inštancií. Štatistické porovnanie robí finálny "
                  "experiment na 60 testovacích inštanciách (osoba C).")
    (vystup / f"ladenie_{metoda}.md").write_text("\n".join(riadky) + "\n", encoding="utf-8")

    cfg = json.loads(config.read_text(encoding="utf-8")) if config.is_file() else {}
    cfg[metoda] = json.loads(najlepsia.parametre)
    config.parent.mkdir(parents=True, exist_ok=True)
    config.write_text(json.dumps(cfg, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Uložené: {vystup / f'ladenie_{metoda}.csv'}, {vystup / f'ladenie_{metoda}.md'}, "
          f"{config} ({metoda}: {cfg[metoda]})")


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--metoda", required=True, choices=sorted(MRIEZKY))
    ap.add_argument("--mriezka", help="JSON {parameter: [hodnoty]} namiesto predvolenej mriežky")
    ap.add_argument("--pevne", default="{}", help="JSON nastavení pridaných ku každej kombinácii")
    ap.add_argument("--seedy", type=int, default=5)
    ap.add_argument("--rozpocet", type=int, default=1000)
    ap.add_argument("--penalizacia", default="miera", choices=["pocet", "miera"])
    ap.add_argument("--mu", type=float, default=Parametre().mu)
    ap.add_argument("--instancie", default=str(KOREN / "data" / "instances_ladenie.json"))
    ap.add_argument("--referencia", default=str(KOREN / "results" / "final" / "referencia_ladenie.csv"))
    ap.add_argument("--gtfs", default=str(KOREN / "data" / "gtfs"))
    ap.add_argument("--vystup", default=str(KOREN / "results" / "final" / "ladenie"))
    ap.add_argument("--config", default=str(KOREN / "config" / "parametre_final.json"))
    ap.add_argument("--procesy", type=int, default=1)
    ap.add_argument("--iba-suhrn", action="store_true")
    a = ap.parse_args()
    vystup, config = Path(a.vystup), Path(a.config)

    if not a.iba_suhrn:
        mriezka = json.loads(a.mriezka) if a.mriezka else MRIEZKY[a.metoda]
        pevne = json.loads(a.pevne)
        komb = [{**k, **pevne} for k in kombinacie(mriezka)]
        instancie = nacitaj_instancie(a.instancie)
        ref = pd.read_csv(a.referencia).set_index("instancia").f_opt.astype(float).to_dict()
        par_kw = {"penalizacia": a.penalizacia, "mu": a.mu}
        seedy = list(range(a.seedy))
        ulohy = [(m, f"baseline_{m}", kw, p, [0] if m == "greedy" else seedy, a.rozpocet,
                  par_kw, ref[p.id]) for m, kw in BASELINE.items() for p in instancie]
        ulohy += [(a.metoda, i, k, p, seedy, a.rozpocet, par_kw, ref[p.id])
                  for i, k in enumerate(komb) for p in instancie]
        print(f"{a.metoda}: {len(komb)} kombinácií × {len(instancie)} inštancií × {len(seedy)} "
              f"seedov (+ baseline), pokuta {a.penalizacia}, μ = {a.mu}, procesy {a.procesy}",
              flush=True)
        riadky = spusti_behy(ulohy, a.procesy, a.gtfs)
        vystup.mkdir(parents=True, exist_ok=True)
        pd.DataFrame(riadky).to_csv(vystup / f"ladenie_{a.metoda}_behy.csv", index=False)
    suhrn(a.metoda, vystup, config, a.penalizacia)


if __name__ == "__main__":
    main()
