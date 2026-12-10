"""Testy spoločného rozhrania metód (mhd.metody) na toy sieti."""

import copy
import inspect
import json
import math
import pickle
import random
from datetime import date

import pytest

from mhd.baselines.greedy import greedy
from mhd.baselines.random_search import Pamat, nahodne_hladanie, nahodny_kandidat
from mhd.evaluate import Hodnotitel
from mhd.metody import METODY, HodnotitelCezRozpocet, Rozpocet, RozpocetMinuty
from mhd.metody.zaklad import CestovnyPoriadokPamat
from mhd.model import Kandidat, Poziadavka, Usek
from mhd.params import Parametre

PO, NE = date(2026, 11, 16), date(2026, 11, 22)
PAR = Parametre()
DVOJICE = [("01", "03"), ("01", "08"), ("02", "01"), ("03", "07"), ("08", "06")]


def poz(cp, start: str, ciel: str, datum: date = PO, t0: int = 25200) -> Poziadavka:
    return Poziadavka(f"{start}-{ciel}", cp.suradnice(start), cp.suradnice(ciel), datum, t0)


@pytest.fixture
def hod(cp):
    return Hodnotitel(cp, PAR)


def nahodni(cp, p, n, seed=0):
    rng, pamat = random.Random(seed), Pamat(cp, p)
    return [nahodny_kandidat(cp, p, PAR, rng, pamat) for _ in range(n)]


# ------------------------------------------------------------ Rozpocet
def test_rozpocet_pocita_presne_a_minie_sa(cp, hod):
    p = poz(cp, "01", "08")
    hod.pocet_vyhodnoteni = 5
    rz = Rozpocet(hod, p, 7)
    kandidati = nahodni(cp, p, 10)
    for i, k in enumerate(kandidati[:7], start=1):
        rz.ohodnot(k)
        assert rz.pocet == i and rz.zostava == 7 - i
    with pytest.raises(RozpocetMinuty):
        rz.ohodnot(kandidati[7])
    assert rz.pocet == 7 and hod.pocet_vyhodnoteni == 5 + 7  # nad limit sa nehodnotí


def test_rozpocet_neplatny_limit(cp, hod):
    with pytest.raises(ValueError):
        Rozpocet(hod, poz(cp, "01", "03"), 0)


def test_rozpocet_vysledok_bez_vyhodnotenia(cp, hod):
    with pytest.raises(RuntimeError):
        Rozpocet(hod, poz(cp, "01", "03"), 5).vysledok("x")


@pytest.mark.parametrize("start,ciel", DVOJICE)
def test_rozpocet_najlepsi_historia_a_statistika(cp, hod, start, ciel):
    p = poz(cp, start, ciel)
    kandidati = nahodni(cp, p, 150, seed=7)
    rz = Rozpocet(hod, p, 150)
    gs = [rz.ohodnot(k).g for k in kandidati]
    v = rz.vysledok("test", {"a": 1})

    # najlepší = prvý kandidát s minimálnym g
    i_min = gs.index(min(gs))
    assert v.hodnotenie.g == min(gs)
    assert v.kandidat == kandidati[i_min]
    assert v.vyhodnotenie_najlepsieho == i_min + 1

    # história: prvé vyhodnotenie + každé ostré zlepšenie, g klesá
    ocakavana, best = [], math.inf
    for i, g in enumerate(gs, start=1):
        if i == 1 or g < best:
            ocakavana.append((i, g))
            best = g
    assert v.historia == ocakavana
    assert all(a[1] > b[1] for a, b in zip(v.historia, v.historia[1:]))
    assert v.historia[-1] == (v.vyhodnotenie_najlepsieho, v.hodnotenie.g)

    # štatistika
    hs = [Hodnotitel(cp, PAR).ohodnot(k, p) for k in kandidati]
    assert v.pocet_vyhodnoteni == 150
    assert v.pocet_pripustnych == sum(h.pripustny for h in hs)
    assert v.pocet_nedekodovatelnych == sum(not h.dekodovatelny for h in hs)
    assert v.pocet_pripustnych + v.pocet_nepripustnych + v.pocet_nedekodovatelnych == 150
    assert sum(v.porusenia.values()) == sum(len(h.porusenia) for h in hs)
    assert v.metoda == "test" and v.info == {"a": 1} and v.cas_behu_s >= 0


def test_rozpocet_pri_rovnosti_necha_prveho(cp, hod):
    p = poz(cp, "01", "03")
    a = Kandidat([Usek("1", "01", "03")])
    b = Kandidat([Usek("1", "01", "03")])
    rz = Rozpocet(hod, p, 5)
    rz.ohodnot(a)
    rz.ohodnot(b)
    assert rz.vyhodnotenie_najlepsieho == 1 and rz.historia == [(1, 7.0)]


def test_rozpocet_uklada_kopiu_najlepsieho(cp, hod):
    p = poz(cp, "01", "03")
    k = Kandidat([Usek("1", "01", "03")])
    rz = Rozpocet(hod, p, 5)
    rz.ohodnot(k)
    k.useky.append(Usek("2", "02", "08"))  # metóda zmení svoj zoznam
    assert rz.najlepsi.useky == [Usek("1", "01", "03")]


def test_rozpocet_nedekodovatelny_prvy(cp, hod):
    p = poz(cp, "08", "02")
    rz = Rozpocet(hod, p, 3)
    rz.ohodnot(Kandidat([Usek("2", "08", "02")]))  # O2 – g = inf
    assert rz.historia == [(1, math.inf)] and rz.najlepsie_g == math.inf
    rz.ohodnot(Kandidat([]))
    assert rz.historia[-1][0] == 2 and rz.najlepsie_g < math.inf


def test_hodnotitel_cez_rozpocet(cp, hod):
    p = poz(cp, "01", "03")
    rz = Rozpocet(hod, p, 2)
    proxy = HodnotitelCezRozpocet(rz)
    proxy.ohodnot(Kandidat([]), p)
    assert proxy.pocet_vyhodnoteni == rz.pocet == hod.pocet_vyhodnoteni == 1
    with pytest.raises(ValueError):
        proxy.ohodnot(Kandidat([]), poz(cp, "01", "08"))
    proxy.ohodnot(Kandidat([]), p)
    with pytest.raises(RozpocetMinuty):
        proxy.ohodnot(Kandidat([]), p)


def test_cestovny_poriadok_pamat_vracia_to_iste(cp):
    pc = CestovnyPoriadokPamat(cp)
    for datum in (PO, date(2026, 11, 21), NE):
        for z in ["01", "02", "03", "05", "07", "08"]:
            for _ in range(2):  # druhýkrát z pamäte
                assert pc.linky_na_zastavke(z, datum) == cp.linky_na_zastavke(z, datum)
                for l in cp.linky_na_zastavke(z, datum):
                    assert pc.zastavky_za(l, z, datum) == cp.zastavky_za(l, z, datum)
    bod = cp.suradnice("07")
    assert pc.zastavky_v_okoli(bod, 400) == cp.zastavky_v_okoli(bod, 400)
    pc.zastavky_v_okoli(bod, 400).clear()  # zmena vrátenej kópie nepokazí pamäť
    assert pc.zastavky_v_okoli(bod, 400) == cp.zastavky_v_okoli(bod, 400)
    assert pc.suradnice("01") == cp.suradnice("01") and pc.je_zastavka("09")


def test_cestovny_poriadok_pamat_kopia_a_pickle(cp):
    # objekt vytvorený bez __init__ (copy, pickle, multiprocessing) nesmie zacykliť __getattr__;
    # pickle tu načítava iba vlastný objekt práve vytvorený v teste (bezpečné)
    pc = CestovnyPoriadokPamat(cp)
    pc.linky_na_zastavke("02", PO)
    for kopia in (copy.copy(pc), pickle.loads(pickle.dumps(pc))):
        assert kopia.linky_na_zastavke("02", PO) == cp.linky_na_zastavke("02", PO)
    with pytest.raises(AttributeError):
        CestovnyPoriadokPamat.__new__(CestovnyPoriadokPamat)._cp


def test_rozpocet_zapocita_aj_vyhodnotenie_s_chybou(cp, hod):
    class Chybny:
        useky = None  # ohodnot spadne na len(None)

    rz = Rozpocet(hod, poz(cp, "01", "03"), 3)
    with pytest.raises(TypeError):
        rz.ohodnot(Chybny())
    assert rz.pocet == hod.pocet_vyhodnoteni == 1


# ------------------------------------------------------------ register a adaptéry
def test_register_metod():
    assert set(METODY) == {"greedy", "nahodne", "ivr", "ga", "ils", "mga"}  # ils, mga: 4. fáza (B)
    for nazov, f in METODY.items():
        params = list(inspect.signature(f).parameters.values())
        assert [x.name for x in params[:6]] == \
            ["hodnotitel", "cp", "p", "par", "rozpocet", "seed"], nazov
        assert params[4].default == 1000 and params[5].default == 0
        assert params[-1].kind is inspect.Parameter.VAR_KEYWORD, nazov  # **nastavenia


@pytest.mark.parametrize("start,ciel", DVOJICE)
def test_adapter_greedy_zhodny_s_povodnym(cp, start, ciel):
    p = poz(cp, start, ciel)
    hod = Hodnotitel(cp, PAR)
    v = METODY["greedy"](hod, cp, p, PAR)
    r, volani = greedy(Hodnotitel(cp, PAR), cp, p, PAR)
    assert v.kandidat == r.kandidat and v.hodnotenie.g == r.hodnotenie.g
    assert v.pocet_vyhodnoteni == 2 == hod.pocet_vyhodnoteni
    assert v.pocet_pripustnych == r.pocet_pripustnych
    assert v.pocet_nedekodovatelnych == r.pocet_nedekodovatelnych
    assert v.porusenia == r.porusenia
    assert v.info == {"volani_najblizsi_odchod": volani}
    assert v.metoda == "greedy"


def test_adapter_greedy_rozpocet_1(cp, hod):
    v = METODY["greedy"](hod, cp, poz(cp, "01", "08"), PAR, rozpocet=1)
    assert v.pocet_vyhodnoteni == 1 == hod.pocet_vyhodnoteni
    assert v.info == {"volani_najblizsi_odchod": None}  # rovnaký tvar ako pri rozpočte ≥ 2


@pytest.mark.parametrize("start,ciel", DVOJICE)
@pytest.mark.parametrize("seed", [0, 3, 11])
def test_adapter_nahodne_zhodny_s_povodnym(cp, start, ciel, seed):
    p = poz(cp, start, ciel)
    hod = Hodnotitel(cp, PAR)
    v = METODY["nahodne"](hod, cp, p, PAR, rozpocet=300, seed=seed)
    r = nahodne_hladanie(Hodnotitel(cp, PAR), cp, p, PAR, rozpocet=300, seed=seed)
    assert v.kandidat == r.kandidat
    assert v.hodnotenie.g == r.hodnotenie.g
    assert (v.pocet_pripustnych, v.pocet_nepripustnych, v.pocet_nedekodovatelnych) == \
           (r.pocet_pripustnych, r.pocet_nepripustnych, r.pocet_nedekodovatelnych)
    assert v.porusenia == r.porusenia
    assert v.pocet_vyhodnoteni == 300 == hod.pocet_vyhodnoteni
    assert v.historia[-1] == (v.vyhodnotenie_najlepsieho, v.hodnotenie.g)


def test_adapter_nahodne_bez_spojov(cp, hod):
    v = METODY["nahodne"](hod, cp, poz(cp, "01", "03", NE), PAR, rozpocet=50)
    assert v.kandidat.useky == [] and v.pocet_vyhodnoteni == 50


def test_adaptery_odmietnu_nezname_nastavenia(cp, hod):
    for nazov in ("greedy", "nahodne"):
        with pytest.raises(TypeError):
            METODY[nazov](hod, cp, poz(cp, "01", "03"), PAR, preklep=1)


def test_ga_je_v_registri(cp, hod):
    # GA implementuje B (podrobné testy v tests/test_ga.py); tu iba kontrakt
    v = METODY["ga"](hod, cp, poz(cp, "01", "03"), PAR, rozpocet=50, seed=0)
    assert v.metoda == "ga" and v.pocet_vyhodnoteni == 50


def test_info_sa_da_ulozit_do_json(cp, hod):
    v = METODY["greedy"](hod, cp, poz(cp, "01", "08"), PAR)
    json.dumps(v.info)
