"""Testy generátora kandidátov v2 (4. fáza) na toy sieti a na reálnych dátach."""

import random
from datetime import date
from pathlib import Path

import pytest

from mhd import geo
from mhd.baselines.random_search import (
    PamatV2,
    nahodne_hladanie,
    nahodny_kandidat,
    nahodny_kandidat_v2,
    vyber_generator,
)
from mhd.evaluate import Hodnotitel
from mhd.metody import METODY
from mhd.model import Poziadavka
from mhd.neighborhood import splna_v2
from mhd.params import Parametre

PO, NE = date(2026, 11, 16), date(2026, 11, 22)
PAR = Parametre()
KOREN = Path(__file__).resolve().parents[1]
DVOJICE = [("01", "03"), ("01", "08"), ("02", "01"), ("03", "07"), ("08", "06"), ("06", "03")]


def poz(cp, start, ciel, t0=25200, datum=PO):
    return Poziadavka(f"{start}-{ciel}", cp.suradnice(start), cp.suradnice(ciel), datum, t0)


@pytest.mark.parametrize("t0", [25200, 30600])
@pytest.mark.parametrize("start,ciel", DVOJICE)
def test_kandidat_v2_je_dekodovatelny(cp, start, ciel, t0):
    p = poz(cp, start, ciel, t0)
    hod = Hodnotitel(cp, PAR)
    rng, pamat = random.Random(0), PamatV2(cp, p)
    for _ in range(300):
        k = nahodny_kandidat_v2(cp, p, PAR, rng, pamat)
        assert len(k.useky) <= 4
        assert splna_v2(k, p, cp, PAR)          # O2, nástup do d_max, prestupy do d_prestup
        h = hod.ohodnot(k, p)
        assert h.dekodovatelny
        assert "O5" not in h.porusenia
        # skončí pri cieli: pred posledným úsekom žiadny výstup nie je do d_max od cieľa
        for u in k.useky[:-1]:
            assert geo.pesia_vzdialenost_m(cp.suradnice(u.vystup), p.ciel, PAR) > PAR.d_max


def test_v2_bez_spojov_vrati_pesho(cp):
    k = nahodny_kandidat_v2(cp, poz(cp, "01", "03", datum=NE), PAR, random.Random(0))
    assert k.useky == []


def test_v2_mimo_casoveho_okna_vrati_pesho(cp):
    # o 9:00 už žiadna linka nemá spoj (posledné okolo 8:55)
    p = poz(cp, "01", "03", t0=32400)
    for s in range(20):
        assert nahodny_kandidat_v2(cp, p, PAR, random.Random(s)).useky == []


def test_v2_deterministicky(cp):
    p = poz(cp, "01", "08")
    a = [nahodny_kandidat_v2(cp, p, PAR, random.Random(5)) for _ in range(3)]
    b = [nahodny_kandidat_v2(cp, p, PAR, random.Random(5)) for _ in range(3)]
    assert a == b


def test_vyber_generatora():
    assert vyber_generator("v1") is nahodny_kandidat
    assert vyber_generator("v2") is nahodny_kandidat_v2
    with pytest.raises(ValueError):
        vyber_generator("v3")


def test_nahodne_hladanie_s_generatorom(cp):
    p = poz(cp, "02", "01", t0=30600)  # 8:30 – v1 tvorí aj nedekódovateľných (O3)
    v1 = nahodne_hladanie(Hodnotitel(cp, PAR), cp, p, PAR, rozpocet=200, seed=1)
    v1b = nahodne_hladanie(Hodnotitel(cp, PAR), cp, p, PAR, rozpocet=200, seed=1, generator="v1")
    v2 = nahodne_hladanie(Hodnotitel(cp, PAR), cp, p, PAR, rozpocet=200, seed=1, generator="v2")
    assert v1.kandidat == v1b.kandidat and v1.hodnotenie.g == v1b.hodnotenie.g  # predvolene v1
    assert v2.pocet_nedekodovatelnych == 0 < v1.pocet_nedekodovatelnych
    assert v2.hodnotenie.g <= v1.hodnotenie.g


def test_adapter_nahodne_generator(cp):
    p = poz(cp, "01", "08")
    v = METODY["nahodne"](Hodnotitel(cp, PAR), cp, p, PAR, rozpocet=100, seed=0, generator="v2")
    assert v.info == {"generator": "v2"} and v.pocet_nedekodovatelnych == 0
    r = nahodne_hladanie(Hodnotitel(cp, PAR), cp, p, PAR, rozpocet=100, seed=0, generator="v2")
    assert v.kandidat == r.kandidat
    with pytest.raises(ValueError):
        METODY["nahodne"](Hodnotitel(cp, PAR), cp, p, PAR, generator="zly")


@pytest.fixture(scope="module")
def realne():
    if not (KOREN / "data" / "gtfs" / "stop_times.txt").exists():
        pytest.skip("chýba data/gtfs")
    from mhd.gtfs import CestovnyPoriadok
    from mhd.instances import nacitaj_instancie
    from mhd.metody.zaklad import CestovnyPoriadokPamat
    cp = CestovnyPoriadok.nacitaj(str(KOREN / "data" / "gtfs"))
    return CestovnyPoriadokPamat(cp), nacitaj_instancie(KOREN / "data" / "instances.json")


@pytest.mark.parametrize("i", [0, 20, 40, 47, 59])
def test_realne_v2_iba_dekodovatelne(realne, i):
    cp, instancie = realne
    p = instancie[i]
    hod = Hodnotitel(cp, PAR)
    rng, pamat = random.Random(i), PamatV2(cp, p)
    for _ in range(200):
        assert hod.ohodnot(nahodny_kandidat_v2(cp, p, PAR, rng, pamat), p).dekodovatelny
