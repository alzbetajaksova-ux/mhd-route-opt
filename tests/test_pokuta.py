"""Testy pokuty podľa miery porušenia (4. fáza) na toy sieti.

g = f + λ · V + μ · M pri Parametre(penalizacia='miera'); M = súčet pomerných
prekročení limitov. Očakávané hodnoty sú zo scenárov v tests/data/toy_gtfs/README.md.
"""

import math
from datetime import date

import pytest

from mhd.evaluate import Hodnotitel
from mhd.instances import posun_bod
from mhd.model import Kandidat, Poziadavka, Usek
from mhd.params import Parametre

PO = date(2026, 11, 16)
POCET = Parametre()
MIERA = Parametre(penalizacia="miera", mu=100.0)
PATRONKA = (48.168411, 17.076723)  # 3 295,77 m pešo od zastávky 01


def poz(cp, start, ciel, t0=25200, datum=PO):
    s = cp.suradnice(start) if isinstance(start, str) else start
    c = cp.suradnice(ciel) if isinstance(ciel, str) else ciel
    return Poziadavka("t", s, c, datum, t0)


def oba(cp, k, p):
    return Hodnotitel(cp, POCET).ohodnot(k, p), Hodnotitel(cp, MIERA).ohodnot(k, p)


def test_neplatne_parametre():
    with pytest.raises(ValueError):
        Parametre(penalizacia="iné")
    with pytest.raises(ValueError):
        Parametre(mu=-1)


@pytest.mark.parametrize("useky,start,ciel,t0", [
    ([Usek("1", "01", "03")], "01", "03", 25200),                        # scenár 1
    ([Usek("1", "01", "02"), Usek("2", "02", "08")], "01", "08", 25200),  # scenár 2
    ([], "07", "06", 25200),                                             # scenár 4 – pešo
])
def test_pripustny_kandidat_ma_nulovu_mieru(cp, useky, start, ciel, t0):
    a, b = oba(cp, Kandidat(useky), poz(cp, start, ciel, t0))
    assert a.pripustny and b.pripustny
    assert a.miera_porusenia == b.miera_porusenia == 0.0
    assert a.f == b.f == a.g == b.g


@pytest.mark.parametrize("useky,start,ciel,t0,f,porusenia,m", [
    # scenár 5 – O1: chôdza 3 295,77 m pri d_max 800 m
    ([Usek("1", "01", "03")], PATRONKA, "03", 25200, 57.0, ["O1"], (3295.77 - 800) / 800),
    # scenár 6 – O5: prestup 1 240,92 m pri d_prestup 400 m
    ([Usek("2", "02", "08"), Usek("3", "06", "01")], "02", "01", 25200, 46.0, ["O5"],
     (1240.92 - 400) / 400),
    # scenár 7 – O6: 4 prestupy pri K_max = 3
    ([Usek("1", "01", "02"), Usek("2", "02", "04"), Usek("2", "04", "05"),
      Usek("2", "05", "07"), Usek("2", "07", "08")], "01", "08", 25200, 68.0, ["O6"], 1 / 3),
    # scenár 8 – O6: príchod 87 060 s pri limite 87 000 s
    ([Usek("3", "06", "01")], "06", "01", 76200, 181.0, ["O6"], 60 / 10800),
])
def test_miera_porusenia_scenare(cp, useky, start, ciel, t0, f, porusenia, m):
    a, b = oba(cp, Kandidat(useky), poz(cp, start, ciel, t0))
    assert a.porusenia == b.porusenia == porusenia
    assert a.f == pytest.approx(f) and b.f == pytest.approx(f)     # f sa nemení
    assert a.miera_porusenia == pytest.approx(m, abs=1e-4)
    assert a.g == pytest.approx(f + 200 * len(porusenia))          # 'pocet' ako doteraz
    assert b.g == pytest.approx(f + 200 * len(porusenia) + 100 * m, abs=1e-2)


def test_menej_poruseny_kandidat_ma_mensie_g(cp):
    """Trasa 900 m od nástupu má pri 'miera' menšie g ako trasa 3,7 km od nástupu.

    Pri 'pocet' majú obe rovnakú pokutu (λ za jedno O1) – g sa líši iba o čas chôdze.
    """
    k = Kandidat([Usek("1", "01", "03")])
    z01 = cp.suradnice("01")
    blizko = poz(cp, posun_bod(z01, 900 / 1.3, 0.0), "03")    # pešo ~900 m
    daleko = poz(cp, posun_bod(z01, 3700 / 1.3, 0.0), "03")   # pešo ~3,7 km
    hb, hd = Hodnotitel(cp, MIERA).ohodnot(k, blizko), Hodnotitel(cp, MIERA).ohodnot(k, daleko)
    assert hb.porusenia == hd.porusenia == ["O1"]
    assert 0 < hb.miera_porusenia < hd.miera_porusenia
    assert hb.g < hd.g
    # rozdiel v g pri 'miera' je väčší ako pri 'pocet' presne o μ · ΔM
    pb, pd = Hodnotitel(cp, POCET).ohodnot(k, blizko), Hodnotitel(cp, POCET).ohodnot(k, daleko)
    assert (hd.g - hb.g) - (pd.g - pb.g) == pytest.approx(
        100 * (hd.miera_porusenia - hb.miera_porusenia))


def test_pripustny_vzdy_lepsi_ako_nepripustny(cp):
    """Pokuta pridáva μ · M ≥ 0, takže neprípustný má stále g ≥ λ > f prípustného."""
    p = poz(cp, PATRONKA, "03")
    pesho = Hodnotitel(cp, MIERA).ohodnot(Kandidat([]), p)   # pešo, prípustné
    o1 = Hodnotitel(cp, MIERA).ohodnot(Kandidat([Usek("1", "01", "03")]), p)
    assert pesho.pripustny and not o1.pripustny and pesho.g < o1.g


def test_nedekodovatelny_ostava_inf(cp):
    _, b = oba(cp, Kandidat([Usek("2", "08", "02")]), poz(cp, "08", "02"))
    assert math.isinf(b.g) and math.isinf(b.f) and not b.dekodovatelny
