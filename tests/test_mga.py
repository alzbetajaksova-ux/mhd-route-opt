"""Testy memetického GA (mhd.metody.mga) na toy sieti (tests/data/toy_gtfs)."""

import itertools
import json

import pytest

from mhd.baselines.greedy import greedy
from mhd.evaluate import Hodnotitel
from mhd.metody import METODY, mga, pomocne
from mhd.neighborhood import OPERATORY_V2, splna_o2
from mhd.params import Parametre
from test_ga import SledovanyHodnotitel
from test_ivr import NE, PO, SO, ZASTAVKY, optimum, poz  # zdieľané pomocné funkcie

PAR = Parametre()
MIERA = Parametre(penalizacia="miera")


def spusti_mga(cp, p, rozpocet=300, seed=0, par=PAR, **nast):
    return METODY["mga"](Hodnotitel(cp, par), cp, p, par, rozpocet=rozpocet, seed=seed, **nast)


# ------------------------------------------------------------ rozpočet a determinizmus
@pytest.mark.parametrize("p_ls", [0.3, "najlepsi"])
@pytest.mark.parametrize("rozpocet", [1, 2, 3, 41, 100, 500])
def test_rozpocet_sa_minie_presne(cp, rozpocet, p_ls):
    hod = Hodnotitel(cp, PAR)
    hod.pocet_vyhodnoteni = 9
    v = METODY["mga"](hod, cp, poz(cp, "02", "01"), PAR, rozpocet=rozpocet, seed=1, p_ls=p_ls)
    assert v.metoda == "mga"
    assert v.pocet_vyhodnoteni == rozpocet
    assert hod.pocet_vyhodnoteni == 9 + rozpocet
    assert v.pocet_pripustnych + v.pocet_nepripustnych + v.pocet_nedekodovatelnych == rozpocet
    assert 1 <= v.vyhodnotenie_najlepsieho <= rozpocet


@pytest.mark.parametrize("p_ls", [0.3, "najlepsi"])
@pytest.mark.parametrize("start,ciel", [("01", "08"), ("02", "01"), ("08", "06")])
def test_rovnaky_seed_rovnaky_vysledok(cp, start, ciel, p_ls):
    p = poz(cp, start, ciel)
    a = spusti_mga(cp, p, 400, seed=5, p_ls=p_ls)
    b = spusti_mga(cp, p, 400, seed=5, p_ls=p_ls)
    assert a.kandidat == b.kandidat
    assert a.historia == b.historia
    assert a.info == b.info


def test_ine_seedy_daju_ine_behy(cp):
    p = poz(cp, "01", "08")
    behy = {json.dumps(spusti_mga(cp, p, 300, seed=s).info, sort_keys=True) for s in range(4)}
    assert len(behy) > 1


@pytest.mark.parametrize("operatory", pomocne.SADY)
@pytest.mark.parametrize("start,ciel,datum", [("01", "08", PO), ("02", "01", PO),
                                              ("08", "06", PO), ("03", "05", SO)])
def test_kazdy_vyhodnoteny_kandidat_splna_o2_a_dlzku(cp, start, ciel, datum, operatory):
    p = poz(cp, start, ciel, datum)
    hod = SledovanyHodnotitel(cp, MIERA)
    METODY["mga"](hod, cp, p, MIERA, rozpocet=500, seed=3, operatory=operatory, p_ls=0.5)
    assert len(hod.kandidati) == 500
    for k in hod.kandidati:
        assert len(k.useky) <= 4
        assert splna_o2(k, p, cp)


# ------------------------------------------------------------ kvalita
@pytest.mark.parametrize("start,ciel", [("01", "08"), ("02", "01"), ("03", "07"),
                                        ("08", "06"), ("06", "03"), ("09", "08")])
def test_nie_je_horsi_ako_greedy(cp, start, ciel):
    p = poz(cp, start, ciel)
    g_greedy = greedy(Hodnotitel(cp, PAR), cp, p, PAR)[0].hodnotenie.g
    for seed in range(3):
        assert spusti_mga(cp, p, 200, seed=seed).hodnotenie.g <= g_greedy


@pytest.mark.parametrize("start,ciel,t0,g", [
    ("01", "03", 25200, 7.0),    # scenár 1 z toy README – priama trasa
    ("01", "08", 25200, 23.0),   # scenár 2 – prestup na tej istej zastávke
    ("03", "01", 25200, 12.0),   # scenár 10 – opačný smer
    ("06", "01", 85800, 17.5),   # po polnoci: pešo je lepšie ako spoj 24:05
    ("07", "06", 25200, 2.85),   # scenár 4 – iba pešo
])
def test_najde_rucne_overene_optimum(cp, start, ciel, t0, g):
    v = spusti_mga(cp, poz(cp, start, ciel, t0=t0), 300, seed=0)
    assert v.hodnotenie.g == pytest.approx(g)


@pytest.mark.parametrize("p_ls", [0.1, "najlepsi"])
@pytest.mark.parametrize("datum,par", [(PO, PAR), (SO, PAR), (PO, MIERA)])
def test_najde_optimum_pre_vsetky_dvojice(cp, datum, par, p_ls):
    """Všetkých 72 dvojíc toy siete: mGA (rozpočet 300) = úplné prehľadávanie."""
    zle = []
    for start, ciel in itertools.permutations(ZASTAVKY, 2):
        p = poz(cp, start, ciel, datum)
        g_opt = optimum(cp, p)
        g = spusti_mga(cp, p, 300, seed=0, par=par, p_ls=p_ls).hodnotenie.g
        assert g >= g_opt - 1e-9  # nikdy lepšie ako optimum
        if g > g_opt + 1e-9:
            zle.append((start, ciel, g, g_opt))
    assert not zle


def test_bez_spojov_vrati_pesho(cp):
    v = spusti_mga(cp, poz(cp, "01", "03", NE), 100, seed=0)
    assert v.kandidat.useky == [] and v.hodnotenie.dekodovatelny
    assert v.pocet_vyhodnoteni == 100  # aj keď sa nič nové nedá vytvoriť, rozpočet sa minie


# ------------------------------------------------------------ info a nastavenia
def test_info_obsahuje_vsetky_polozky(cp):
    v = spusti_mga(cp, poz(cp, "02", "01"), 500, seed=2, p_ls=0.5)
    i = v.info
    for kluc in ("generacie", "generacia_najlepsieho", "povod_najlepsieho",
                 "krizenia_s_bodom", "krizenia_bez_bodu", "krizenia_nedekodovatelne",
                 "opravene", "opravy_neuspesne", "mutacie", "mutacie_bez_zmeny",
                 "ls_spustenia", "ls_vyhodnotenia", "ls_zlepsenia",
                 "potomkovia_vyhodnoteni", "potomkovia_lepsi_ako_rodicia",
                 "kopie_bez_vyhodnotenia", "nahradene_duplicity", "obnovy_populacie",
                 "imigranti", "volania_operatorov", "none_z_operatorov", "operatory",
                 "parametre"):
        assert kluc in i, kluc
    assert i["generacie"] >= 1
    assert 0 <= i["generacia_najlepsieho"] <= i["generacie"]
    assert i["povod_najlepsieho"] in ("greedy", "populacia", "potomok", "ls", "novy")
    assert i["ls_spustenia"] >= 1 and i["ls_zlepsenia"] <= i["ls_spustenia"]
    assert i["ls_vyhodnotenia"] <= i["ls_spustenia"] * mga.PREDVOLENE["ls_krokov"]
    assert i["potomkovia_lepsi_ako_rodicia"] <= i["potomkovia_vyhodnoteni"]
    assert i["opravene"] + i["opravy_neuspesne"] <= i["krizenia_s_bodom"]
    assert 0 <= i["none_z_operatorov"] <= i["volania_operatorov"]
    assert set(i["operatory"]) == set(OPERATORY_V2)
    assert i["parametre"] == {**mga.PREDVOLENE, "p_ls": 0.5}
    json.dumps(i)


def test_najlepsi_rezim_vylepsi_jedneho_potomka_v_generacii(cp):
    v = spusti_mga(cp, poz(cp, "01", "08"), 400, seed=0, p_ls="najlepsi")
    assert 1 <= v.info["ls_spustenia"] <= v.info["generacie"] + 1


def test_bez_ls_ziadne_lokalne_vylepsenie(cp):
    v = spusti_mga(cp, poz(cp, "01", "08"), 300, seed=0, p_ls=0.0)
    assert v.info["ls_spustenia"] == v.info["ls_vyhodnotenia"] == 0


def test_obnova_populacie_pri_stagnacii(cp):
    # jednoduchá dvojica: optimum sa nájde hneď, potom populácia stagnuje
    v = spusti_mga(cp, poz(cp, "01", "03"), 500, seed=0, stagnacia_gen=2)
    assert v.info["obnovy_populacie"] >= 1


def test_v1_pouzije_operatory_z_3_fazy(cp):
    v = spusti_mga(cp, poz(cp, "01", "08"), 300, seed=0, operatory="v1", p_ls=0.5)
    assert set(v.info["operatory"]) == set(pomocne.sada_operatorov("v1"))
    assert v.info["krizenia_nedekodovatelne"] == 0  # kontrola dekódovateľnosti iba pri v2


def test_nastavenia(cp):
    p = poz(cp, "01", "08")
    v = spusti_mga(cp, p, 200, seed=0, velkost_populacie=10, elita=1, p_krizenia=1.0,
                   p_mutacie=0.0, turnaj=2, ls_krokov=3)
    assert v.info["parametre"]["velkost_populacie"] == 10
    assert v.info["mutacie"] == v.info["mutacie_bez_zmeny"] == 0
    with pytest.raises(TypeError):
        spusti_mga(cp, p, 10, nieco=1)
    for zle in ({"velkost_populacie": 1}, {"elita": 40}, {"p_krizenia": 1.5},
                {"p_mutacie": -0.1}, {"turnaj": 0}, {"p_ls": "vsetci"}, {"p_ls": 2},
                {"ls_krokov": 0}, {"stagnacia_gen": 0.5}, {"operatory": "v3"}):
        with pytest.raises(ValueError):
            spusti_mga(cp, p, 10, **zle)
