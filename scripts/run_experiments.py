"""Experiment 3. fázy: greedy, náhodné hľadanie, IV-R a GA na všetkých inštanciách.

Greedy beží raz, náhodné metódy so seedmi 0 .. behy−1, všetky s rovnakým rozpočtom
vyhodnotení. Odchýlka od optima Δ = f − f_opt sa počíta z results/final/referencia.csv
(osoba C). Ak súbor chýba, Δ sa v súhrne počíta od najlepšieho známeho riešenia
(najmenšie f prípustného behu ktorejkoľvek metódy) a súhrn to uvedie.

Vytvorí:
    results/final/experiment/experimenty.csv          – riadok za každý beh
    results/final/experiment/konvergencia.csv         – najlepšie g po 10, 20, 50, 100, 200, 500, 1 000 vyhodnoteniach
    results/final/experiment/experimenty_summary.md   – tabuľky, Wilcoxonov test, kritériá vhodnosti
    results/final/experiment/konvergencia.png         – medián Δ [%] podľa počtu vyhodnotení
    results/final/experiment/odchylka_box.png         – Δ [%] podľa metódy a skupiny

Spustenie (z koreňa repozitára):
    python scripts/run_experiments.py                       # plný experiment
    python scripts/run_experiments.py --procesy 4           # paralelne (časy behov sú hrubšie)
    python scripts/run_experiments.py --metody greedy,nahodne,ga --behy 3 \
        --instancie K01-ut0730,S01-ut0730,D01-ut0730        # rýchla skúška
    python scripts/run_experiments.py --iba-suhrn           # iba súhrn a grafy z CSV

Ak results/final/referencia.csv príde až po experimente, stačí --iba-suhrn: doplní f_opt,
delta_min, delta_pct a uspech do results/final/experiment/experimenty.csv (behy sú deterministické,
netreba ich opakovať), urobí kontrolu f < f_opt a prepočíta súhrn aj grafy.

Ak niektorý prípustný beh dá f < f_opt − 0,01, skript skončí s chybou
(chyba v referencii alebo v modeli).

4. fáza (osoba C) – ďalšie prepínače; bez nich sa skript správa ako v 3. fáze:
    --penalizacia pocet|miera, --mu      pokuta v g (Parametre.penalizacia, mu)
    --alfa                               penalizácia prestupu α [min]
    --operatory v1|v2                    sada operátorov ILS a mGA (ablácia; v1 mení aj generátor)
    --generator v1|v2                    generátor kandidátov náhodného hľadania
    --parametre config/parametre_final.json   nastavenia metód (kľúč = metóda)
    --seedy 0-9 | 0,3,5                  seedy náhodných metód (inak 0 .. behy−1)
    --skupiny S,D                        iba inštancie zo skupín
    --nadpis "…"                         nadpis súhrnu
Súhrn navyše obsahuje Friedmanov test, párový Wilcoxon s Holmovou korekciou a päť
kritérií vhodnosti; podiel prípustných sa počíta iba na riešiteľných inštanciách.
Celý finálny experiment 4. fázy spúšťa scripts/run_final.py.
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
PORADIE_METOD = ["greedy", "nahodne", "ivr", "ga", "ils", "mga"]
NAZVY = {"greedy": "greedy", "nahodne": "náhodné", "ivr": "IV-R", "ga": "GA",
         "ils": "ILS", "mga": "mGA"}
VLASTNE_METODY = ["ivr", "ga", "ils", "mga"]  # metódy, pre ktoré sa hodnotia kritériá vhodnosti
VSETKY_BODY = [10, 20, 50, 100, 200, 500, 1000, 2000, 4000]
BODY_KONVERGENCIE = [n for n in VSETKY_BODY if n <= 1000]  # pri rozpočte 1 000 (3. fáza)
TOLERANCIA = 0.01   # [min] – úspech aj kontrola f < f_opt
ALFA = 0.05         # hladina Wilcoxonovho testu
SIGMA_NAHODNE_D = 19.0  # [min] – σ f náhodného hľadania na D z 2. fázy (kritérium 4)
PRIPUSTNE_D = 95.0      # [%] – kritérium 5 (4. fáza): prípustné behy na riešiteľných D

STLPCE = [
    "instancia", "skupina", "cas", "metoda", "seed", "f", "g", "pripustny", "prestupy",
    "chodza_m", "pocet_vyhodnoteni", "vyhodnotenie_najlepsieho", "cas_behu_s",
    "podiel_pripustnych", "podiel_nedekodovatelnych", "porusenia", "info",
    "f_opt", "delta_min", "delta_pct", "uspech",
    "kandidat", "podiel_nepripustnych", "porusenia_kandidatov",
    # 4. fáza: nastavenie behu
    "operatory", "penalizacia", "alfa", "rozpocet",
]


def body_konvergencie(rozpocet: int) -> list[int]:
    """Body konvergencie do rozpočtu (vždy aj samotný rozpočet)."""
    body = [n for n in VSETKY_BODY if n < rozpocet]
    return body + [rozpocet]


def stlpce_konv(body: list[int]) -> list[str]:
    return ["instancia", "skupina", "cas", "metoda", "seed"] + [f"g_{n}" for n in body]


STLPCE_KONV = stlpce_konv(BODY_KONVERGENCIE)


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
    """{instancia: f_opt} z results/final/referencia.csv alebo None, ak súbor nie je."""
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


def riadok(p: Poziadavka, v: VysledokMetody, seed, f_opt: float | None,
           konfig: dict | None = None) -> dict:
    konfig = konfig or {}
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
        "operatory": _sada_metody(v.metoda, konfig),
        "penalizacia": konfig.get("penalizacia", "pocet"),
        "alfa": konfig.get("alfa", Parametre().penalizacia_prestupu),
        "rozpocet": konfig.get("rozpocet", n),
    }


def _sada_metody(metoda: str, konfig: dict) -> str:
    """Sada operátorov / generátor, ktorý metóda v behu použila (pre CSV)."""
    if metoda in ("ils", "mga"):
        return konfig.get("nastavenia", {}).get(metoda, {}).get("operatory", "v2")
    if metoda == "nahodne":
        return konfig.get("generator") or "v1"
    if metoda in ("ivr", "ga"):
        return "v1"
    return ""


def riadok_konvergencie(p: Poziadavka, v: VysledokMetody, seed,
                        body: list[int] = BODY_KONVERGENCIE) -> dict:
    r = {"instancia": p.id, "skupina": skupina(p.id), "cas": kod_casu(p.id),
         "metoda": v.metoda, "seed": seed}
    for n in body:
        r[f"g_{n}"] = round(najlepsie_g_po(v.historia, n), 4)
    return r


# stav procesu (pri paralelnom behu má každý proces vlastný cestovný poriadok)
_CP: CestovnyPoriadok | None = None


def _inicializuj(gtfs: str) -> None:
    global _CP
    _CP = CestovnyPoriadok.nacitaj(gtfs)


def parametre_behu(konfig: dict) -> Parametre:
    """Parametre modelu pre beh (pokuta, μ, α); ostatné ako v Parametre()."""
    return Parametre(penalizacia=konfig.get("penalizacia", "pocet"),
                     mu=konfig.get("mu", Parametre().mu),
                     penalizacia_prestupu=konfig.get("alfa", Parametre().penalizacia_prestupu))


def nastavenia_metody(m: str, konfig: dict) -> dict:
    """**nastavenia pre METODY[m] podľa konfigurácie behu."""
    nast = dict(konfig.get("nastavenia", {}).get(m, {}))
    if m == "nahodne" and konfig.get("generator"):
        nast["generator"] = konfig["generator"]
    return nast


def behy_instancie(p: Poziadavka, metody: list[str], behy: int | list[int], rozpocet: int,
                   f_opt: float | None, konfig: dict | None = None) -> tuple[list[dict], list[dict]]:
    """Všetky behy všetkých metód na jednej inštancii (greedy raz, ostatné so seedmi).

    behy: počet behov (seedy 0 .. behy−1) alebo zoznam seedov.
    konfig: penalizacia, mu, alfa, generator, nastavenia {metóda: {…}} (4. fáza);
    bez neho sa beh správa ako v 3. fáze.
    """
    konfig = {**(konfig or {}), "rozpocet": rozpocet}
    par = parametre_behu(konfig)
    hod = Hodnotitel(_CP, par)
    body = body_konvergencie(rozpocet)
    seedy_nahodne = list(range(behy)) if isinstance(behy, int) else list(behy)
    riadky, konv = [], []
    for m in metody:
        nast = nastavenia_metody(m, konfig)
        seedy = [""] if m == "greedy" else seedy_nahodne
        for seed in seedy:
            v = METODY[m](hod, _CP, p, par, rozpocet=rozpocet,
                          seed=0 if seed == "" else seed, **nast)
            riadky.append(riadok(p, v, seed, f_opt, konfig))
            konv.append(riadok_konvergencie(p, v, seed, body))
    return riadky, konv


def parsuj_seedy(text: str) -> list[int]:
    """'0-9' → [0..9]; '0,3,5' → [0, 3, 5]; kombinácie '0-4,10'."""
    seedy: list[int] = []
    for kus in text.split(","):
        kus = kus.strip()
        if not kus:
            continue
        if "-" in kus:
            a, b = kus.split("-", 1)
            seedy.extend(range(int(a), int(b) + 1))
        else:
            seedy.append(int(kus))
    if not seedy:
        raise SystemExit(f"--seedy: prázdny zoznam ({text!r})")
    return seedy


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
    if a.skupiny:
        skupiny = {s.strip() for s in a.skupiny.split(",") if s.strip()}
        instancie = [p for p in instancie if skupina(p.id) in skupiny]
        if not instancie:
            raise SystemExit(f"žiadna inštancia zo skupín {sorted(skupiny)}")
    konfig = konfiguracia(a)
    behy = parsuj_seedy(a.seedy) if a.seedy else a.behy
    ref = nacitaj_referenciu(Path(a.referencia))
    if ref is None:
        print(f"Referencia {a.referencia} neexistuje – Δ sa v súhrne počíta od najlepšieho "
              "známeho riešenia, kontrola f < f_opt sa nerobí.")
    else:
        chyba = [p.id for p in instancie if p.id not in ref]
        if chyba:
            raise SystemExit(f"referencia nemá inštancie {chyba}")

    seedy_popis = a.seedy if a.seedy else f"0 – {a.behy - 1}"
    print(f"{len(instancie)} inštancií, metódy {metody}, seedy {seedy_popis}, rozpočet {a.rozpocet}, "
          f"pokuta {konfig['penalizacia']}, α = {konfig['alfa']}, procesy {a.procesy}", flush=True)
    vystup.mkdir(parents=True, exist_ok=True)
    csv_cesta, konv_cesta = vystup / "experimenty.csv", vystup / "konvergencia.csv"
    ulohy = [(p, metody, behy, a.rozpocet, None if ref is None else ref[p.id], konfig)
             for p in instancie]
    (vystup / "konfiguracia.json").write_text(
        _json({**konfig, "metody": metody, "seedy": behy if isinstance(behy, list)
               else list(range(behy)), "rozpocet": a.rozpocet,
               "instancie": [p.id for p in instancie], "subor_instancii": a.subor_instancii,
               "referencia": a.referencia}), encoding="utf-8")

    with open(csv_cesta, "w", newline="", encoding="utf-8") as f1, \
         open(konv_cesta, "w", newline="", encoding="utf-8") as f2:
        w1 = csv.DictWriter(f1, fieldnames=STLPCE)
        w2 = csv.DictWriter(f2, fieldnames=stlpce_konv(body_konvergencie(a.rozpocet)))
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


def konfiguracia(a) -> dict:
    """Konfigurácia behu z argumentov (pokuta, μ, α, operátory, generátor, nastavenia)."""
    nastavenia: dict = {}
    if a.parametre:
        cesta = Path(a.parametre)
        if not cesta.is_file():
            raise SystemExit(f"--parametre: súbor {cesta} neexistuje")
        nastavenia = {m: dict(v) for m, v in json.loads(cesta.read_text(encoding="utf-8")).items()}
    if a.operatory:
        for m in ("ils", "mga"):
            nastavenia.setdefault(m, {})["operatory"] = a.operatory
    return {"penalizacia": a.penalizacia, "mu": a.mu, "alfa": a.alfa,
            "generator": a.generator, "nastavenia": nastavenia}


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
        ref, zdroj = df.f_opt, "presné optimum f_opt z referencie (RAPTOR, súbor `--referencia`)"
    else:
        best = df[df.pripustny == 1].groupby("instancia").f.min()
        ref = df.instancia.map(best).fillna(np.inf)
        zdroj = ("**najlepšie známe riešenie** (najmenšie f prípustného behu ktorejkoľvek "
                 "metódy) – `results/final/referencia.csv` ešte nebol k dispozícii")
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


def pripustne_pct(x: pd.DataFrame) -> float:
    """Podiel prípustných behov [%] iba na riešiteľných inštanciách (konečné f_ref)."""
    r = x[np.isfinite(x.ref)]
    return 100 * r.pripustny.mean() if len(r) else math.nan


def _blok(x: pd.DataFrame, nahodna: bool) -> dict:
    d = x.d_pct.dropna()
    return {
        "behov": len(x),
        "pripustne": pripustne_pct(x),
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


def holm(p_hodnoty: list[float]) -> list[float]:
    """Holmova–Bonferroniho korekcia: upravené p v pôvodnom poradí."""
    m = len(p_hodnoty)
    poradie = sorted(range(m), key=lambda i: p_hodnoty[i])
    upravene = [1.0] * m
    maximum = 0.0
    for k, i in enumerate(poradie):
        maximum = max(maximum, min(1.0, (m - k) * p_hodnoty[i]))
        upravene[i] = maximum
    return upravene


def wilcoxon_holm(df: pd.DataFrame, metody: list[str], sk: str | None = None) -> dict:
    """Párový Wilcoxon pre všetky dvojice metód v skupine s Holmovou korekciou.

    Rodina testov = všetky dvojice metód v danej skupine (alebo spolu). Vráti
    {(a, b): výsledok} pre oba smery; výsledok má navyše p_holm a
    vyznamne_lepsia podľa p_holm (lepšia = metóda a).
    """
    dvojice = list(combinations(metody, 2))
    vysledky = [wilcoxon(df, a, b, sk) for a, b in dvojice]
    for w, ph in zip(vysledky, holm([w["p"] for w in vysledky])):
        w["p_holm"] = ph
    out = {}
    for (a, b), w in zip(dvojice, vysledky):
        out[(a, b)] = {**w, "vyznamne_lepsia": w["p_holm"] < ALFA and w["lepsia"] > w["horsia"]}
        out[(b, a)] = {**w, "lepsia": w["horsia"], "horsia": w["lepsia"],
                       "vyznamne_lepsia": w["p_holm"] < ALFA and w["horsia"] > w["lepsia"]}
    return out


def friedman(df: pd.DataFrame, metody: list[str], sk: str | None = None) -> dict:
    """Friedmanov test mediánov Δ na inštanciu cez všetky metódy a priemerné poradie.

    Neprípustný medián (inf) sa nahradí číslom väčším ako každé konečné Δ.
    Menšie priemerné poradie = lepšia metóda.
    """
    from scipy.stats import friedmanchisquare, rankdata

    x = df if sk is None else df[df.skupina == sk]
    tab = pd.concat([_median_na_instanciu(x, m) for m in metody], axis=1, keys=metody).dropna()
    hodnoty = tab.to_numpy(dtype=float)
    konecne = hodnoty[np.isfinite(hodnoty)]
    velke = (np.abs(konecne).max() if len(konecne) else 0.0) * 10 + 1000
    hodnoty = np.where(np.isfinite(hodnoty), hodnoty, velke)
    poradia = np.vstack([rankdata(r) for r in hodnoty]) if len(hodnoty) else np.empty((0, len(metody)))
    priemer = dict(zip(metody, poradia.mean(axis=0))) if len(hodnoty) else {}
    if len(metody) < 3 or len(hodnoty) < 2 or np.all(hodnoty == hodnoty[:, :1]):
        return {"n": len(hodnoty), "chi2": math.nan, "p": 1.0, "poradie": priemer}
    stat = friedmanchisquare(*[hodnoty[:, j] for j in range(len(metody))])
    return {"n": len(hodnoty), "chi2": float(stat.statistic), "p": float(stat.pvalue),
            "poradie": priemer}


def kriteria(df: pd.DataFrame, metody: list[str], w_holm: dict) -> list[dict]:
    """Päť kritérií vhodnosti pre každú vlastnú metódu (IV-R, GA, ILS, mGA).

    w_holm: {skupina: wilcoxon_holm(...)} – kritérium 3 používa p po Holmovej korekcii.
    """
    sigma_nahodne = _sigma_cez_seedy(df[(df.metoda == "nahodne") & (df.skupina == "D")]) \
        if "nahodne" in metody else math.nan
    out = []
    for m in [m for m in VLASTNE_METODY if m in metody]:
        x = df[df.metoda == m]
        pr_k, pr_s = pripustne_pct(x[x.skupina == "K"]), pripustne_pct(x[x.skupina == "S"])
        pr_d = pripustne_pct(x[x.skupina == "D"])
        med = kvantil(x.d_pct.dropna(), 0.5)
        k3, casti = True, []
        for sk in ("S", "D"):
            for ref_m in ("greedy", "nahodne"):
                if ref_m in metody:
                    w = w_holm[sk][(m, ref_m)]
                    k3 = k3 and w["vyznamne_lepsia"]
                    casti.append(f"{sk} vs. {NAZVY[ref_m]}: {w['lepsia']}/{w['horsia']}, "
                                 f"p_Holm = {_p(w['p_holm'])}")
        sig = _sigma_cez_seedy(x[x.skupina == "D"])
        k1 = None if math.isnan(pr_k) or math.isnan(pr_s) else (pr_k >= 95 and pr_s >= 95)
        out += [
            {"metoda": m, "kriterium": "1. K a S prípustné v ≥ 95 % behov",
             "hodnota": f"K {_fmt(pr_k, 0, True)}, S {_fmt(pr_s, 0, True)}",
             "splnene": k1},
            {"metoda": m, "kriterium": "2. medián Δ ≤ 5 %", "hodnota": _fmt(med, 2, True),
             "splnene": med <= 5},
            {"metoda": m, "kriterium": "3. významne lepšia ako greedy aj náhodné (Wilcoxon + Holm) v S a D",
             "hodnota": "; ".join(casti), "splnene": k3},
            {"metoda": m, "kriterium": "4. σ f na D < 19 min",
             "hodnota": f"{_fmt(sig)} min (náhodné v tomto experimente {_fmt(sigma_nahodne)})",
             "splnene": sig < SIGMA_NAHODNE_D},
            {"metoda": m, "kriterium": "5. riešiteľné D prípustné v ≥ 95 % behov",
             "hodnota": _fmt(pr_d, 1, True), "splnene": pr_d >= PRIPUSTNE_D},
        ]
    return out


def _info_priemery(df: pd.DataFrame, m: str, kluce: list[str]) -> dict:
    x = df[df.metoda == m]
    infos = [json.loads(i) for i in x["info"].fillna("{}")]
    return {k: float(np.mean([i.get(k, 0) or 0 for i in infos])) if infos else 0.0 for k in kluce}


def _p(p: float) -> str:
    s = f"{p:.2g}"
    if p < ALFA <= float(s):  # zaokrúhlenie by skrylo, že p je pod hladinou (napr. 0,04995)
        s = f"{p:.4g}"
    return s.replace(".", ",")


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
        w = csv.DictWriter(f, fieldnames=STLPCE, restval="", extrasaction="ignore")
        w.writeheader()
        w.writerows(riadky)
    print(f"Referencia {referencia} doplnená do {csv_cesta}")


def nacitaj_vysledky(vystup: Path) -> tuple[pd.DataFrame, str]:
    """experimenty.csv z priečinka s doplnenými stĺpcami ref, d_pct, usp (pozri priprav)."""
    df = pd.read_csv(vystup / "experimenty.csv", dtype={"seed": "Int64"})
    return priprav(df)


def suhrn(vystup: Path, referencia: Path | None = None,
          nadpis: str = "Výsledky experimentu (3. fáza)") -> None:
    if referencia is not None:
        doplnit_referenciu(vystup / "experimenty.csv", referencia)
    df, zdroj = nacitaj_vysledky(vystup)
    metody = [m for m in PORADIE_METOD if m in set(df.metoda)]
    nahodne_metody = [m for m in metody if m != "greedy"]
    seedy = sorted(int(s) for s in df[df.metoda != "greedy"].seed.dropna().unique())
    behy = len(seedy) if nahodne_metody else 1
    rozpocet = int(df[df.metoda != "greedy"].pocet_vyhodnoteni.max()) if nahodne_metody else 0
    bez_trasy = sorted(df[~np.isfinite(df.ref)].instancia.unique())
    nastavenie = ""
    if "penalizacia" in df.columns and df.penalizacia.notna().any():
        pen = ", ".join(sorted(df.penalizacia.dropna().astype(str).unique()))
        alfa = ", ".join(_fmt(float(a), 0) for a in sorted(df.alfa.dropna().unique()))
        nastavenie = f" Pokuta v g: {pen}; α = {alfa} min."
    seedy_text = f"seedy {seedy[0]} – {seedy[-1]}" if seedy else "bez seedov"

    md = [
        f"# {nadpis}", "",
        f"{df.instancia.nunique()} inštancií, metódy {', '.join(NAZVY[m] for m in metody)}; "
        f"greedy 1 beh, ostatné {behy} behov ({seedy_text}) s rozpočtom {rozpocet} "
        f"vyhodnotení.{nastavenie} Vygenerované skriptom `scripts/run_experiments.py`.", "",
        f"Odchýlka Δ = (f − f_ref) / f_ref · 100 %, kde f_ref je {zdroj}. Neprípustný beh "
        f"má Δ = ∞ (počíta sa do mediánu aj IQR). Úspech = prípustný beh s f − f_ref ≤ "
        f"{_fmt(TOLERANCIA, 2)} min. σ f = priemer cez inštancie zo smerodajnej odchýlky f "
        "prípustných behov cez seedy. Podiel prípustných behov sa počíta iba na riešiteľných "
        "inštanciách (konečné f_ref).", "",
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

    # 3. Friedmanov test a Wilcoxon s Holmovou korekciou
    skupiny_testu = [sk for sk in SKUPINY if sk in set(df.skupina)] + [None]
    if len(metody) >= 3:
        md += ["## Friedmanov test", "",
               "Mediány Δ [%] na inštanciu cez všetky metódy; menšie priemerné poradie = lepšia "
               "metóda (1 = najlepšia).", ""]
        riadky = []
        for sk in skupiny_testu:
            fr = friedman(df, metody, sk)
            riadky.append([sk or "spolu", str(fr["n"]), _fmt(fr["chi2"], 1), _p(fr["p"])]
                          + [_fmt(fr["poradie"].get(m, math.nan), 2) for m in metody])
        md += [_tabulka(["skupina", "inštancií", "χ²", "p"] + [f"poradie {NAZVY[m]}" for m in metody],
                        riadky), ""]
    w_holm = {sk or "spolu": wilcoxon_holm(df, metody, sk) for sk in skupiny_testu}
    md += ["## Wilcoxonov párový test s Holmovou korekciou", "",
           "Medián Δ [%] cez behy pre každú inštanciu, párovo medzi metódami. „lepšia / horšia“ "
           "= počet inštancií, kde má prvá metóda menší / väčší medián Δ. p_Holm = p upravené "
           "Holmovou korekciou cez všetky dvojice metód v danej skupine. Významne lepšia: "
           f"p_Holm < {_fmt(ALFA, 2)} a viac inštancií „lepšia“ ako „horšia“.", ""]
    riadky = []
    for a, b in combinations(list(reversed(metody)), 2):
        for sk in skupiny_testu:
            w = w_holm[sk or "spolu"][(a, b)]
            riadky.append([f"{NAZVY[a]} vs. {NAZVY[b]}", sk or "spolu", str(w["n"]),
                           str(w["lepsia"]), str(w["horsia"]), _p(w["p"]), _p(w["p_holm"]),
                           "áno" if w["vyznamne_lepsia"] else "nie"])
    md += [_tabulka(["dvojica", "skupina", "inštancií", "lepšia", "horšia", "p", "p_Holm",
                     "významne lepšia"], riadky), ""]

    # 4. kritériá vhodnosti
    if all(sk in w_holm for sk in ("S", "D")):
        krit = kriteria(df, metody, w_holm)
        if krit:
            md += ["## Kritériá vhodnosti", ""]
            md += [_tabulka(["metóda", "kritérium", "hodnota", "splnené"],
                            [[NAZVY[k["metoda"]], k["kriterium"], k["hodnota"],
                              "–" if k["splnene"] is None else ("áno" if k["splnene"] else "nie")]
                             for k in krit]), ""]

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
    md += _spravanie_v4(df, metody)
    md.append("")

    # 6. konvergencia
    konv = _konvergencia(vystup, df)
    if konv is not None:
        body = _body_v_konv(konv)
        md += ["## Konvergencia – medián Δ [%] po n vyhodnoteniach", ""]
        riadky = []
        for m in metody:
            for sk in SKUPINY:
                x = konv[(konv.metoda == m) & (konv.skupina == sk)]
                if len(x):
                    riadky.append([NAZVY[m], sk] + [_fmt(kvantil(x[f"d_{n}"].dropna(), 0.5), 1)
                                                    for n in body])
        md += [_tabulka(["metóda", "skupina"] + [str(n) for n in body], riadky), ""]

    (vystup / "experimenty_summary.md").write_text("\n".join(md), encoding="utf-8", newline="\n")
    print(f"Uložené: {vystup / 'experimenty_summary.md'}")
    _grafy(df, konv, metody, vystup)


def _info_zoznam(df: pd.DataFrame, m: str) -> list[dict]:
    return [json.loads(i) for i in df[df.metoda == m]["info"].fillna("{}")]


def _none_operatorov(infos: list[dict]) -> str:
    """Podiel volaní operátorov bez výsledku [%] a tri operátory s najvyšším podielom."""
    vol = sum(i.get("volania_operatorov", 0) or 0 for i in infos)
    non = sum(i.get("none_z_operatorov", 0) or 0 for i in infos)
    po_op: dict[str, list[int]] = {}
    for i in infos:
        for op, (v, n) in (i.get("operatory") or {}).items():
            a = po_op.setdefault(op, [0, 0])
            a[0] += v
            a[1] += n
    top = sorted(((n / v, op) for op, (v, n) in po_op.items() if v), reverse=True)[:3]
    text = f"{_fmt(100 * non / max(vol, 1))} %"
    if top:
        text += " (" + ", ".join(f"`{op}` {_fmt(100 * r)} %" for r, op in top) + ")"
    return text


def _podiely(hodnoty: list) -> str:
    c = pd.Series(hodnoty).value_counts(normalize=True)
    return ", ".join(f"{k} {_fmt(100 * v, 0)} %" for k, v in c.items())


def _spravanie_v4(df: pd.DataFrame, metody: list[str]) -> list[str]:
    """Riadky súhrnu o správaní ILS a mGA (priemery z info na beh)."""
    md = []
    if "ils" in metody:
        infos = _info_zoznam(df, "ils")
        pr = lambda k: _fmt(float(np.mean([i.get(k, 0) or 0 for i in infos])))  # noqa: E731
        md.append(f"- ILS: štart {_podiely([i.get('start') for i in infos])}; perturbácie "
                  f"{pr('perturbacie')}, kroky {pr('kroky')} (zlepšujúce {pr('zlepsujuce_kroky')}, "
                  f"horšie prijaté {pr('horsie_prijate')}), prázdne okolia {pr('prazdne_okolia')}; "
                  f"pôvod najlepšieho riešenia: {_podiely([i.get('povod_najlepsieho') for i in infos])}; "
                  f"None z operátorov {_none_operatorov(infos)}.")
    if "mga" in metody:
        infos = _info_zoznam(df, "mga")
        pr = lambda k: _fmt(float(np.mean([i.get(k, 0) or 0 for i in infos])))  # noqa: E731
        md.append(f"- mGA: generácie {pr('generacie')} (najlepšie riešenie v priemere v "
                  f"{pr('generacia_najlepsieho')}. generácii), potomkovia lepší ako oba rodičia "
                  f"{pr('potomkovia_lepsi_ako_rodicia')} z {pr('potomkovia_vyhodnoteni')} "
                  f"vyhodnotených, lokálne hľadanie {pr('ls_spustenia')}× ({pr('ls_vyhodnotenia')} "
                  f"vyhodnotení, {pr('ls_zlepsenia')} zlepšení), obnovy populácie "
                  f"{pr('obnovy_populacie')}, nahradené duplicity {pr('nahradene_duplicity')}; pôvod "
                  f"najlepšieho riešenia: {_podiely([i.get('povod_najlepsieho') for i in infos])}; "
                  f"None z operátorov {_none_operatorov(infos)}.")
    return md


def _body_v_konv(konv: pd.DataFrame) -> list[int]:
    return [int(c[2:]) for c in konv.columns if c.startswith("g_")]


def _konvergencia(vystup: Path, df: pd.DataFrame) -> pd.DataFrame | None:
    """konvergencia.csv doplnená o Δ [%] po n vyhodnoteniach (g < λ → prípustné, f = g)."""
    cesta = vystup / "konvergencia.csv"
    if not cesta.is_file():
        return None
    konv = pd.read_csv(cesta, dtype={"seed": "Int64"})
    ref = df.drop_duplicates("instancia").set_index("instancia").ref
    r = konv.instancia.map(ref).astype(float)
    lam = Parametre().penalizacia_porusenia
    for n in _body_v_konv(konv):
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

    skupiny = [sk for sk in SKUPINY if sk in set(df.skupina)]
    fig, axy = plt.subplots(1, len(skupiny), figsize=(3.7 * len(skupiny), 4), sharey=True,
                            squeeze=False)
    axy = axy[0]
    for ax, sk in zip(axy, skupiny):
        data = [df[(df.metoda == m) & (df.skupina == sk) & np.isfinite(df.d_pct)].d_pct.to_numpy()
                for m in metody]
        ax.boxplot(data, tick_labels=[NAZVY[m] for m in metody])
        ax.tick_params(axis="x", labelsize=8)
        pr = [pripustne_pct(df[(df.metoda == m) & (df.skupina == sk)]) for m in metody]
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
    body = _body_v_konv(konv)
    fig, axy = plt.subplots(1, len(skupiny), figsize=(3.7 * len(skupiny), 4), sharey=True,
                            squeeze=False)
    axy = axy[0]
    for ax, sk in zip(axy, skupiny):
        for m in metody:
            x = konv[(konv.metoda == m) & (konv.skupina == sk)]
            if len(x):
                y = [kvantil(x[f"d_{n}"].dropna(), 0.5) for n in body]
                ax.plot(body, y, marker="o", markersize=3, label=NAZVY[m])
        ax.set_xscale("log")
        ax.set_xlim(body[0] * 0.8, body[-1] * 1.25)
        ax.set_xticks(body, [str(n) for n in body])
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
    ap.add_argument("--referencia", default=str(KOREN / "results" / "final" / "referencia.csv"))
    ap.add_argument("--gtfs", default=str(KOREN / "data" / "gtfs"))
    ap.add_argument("--vystup", default=str(KOREN / "results" / "final" / "experiment"))
    ap.add_argument("--procesy", type=int, default=1, help="počet paralelných procesov")
    ap.add_argument("--iba-suhrn", action="store_true", help="iba súhrn a grafy z existujúcich CSV")
    # 4. fáza
    ap.add_argument("--penalizacia", default="pocet", choices=["pocet", "miera"])
    ap.add_argument("--mu", type=float, default=Parametre().mu, help="váha miery porušenia μ [min]")
    ap.add_argument("--alfa", type=float, default=Parametre().penalizacia_prestupu,
                    help="penalizácia prestupu α [min]")
    ap.add_argument("--operatory", default="", choices=["", "v1", "v2", "v3"],
                    help="sada operátorov ILS a mGA (predvolene podľa metódy, t. j. v2)")
    ap.add_argument("--generator", default="", choices=["", "v1", "v2", "v3"],
                    help="generátor náhodného hľadania (predvolene v1 ako v 3. fáze)")
    ap.add_argument("--parametre", default="", help="JSON s nastaveniami metód (kľúč = metóda)")
    ap.add_argument("--seedy", default="", help="seedy náhodných metód, napr. 0-9 alebo 0,3,5")
    ap.add_argument("--skupiny", default="", help="iba inštancie zo skupín, napr. S,D")
    ap.add_argument("--nadpis", default="Výsledky experimentu (3. fáza)", help="nadpis súhrnu")
    a = ap.parse_args()

    vystup = Path(a.vystup)
    if not a.iba_suhrn:
        spusti(a, vystup)
    suhrn(vystup, Path(a.referencia), a.nadpis)
    return 0


if __name__ == "__main__":
    sys.exit(main())
