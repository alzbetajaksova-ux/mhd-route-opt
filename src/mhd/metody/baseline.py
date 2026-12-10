"""Adaptéry baseline z 2. fázy na spoločné rozhranie metód.

Implementuje osoba A. Pôvodné funkcie greedy() a nahodne_hladanie() sa nemenia.

- greedy: pôvodný greedy() dostane namiesto Hodnotitela HodnotitelCezRozpocet,
  takže jeho 2 vyhodnotenia (greedy trasa a iba pešo) idú cez Rozpocet.
- nahodne: zopakuje cyklus nahodne_hladanie() cez Rozpocet – rovnaký generátor
  (random.Random(seed)), rovnaká Pamat, rovnaké poradie kandidátov a rovnaké
  pravidlo najlepšieho (ostro menšie g). Výsledok je preto zhodný s
  nahodne_hladanie() (overené v tests/test_metody_zaklad.py), navyše má
  históriu zlepšení.
"""

import random

from mhd.baselines.greedy import greedy
from mhd.baselines.random_search import vyber_generator, vytvor_pamat
from mhd.evaluate import Hodnotitel
from mhd.gtfs import CestovnyPoriadok
from mhd.metody.zaklad import HodnotitelCezRozpocet, Rozpocet, RozpocetMinuty, VysledokMetody
from mhd.model import Poziadavka
from mhd.params import Parametre


def _bez_nastaveni(metoda: str, nastavenia: dict) -> None:
    if nastavenia:
        raise TypeError(f"{metoda}: neznáme nastavenia {sorted(nastavenia)}")


def spusti_greedy(
    hodnotitel: Hodnotitel,
    cp: CestovnyPoriadok,
    p: Poziadavka,
    par: Parametre,
    rozpocet: int = 1000,
    seed: int = 0,
    **nastavenia,
) -> VysledokMetody:
    """Greedy z 2. fázy cez spoločné rozhranie.

    Deterministický (seed sa ignoruje), použije 2 vyhodnotenia bez ohľadu na
    rozpočet. info: volani_najblizsi_odchod (None, ak rozpočet 1 nestačil na
    dokončenie greedy – počet volaní sa vtedy nedá zistiť).
    """
    _bez_nastaveni("greedy", nastavenia)
    rz = Rozpocet(hodnotitel, p, rozpocet)
    info: dict = {"volani_najblizsi_odchod": None}
    try:
        _, volani = greedy(HodnotitelCezRozpocet(rz), cp, p, par)
        info["volani_najblizsi_odchod"] = volani
    except RozpocetMinuty:  # rozpočet 1: stihne sa iba greedy trasa
        pass
    return rz.vysledok("greedy", info)


def spusti_nahodne(
    hodnotitel: Hodnotitel,
    cp: CestovnyPoriadok,
    p: Poziadavka,
    par: Parametre,
    rozpocet: int = 1000,
    seed: int = 0,
    **nastavenia,
) -> VysledokMetody:
    """Náhodné hľadanie z 2. fázy cez spoločné rozhranie (s históriou zlepšení).

    Generuje kandidátov a hodnotí ich, kým neminie celý rozpočet.
    nastavenia: generator = 'v1' (predvolene, nahodny_kandidat ako v 2. a 3.
    fáze), 'v2' (nahodny_kandidat_v2, iba dekódovateľné úseky) alebo 'v3' (v2 s
    orezávaním podľa dosiahnuteľnosti cieľa, mhd.dosah).
    """
    generator = nastavenia.pop("generator", "v1")
    _bez_nastaveni("nahodne", nastavenia)
    gen = vyber_generator(generator)
    rz = Rozpocet(hodnotitel, p, rozpocet)
    rng = random.Random(seed)
    pamat = vytvor_pamat(generator, cp, p, par)
    while rz.zostava > 0:
        rz.ohodnot(gen(cp, p, par, rng, pamat))
    info = {"generator": generator}
    if hasattr(pamat, "cas_dosah_s"):  # v3: jednorazový výpočet dosiahnuteľnosti (mimo rozpočtu)
        info["cas_dosah_s"] = round(pamat.cas_dosah_s, 4)
    return rz.vysledok("nahodne", info)
