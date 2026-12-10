"""Testy štatistiky a konfigurácie finálneho experimentu (scripts/run_experiments.py, 4. fáza)."""

import importlib.util
import math
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

KOREN = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def re_():
    spec = importlib.util.spec_from_file_location("run_experiments", KOREN / "scripts" / "run_experiments.py")
    modul = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modul)
    return modul


# ------------------------------------------------------------ Holm a seedy
def test_holm_rucne(re_):
    # p = [0,01; 0,04; 0,03; 0,005], m = 4: zoradené 0,005·4 = 0,02; 0,01·3 = 0,03;
    # 0,03·2 = 0,06; 0,04·1 = 0,04 → monotónne max: 0,06
    assert re_.holm([0.01, 0.04, 0.03, 0.005]) == pytest.approx([0.03, 0.06, 0.06, 0.02])


def test_holm_hranice(re_):
    assert re_.holm([]) == []
    assert re_.holm([0.3]) == [0.3]
    assert re_.holm([0.6, 0.7]) == [1.0, 1.0]  # orezanie na 1


def test_parsuj_seedy(re_):
    assert re_.parsuj_seedy("0-4") == [0, 1, 2, 3, 4]
    assert re_.parsuj_seedy("0,3,5") == [0, 3, 5]
    assert re_.parsuj_seedy("0-2,10") == [0, 1, 2, 10]
    with pytest.raises(SystemExit):
        re_.parsuj_seedy(" , ")


def test_body_konvergencie(re_):
    assert re_.body_konvergencie(1000) == [10, 20, 50, 100, 200, 500, 1000]
    assert re_.body_konvergencie(250) == [10, 20, 50, 100, 200, 250]
    assert re_.body_konvergencie(4000)[-2:] == [2000, 4000]


# ------------------------------------------------------------ súhrnná štatistika na umelých dátach
def umele(re_, medianny: dict[str, list[float]], skupina: str = "S") -> pd.DataFrame:
    """DataFrame vo formáte experimenty.csv: pre metódu a inštanciu jeden beh s daným Δ [%]."""
    riadky = []
    for m, hodnoty in medianny.items():
        for i, d in enumerate(hodnoty):
            pripustny = math.isfinite(d)
            riadky.append({"instancia": f"{skupina}{i:02d}-ut0730", "skupina": skupina, "cas": "ut0730",
                           "metoda": m, "seed": 0, "f": 100 * (1 + d / 100) if pripustny else 300.0,
                           "g": 0.0, "pripustny": int(pripustny), "f_opt": 100.0})
    df = pd.DataFrame(riadky)
    df, _ = re_.priprav(df)
    return df


def test_wilcoxon_holm_symetria(re_):
    n = 12
    df = umele(re_, {"greedy": [10.0] * n, "ils": [0.0] * n, "mga": [0.0] * (n - 1) + [5.0]})
    w = re_.wilcoxon_holm(df, ["greedy", "ils", "mga"])
    a, b = w[("ils", "greedy")], w[("greedy", "ils")]
    assert (a["lepsia"], a["horsia"]) == (n, 0)
    assert (b["lepsia"], b["horsia"]) == (0, n)
    assert a["p_holm"] == b["p_holm"] >= a["p"]
    assert a["vyznamne_lepsia"] and not b["vyznamne_lepsia"]
    # rovnaké mediány → p = 1, žiadna významnosť
    assert w[("ils", "mga")]["lepsia"] == 1 and w[("ils", "mga")]["horsia"] == 0


def test_friedman_poradie(re_):
    n = 10
    df = umele(re_, {"greedy": [20.0] * n, "nahodne": [10.0] * n, "ils": [0.0] * n})
    fr = re_.friedman(df, ["greedy", "nahodne", "ils"])
    assert fr["n"] == n
    assert fr["poradie"] == pytest.approx({"greedy": 3.0, "nahodne": 2.0, "ils": 1.0})
    assert fr["p"] < 0.001


def test_friedman_neprípustne_je_najhorsie(re_):
    df = umele(re_, {"greedy": [math.inf] * 5, "ils": [50.0] * 5, "mga": [0.0] * 5})
    fr = re_.friedman(df, ["greedy", "ils", "mga"])
    assert fr["poradie"]["greedy"] == pytest.approx(3.0)


def test_pripustne_iba_riesitelne(re_):
    df = pd.DataFrame({"pripustny": [1, 0, 0], "ref": [10.0, 10.0, np.inf]})
    assert re_.pripustne_pct(df) == pytest.approx(50.0)


def test_kriteria_vsetky_splnene(re_):
    n = 12
    casti = []
    for sk in ("K", "S", "D"):
        casti.append(umele(re_, {"greedy": [30.0] * n, "nahodne": [20.0] * n, "ils": [0.0] * n}, sk))
    df = pd.concat(casti, ignore_index=True)
    w = {sk: re_.wilcoxon_holm(df, ["greedy", "nahodne", "ils"], sk) for sk in ("K", "S", "D")}
    krit = re_.kriteria(df, ["greedy", "nahodne", "ils"], w)
    assert [k["metoda"] for k in krit] == ["ils"] * 5
    assert all(k["splnene"] for k in krit)


def test_kriterium_1_bez_skupiny_k(re_):
    n = 12
    df = pd.concat([umele(re_, {"greedy": [30.0] * n, "nahodne": [20.0] * n, "mga": [0.0] * n}, sk)
                    for sk in ("S", "D")], ignore_index=True)
    w = {sk: re_.wilcoxon_holm(df, ["greedy", "nahodne", "mga"], sk) for sk in ("S", "D")}
    krit = re_.kriteria(df, ["greedy", "nahodne", "mga"], w)
    assert krit[0]["splnene"] is None  # K chýba – kritérium sa nehodnotí


# ------------------------------------------------------------ konfigurácia behu
def test_nastavenia_metody(re_):
    konfig = {"generator": "v2", "nastavenia": {"ils": {"vzorka": 15, "operatory": "v1"}}}
    assert re_.nastavenia_metody("nahodne", konfig) == {"generator": "v2"}
    assert re_.nastavenia_metody("ils", konfig) == {"vzorka": 15, "operatory": "v1"}
    assert re_.nastavenia_metody("greedy", konfig) == {}
    par = re_.parametre_behu({"penalizacia": "miera", "mu": 50.0, "alfa": 3.0})
    assert (par.penalizacia, par.mu, par.penalizacia_prestupu) == ("miera", 50.0, 3.0)
    assert re_.parametre_behu({}) == re_.Parametre()  # bez konfigurácie ako v 3. fáze
