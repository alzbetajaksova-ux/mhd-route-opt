"""Testy dosiahnuteľnosti (mhd.dosah), generátora v3 a normalizovanej pokuty miera_log."""

import itertools
import math
import random
from datetime import date

import pytest

from mhd import geo
from mhd.baselines.random_search import (
    MAX_USEKOV,
    PamatV3,
    nahodne_hladanie,
    nahodny_kandidat_v2,
    vyber_generator,
    vytvor_pamat,
    zostava_dosahu,
)
from mhd.dosah import INF, Dosah
from mhd.evaluate import Hodnotitel
from mhd.metody import METODY, pomocne
from mhd.model import Kandidat, Poziadavka, Usek
from mhd.params import Parametre

PO, NE = date(2026, 11, 16), date(2026, 11, 22)
PAR = Parametre()
ZASTAVKY = ["01", "02", "03", "04", "05", "06", "07", "08", "09"]
PATRONKA = (48.168411, 17.076723)


def poz(cp, start, ciel, t0=25200, datum=PO):
    s = cp.suradnice(start) if isinstance(start, str) else start
    c = cp.suradnice(ciel) if isinstance(ciel, str) else ciel
    return Poziadavka("t", s, c, datum, t0)


def najmenej_jazd(cp, p, par=PAR, max_jazd=4):
    """Nezávislý výpočet: najmenší počet jázd zo zastávok do d_max od štartu po zastávku
    do d_max od cieľa; prestup do d_prestup (aj tá istá). Iba topológia, bez časov."""
    cielove = {z for z in ZASTAVKY if geo.pesia_vzdialenost_m(cp.suradnice(z), p.ciel, par) <= par.d_max}
    start = [z for z in ZASTAVKY if geo.pesia_vzdialenost_m(p.start, cp.suradnice(z), par) <= par.d_max]
    aktualne = set(start)  # kde možno nastúpiť
    for k in range(1, max_jazd + 1):
        vystupy = {v for z in aktualne for l in cp.linky_na_zastavke(z, p.datum)
                   for v in cp.zastavky_za(l, z, p.datum)}
        if vystupy & cielove:
            return k
        aktualne = {z for v in vystupy for z in ZASTAVKY
                    if z == v or geo.pesia_vzdialenost_m(cp.suradnice(v), cp.suradnice(z), par)
                    <= par.d_prestup}
    return INF


# ------------------------------------------------------------ Dosah
def test_dosah_rucne_overene_hodnoty(cp):
    d = Dosah(cp, poz(cp, "01", "03"), PAR)
    assert d.aktivne
    # vzdialenosti od cieľa 03: 02 = 626 m, 09 = 515 m (cieľová zóna ≤ 800 m), 01 = 1 948 m
    assert d.po_vystupe("03") == d.po_vystupe("02") == d.po_vystupe("09") == 0
    assert d.po_vystupe("01") == 1                                   # z 01 ešte jedna jazda (linka 1)
    assert d.z_nastupu("01") == 1 and d.z_nastupu("02") == 1         # priama linka 1
    assert d.z_nastupu("06") == 2                                    # 06 → 01 (linka 3), 01 → 03 (linka 1)
    assert d.po_vystupe("07") == 2                                   # výstup na 07 → pešo 06 (221 m) → 2 jazdy
    assert d.po_vystupe("08") == INF and d.z_nastupu("08") == INF    # 08 je konečná linky 2, 06 je 1,2 km ďaleko
    assert d.z_nastupu("07") == INF                                  # linka 2 z 07 vedie iba na 08


@pytest.mark.parametrize("start,ciel", list(itertools.permutations(ZASTAVKY, 2)))
def test_dosah_zodpoveda_nezavislemu_vypoctu(cp, start, ciel):
    p = poz(cp, start, ciel)
    d = Dosah(cp, p, PAR)
    startove = [z for z in ZASTAVKY
                if geo.pesia_vzdialenost_m(p.start, cp.suradnice(z), PAR) <= PAR.d_max]
    ocakavane = najmenej_jazd(cp, p)
    skutocne = min((d.z_nastupu(z) for z in startove), default=INF)
    assert skutocne == ocakavane
    assert d.aktivne == (ocakavane != INF)


def test_dosah_bez_spojov_je_neaktivny(cp):
    d = Dosah(cp, poz(cp, "01", "03", datum=NE), PAR)
    assert not d.aktivne and d.po_vystupe("03") == 0 and d.z_nastupu("01") == INF


def test_dosah_pamat_medzi_instanciami_nemeni_vysledok(cp):
    p = poz(cp, "01", "08")
    a = Dosah(cp, p, PAR)
    b = Dosah(cp, p, PAR)  # druhýkrát z pamäte
    assert all(a.po_vystupe(z) == b.po_vystupe(z) for z in ZASTAVKY)


# ------------------------------------------------------------ generátor v3
@pytest.mark.parametrize("start,ciel", [("01", "03"), ("01", "08"), ("02", "01"), ("03", "07"),
                                        ("06", "03"), ("09", "08")])
@pytest.mark.parametrize("t0", [25200, 30600])
def test_v3_kandidati_su_dekodovatelni_a_orezani(cp, start, ciel, t0):
    p = poz(cp, start, ciel, t0)
    pam = PamatV3(cp, p, PAR)
    hod = Hodnotitel(cp, PAR)
    rng = random.Random(1)
    for _ in range(200):
        k = nahodny_kandidat_v2(cp, p, PAR, rng, pam)
        assert hod.ohodnot(k, p).dekodovatelny and len(k.useky) <= MAX_USEKOV
        if pam.dosah is not None:
            for i, u in enumerate(k.useky):
                assert pam.dosah.po_vystupe(u.vystup) <= MAX_USEKOV - i - 1


def test_v3_vytvara_viac_pripustnych_ako_v2(cp):
    p = poz(cp, "06", "03", t0=25200)  # 06 → 01 (3) → 03 (1): dve jazdy
    hod = Hodnotitel(cp, PAR)
    prip = {}
    for nazov in ("v2", "v3"):
        pam = vytvor_pamat(nazov, cp, p, PAR)
        rng = random.Random(0)
        prip[nazov] = sum(hod.ohodnot(nahodny_kandidat_v2(cp, p, PAR, rng, pam), p).pripustny
                          for _ in range(300))
    assert prip["v3"] >= prip["v2"]


def test_v3_neriesitelna_inštancia_sa_sprava_ako_v2(cp):
    p = poz(cp, "01", "03", datum=NE)  # v nedeľu nič nepremáva
    pam = PamatV3(cp, p, PAR)
    assert pam.dosah is None and zostava_dosahu(pam, []) is None
    assert nahodny_kandidat_v2(cp, p, PAR, random.Random(0), pam).useky == []


def test_v2_pamat_nema_dosah_a_ignoruje_zostavu(cp):
    p = poz(cp, "01", "08")
    pam = vytvor_pamat("v2", cp, p, PAR)
    assert pam.dosah is None and zostava_dosahu(pam, []) is None
    a = pam.moznosti_k_cielu(p.start, PAR.d_max, PAR)
    assert pam.moznosti_k_cielu(p.start, PAR.d_max, PAR, 0) == a


def test_v3_deterministicky(cp):
    p = poz(cp, "01", "08")
    pam = PamatV3(cp, p, PAR)
    a = [nahodny_kandidat_v2(cp, p, PAR, random.Random(5), pam) for _ in range(3)]
    b = [nahodny_kandidat_v2(cp, p, PAR, random.Random(5), PamatV3(cp, p, PAR)) for _ in range(3)]
    assert a == b


def test_zostava_dosahu_vypne_filter_pre_neuspesny_prefix(cp):
    p = poz(cp, "01", "03")
    pam = PamatV3(cp, p, PAR)
    assert zostava_dosahu(pam, []) == MAX_USEKOV - 1
    # prefix 3 úsekov pri zastávke, z ktorej ciel nedosiahne v poslednom úseku → bez filtra
    zly = [Usek("1", "01", "02")] * 3 + []
    assert zostava_dosahu(pam, zly) in (None, 0)


def test_vyber_generatora_v3():
    assert vyber_generator("v3") is nahodny_kandidat_v2
    with pytest.raises(ValueError):
        vyber_generator("v4")


def test_nahodne_hladanie_a_adapter_s_generatorom_v3(cp):
    p = poz(cp, "06", "03")
    r = nahodne_hladanie(Hodnotitel(cp, PAR), cp, p, PAR, rozpocet=100, seed=2, generator="v3")
    assert r.pocet_vyhodnoteni == 100 and r.pocet_nedekodovatelnych == 0
    v = METODY["nahodne"](Hodnotitel(cp, PAR), cp, p, PAR, rozpocet=100, seed=2, generator="v3")
    assert v.info["generator"] == "v3" and v.info["cas_dosah_s"] >= 0
    assert v.kandidat == r.kandidat


def test_pomocne_v3(cp):
    p = poz(cp, "01", "08")
    assert pomocne.sada_operatorov("v3") is pomocne.sada_operatorov("v2")
    gen, pamat = pomocne.generator("v3", cp, p, PAR)
    assert isinstance(pamat, PamatV3)
    k = gen(PAR, random.Random(0))
    assert Hodnotitel(cp, PAR).ohodnot(k, p).dekodovatelny


@pytest.mark.parametrize("metoda", ["ils", "mga"])
def test_metody_s_operatory_v3(cp, metoda):
    p = poz(cp, "06", "03")
    hod = Hodnotitel(cp, PAR)
    v = METODY[metoda](hod, cp, p, PAR, rozpocet=150, seed=1, operatory="v3")
    assert v.pocet_vyhodnoteni == 150 and v.pripustny
    again = METODY[metoda](Hodnotitel(cp, PAR), cp, p, PAR, rozpocet=150, seed=1, operatory="v3")
    assert again.kandidat == v.kandidat and again.historia == v.historia


# ------------------------------------------------------------ miera_log
def test_neplatna_penalizacia():
    with pytest.raises(ValueError):
        Parametre(penalizacia="log")
    Parametre(penalizacia="miera_log")


@pytest.mark.parametrize("useky,start,ciel,t0,f,x", [
    # scenár 5 – O1: chôdza 3 295,77 m pri d_max 800 m
    ([Usek("1", "01", "03")], PATRONKA, "03", 25200, 57.0, [(3295.77 - 800) / 800]),
    # scenár 6 – O5: prestup 1 240,92 m pri d_prestup 400 m
    ([Usek("2", "02", "08"), Usek("3", "06", "01")], "02", "01", 25200, 46.0,
     [(1240.92 - 400) / 400]),
    # scenár 7 – O6: 4 prestupy pri K_max = 3
    ([Usek("1", "01", "02"), Usek("2", "02", "04"), Usek("2", "04", "05"),
      Usek("2", "05", "07"), Usek("2", "07", "08")], "01", "08", 25200, 68.0, [1 / 3]),
    # scenár 8 – O6: príchod 60 s po limite; mierka = čas chôdze na d_max (800 / 1,3 s)
    ([Usek("3", "06", "01")], "06", "01", 76200, 181.0, [60 / (800 / 1.3)]),
])
def test_miera_log_scenare(cp, useky, start, ciel, t0, f, x):
    p = poz(cp, start, ciel, t0)
    h = Hodnotitel(cp, Parametre(penalizacia="miera_log", mu=50.0)).ohodnot(Kandidat(useky), p)
    m_log = sum(math.log1p(v) for v in x)
    assert h.miera_log == pytest.approx(m_log, abs=1e-3)
    assert h.f == pytest.approx(f)
    assert h.g == pytest.approx(f + 200 * len(h.porusenia) + 50 * m_log, abs=0.05)


def test_miera_log_porovnatelna_medzi_o1_a_o6(cp):
    """V M dominuje chôdza (tisíckrát viac ako minúta oneskorenia), v M_log nie."""
    o1 = Hodnotitel(cp, Parametre()).ohodnot(Kandidat([Usek("1", "01", "03")]),
                                             poz(cp, PATRONKA, "03"))
    o6 = Hodnotitel(cp, Parametre()).ohodnot(Kandidat([Usek("3", "06", "01")]),
                                             poz(cp, "06", "01", 76200))
    assert o1.miera_porusenia / o6.miera_porusenia > 500
    assert o1.miera_log / o6.miera_log < 20


def test_miera_log_pripustny_a_pocet_bez_zmeny(cp):
    p = poz(cp, "01", "03")
    k = Kandidat([Usek("1", "01", "03")])
    a = Hodnotitel(cp, Parametre()).ohodnot(k, p)
    b = Hodnotitel(cp, Parametre(penalizacia="miera_log")).ohodnot(k, p)
    assert a.g == b.g == a.f and b.miera_log == 0.0
    # režim 'pocet' ignoruje miera_log
    h = Hodnotitel(cp, Parametre()).ohodnot(Kandidat([Usek("1", "01", "03")]), poz(cp, PATRONKA, "03"))
    assert h.g == pytest.approx(h.f + 200) and h.miera_log > 0


def test_miera_log_menej_poruseny_ma_mensie_g(cp):
    from mhd.instances import posun_bod
    k = Kandidat([Usek("1", "01", "03")])
    z01 = cp.suradnice("01")
    par = Parametre(penalizacia="miera_log")
    b = Hodnotitel(cp, par).ohodnot(k, poz(cp, posun_bod(z01, 900 / 1.3, 0.0), "03"))
    d = Hodnotitel(cp, par).ohodnot(k, poz(cp, posun_bod(z01, 3700 / 1.3, 0.0), "03"))
    assert 0 < b.miera_log < d.miera_log and b.g < d.g
