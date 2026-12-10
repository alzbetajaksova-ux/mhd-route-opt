"""Testy ILS (mhd.metody.ils) a spoločných pomocných funkcií 4. fázy (mhd.metody.pomocne)
na toy sieti (tests/data/toy_gtfs)."""

import itertools
import json
import math
import random

import pytest

from mhd.baselines.greedy import greedy
from mhd.baselines.random_search import PamatV2, nahodny_kandidat_v2
from mhd.evaluate import Hodnotitel
from mhd.metody import METODY, ils, pomocne
from mhd.metody.zaklad import CestovnyPoriadokPamat
from mhd.model import Kandidat, Usek
from mhd.neighborhood import OPERATORY_V2, dekodovatelny, splna_o2, splna_v2, susedia
from mhd.params import Parametre
from test_ga import SledovanyHodnotitel
from test_ivr import NE, PO, SO, ZASTAVKY, optimum, poz  # zdieľané pomocné funkcie

PAR = Parametre()
MIERA = Parametre(penalizacia="miera")


def spusti_ils(cp, p, rozpocet=300, seed=0, par=PAR, **nast):
    return METODY["ils"](Hodnotitel(cp, par), cp, p, par, rozpocet=rozpocet, seed=seed, **nast)


# ------------------------------------------------------------ pomocne
@pytest.mark.parametrize("useky", [[], [Usek("1", "01", "03")],
                                   [Usek("1", "01", "02"), Usek("2", "02", "08")]])
def test_susedia_s_pocitadlom_zhodni_s_neighborhood_v2(cp, useky):
    p = poz(cp, "01", "08")
    k = Kandidat(useky)
    for seed in range(5):
        stat = pomocne.nove_statistiky(OPERATORY_V2)
        a = pomocne.susedia(k, p, cp, PAR, random.Random(seed), 15, OPERATORY_V2, stat)
        b = susedia(k, p, cp, PAR, random.Random(seed), limit=15, operatory=OPERATORY_V2)
        assert a == b
        assert stat["volania_operatorov"] == sum(v[0] for v in stat["operatory"].values())
        assert stat["none_z_operatorov"] == sum(v[1] for v in stat["operatory"].values())


@pytest.mark.parametrize("start,ciel,datum", [("01", "08", PO), ("02", "01", PO),
                                              ("03", "07", SO), ("09", "04", PO)])
def test_dostavanie_ponecha_zaciatok_a_je_dekodovatelne(cp, start, ciel, datum):
    p = poz(cp, start, ciel, datum)
    cpp = CestovnyPoriadokPamat(cp)
    pamat = PamatV2(cpp, p)
    rng = random.Random(7)
    for _ in range(100):
        k = nahodny_kandidat_v2(cpp, p, PAR, rng, pamat)
        for sila in (1, 2, 4):
            y = pomocne.rozbi_a_dostavaj(k, p, cpp, PAR, rng, pamat, sila)
            assert len(y.useky) <= 4
            assert splna_v2(y, p, cp, PAR)  # dekódovateľný, O2, O1 pri štarte, O5
            ponechane = max(0, len(k.useky) - sila)
            assert y.useky[:ponechane] == k.useky[:ponechane]


def test_dostavanie_nedekodovatelneho_prefixu_ho_nezmeni(cp):
    p = poz(cp, "01", "08", NE)  # v nedeľu linky nepremávajú
    prefix = [Usek("1", "01", "02")]
    assert not dekodovatelny(Kandidat(prefix), p, cp, PAR)
    y = pomocne.dostavaj(prefix, p, cp, PAR, random.Random(0), PamatV2(cp, p))
    assert y.useky == prefix


def test_teplota_a_prijatie():
    assert ils.teplota(10.0, 0, 1000) == pytest.approx(10.0)
    assert ils.teplota(10.0, 1000, 1000) == pytest.approx(0.1)
    assert ils.teplota(10.0, 500, 1000) == pytest.approx(1.0)
    rng = random.Random(0)
    assert ils.prijmi(50.0, 50.0, 1.0, "lepsi", rng)
    assert not ils.prijmi(50.0, 51.0, 1e9, "lepsi", rng)
    assert not ils.prijmi(50.0, math.inf, 1e9, "metropolis", rng)
    assert ils.prijmi(math.inf, 300.0, 1.0, "lepsi", rng)
    # pri vysokej teplote sa horší sused prijme takmer vždy, pri nízkej takmer nikdy
    assert sum(ils.prijmi(50.0, 51.0, 1e6, "metropolis", rng) for _ in range(100)) > 95
    assert sum(ils.prijmi(50.0, 60.0, 0.1, "metropolis", rng) for _ in range(100)) == 0


# ------------------------------------------------------------ rozpočet a determinizmus
@pytest.mark.parametrize("prijatie", ils.PRIJATIA)
@pytest.mark.parametrize("rozpocet", [1, 2, 3, 23, 100, 500])
def test_rozpocet_sa_minie_presne(cp, rozpocet, prijatie):
    hod = Hodnotitel(cp, PAR)
    hod.pocet_vyhodnoteni = 9
    v = METODY["ils"](hod, cp, poz(cp, "02", "01"), PAR, rozpocet=rozpocet, seed=1,
                      prijatie=prijatie)
    assert v.metoda == "ils"
    assert v.pocet_vyhodnoteni == rozpocet
    assert hod.pocet_vyhodnoteni == 9 + rozpocet
    assert v.pocet_pripustnych + v.pocet_nepripustnych + v.pocet_nedekodovatelnych == rozpocet
    assert 1 <= v.vyhodnotenie_najlepsieho <= rozpocet


@pytest.mark.parametrize("prijatie", ils.PRIJATIA)
@pytest.mark.parametrize("start,ciel", [("01", "08"), ("02", "01"), ("08", "06")])
def test_rovnaky_seed_rovnaky_vysledok(cp, start, ciel, prijatie):
    p = poz(cp, start, ciel)
    a = spusti_ils(cp, p, 400, seed=5, prijatie=prijatie)
    b = spusti_ils(cp, p, 400, seed=5, prijatie=prijatie)
    assert a.kandidat == b.kandidat
    assert a.historia == b.historia
    assert a.info == b.info


def test_ine_seedy_daju_ine_behy(cp):
    p = poz(cp, "01", "08")
    behy = {json.dumps(spusti_ils(cp, p, 300, seed=s).info, sort_keys=True) for s in range(4)}
    assert len(behy) > 1


@pytest.mark.parametrize("operatory", pomocne.SADY)
@pytest.mark.parametrize("start,ciel,datum", [("01", "08", PO), ("02", "01", PO),
                                              ("03", "05", SO)])
def test_kazdy_vyhodnoteny_kandidat_splna_o2_a_dlzku(cp, start, ciel, datum, operatory):
    p = poz(cp, start, ciel, datum)
    hod = SledovanyHodnotitel(cp, MIERA)
    METODY["ils"](hod, cp, p, MIERA, rozpocet=400, seed=3, operatory=operatory)
    assert len(hod.kandidati) == 400
    for k in hod.kandidati:
        assert len(k.useky) <= 4
        assert splna_o2(k, p, cp)


# ------------------------------------------------------------ kvalita
@pytest.mark.parametrize("prijatie", ils.PRIJATIA)
@pytest.mark.parametrize("start,ciel", [("01", "08"), ("02", "01"), ("03", "07"),
                                        ("08", "06"), ("06", "03"), ("09", "08")])
def test_nie_je_horsi_ako_greedy(cp, start, ciel, prijatie):
    p = poz(cp, start, ciel)
    g_greedy = greedy(Hodnotitel(cp, PAR), cp, p, PAR)[0].hodnotenie.g
    for seed in range(3):
        assert spusti_ils(cp, p, 200, seed=seed, prijatie=prijatie).hodnotenie.g <= g_greedy


@pytest.mark.parametrize("start,ciel,t0,g", [
    ("01", "03", 25200, 7.0),    # scenár 1 z toy README – priama trasa
    ("01", "08", 25200, 23.0),   # scenár 2 – prestup na tej istej zastávke
    ("03", "01", 25200, 12.0),   # scenár 10 – opačný smer
    ("06", "01", 85800, 17.5),   # po polnoci: pešo je lepšie ako spoj 24:05
    ("07", "06", 25200, 2.85),   # scenár 4 – iba pešo
])
def test_najde_rucne_overene_optimum(cp, start, ciel, t0, g):
    v = spusti_ils(cp, poz(cp, start, ciel, t0=t0), 300, seed=0)
    assert v.hodnotenie.g == pytest.approx(g)


@pytest.mark.parametrize("prijatie", ils.PRIJATIA)
@pytest.mark.parametrize("datum,par", [(PO, PAR), (SO, PAR), (PO, MIERA)])
def test_najde_optimum_pre_vsetky_dvojice(cp, datum, par, prijatie):
    """Všetkých 72 dvojíc toy siete: ILS (rozpočet 300) = úplné prehľadávanie.

    Pri pokute podľa miery majú prípustní kandidáti rovnaké g, takže optimum je
    rovnaké ako pri pokute podľa počtu (optimum je na toy sieti prípustné).
    """
    zle = []
    for start, ciel in itertools.permutations(ZASTAVKY, 2):
        p = poz(cp, start, ciel, datum)
        g_opt = optimum(cp, p)
        g = spusti_ils(cp, p, 300, seed=0, par=par, prijatie=prijatie).hodnotenie.g
        assert g >= g_opt - 1e-9  # nikdy lepšie ako optimum
        if g > g_opt + 1e-9:
            zle.append((start, ciel, g, g_opt))
    assert not zle


def test_bez_spojov_vrati_pesho(cp):
    v = spusti_ils(cp, poz(cp, "01", "03", NE), 100, seed=0)
    assert v.kandidat.useky == [] and v.hodnotenie.dekodovatelny
    assert v.pocet_vyhodnoteni == 100  # aj keď sa nič nové nedá vytvoriť, rozpočet sa minie


# ------------------------------------------------------------ info a nastavenia
def test_info_obsahuje_vsetky_polozky(cp):
    v = spusti_ils(cp, poz(cp, "02", "01"), 500, seed=2, prijatie="metropolis")
    i = v.info
    for kluc in ("start", "perturbacie", "kroky", "zlepsujuce_kroky", "horsie_prijate",
                 "prazdne_okolia", "povod_najlepsieho", "perturbacia_najlepsieho",
                 "volania_operatorov", "none_z_operatorov", "operatory", "parametre"):
        assert kluc in i, kluc
    assert i["start"] in ("greedy", "generator")
    assert i["povod_najlepsieho"] in ("greedy", "generator", "lokalne", "perturbacia")
    assert i["perturbacie"] >= 1
    assert 0 <= i["perturbacia_najlepsieho"] <= i["perturbacie"]
    assert i["zlepsujuce_kroky"] + i["horsie_prijate"] <= i["kroky"]
    assert 0 <= i["none_z_operatorov"] <= i["volania_operatorov"]
    assert set(i["operatory"]) == set(OPERATORY_V2)
    assert i["parametre"] == {**ils.PREDVOLENE, "prijatie": "metropolis"}
    json.dumps(i)


def test_lepsi_neprijme_horsieho_suseda(cp):
    v = spusti_ils(cp, poz(cp, "01", "08"), 500, seed=0, prijatie="lepsi")
    assert v.info["horsie_prijate"] == 0


def test_v1_pouzije_operatory_z_3_fazy(cp):
    v = spusti_ils(cp, poz(cp, "01", "08"), 300, seed=0, operatory="v1")
    assert set(v.info["operatory"]) == set(pomocne.sada_operatorov("v1"))


def test_nastavenia(cp):
    p = poz(cp, "01", "08")
    v = spusti_ils(cp, p, 200, seed=0, vzorka=3, stagnacia=5, sila=2, starty=0)
    assert v.info["parametre"]["vzorka"] == 3 and v.info["start"] == "greedy"
    with pytest.raises(TypeError):
        spusti_ils(cp, p, 10, nieco=1)
    for zle in ({"vzorka": 0}, {"stagnacia": 1.5}, {"sila": True}, {"prijatie": "vzdy"},
                {"T0": 0}, {"T0": -1.0}, {"starty": -1}, {"operatory": "v4"},
                {"perturbacia": "nic"}):
        with pytest.raises(ValueError):
            spusti_ils(cp, p, 10, **zle)
