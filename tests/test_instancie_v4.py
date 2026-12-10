"""Testy inštancií 4. fázy na reálnych dátach (preskočia sa, ak chýba data/gtfs).

- všetkých 60 testovacích inštancií má prípustnú trasu (konečné f_opt),
- 12 ladiacich inštancií (4 K, 4 S, 4 D) sa s testovacími neprekrýva,
- neriešiteľná D04-so2200: každá metóda z METODY vráti neprípustný výsledok
  a nespadne (aj ILS a memetický GA, keď ich B pridá do registra).
"""

import csv
import math
from pathlib import Path

import pytest

from mhd.evaluate import Hodnotitel
from mhd.instances import nacitaj_instancie, skupina
from mhd.metody import METODY
from mhd.params import Parametre

KOREN = Path(__file__).resolve().parents[1]
DATA = KOREN / "data"
REF = KOREN / "results" / "final"


def _bez_gtfs():
    return not (DATA / "gtfs" / "stop_times.txt").exists()


def _body(instancie) -> set:
    return {p.start for p in instancie} | {p.ciel for p in instancie}


def test_testovacie_instancie():
    test = nacitaj_instancie(DATA / "instances.json")
    assert len(test) == 60 and len({p.id for p in test}) == 60
    sk = [skupina(p.id) for p in test]
    assert (sk.count("K"), sk.count("S"), sk.count("D")) == (18, 24, 18)
    assert "D04-so2200" not in {p.id for p in test} and "D07-so2200" in {p.id for p in test}


def test_ladiace_instancie_oddelene_od_testovacich():
    test = nacitaj_instancie(DATA / "instances.json")
    lad = nacitaj_instancie(DATA / "instances_ladenie.json")
    assert len(lad) == 12
    sk = [skupina(p.id) for p in lad]
    assert (sk.count("K"), sk.count("S"), sk.count("D")) == (4, 4, 4)
    assert all("L-" in p.id for p in lad)
    assert not _body(lad) & _body(test)


@pytest.mark.parametrize("subor,pocet", [("referencia.csv", 60), ("referencia_ladenie.csv", 12),
                                         ("referencia_alfa0.csv", 60), ("referencia_alfa3.csv", 60),
                                         ("referencia_alfa5.csv", 60), ("referencia_alfa10.csv", 60)])
def test_referencia_vsetky_riesitelne(subor, pocet):
    """results/final/referencia*.csv (run_referencia.py) – každá inštancia má konečné f_opt."""
    with open(REF / subor, encoding="utf-8") as f:
        riadky = list(csv.DictReader(f))
    assert len(riadky) == pocet
    assert all(math.isfinite(float(r["f_opt"])) for r in riadky)
    if pocet == 60:
        assert [r["instancia"] for r in riadky] == \
            [p.id for p in nacitaj_instancie(DATA / "instances.json")]


@pytest.fixture(scope="module")
def nepripustna():
    if _bez_gtfs():
        pytest.skip("chýba data/gtfs")
    from mhd.gtfs import CestovnyPoriadok
    cp = CestovnyPoriadok.nacitaj(str(DATA / "gtfs"))
    (p,) = nacitaj_instancie(DATA / "instances_nepripustne.json")
    assert p.id == "D04-so2200"
    return cp, p


def test_nepripustna_nema_riesenie(nepripustna):
    from mhd.referencia import optimum
    cp, p = nepripustna
    assert math.isinf(optimum(cp, p, Parametre()).f_opt)


@pytest.mark.parametrize("penalizacia", ["pocet", "miera"])
@pytest.mark.parametrize("metoda", sorted(METODY))
def test_metody_na_nepripustnej_vratia_nepripustny_vysledok(nepripustna, metoda, penalizacia):
    cp, p = nepripustna
    par = Parametre(penalizacia=penalizacia)
    v = METODY[metoda](Hodnotitel(cp, par), cp, p, par, rozpocet=200, seed=0)
    assert v.pripustny is False                       # príznak neprípustnosti
    assert v.hodnotenie.porusenia                     # a dôvod (O1 / O6)
    assert v.pocet_vyhodnoteni <= 200
    assert v.kandidat is not None


@pytest.mark.parametrize("generator", ["v1", "v2"])
def test_nahodne_s_generatorom_na_nepripustnej(nepripustna, generator):
    cp, p = nepripustna
    par = Parametre(penalizacia="miera")
    v = METODY["nahodne"](Hodnotitel(cp, par), cp, p, par, rozpocet=200, seed=0,
                          generator=generator)
    assert not v.pripustny and v.pocet_vyhodnoteni == 200


# ------------------------------------------------------------ ťažké ladiace a potvrdzujúce sady
def _vsetky_body(*sady) -> set:
    return {b for s in sady for p in s for b in (p.start, p.ciel)}


def test_tazke_ladiace_instancie():
    tazke = nacitaj_instancie(DATA / "instances_ladenie_tazke.json")
    assert len(tazke) == 12 and all(skupina(p.id) == "D" and "T-" in p.id for p in tazke)
    ine = _vsetky_body(nacitaj_instancie(DATA / "instances.json"),
                       nacitaj_instancie(DATA / "instances_ladenie.json"),
                       nacitaj_instancie(DATA / "instances_potvrdenie.json"))
    assert not _vsetky_body(tazke) & ine


def test_potvrdzujuca_sada():
    potv = nacitaj_instancie(DATA / "instances_potvrdenie.json")
    test = nacitaj_instancie(DATA / "instances.json")
    assert len(potv) == 60 and len({p.id for p in potv}) == 60
    sk = [skupina(p.id) for p in potv]
    assert (sk.count("K"), sk.count("S"), sk.count("D")) == (18, 24, 18)
    assert not _vsetky_body(potv) & _vsetky_body(
        test, nacitaj_instancie(DATA / "instances_ladenie.json"),
        nacitaj_instancie(DATA / "instances_ladenie_tazke.json"),
        nacitaj_instancie(DATA / "instances_nepripustne.json"))


@pytest.mark.parametrize("subor,pocet", [("referencia_ladenie_tazke.csv", 12),
                                         ("referencia_potvrdenie.csv", 60)])
def test_referencia_novych_sad_riesitelna(subor, pocet):
    with open(REF / subor, encoding="utf-8") as f:
        riadky = list(csv.DictReader(f))
    assert len(riadky) == pocet and all(math.isfinite(float(r["f_opt"])) for r in riadky)
