"""Testy operátorov v2 (4. fáza) na toy sieti a krátko na reálnych dátach.

Operátory v2 musia vracať iba dekódovateľných susedov s nástupom do d_max od
štartu a prestupmi do d_prestup. Kontrola dekódovateľnosti (casy_usekov) sa
musí zhodovať s dekóderom Hodnotitel.ohodnot.
"""

import itertools
import random
from datetime import date
from pathlib import Path

import pytest

from mhd import geo
from mhd.baselines.random_search import Pamat, nahodny_kandidat
from mhd.evaluate import Hodnotitel
from mhd.model import Kandidat, Poziadavka, Usek
from mhd.neighborhood import (
    OPERATORY,
    OPERATORY_V2,
    casy_usekov,
    dekodovatelny,
    nahodny_sused,
    nahrad_dva_prestupy,
    oprav_o1,
    pridaj_prvy_usek,
    splna_v2,
    susedia,
)
from mhd.params import Parametre

PO = date(2026, 11, 16)
PAR = Parametre()
KOREN = Path(__file__).resolve().parents[1]
DVOJICE = [("01", "03"), ("01", "08"), ("02", "01"), ("03", "07"), ("08", "06"), ("06", "03")]


def poz(cp, start, ciel, t0=25200, datum=PO):
    return Poziadavka(f"{start}-{ciel}", cp.suradnice(start), cp.suradnice(ciel), datum, t0)


def vzorka(cp, p, n=150, seed=0):
    rng, pamat = random.Random(seed), Pamat(cp, p)
    return [nahodny_kandidat(cp, p, PAR, rng, pamat) for _ in range(n)]


@pytest.mark.parametrize("t0", [25200, 30600, 32400])  # 7:00, 8:30, 9:00 (koniec spojov)
@pytest.mark.parametrize("start,ciel", DVOJICE)
def test_dekodovatelnost_zhodna_s_dekoderom(cp, start, ciel, t0):
    p = poz(cp, start, ciel, t0)
    hod = Hodnotitel(cp, PAR)
    for k in vzorka(cp, p):
        h = hod.ohodnot(k, p)
        assert dekodovatelny(k, p, cp, PAR) == h.dekodovatelny
        casy = casy_usekov(k, p, cp, PAR)
        if casy and k.useky:
            jazdy = [c for c in h.itinerar if c.typ == "jazda"]
            assert [(o, a) for _, o, a in casy] == [(j.cas_od, j.cas_do) for j in jazdy]


@pytest.mark.parametrize("nazov", list(OPERATORY_V2))
@pytest.mark.parametrize("start,ciel", DVOJICE)
def test_operator_v2_vracia_iba_platnych_susedov(cp, nazov, start, ciel):
    p = poz(cp, start, ciel)
    hod = Hodnotitel(cp, PAR)
    op = OPERATORY_V2[nazov]
    rng = random.Random(3)
    kandidati = vzorka(cp, p, 80) + [Kandidat([])]
    for k in kandidati:
        povodny = list(k.useky)
        s = op(k, p, cp, PAR, rng)
        assert k.useky == povodny  # pôvodný kandidát sa nemení
        if s is None:
            continue
        assert len(s.useky) <= 4 and s.useky != k.useky
        assert splna_v2(s, p, cp, PAR)
        h = hod.ohodnot(s, p)
        assert h.dekodovatelny
        assert "O5" not in h.porusenia
        if s.useky:
            d = geo.pesia_vzdialenost_m(p.start, cp.suradnice(s.useky[0].nastup), PAR)
            assert d <= PAR.d_max


def test_v2_menej_nedekodovatelnych_ako_v1(cp):
    """Na rovnakej vzorke: v1 vytvorí nedekódovateľných susedov, v2 nikdy."""
    nedek = {"v1": 0, "v2": 0}
    hod = Hodnotitel(cp, PAR)
    for start, ciel in DVOJICE:
        p = poz(cp, start, ciel, t0=30600)  # 8:30 – blízko konca spojov
        for verzia, ops in (("v1", OPERATORY), ("v2", OPERATORY_V2)):
            rng = random.Random(1)
            for k in vzorka(cp, p, 60):
                s = nahodny_sused(k, p, cp, PAR, rng, ops)
                if s is not None and not hod.ohodnot(s, p).dekodovatelny:
                    nedek[verzia] += 1
    assert nedek["v2"] == 0 and nedek["v1"] > 0


def test_oprav_o1_posunie_vystup_k_cielu(cp):
    p = poz(cp, "01", "03")
    s = oprav_o1(Kandidat([Usek("1", "01", "02")]), p, cp, PAR, random.Random(0))
    assert s == Kandidat([Usek("1", "01", "03")])
    # výstup už je najbližšie k cieľu – nie je čo opraviť
    assert oprav_o1(Kandidat([Usek("1", "01", "03")]), p, cp, PAR, random.Random(0)) is None
    assert oprav_o1(Kandidat([]), p, cp, PAR, random.Random(0)) is None


def test_oprav_o1_odstrani_porusenie(cp):
    # 01 → 08: (1: 01→02), (2: 02→04) končí 04 Blumentál, ďaleko od 08 Most SNP
    p = poz(cp, "01", "08")
    k = Kandidat([Usek("1", "01", "02"), Usek("2", "02", "04")])
    hod = Hodnotitel(cp, PAR)
    assert "O1" in hod.ohodnot(k, p).porusenia
    s = oprav_o1(k, p, cp, PAR, random.Random(0))
    assert s.useky[-1] == Usek("2", "02", "08")
    assert hod.ohodnot(s, p).pripustny


def test_pridaj_prvy_usek(cp):
    p = poz(cp, "01", "03")
    s = pridaj_prvy_usek(Kandidat([]), p, cp, PAR, random.Random(0))
    assert s is not None and len(s.useky) == 1 and dekodovatelny(s, p, cp, PAR)
    assert pridaj_prvy_usek(Kandidat([Usek("1", "01", "03")]), p, cp, PAR, random.Random(0)) is None
    # v nedeľu nepremáva nič
    ne = poz(cp, "01", "03", datum=date(2026, 11, 22))
    assert pridaj_prvy_usek(Kandidat([]), ne, cp, PAR, random.Random(0)) is None


def test_trasa_iba_pesho_ma_v2_suseda(cp):
    p = poz(cp, "01", "08")
    assert nahodny_sused(Kandidat([]), p, cp, PAR, random.Random(0)) is None          # v1
    assert nahodny_sused(Kandidat([]), p, cp, PAR, random.Random(0), OPERATORY_V2)    # v2


def test_nahrad_dva_prestupy(cp):
    # 3 úseky (2 prestupy) 01 → 08; existuje trasa s 1 prestupom (1: 01→02, 2: 02→08)
    p = poz(cp, "01", "08")
    k = Kandidat([Usek("1", "01", "02"), Usek("2", "02", "05"), Usek("2", "05", "08")])
    for seed in range(5):
        s = nahrad_dva_prestupy(k, p, cp, PAR, random.Random(seed))
        assert s is not None and len(s.useky) <= 2
        assert s.useky[0].nastup == "01" and s.useky[-1].vystup == "08"
        assert splna_v2(s, p, cp, PAR)
    assert nahrad_dva_prestupy(Kandidat(k.useky[:2]), p, cp, PAR, random.Random(0)) is None


def test_determinizmus_v2(cp):
    p = poz(cp, "02", "01")
    k = Kandidat([Usek("2", "02", "07"), Usek("3", "06", "01")])
    a = susedia(k, p, cp, PAR, random.Random(9), limit=10, operatory=OPERATORY_V2)
    b = susedia(k, p, cp, PAR, random.Random(9), limit=10, operatory=OPERATORY_V2)
    assert a == b and all(splna_v2(s, p, cp, PAR) for s in a)


def test_predvolene_operatory_su_v1(cp):
    """susedia/nahodny_sused bez parametra sa správajú ako v 3. fáze."""
    p = poz(cp, "01", "08")
    k = Kandidat([Usek("1", "01", "02"), Usek("2", "02", "08")])
    a = susedia(k, p, cp, PAR, random.Random(4), limit=10)
    b = susedia(k, p, cp, PAR, random.Random(4), limit=10, operatory=OPERATORY)
    assert a == b


# ------------------------------------------------------------ reálne dáta
@pytest.fixture(scope="module")
def realne():
    if not (KOREN / "data" / "gtfs" / "stop_times.txt").exists():
        pytest.skip("chýba data/gtfs")
    from mhd.gtfs import CestovnyPoriadok
    from mhd.instances import nacitaj_instancie
    from mhd.metody.zaklad import CestovnyPoriadokPamat
    cp = CestovnyPoriadok.nacitaj(str(KOREN / "data" / "gtfs"))
    return CestovnyPoriadokPamat(cp), nacitaj_instancie(KOREN / "data" / "instances.json")


@pytest.mark.parametrize("i", [0, 25, 44, 59])
def test_realne_v2_dekodovatelny_a_zhoda(realne, i):
    cp, instancie = realne
    p = instancie[i]
    hod = Hodnotitel(cp, PAR)
    rng, pamat = random.Random(i), Pamat(cp, p)
    for k in itertools.islice((nahodny_kandidat(cp, p, PAR, rng, pamat) for _ in range(400)), 400):
        assert dekodovatelny(k, p, cp, PAR) == hod.ohodnot(k, p).dekodovatelny
        if not hod.ohodnot(k, p).dekodovatelny:
            continue
        s = nahodny_sused(k, p, cp, PAR, rng, OPERATORY_V2)
        if s is not None:
            assert hod.ohodnot(s, p).dekodovatelny and splna_v2(s, p, cp, PAR)
