"""Testy IV-R (mhd.metody.ivr) na toy sieti (tests/data/toy_gtfs).

Optimum na toy sieti sa počíta úplným prehľadávaním všetkých kandidátov do 4
úsekov, ktoré spĺňajú O2 a O5 (prestup do d_prestup). Kandidáti s porušeným O5
majú g ≥ λ = 200, takže ak je nájdené optimum prípustné (g < 200), je to
optimum cez všetkých kandidátov.
"""

import itertools
import json
import random
from datetime import date

import pytest

from mhd import geo
from mhd.baselines.greedy import greedy
from mhd.baselines.random_search import nahodny_kandidat
from mhd.evaluate import Hodnotitel
from mhd.metody import METODY
from mhd.metody import ivr
from mhd.metody.zaklad import CestovnyPoriadokPamat, Rozpocet
from mhd.model import Kandidat, Poziadavka, Usek
from mhd.neighborhood import susedia
from mhd.params import Parametre

PO, SO, NE = date(2026, 11, 16), date(2026, 11, 21), date(2026, 11, 22)
PAR = Parametre()
ZASTAVKY = ["01", "02", "03", "04", "05", "06", "07", "08", "09"]


def poz(cp, start: str, ciel: str, datum: date = PO, t0: int = 25200) -> Poziadavka:
    return Poziadavka(f"{start}-{ciel}", cp.suradnice(start), cp.suradnice(ciel), datum, t0)


@pytest.fixture
def hod(cp):
    return Hodnotitel(cp, PAR)


def optimum(cp, p: Poziadavka) -> float:
    """Najmenšie g cez všetkých kandidátov do 4 úsekov so splneným O2 a O5."""
    d = p.datum
    useky = [Usek(l, z, v) for z in ZASTAVKY for l in cp.linky_na_zastavke(z, d)
             for v in cp.zastavky_za(l, z, d)]
    nadvazuje = {
        a: [b for b in useky if geo.pesia_vzdialenost_m(
            cp.suradnice(a.vystup), cp.suradnice(b.nastup), PAR) <= PAR.d_prestup]
        for a in useky
    }
    hod = Hodnotitel(cp, PAR)
    best = hod.ohodnot(Kandidat([]), p).g

    def rozsir(trasa: list[Usek]) -> None:
        # Orezanie je presné: dekóder ide po úsekoch, takže predĺženie trasy má
        # rovnaký začiatok. Nedekódovateľná trasa sa predĺžením nespraví
        # dekódovateľnou a predĺženie príde najskôr v čase príchodu na
        # posledný výstup s aspoň len(trasa) prestupmi.
        nonlocal best
        h = hod.ohodnot(Kandidat(list(trasa)), p)
        best = min(best, h.g)
        if len(trasa) == 4 or not h.dekodovatelny:
            return
        prichod = [c for c in h.itinerar if c.typ == "jazda"][-1].cas_do
        if (prichod - p.cas_odchodu) / 60 + PAR.penalizacia_prestupu * len(trasa) >= best:
            return
        for b in nadvazuje[trasa[-1]]:
            rozsir(trasa + [b])

    for u in useky:
        rozsir([u])
    assert best < PAR.penalizacia_porusenia, "optimum nie je prípustné – prehľadávanie neúplné"
    return best


# ------------------------------------------------------------ zhoda vzorkovania okolia
@pytest.mark.parametrize("useky", [
    [Usek("1", "01", "03")],
    [Usek("1", "01", "02"), Usek("2", "02", "08")],
    [Usek("2", "02", "07"), Usek("3", "06", "01")],
])
def test_susedia_s_pocitadlom_zhodni_s_neighborhood(cp, useky):
    p = poz(cp, "01", "08")
    k = Kandidat(useky)
    cp_pamat = CestovnyPoriadokPamat(cp)  # IV-R volá operátory s pamäťou
    for seed in range(5):
        info = {"volania_operatorov": 0, "none_z_operatorov": 0,
                "operatory": {n: [0, 0] for n in ivr.OPERATORY}}
        a = ivr._susedia(k, p, cp_pamat, PAR, random.Random(seed), 15, info)
        b = susedia(k, p, cp, PAR, random.Random(seed), limit=15)
        assert a == b
        assert info["volania_operatorov"] >= len(a)
        assert info["volania_operatorov"] == sum(v[0] for v in info["operatory"].values())
        assert info["none_z_operatorov"] == sum(v[1] for v in info["operatory"].values())


@pytest.mark.parametrize("start,ciel", [("01", "08"), ("02", "01"), ("03", "07")])
def test_susedia_zhodni_na_nahodnych_kandidatoch(cp, start, ciel):
    # kópia vzorkovania v ivr = neighborhood.susedia aj na 200 náhodných kandidátoch
    p = poz(cp, start, ciel)
    rng_k = random.Random(42)
    cp_pamat = CestovnyPoriadokPamat(cp)
    for i in range(200):
        k = nahodny_kandidat(cp, p, PAR, rng_k)
        info = {"volania_operatorov": 0, "none_z_operatorov": 0,
                "operatory": {n: [0, 0] for n in ivr.OPERATORY}}
        a = ivr._susedia(k, p, cp_pamat, PAR, random.Random(i), 15, info)
        assert a == susedia(k, p, cp, PAR, random.Random(i), limit=15)


# ------------------------------------------------------------ rozpočet a determinizmus
@pytest.mark.parametrize("rozpocet", [1, 2, 3, 17, 100, 500])
def test_rozpocet_sa_minie_presne(cp, rozpocet):
    hod = Hodnotitel(cp, PAR)
    hod.pocet_vyhodnoteni = 9
    v = METODY["ivr"](hod, cp, poz(cp, "02", "01"), PAR, rozpocet=rozpocet, seed=1)
    assert v.pocet_vyhodnoteni == rozpocet
    assert hod.pocet_vyhodnoteni == 9 + rozpocet
    assert v.pocet_pripustnych + v.pocet_nepripustnych + v.pocet_nedekodovatelnych == rozpocet
    assert 1 <= v.vyhodnotenie_najlepsieho <= rozpocet


@pytest.mark.parametrize("start,ciel", [("01", "08"), ("02", "01"), ("08", "06")])
def test_rovnaky_seed_rovnaky_vysledok(cp, start, ciel):
    p = poz(cp, start, ciel)
    a = METODY["ivr"](Hodnotitel(cp, PAR), cp, p, PAR, rozpocet=400, seed=5)
    b = METODY["ivr"](Hodnotitel(cp, PAR), cp, p, PAR, rozpocet=400, seed=5)
    assert a.kandidat == b.kandidat
    assert a.historia == b.historia
    assert a.info == b.info
    assert (a.pocet_pripustnych, a.pocet_nedekodovatelnych) == \
           (b.pocet_pripustnych, b.pocet_nedekodovatelnych)


def test_ine_seedy_daju_ine_behy(cp):
    p = poz(cp, "01", "08")
    behy = {json.dumps(METODY["ivr"](Hodnotitel(cp, PAR), cp, p, PAR, rozpocet=300,
                                     seed=s).info, sort_keys=True) for s in range(4)}
    assert len(behy) > 1


# ------------------------------------------------------------ kvalita
@pytest.mark.parametrize("start,ciel", [("01", "08"), ("02", "01"), ("03", "07"),
                                        ("08", "06"), ("06", "03"), ("09", "08")])
def test_nie_je_horsi_ako_greedy(cp, start, ciel):
    p = poz(cp, start, ciel)
    g_greedy = greedy(Hodnotitel(cp, PAR), cp, p, PAR)[0].hodnotenie.g
    for seed in range(3):
        v = METODY["ivr"](Hodnotitel(cp, PAR), cp, p, PAR, rozpocet=200, seed=seed)
        assert v.hodnotenie.g <= g_greedy


@pytest.mark.parametrize("start,ciel,t0,g", [
    ("01", "03", 25200, 7.0),    # scenár 1 z toy README – priama trasa
    ("01", "08", 25200, 23.0),   # scenár 2 – prestup na tej istej zastávke
    ("03", "01", 25200, 12.0),   # scenár 10 – opačný smer
    ("06", "01", 85800, 17.5),   # scenár 9: spoj po polnoci má g = 21,0, pešo 1 364 m = 17,5
    ("07", "06", 25200, 2.85),   # scenár 4 – iba pešo
])
def test_najde_rucne_overene_optimum(cp, start, ciel, t0, g):
    p = poz(cp, start, ciel, t0=t0)
    assert optimum(cp, p) == pytest.approx(g)
    v = METODY["ivr"](Hodnotitel(cp, PAR), cp, p, PAR, rozpocet=300, seed=0)
    assert v.hodnotenie.g == pytest.approx(g)


@pytest.mark.parametrize("datum,t0", [(PO, 25200), (PO, 27000), (SO, 25200)])
def test_najde_optimum_pre_vsetky_dvojice(cp, datum, t0):
    """Všetkých 72 dvojíc zastávok toy siete: IV-R (rozpočet 300) = úplné prehľadávanie."""
    zle = []
    for start, ciel in itertools.permutations(ZASTAVKY, 2):
        p = poz(cp, start, ciel, datum, t0)
        g_opt = optimum(cp, p)
        v = METODY["ivr"](Hodnotitel(cp, PAR), cp, p, PAR, rozpocet=300, seed=0)
        if v.hodnotenie.g > g_opt + 1e-9:
            zle.append((start, ciel, v.hodnotenie.g, g_opt))
        assert v.hodnotenie.g >= g_opt - 1e-9  # nikdy lepšie ako optimum
    assert not zle


# ------------------------------------------------------------ správanie a info
def test_info_obsahuje_vsetky_polozky(cp, hod):
    v = METODY["ivr"](hod, cp, poz(cp, "02", "01"), PAR, rozpocet=500, seed=2)
    i = v.info
    for kluc in ("restarty", "kroky", "rovnake_kroky", "zlepsujuce_kroky", "prazdne_okolia",
                 "restarty_stagnacia", "volania_operatorov", "none_z_operatorov",
                 "nedekodovatelne_kroky",
                 "operatory", "nedekodovatelne_starty", "starty_bez_dekodovatelneho",
                 "beh_najlepsieho", "parametre"):
        assert kluc in i, kluc
    assert i["kroky"] == i["rovnake_kroky"] + i["zlepsujuce_kroky"] + i["nedekodovatelne_kroky"]
    assert 0 <= i["none_z_operatorov"] <= i["volania_operatorov"]
    # každý ukončený beh (okrem posledného, ak ho ukončil rozpočet) spustí reštart
    assert i["restarty"] <= i["restarty_stagnacia"] + i["prazdne_okolia"] <= i["restarty"] + 1
    assert 0 <= i["beh_najlepsieho"] <= i["restarty"]
    assert i["parametre"] == {"vzorka": 15, "stagnacia": 100, "max_pokusov_start": 20}
    assert v.metoda == "ivr"
    json.dumps(i)


def test_nastavenia(cp, hod):
    p = poz(cp, "01", "08")
    v = METODY["ivr"](hod, cp, p, PAR, rozpocet=300, seed=0,
                      vzorka=5, stagnacia=20, max_pokusov_start=3)
    assert v.info["parametre"] == {"vzorka": 5, "stagnacia": 20, "max_pokusov_start": 3}
    # menšia stagnácia = viac reštartov
    v100 = METODY["ivr"](Hodnotitel(cp, PAR), cp, p, PAR, rozpocet=300, seed=0)
    assert v.info["restarty"] > v100.info["restarty"]
    with pytest.raises(TypeError):
        METODY["ivr"](hod, cp, p, PAR, vzorky=5)
    with pytest.raises(ValueError):
        METODY["ivr"](hod, cp, p, PAR, stagnacia=0)
    for zle in (True, 2.0, "5"):
        with pytest.raises(ValueError):
            METODY["ivr"](hod, cp, p, PAR, vzorka=zle)
    np = pytest.importorskip("numpy")
    v_np = METODY["ivr"](Hodnotitel(cp, PAR), cp, p, PAR, rozpocet=100, seed=0,
                         stagnacia=np.int64(20))
    assert v_np.info["parametre"]["stagnacia"] == 20
    assert type(v_np.info["parametre"]["stagnacia"]) is int  # dá sa uložiť do JSON
    json.dumps(v_np.info)


@pytest.mark.parametrize("stagnacia", [1, 5, 100])
@pytest.mark.parametrize("start,ciel", [("02", "01"), ("01", "08"), ("02", "08")])
def test_zlepsujuci_sused_sa_nezahodi(cp, monkeypatch, start, ciel, stagnacia):
    # Ak je medzi vyhodnotenými susedmi vzorky niektorý s menším g, ďalšia vzorka
    # sa generuje z neho – reštart ho nesmie zahodiť, ani keď je stagnacia < vzorka.
    p = poz(cp, start, ciel)
    udalosti = []  # ("vzorka", k, okolie) a ("eval", kandidat, g) v poradí, ako nastali
    povodne_susedia, povodne_ohodnot = ivr._susedia, Rozpocet.ohodnot

    def sledovane_susedia(k, *args):
        okolie = povodne_susedia(k, *args)
        udalosti.append(("vzorka", k, okolie))
        return okolie

    def sledovane_ohodnot(self, k):
        h = povodne_ohodnot(self, k)
        udalosti.append(("eval", k, h.g))
        return h

    monkeypatch.setattr(ivr, "_susedia", sledovane_susedia)
    monkeypatch.setattr(Rozpocet, "ohodnot", sledovane_ohodnot)
    hod_kontrola = Hodnotitel(cp, PAR)
    for seed in range(4):
        udalosti.clear()
        METODY["ivr"](Hodnotitel(cp, PAR), cp, p, PAR, rozpocet=300, seed=seed,
                      stagnacia=stagnacia)
        vzorky = [i for i, u in enumerate(udalosti) if u[0] == "vzorka"]
        for i, j in zip(vzorky, vzorky[1:]):
            _, k, okolie = udalosti[i]
            # vyhodnotení susedia = začiatok vzorky, ktorý nasleduje hneď za ňou
            vyhodnotene = []
            for s, u in zip(okolie, udalosti[i + 1:j]):
                if u[1] != s:
                    break
                vyhodnotene.append((s, u[2]))
            g_k = hod_kontrola.ohodnot(k, p).g
            if vyhodnotene and min(g for _, g in vyhodnotene) < g_k:
                g_min = min(g for _, g in vyhodnotene)
                najlepsi = next(s for s, g in vyhodnotene if g == g_min)
                assert udalosti[j][1] == najlepsi


def test_stagnacia_resetuje_beh(cp, hod):
    # 01 → 03: optimum 7,0 nájde greedy hneď; potom už žiadne zlepšenie,
    # takže každý beh končí stagnáciou alebo prázdnym okolím
    v = METODY["ivr"](hod, cp, poz(cp, "01", "03"), PAR, rozpocet=1000, seed=0, stagnacia=30)
    i = v.info
    assert v.hodnotenie.g == pytest.approx(7.0) and v.vyhodnotenie_najlepsieho == 1
    assert i["beh_najlepsieho"] == 0
    assert i["restarty"] >= 1000 // (30 + 15 + 20)
    assert i["restarty"] <= i["restarty_stagnacia"] + i["prazdne_okolia"] <= i["restarty"] + 1


def test_bez_spojov_vrati_pesho(cp, hod):
    # v nedeľu nepremáva nič: greedy aj reštarty dajú trasu iba pešo s prázdnym okolím
    v = METODY["ivr"](hod, cp, poz(cp, "01", "03", NE), PAR, rozpocet=100, seed=0)
    assert v.kandidat.useky == [] and v.hodnotenie.dekodovatelny
    assert v.pocet_vyhodnoteni == 100
    assert v.info["kroky"] == 0 and v.info["prazdne_okolia"] >= 1


def test_prijima_rovnako_dobrych_susedov(cp):
    # na plošinách (rovnaké g) metóda robí aj „rovnaké" kroky
    rovnake = 0
    for start, ciel in [("01", "08"), ("02", "01"), ("02", "08")]:
        v = METODY["ivr"](Hodnotitel(cp, PAR), cp, poz(cp, start, ciel), PAR,
                          rozpocet=500, seed=0)
        rovnake += v.info["rovnake_kroky"]
    assert rovnake > 0
