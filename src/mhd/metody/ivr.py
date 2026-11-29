"""Iteratívne vylepšovanie s reštartmi (návrh v kap. 5.6).

Implementuje osoba A (vetva feat/ivr). Zatiaľ iba hlavička podľa kontraktu
v mhd.metody.zaklad.
"""

from mhd.evaluate import Hodnotitel
from mhd.gtfs import CestovnyPoriadok
from mhd.metody.zaklad import VysledokMetody
from mhd.model import Poziadavka
from mhd.params import Parametre


def spusti(
    hodnotitel: Hodnotitel,
    cp: CestovnyPoriadok,
    p: Poziadavka,
    par: Parametre,
    rozpocet: int = 1000,
    seed: int = 0,
    **nastavenia,
) -> VysledokMetody:
    """IV-R – každé vyhodnotenie cez Rozpocet, koniec pri RozpocetMinuty."""
    raise NotImplementedError("IV-R implementuje osoba A (vetva feat/ivr)")
