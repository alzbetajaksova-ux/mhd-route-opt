"""Testy presnej referencie (src/mhd/referencia.py).

Toy sieť: pre všetky dvojice zastávok a viac dátumov a časov odchodu sa f_opt
porovná s úplným prehľadávaním všetkých kandidátov do 4 úsekov cez ohodnot.
Reálne dáta: optimálny kandidát ohodnotený dekóderom dá presne f_opt a f_opt
nie je horšie ako greedy (test sa preskočí, ak chýba data/gtfs).
"""

import itertools
import math
from datetime import date
from pathlib import Path

import pytest

from mhd import geo
from mhd.baselines.greedy import greedy
from mhd.evaluate import Hodnotitel
from mhd.model import Kandidat, Poziadavka, Usek
from mhd.params import Parametre
from mhd.referencia import Referencia, optimum

PO, SVIATOK, SO, NE = date(2026, 11, 16), date(2026, 11, 17), date(2026, 11, 21), date(2026, 11, 22)
PAR = Parametre()
ZASTAVKY = ["01", "02", "03", "04", "05", "06", "07", "08", "09"]
PATRONKA = (48.1684112548828, 17.0767230987549)
KOREN = Path(__file__).resolve().parents[1]


def poz(cp, start, ciel, datum=PO, t0=25200) -> Poziadavka:
    bod = lambda x: cp.suradnice(x) if isinstance(x, str) else x  # noqa: E731
    return Poziadavka("test", bod(start), bod(ciel), datum, t0)


def uplne_prehladavanie(cp, p: Poziadavka, par: Parametre = PAR) -> float:
    """Najmenšie f prípustného kandidáta cez všetkých kandidátov do 4 úsekov.

    Prehľadávajú sa reťazce úsekov so splneným O2, prvým nástupom do d_max od
    štartu a prestupmi do d_prestup. Ostatní kandidáti porušujú O1 alebo O5
    natrvalo (predĺženie to nenapraví), takže prípustní byť nemôžu. Vetva sa
    oreže, ak je nedekódovateľná alebo ak už jej doterajší príchod + α · prestupy
    nie je lepší ako najlepšie nájdené f.
    """
    d = p.datum
    hod = Hodnotitel(cp, par)
    useky = [Usek(l, z, v) for z in cp.zastavky() for l in cp.linky_na_zastavke(z, d)
             for v in cp.zastavky_za(l, z, d)]
    dist = lambda a, b: geo.pesia_vzdialenost_m(cp.suradnice(a), cp.suradnice(b), par)  # noqa: E731
    nadvazuje = {a: [b for b in useky if dist(a.vystup, b.nastup) <= par.d_prestup] for a in useky}
    prve = [u for u in useky
            if geo.pesia_vzdialenost_m(p.start, cp.suradnice(u.nastup), par) <= par.d_max]

    h0 = hod.ohodnot(Kandidat([]), p)
    best = h0.f if h0.pripustny else math.inf

    def rozsir(trasa):
        nonlocal best
        h = hod.ohodnot(Kandidat(list(trasa)), p)
        if h.pripustny:
            best = min(best, h.f)
        if len(trasa) == 4 or not h.dekodovatelny:
            return
        prichod = [c for c in h.itinerar if c.typ == "jazda"][-1].cas_do
        if (prichod - p.cas_odchodu) / 60 + par.penalizacia_prestupu * len(trasa) >= best:
            return
        for b in nadvazuje[trasa[-1]]:
            rozsir(trasa + [b])

    for u in prve:
        rozsir([u])
    return best


def over_referenciu(cp, p, par=PAR) -> Referencia:
    """Spoločné kontroly: kandidát dá presne f_opt a sedí počet prestupov."""
    r = optimum(cp, p, par)
    h = Hodnotitel(cp, par).ohodnot(r.kandidat, p)
    if math.isinf(r.f_opt):
        assert r.kandidat.useky == []
        assert not h.pripustny
    else:
        assert h.pripustny
        assert h.f == pytest.approx(r.f_opt, abs=1e-9)
    assert r.prestupy == max(0, len(r.kandidat.useky) - 1)
    assert len(r.kandidat.useky) <= par.max_prestupov + 1
    assert r.cas_s >= 0
    return r


# ------------------------------------------------------------ toy sieť: zhoda s úplným prehľadávaním
@pytest.mark.parametrize("datum,t0", [
    (PO, 25200),   # po 7:00
    (PO, 26100),   # po 7:15
    (PO, 30600),   # po 8:30 – koniec prevádzky blízko
    (SO, 25200),   # sobota – iba linka 4
    (SVIATOK, 25200),  # výnimka v kalendári
    (NE, 25200),   # nič nepremáva – iba pešo
    (PO, 76200),   # 21:10 – horizont a spoj po polnoci
])
def test_zhoda_s_uplnym_prehladavanim(cp, datum, t0):
    zle = []
    for start, ciel in itertools.permutations(ZASTAVKY, 2):
        p = poz(cp, start, ciel, datum, t0)
        r = over_referenciu(cp, p)
        f_up = uplne_prehladavanie(cp, p)
        if not (r.f_opt == pytest.approx(f_up, abs=1e-9) or r.f_opt == f_up == math.inf):
            zle.append((start, ciel, r.f_opt, f_up))
    assert not zle


@pytest.mark.parametrize("par", [
    Parametre(d_prestup=1300.0),          # povolený prestup 08 -> 06
    Parametre(penalizacia_prestupu=0.0),  # bez penalizácie prestupu
    Parametre(max_prestupov=1),           # najviac 2 jazdy
    Parametre(d_max=300.0),               # krátka chôdza k zastávke
])
def test_zhoda_pri_inych_parametroch(cp, par):
    for start, ciel in itertools.permutations(ZASTAVKY, 2):
        p = poz(cp, start, ciel)
        r = over_referenciu(cp, p, par)
        f_up = uplne_prehladavanie(cp, p, par)
        assert r.f_opt == pytest.approx(f_up, abs=1e-9) or r.f_opt == f_up == math.inf, (start, ciel)


# ------------------------------------------------------------ toy sieť: ručne overené prípady
@pytest.mark.parametrize("start,ciel,datum,t0,f,useky", [
    ("01", "03", PO, 25200, 7.0, [("1", "01", "03")]),                      # priama trasa
    ("02", "01", PO, 25200, 12.0, [("1", "02", "01")]),                     # linka 1 opačným smerom, spoj 7:08 -> 7:12
    ("03", "05", SO, 25200, 5.0, [("4", "03", "05")]),                      # sobotná linka
    ("01", "08", PO, 25200, 23.0, [("1", "01", "02"), ("2", "02", "08")]),  # prestup bez chôdze (toy README č. 2)
    ("06", "01", PO, 85800, 17.5, []),                                      # o 23:50 je chôdza rýchlejšia
])
def test_rucne_overene(cp, start, ciel, datum, t0, f, useky):
    r = over_referenciu(cp, poz(cp, start, ciel, datum, t0))
    assert r.f_opt == pytest.approx(f)
    assert r.kandidat.useky == [Usek(*u) for u in useky]


def test_spoj_po_polnoci_v_kole_1(cp):
    # toy README č. 9: spoj 3_0_2405 dá f = 21; chôdza (17,5) je lepšia, ale kolo 1 ho nájde
    r = optimum(cp, poz(cp, "06", "01", PO, 85800), PAR)
    assert r.info["f_po_kolach"][1] == pytest.approx(21.0)


def test_iba_pesho_ked_nic_nepremava(cp):
    p = poz(cp, "07", "06", NE)
    r = over_referenciu(cp, p)
    assert r.kandidat.useky == []
    assert r.f_opt == pytest.approx(2.85)


def test_bez_pripustnej_trasy(cp):
    # Patrónka -> 03 v nedeľu: zastávka ďaleko, chôdza ~ 3,9 km sa zmestí do 3 h
    r = over_referenciu(cp, poz(cp, PATRONKA, "03", NE))
    assert r.kandidat.useky == []
    # štart mimo d_max od zastávok a horizont 10 min: neexistuje prípustná trasa
    par = Parametre(horizont=600)
    r = over_referenciu(cp, poz(cp, PATRONKA, "03"), par)
    assert math.isinf(r.f_opt)


def test_info(cp):
    r = optimum(cp, poz(cp, "01", "08"), PAR)
    assert r.f_opt == min(r.info["f_po_kolach"].values())
    assert r.info["volani_najblizsi_odchod"] > 0
    assert r.info["zlepsene_zastavky"][0] > 0


# ------------------------------------------------------------ reálne dáta
@pytest.fixture(scope="module")
def realne():
    if not (KOREN / "data" / "gtfs" / "stop_times.txt").exists():
        pytest.skip("chýba data/gtfs")
    from mhd.gtfs import CestovnyPoriadok
    from mhd.instances import nacitaj_instancie
    return CestovnyPoriadok.nacitaj(str(KOREN / "data" / "gtfs")), \
        nacitaj_instancie(KOREN / "data" / "instances.json")


@pytest.mark.parametrize("i", [0, 13, 25, 42, 59])  # K, K, S, D, D (rôzne časy)
def test_realne_instancie(realne, i):
    cp, instancie = realne
    p = instancie[i]
    r = over_referenciu(cp, p)
    v, _ = greedy(Hodnotitel(cp, PAR), cp, p, PAR)
    if v.hodnotenie.pripustny:
        assert r.f_opt <= v.hodnotenie.f + 1e-9
