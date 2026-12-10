"""Parametre modelu (spoločné pre všetky inštancie).

Hodnoty zodpovedajú opravenej analýze (odovzdávka 1 + pripomienky cvičiaceho).
Jednotky sú uvedené pri každom parametri.
"""

from dataclasses import dataclass


PENALIZACIE = ("pocet", "miera", "miera_log")


@dataclass(frozen=True)
class Parametre:
    """Parametre modelu.

    Atribúty:
        rychlost_chodze: rýchlosť chôdze v [m/s].
        zachadzka: koeficient zachádzky c [-]; pešia vzdialenosť =
            haversine · c (vzdialenosť po uliciach).
        d_max: max. pešia vzdialenosť štart → prvá nástupná a posledná
            výstupná → cieľ [m] (obmedzenie O1).
        d_prestup: max. pešia vzdialenosť pri prestupe d_tr [m] (O5).
        min_prestup: min. čas na prestup τ [s]; pripočíta sa ku každému
            prestupu, aj na tej istej zastávke (O3).
        max_prestupov: max. počet prestupov K_max [-] (O6).
        horizont: časový horizont H [s]; príchod najneskôr t0 + H (O6) a
            odchod každého spoja najneskôr t0 + H (dekóder).
        penalizacia_prestupu: penalizácia prestupu α [min] v f(x).
        penalizacia_porusenia: penalizácia porušenia λ [min] v g(x).
        penalizacia: spôsob pokuty v g(x) (4. fáza):
            'pocet' – g = f + λ · V (počet porušených obmedzení, ako v 2. a 3. fáze),
            'miera' – g = f + λ · V + μ · M, kde M je súčet pomerných prekročení
            limitov (pozri Hodnotitel.ohodnot). Prípustný kandidát má M = 0,
            takže f aj poradie prípustných kandidátov sa nemenia.
            'miera_log' – g = f + λ · V + μ · M_log, kde M_log = Σ log(1 + x_i) a x_i sú
            prekročenia limitov: chôdza a prestup relatívne k d_max
            a d_prestup, príchod po limite relatívne k času chôdze na d_max
            (~10 min), prestupy relatívne k K_max. Logaritmus zabráni, aby jedno
            veľmi veľké prekročenie (napr. chôdza 6,7 km) prevalcovalo ostatné.
        mu: váha miery porušenia μ [min] pri penalizacia = 'miera'; M = 1
            znamená prekročenie limitu o 100 % (napr. chôdza 1 600 m pri d_max = 800 m).
    """

    rychlost_chodze: float = 1.3
    zachadzka: float = 1.3
    d_max: float = 800.0
    d_prestup: float = 400.0
    min_prestup: int = 60
    max_prestupov: int = 3
    horizont: int = 10800
    penalizacia_prestupu: float = 5.0
    penalizacia_porusenia: float = 200.0
    penalizacia: str = "pocet"
    mu: float = 100.0

    def __post_init__(self) -> None:
        if self.penalizacia not in PENALIZACIE:
            raise ValueError(f"penalizacia musí byť jedna z {PENALIZACIE}, nie {self.penalizacia!r}")
        if self.mu < 0:
            raise ValueError("mu musí byť ≥ 0")
