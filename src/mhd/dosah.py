"""Dosiahnuteľnosť cieľa podľa počtu jázd (topológia liniek, bez časov) – 4. fáza.

Implementuje osoba A. Používa ju generátor v3 (random_search.nahodny_kandidat_v2
s PamatV3) na orezávanie úsekov: úsek sa prijme, iba ak sa po jeho výstupe dá
dostať k cieľu v zostávajúcom počte úsekov.

Pre inštanciu spočíta `po_vystupe(v)` = najmenší počet ďalších jázd, ktoré
treba po výstupe na zastávke v, aby cestujúci skončil do d_max pešo od cieľa
(0 = v je už do d_max od cieľa). Prestup z v na zastávku do d_prestup (aj na tú
istú) sa počíta ako zadarmo. Používa iba zoznamy liniek a zastávok za nástupom
(`linky_na_zastavke`, `zastavky_za`), nepozná časy ani spoje.

Čím sa to líši od presnej referencie (RAPTOR, mhd.referencia): nehľadá najlepšiu
trasu ani nepozná časy. Je to len dolná hranica počtu jázd (spoje v čase
nemusia existovať), takže generátor aj po orezaní môže vytvoriť neprípustného
kandidáta. RAPTOR sa vo vnútri metód nepoužíva a ani táto trieda ho nevolá.

Výpočet je jednorazový na inštanciu (~0,1 – 0,3 s, závisí od siete), nemíňa
rozpočet vyhodnotení – rovnako ako dotazy greedy. Čas sa uvádza vo výsledkoch.
Zoznamy (linka, nástup, zastávky za) a susedné zastávky na prestup sa pamätajú
medzi inštanciami s rovnakým cestovným poriadkom a dátumom.
"""

import math

from mhd import geo
from mhd.params import Parametre

INF = math.inf

_SPOJE: dict = {}      # (id(cp), datum) -> (cp, [(nástup, [zastávky za]) po linkách])
_PRESTUPY: dict = {}   # (id(cp), d_prestup, zachádzka) -> (cp, {zastávka: [susedné zastávky]})


def _zaklad(cp):
    """Pôvodný CestovnyPoriadok pod obalom CestovnyPoriadokPamat (kvôli identite v cache)."""
    return getattr(cp, "_cp", cp)


def _prestupy(cp, par: Parametre) -> dict[str, list[str]]:
    """Pre každú zastávku zoznam zastávok do d_prestup pešo (vrátane nej samej)."""
    kluc = (id(_zaklad(cp)), par.d_prestup, par.zachadzka)
    zaznam = _PRESTUPY.get(kluc)
    if zaznam is None or zaznam[0] is not _zaklad(cp):
        susedia = {}
        for z in cp.zastavky():
            bod = cp.suradnice(z)
            susedia[z] = [
                s for s, _ in cp.zastavky_v_okoli(bod, par.d_prestup + 1.0)
                if s == z or geo.pesia_vzdialenost_m(bod, cp.suradnice(s), par) <= par.d_prestup]
        zaznam = (_zaklad(cp), susedia)
        _PRESTUPY[kluc] = zaznam
    return zaznam[1]


def _spoje(cp, datum) -> list[tuple[str, list[str]]]:
    """[(nástup, zastávky za nástupom)] pre každú linku a zastávku, ktorá v deň `datum` premáva."""
    kluc = (id(_zaklad(cp)), datum)
    zaznam = _SPOJE.get(kluc)
    if zaznam is None or zaznam[0] is not _zaklad(cp):
        pary = []
        for z in cp.zastavky():
            for linka in cp.linky_na_zastavke(z, datum):
                za = cp.zastavky_za(linka, z, datum)
                if za:
                    pary.append((z, za))
        zaznam = (_zaklad(cp), pary)
        _SPOJE[kluc] = zaznam
    return zaznam[1]


class Dosah:
    """Najmenší počet ďalších jázd k cieľu po výstupe na zastávke (pre jednu inštanciu).

    Atribúty:
        aktivne: False, ak sa zo žiadnej zastávky do d_max od štartu nedá dosiahnuť
            cieľ ani v max_jazd jazdách – vtedy generátor orezávanie nepoužije
            (správa sa ako v2) a neprípustnosť sa nechá na pokutu.
        max_jazd: najväčší počet jázd, ktorý sa počíta (predvolene 4 = MAX_USEKOV).
    """

    def __init__(self, cp, p, par: Parametre, max_jazd: int = 4):
        self.max_jazd = max_jazd
        ciel = p.ciel
        cielove = {z for z, _ in cp.zastavky_v_okoli(ciel, par.d_max + 1.0)
                   if geo.pesia_vzdialenost_m(cp.suradnice(z), ciel, par) <= par.d_max}
        prestupy = _prestupy(cp, par)
        pary = _spoje(cp, p.datum)

        po: dict[str, int] = {v: 0 for v in cielove}   # po výstupe na v treba `po[v]` ďalších jázd
        nastup: dict[str, int] = {}                     # z nástupu z treba nastup[z] jázd
        for kolo in range(1, max_jazd + 1):
            novy = [z for z, za in pary if z not in nastup and any(v in po and po[v] <= kolo - 1
                                                                     for v in za)]
            for z in novy:
                nastup[z] = kolo
            for z in novy:  # prestup: výstup na zastávke blízko z → ďalej treba kolo jázd
                for v in prestupy[z]:
                    if v not in po:
                        po[v] = kolo
        self._po = po
        self._nastup = nastup
        start = [z for z, _ in cp.zastavky_v_okoli(p.start, par.d_max + 1.0)
                 if geo.pesia_vzdialenost_m(p.start, cp.suradnice(z), par) <= par.d_max]
        self.aktivne = any(z in nastup for z in start)

    def po_vystupe(self, v: str) -> int:
        """Najmenší počet ďalších jázd po výstupe na v (INF, ak sa cieľ nedosiahne)."""
        return self._po.get(v, INF)

    def z_nastupu(self, z: str) -> int:
        """Najmenší počet jázd z nástupu z (INF, ak sa cieľ nedosiahne)."""
        return self._nastup.get(z, INF)
