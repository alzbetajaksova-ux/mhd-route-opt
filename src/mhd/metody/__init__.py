"""Metódy 3. fázy so spoločným rozhraním (kontrakt v mhd.metody.zaklad).

Register METODY mapuje názov metódy na funkciu

    spusti(hodnotitel, cp, p, par, rozpocet=1000, seed=0, **nastavenia) -> VysledokMetody

Použitie (napr. v scripts/run_experiments.py):

    from mhd.metody import METODY
    v = METODY["ivr"](hod, cp, p, par, rozpocet=1000, seed=3)
    print(v.hodnotenie.f, v.pocet_vyhodnoteni, v.historia[-1], v.info)
"""

from collections.abc import Callable

from mhd.metody import ga, ivr
from mhd.metody.baseline import spusti_greedy, spusti_nahodne
from mhd.metody.zaklad import (
    HodnotitelCezRozpocet,
    Rozpocet,
    RozpocetMinuty,
    VysledokMetody,
)

METODY: dict[str, Callable[..., VysledokMetody]] = {
    "greedy": spusti_greedy,
    "nahodne": spusti_nahodne,
    "ivr": ivr.spusti,
    "ga": ga.spusti,
}

__all__ = [
    "METODY",
    "HodnotitelCezRozpocet",
    "Rozpocet",
    "RozpocetMinuty",
    "VysledokMetody",
]
