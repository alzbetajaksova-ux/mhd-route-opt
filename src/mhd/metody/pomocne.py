"""Spoločné pomocné funkcie metód 4. fázy (ILS a memetický GA).

Implementuje osoba B.

- výber sady operátorov ('v2' = OPERATORY_V2 od A, 'v1' = OPERATORY z 3. fázy)
  a k nej generátora náhodných kandidátov (v2: nahodny_kandidat_v2, v1:
  nahodny_kandidat) – nastavenie `operatory` oboch metód; 'v1' slúži iba na
  abláciu (čo priniesli nové operátory a generátor); 'v3' = operátory v2 a
  generátor s orezávaním podľa dosiahnuteľnosti cieľa (mhd.dosah, osoba A),
- náhodný sused a vzorka susedov s počítadlom volaní a None podľa operátora
  (rovnaké vzorkovanie ako neighborhood.nahodny_sused / susedia),
- kontrola nastavení (celé číslo, číslo, pravdepodobnosť, výber z možností).
"""

import operator
import random

from mhd import geo
from mhd.baselines import random_search as rs
from mhd.baselines.random_search import (
    Pamat,
    PamatV2,
    PamatV3,
    nahodny_kandidat,
    nahodny_kandidat_v2,
)
from mhd.model import Kandidat, Usek
from mhd.neighborhood import MAX_POKUSOV, OPERATORY, OPERATORY_V2, casy_usekov

SADY = ("v1", "v2", "v3")
MAX_USEKOV = rs.MAX_USEKOV


def sada_operatorov(nazov: str) -> dict:
    """Sada operátorov podľa názvu: 'v1' = OPERATORY, 'v2' a 'v3' = OPERATORY_V2."""
    return OPERATORY if nazov == "v1" else OPERATORY_V2


def generator(nazov: str, cp, p, par=None):
    """(gen, pamat): gen(par, rng) -> Kandidat pre sadu 'v1' alebo 'v2' a jeho pamäť
    (v2: PamatV2, použije ju aj rozbi_a_dostavaj)."""
    if nazov in ("v2", "v3"):
        pamat = PamatV2(cp, p) if nazov == "v2" else PamatV3(cp, p, par)
        return (lambda par, rng: nahodny_kandidat_v2(cp, p, par, rng, pamat)), pamat
    pamat = Pamat(cp, p)
    return (lambda par, rng: nahodny_kandidat(cp, p, par, rng, pamat)), pamat


def nove_statistiky(operatory: dict) -> dict:
    """Počítadlá do info: volania, None a {operátor: [volania, None]}."""
    return {"volania_operatorov": 0, "none_z_operatorov": 0,
            "operatory": {nazov: [0, 0] for nazov in operatory}}


def nahodny_sused(k: Kandidat, p, cp, par, rng: random.Random, operatory: dict,
                  stat: dict) -> Kandidat | None:
    """Ako neighborhood.nahodny_sused (rovnaké volania rng), navyše počíta do `stat`.

    Operátor s atribútom `pouzitelny` (v2) sa ponúkne iba kandidátovi, na
    ktorého sa dá použiť (napr. pridaj_prvy_usek iba trase iba pešo).
    """
    nazvy = [n for n in operatory
             if getattr(operatory[n], "pouzitelny", None) is None or operatory[n].pouzitelny(k)]
    if not nazvy:
        return None
    for _ in range(MAX_POKUSOV):
        nazov = rng.choice(nazvy)
        sused = operatory[nazov](k, p, cp, par, rng)
        stat["volania_operatorov"] += 1
        stat["operatory"][nazov][0] += 1
        if sused is not None:
            return sused
        stat["none_z_operatorov"] += 1
        stat["operatory"][nazov][1] += 1
    return None


def susedia(k: Kandidat, p, cp, par, rng: random.Random, limit: int, operatory: dict,
            stat: dict) -> list[Kandidat]:
    """Ako neighborhood.susedia: najviac `limit` rôznych susedov (bez k), s počítadlom."""
    vysledok: list[Kandidat] = []
    videne = {tuple(k.useky)}
    for _ in range(2 * limit):
        if len(vysledok) >= limit:
            break
        s = nahodny_sused(k, p, cp, par, rng, operatory, stat)
        if s is None:
            break
        kluc = tuple(s.useky)
        if kluc not in videne:
            videne.add(kluc)
            vysledok.append(s)
    return vysledok


# ------------------------------------------------------------ rozbi a dostavaj
def dostavaj(prefix: list, p, cp, par, rng: random.Random, pamat: PamatV2) -> Kandidat:
    """Dostavia trasu za úsekmi `prefix` rovnako ako nahodny_kandidat_v2.

    Stav po prefixe (čas príchodu, posledný výstup) spočíta casy_usekov ako
    dekóder; ďalšie úseky vyberá z okolia posledného výstupu (do d_prestup),
    s pravdepodobnosťou P_K_CIELU smerom k cieľu, a prijme iba úsek so spojom v
    časovom okne. Skončí do d_max od cieľa, po 4 úsekoch alebo keď sa nedá
    pokračovať. Prázdny prefix = nový kandidát generátora v2 (bez trasy iba pešo).

    Returns:
        Dekódovateľný kandidát, ak je dekódovateľný prefix; inak prefix bez zmeny.
    """
    useky = list(prefix)
    limit = p.cas_odchodu + par.horizont
    if useky:
        casy = casy_usekov(Kandidat(useky), p, cp, par)
        if casy is None:
            return Kandidat(useky)
        t, predosla = casy[-1][2], useky[-1].vystup
        bod, polomer = cp.suradnice(predosla), par.d_prestup
    else:
        t, predosla, bod, polomer = p.cas_odchodu, None, p.start, par.d_max
    while len(useky) < rs.MAX_USEKOV:
        moznosti = pamat.moznosti_k_cielu(bod, polomer, par, rs.zostava_dosahu(pamat, useky))
        if not moznosti:
            break
        zvoleny = None
        for _ in range(rs.MAX_POKUSOV_USEK):
            if rng.random() < rs.P_K_CIELU:
                z, d, linka, za = rng.choice(moznosti[:rs.K_LINIEK])
                v = rng.choice(pamat.k_cielu(linka, z, za, par)[:rs.K_CIELU])
            else:
                z, d, linka, za = rng.choice(moznosti)
                v = rng.choice(za)
            chodza = 0 if z == predosla else geo.cas_chodze_s(d, par)
            pripraveny = t + chodza + (par.min_prestup if useky else 0)
            spoj = cp.najblizsi_odchod(linka, z, v, pripraveny, p.datum)
            if spoj is not None and spoj[1] <= limit and spoj[2] <= limit:
                zvoleny = (Usek(linka, z, v), spoj[2])
                break
        if zvoleny is None:
            break
        usek, t = zvoleny
        useky.append(usek)
        predosla, bod, polomer = usek.vystup, cp.suradnice(usek.vystup), par.d_prestup
        if geo.pesia_vzdialenost_m(bod, p.ciel, par) <= par.d_max:
            break
    return Kandidat(useky)


def rozbi_a_dostavaj(k: Kandidat, p, cp, par, rng: random.Random, pamat: PamatV2,
                     sila: int = MAX_USEKOV) -> Kandidat:
    """Perturbácia „rozbi a dostavaj“: odstráni r posledných úsekov (r náhodne z
    1 … sila, najviac všetky) a trasu dostavia funkciou dostavaj. Pri sile ≥ 4
    môže vzniknúť úplne nová trasa; trasu iba pešo nahradí novou."""
    r = rng.randint(1, sila)
    return dostavaj(k.useky[:max(0, len(k.useky) - r)], p, cp, par, rng, pamat)


# ------------------------------------------------------------ kontrola nastavení
def cele_cislo(metoda: str, kluc: str, v, minimum: int) -> int:
    """Nastavenie ako int ≥ minimum (prijme aj numpy celé čísla, odmietne bool a float)."""
    try:
        if isinstance(v, bool):
            raise TypeError
        c = operator.index(v)
    except TypeError:
        raise ValueError(f"{metoda}: nastavenie {kluc} musí byť celé číslo, nie {v!r}") from None
    if c < minimum:
        raise ValueError(f"{metoda}: nastavenie {kluc} musí byť ≥ {minimum}, nie {c}")
    return c


def cislo(metoda: str, kluc: str, v, minimum: float, ostro: bool = False) -> float:
    """Nastavenie ako float ≥ minimum (pri ostro > minimum)."""
    if isinstance(v, bool) or not isinstance(v, (int, float)) or v != v:
        raise ValueError(f"{metoda}: nastavenie {kluc} musí byť číslo, nie {v!r}")
    if v < minimum or (ostro and v == minimum):
        znak = ">" if ostro else "≥"
        raise ValueError(f"{metoda}: nastavenie {kluc} musí byť {znak} {minimum}, nie {v}")
    return float(v)


def pravdepodobnost(metoda: str, kluc: str, v) -> float:
    """Nastavenie ako pravdepodobnosť z [0, 1]."""
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not 0.0 <= v <= 1.0:
        raise ValueError(f"{metoda}: nastavenie {kluc} musí byť číslo z [0, 1], nie {v!r}")
    return float(v)


def vyber(metoda: str, kluc: str, v, moznosti: tuple) -> str:
    """Nastavenie ako jedna z `moznosti`."""
    if v not in moznosti:
        raise ValueError(f"{metoda}: nastavenie {kluc} musí byť jedno z {moznosti}, nie {v!r}")
    return v
