"""Testy genetického algoritmu (mhd.metody.ga) na toy sieti (tests/data/toy_gtfs)."""

import itertools
import json
import random

import pytest

from mhd.baselines.greedy import greedy
from mhd.evaluate import Hodnotitel
from mhd.metody import METODY
from mhd.metody import ga
from mhd.model import Kandidat, Usek
from mhd.neighborhood import splna_o2
from mhd.params import Parametre
from test_ivr import NE, PO, SO, ZASTAVKY, optimum, poz  # zdieľané pomocné funkcie

PAR = Parametre()


class SledovanyHodnotitel(Hodnotitel):
    """Hodnotitel, ktorý si zapamätá každého vyhodnoteného kandidáta."""

    def __init__(self, cp, par):
        super().__init__(cp, par)
        self.kandidati: list[Kandidat] = []

    def ohodnot(self, k, p):
        self.kandidati.append(Kandidat(list(k.useky)))
        return super().ohodnot(k, p)


def spusti_ga(cp, p, rozpocet=300, seed=0, **nast):
    return METODY["ga"](Hodnotitel(cp, PAR), cp, p, PAR, rozpocet=rozpocet, seed=seed, **nast)


# ------------------------------------------------------------ rozpočet a determinizmus
@pytest.mark.parametrize("rozpocet", [1, 2, 3, 41, 100, 500])
def test_rozpocet_sa_minie_presne(cp, rozpocet):
    hod = Hodnotitel(cp, PAR)
    hod.pocet_vyhodnoteni = 9
    v = METODY["ga"](hod, cp, poz(cp, "02", "01"), PAR, rozpocet=rozpocet, seed=1)
    assert v.metoda == "ga"
    assert v.pocet_vyhodnoteni == rozpocet
    assert hod.pocet_vyhodnoteni == 9 + rozpocet
    assert v.pocet_pripustnych + v.pocet_nepripustnych + v.pocet_nedekodovatelnych == rozpocet
    assert 1 <= v.vyhodnotenie_najlepsieho <= rozpocet


@pytest.mark.parametrize("start,ciel", [("01", "08"), ("02", "01"), ("08", "06")])
def test_rovnaky_seed_rovnaky_vysledok(cp, start, ciel):
    p = poz(cp, start, ciel)
    a, b = spusti_ga(cp, p, 400, seed=5), spusti_ga(cp, p, 400, seed=5)
    assert a.kandidat == b.kandidat
    assert a.historia == b.historia
    assert a.info == b.info


def test_ine_seedy_daju_ine_behy(cp):
    p = poz(cp, "01", "08")
    behy = {json.dumps(spusti_ga(cp, p, 300, seed=s).info, sort_keys=True) for s in range(4)}
    assert len(behy) > 1


# ------------------------------------------------------------ potomkovia
@pytest.mark.parametrize("start,ciel,datum", [("01", "08", PO), ("02", "01", PO),
                                              ("08", "06", PO), ("03", "05", SO)])
def test_kazdy_vyhodnoteny_kandidat_spina_o2_a_dlzku(cp, start, ciel, datum):
    p = poz(cp, start, ciel, datum)
    hod = SledovanyHodnotitel(cp, PAR)
    METODY["ga"](hod, cp, p, PAR, rozpocet=500, seed=3)
    assert len(hod.kandidati) == 500
    for k in hod.kandidati:
        assert len(k.useky) <= 4
        assert splna_o2(k, p, cp)


def test_krizenie_v_prestupnom_bode(cp):
    # rodič 1: 01 → 02 (l. 1) → 08 (l. 2); rodič 2: 06 → 01 (l. 3) → 03 (l. 1).
    # Výstupy 02 a 08 sú od nástupov 06 a 01 ďalej ako 400 m → žiadny bod.
    r1 = Kandidat([Usek("1", "01", "02"), Usek("2", "02", "08")])
    r2 = Kandidat([Usek("3", "06", "01"), Usek("1", "01", "03")])
    assert ga.prestupne_body(r1, r2, cp, PAR) == []
    assert ga.krizenie(r1, r2, cp, PAR, random.Random(0)) is None

    # výstup 07 (rodič 1) je 221,5 m od nástupu 06 (rodič 2) → jediný bod (0, 0)
    r1 = Kandidat([Usek("2", "02", "07")])
    r2 = Kandidat([Usek("3", "06", "01")])
    assert ga.prestupne_body(r1, r2, cp, PAR) == [(0, 0)]
    potomok = ga.krizenie(r1, r2, cp, PAR, random.Random(0))
    assert potomok == Kandidat([Usek("2", "02", "07"), Usek("3", "06", "01")])

    # bod na tej istej zastávke (02, 0 m) aj s chôdzou (07 → 06); výber z oboch
    r1 = Kandidat([Usek("1", "01", "02"), Usek("2", "02", "07")])
    r2 = Kandidat([Usek("2", "02", "05"), Usek("3", "06", "01")])
    assert ga.prestupne_body(r1, r2, cp, PAR) == [(0, 0), (1, 1)]
    potomkovia = {tuple(ga.krizenie(r1, r2, cp, PAR, random.Random(s)).useky) for s in range(20)}
    assert potomkovia == {
        (Usek("1", "01", "02"), Usek("2", "02", "05"), Usek("3", "06", "01")),
        (Usek("1", "01", "02"), Usek("2", "02", "07"), Usek("3", "06", "01")),
    }


def test_oprava_skrati_na_styri_useky(cp):
    p = poz(cp, "01", "08")
    dlhy = Kandidat([Usek("1", "01", "02"), Usek("2", "02", "04"), Usek("2", "04", "05"),
                     Usek("2", "05", "07"), Usek("2", "07", "08")])
    opraveny = ga.oprav(dlhy, p, cp, PAR, random.Random(0))
    assert opraveny is not None and len(opraveny.useky) == 4
    assert splna_o2(opraveny, p, cp)
    assert opraveny.useky[0].nastup == "01" and opraveny.useky[-1].vystup == "08"
    # krátkeho kandidáta nemení
    kratky = Kandidat([Usek("1", "01", "03")])
    assert ga.oprav(kratky, p, cp, PAR, random.Random(0)) is kratky


def test_oprava_zlyha_ak_sa_neda_zlucit(cp):
    # päť úsekov, žiadne dva susedné sa nedajú spojiť jednou linkou:
    # 06 → 02, 01 → 08, 02 → 02 a 03 → 08 nespojí žiadna linka
    p = poz(cp, "06", "08")
    k = Kandidat([Usek("3", "06", "01"), Usek("1", "01", "02"), Usek("2", "02", "08"),
                  Usek("1", "03", "02"), Usek("2", "02", "08")])
    assert ga.oprav(k, p, cp, PAR, random.Random(0)) is None


def test_turnaj_vyberie_najlepsieho(cp):
    hod = Hodnotitel(cp, PAR)
    p = poz(cp, "01", "03")
    pop = [(k, hod.ohodnot(k, p)) for k in (
        Kandidat([]), Kandidat([Usek("1", "01", "03")]), Kandidat([Usek("2", "08", "02")]))]
    # veľký turnaj takmer iste obsiahne priamu linku (g = 7) a vyberie ju
    assert ga.turnaj(pop, 50, random.Random(0))[0] == Kandidat([Usek("1", "01", "03")])
    # turnaj veľkosti 1 = náhodný výber
    assert {tuple(ga.turnaj(pop, 1, random.Random(s))[0].useky) for s in range(30)} == \
           {tuple(k.useky) for k, _ in pop}


# ------------------------------------------------------------ kvalita
@pytest.mark.parametrize("start,ciel", [("01", "08"), ("02", "01"), ("03", "07"),
                                        ("08", "06"), ("06", "03"), ("09", "08")])
def test_nie_je_horsi_ako_greedy(cp, start, ciel):
    p = poz(cp, start, ciel)
    g_greedy = greedy(Hodnotitel(cp, PAR), cp, p, PAR)[0].hodnotenie.g
    for seed in range(3):
        assert spusti_ga(cp, p, 200, seed=seed).hodnotenie.g <= g_greedy


@pytest.mark.parametrize("start,ciel,t0,g", [
    ("01", "03", 25200, 7.0),    # scenár 1 z toy README – priama trasa
    ("01", "08", 25200, 23.0),   # scenár 2 – prestup na tej istej zastávke
    ("03", "01", 25200, 12.0),   # scenár 10 – opačný smer
    ("06", "01", 85800, 17.5),   # po polnoci: pešo je lepšie ako spoj 24:05
    ("07", "06", 25200, 2.85),   # scenár 4 – iba pešo
])
def test_najde_rucne_overene_optimum(cp, start, ciel, t0, g):
    v = spusti_ga(cp, poz(cp, start, ciel, t0=t0), 300, seed=0)
    assert v.hodnotenie.g == pytest.approx(g)


@pytest.mark.parametrize("datum,t0", [(PO, 25200), (SO, 25200)])
def test_najde_optimum_pre_vsetky_dvojice(cp, datum, t0):
    """Všetkých 72 dvojíc zastávok toy siete: GA (rozpočet 300) = úplné prehľadávanie."""
    zle = []
    for start, ciel in itertools.permutations(ZASTAVKY, 2):
        p = poz(cp, start, ciel, datum, t0)
        g_opt = optimum(cp, p)
        g = spusti_ga(cp, p, 300, seed=0).hodnotenie.g
        assert g >= g_opt - 1e-9  # nikdy lepšie ako optimum
        if g > g_opt + 1e-9:
            zle.append((start, ciel, g, g_opt))
    assert not zle


def test_bez_spojov_vrati_pesho(cp):
    v = spusti_ga(cp, poz(cp, "01", "03", NE), 100, seed=0)
    assert v.kandidat.useky == [] and v.hodnotenie.dekodovatelny
    assert v.pocet_vyhodnoteni == 100  # aj keď sa nič nové nedá vytvoriť, rozpočet sa minie


# ------------------------------------------------------------ info a nastavenia
def test_info_obsahuje_vsetky_polozky(cp):
    v = spusti_ga(cp, poz(cp, "02", "01"), 500, seed=2)
    i = v.info
    for kluc in ("generacie", "generacia_najlepsieho", "krizenia_s_bodom", "krizenia_bez_bodu",
                 "opravene", "opravy_neuspesne", "mutacie", "mutacie_bez_suseda",
                 "volania_operatorov", "none_z_operatorov", "potomkovia_vyhodnoteni",
                 "potomkovia_lepsi_ako_rodicia", "kopie_bez_vyhodnotenia",
                 "nahradene_duplicity", "nedekodovatelne_nove", "imigranti", "parametre"):
        assert kluc in i, kluc
    assert i["generacie"] >= 1
    assert 0 <= i["generacia_najlepsieho"] <= i["generacie"]
    assert 0 <= i["none_z_operatorov"] <= i["volania_operatorov"]
    assert i["potomkovia_lepsi_ako_rodicia"] <= i["potomkovia_vyhodnoteni"]
    assert i["opravene"] + i["opravy_neuspesne"] <= i["krizenia_s_bodom"]
    assert i["parametre"] == ga.PREDVOLENE
    json.dumps(i)


def test_nastavenia(cp):
    p = poz(cp, "01", "08")
    v = spusti_ga(cp, p, 200, seed=0, velkost_populacie=10, elita=1, p_krizenia=1.0,
                  p_mutacie=0.0, turnaj=2)
    assert v.info["parametre"]["velkost_populacie"] == 10
    assert v.info["mutacie"] == v.info["mutacie_bez_suseda"] == 0
    assert v.info["generacie"] > spusti_ga(cp, p, 200, seed=0).info["generacie"]
    with pytest.raises(TypeError):
        spusti_ga(cp, p, 10, nieco=1)
    for zle in ({"velkost_populacie": 1}, {"elita": 40}, {"p_krizenia": 1.5},
                {"p_mutacie": -0.1}, {"turnaj": 0}, {"turnaj": 2.0}, {"elita": True}):
        with pytest.raises(ValueError):
            spusti_ga(cp, p, 10, **zle)


def test_kopie_rodicov_sa_nevyhodnocuju(cp):
    # bez kríženia a mutácie sú všetci potomkovia kópie: rozpočet minú iba
    # počiatočná populácia, náhrady duplicít a imigranti
    p = poz(cp, "02", "01")
    v = spusti_ga(cp, p, 150, seed=0, p_krizenia=0.0, p_mutacie=0.0)
    assert v.pocet_vyhodnoteni == 150
    assert v.info["potomkovia_vyhodnoteni"] == 0
    assert v.info["kopie_bez_vyhodnotenia"] > 0
