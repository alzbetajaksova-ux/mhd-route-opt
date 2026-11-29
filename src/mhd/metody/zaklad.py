"""Spoločné rozhranie metód 3. fázy – kontrakt tímu.

Implementuje osoba A. Mená, typy a význam sa menia iba po dohode v skupine.

Každá metóda (greedy, náhodné hľadanie, IV-R, GA) má podpis

    spusti(hodnotitel, cp, p, par, rozpocet=1000, seed=0, **nastavenia) -> VysledokMetody

a každé vyhodnotenie kandidáta robí cez Rozpocet.ohodnot – aj pri generovaní
počiatočných kandidátov. Rozpočet teda počíta Rozpocet, nie metóda sama, takže
porovnanie metód je férové. Keď sa rozpočet minie, Rozpocet.ohodnot vyhodí
RozpocetMinuty; metóda ju zachytí a vráti rozpocet.vysledok(...).

Rozpocet zároveň drží najlepšieho kandidáta podľa g, históriu zlepšení
(na grafy konvergencie) a štatistiku vyhodnotených kandidátov.
"""

import time
from collections import Counter
from dataclasses import dataclass, field

from mhd.evaluate import Hodnotitel
from mhd.model import Hodnotenie, Kandidat, Poziadavka


@dataclass
class VysledokMetody:
    """Výsledok jedného behu metódy na jednej inštancii.

    Atribúty:
        metoda: 'greedy', 'nahodne', 'ivr' alebo 'ga'.
        kandidat: najlepší vyhodnotený kandidát podľa g.
        hodnotenie: jeho Hodnotenie.
        pocet_vyhodnoteni: počet volaní ohodnot počas behu (≤ rozpočet).
        cas_behu_s: čas od vytvorenia Rozpoctu po vysledok() [s].
        vyhodnotenie_najlepsieho: koľké vyhodnotenie (od 1) našlo najlepšieho.
        historia: [(poradie vyhodnotenia, najlepšie g)] – záznam pri prvom
            vyhodnotení a pri každom ostrom zlepšení g; g v nej klesá. Ak je
            prvý kandidát nedekódovateľný, prvý záznam má g = inf (rovnako
            hodnotenie.g, ak nebol dekódovateľný žiadny) – pri exporte do JSON
            treba inf previesť (napr. na None); CSV ho zapíše ako „inf“.
        pocet_pripustnych: vyhodnotení kandidáti, ktorí spĺňajú O1 – O6.
        pocet_nepripustnych: dekódovateľní s porušením O1/O5/O6.
        pocet_nedekodovatelnych: s g = inf (O2 – O4).
        porusenia: početnosť porušení cez všetkých vyhodnotených kandidátov.
        info: údaje špecifické pre metódu (reštarty, generácie, None z
            operátorov …); hodnoty musia byť serializovateľné do JSON.
    """

    metoda: str
    kandidat: Kandidat
    hodnotenie: Hodnotenie
    pocet_vyhodnoteni: int
    cas_behu_s: float
    vyhodnotenie_najlepsieho: int
    historia: list[tuple[int, float]]
    pocet_pripustnych: int = 0
    pocet_nepripustnych: int = 0
    pocet_nedekodovatelnych: int = 0
    porusenia: Counter = field(default_factory=Counter)
    info: dict = field(default_factory=dict)

    @property
    def pripustny(self) -> bool:
        """True, ak vrátené riešenie spĺňa všetky obmedzenia."""
        return self.hodnotenie.pripustny


class RozpocetMinuty(Exception):
    """Rozpočet vyhodnotení je vyčerpaný – metóda má skončiť."""


class Rozpocet:
    """Obal nad Hodnotitel: počíta vyhodnotenia, drží najlepšieho a históriu.

    Atribúty:
        hodnotitel: Hodnotitel (jeho pocet_vyhodnoteni sa zvyšuje spolu s naším).
        p: požiadavka, pre ktorú sa kandidáti hodnotia.
        limit: najväčší povolený počet vyhodnotení.
        pocet: doteraz použité vyhodnotenia.
        najlepsi: najlepší kandidát podľa g (None pred prvým vyhodnotením).
        najlepsie_hodnotenie: jeho Hodnotenie.
        vyhodnotenie_najlepsieho: poradie (od 1) vyhodnotenia, ktoré ho našlo.
        historia: [(poradie, g)] pri prvom vyhodnotení a pri každom zlepšení.
    """

    def __init__(self, hodnotitel: Hodnotitel, p: Poziadavka, limit: int):
        if limit < 1:
            raise ValueError("limit rozpočtu musí byť aspoň 1")
        self.hodnotitel = hodnotitel
        self.p = p
        self.limit = limit
        self.pocet = 0
        self.najlepsi: Kandidat | None = None
        self.najlepsie_hodnotenie: Hodnotenie | None = None
        self.vyhodnotenie_najlepsieho = 0
        self.historia: list[tuple[int, float]] = []
        self.pripustne = self.nepripustne = self.nedekodovatelne = 0
        self.porusenia: Counter = Counter()
        self._t_start = time.perf_counter()

    def ohodnot(self, k: Kandidat) -> Hodnotenie:
        """Ohodnotí kandidáta cez Hodnotitel.ohodnot a zapíše štatistiku.

        Najlepší sa mení iba pri ostro menšom g, takže pri rovnosti ostáva
        skôr nájdený kandidát (rovnako ako v nahodne_hladanie).

        Raises:
            RozpocetMinuty: ak už bolo použitých `limit` vyhodnotení; vtedy
                sa kandidát nevyhodnotí ani nezapočíta.
        """
        if self.pocet >= self.limit:
            raise RozpocetMinuty
        self.pocet += 1  # pred volaním: aj vyhodnotenie, ktoré spadne, sa započíta
        h = self.hodnotitel.ohodnot(k, self.p)

        self.porusenia.update(h.porusenia)
        if not h.dekodovatelny:
            self.nedekodovatelne += 1
        elif h.pripustny:
            self.pripustne += 1
        else:
            self.nepripustne += 1

        if self.najlepsie_hodnotenie is None or h.g < self.najlepsie_hodnotenie.g:
            self.najlepsi = Kandidat(list(k.useky))  # kópia – metóda môže k ďalej meniť
            self.najlepsie_hodnotenie = h
            self.vyhodnotenie_najlepsieho = self.pocet
            self.historia.append((self.pocet, h.g))
        return h

    @property
    def zostava(self) -> int:
        """Počet vyhodnotení, ktoré ešte možno použiť."""
        return self.limit - self.pocet

    @property
    def najlepsie_g(self) -> float:
        """g najlepšieho doteraz vyhodnoteného kandidáta (inf pred prvým)."""
        return self.najlepsie_hodnotenie.g if self.najlepsie_hodnotenie else float("inf")

    def vysledok(self, metoda: str, info: dict | None = None) -> VysledokMetody:
        """Výsledok behu – najlepší kandidát, štatistika a čas od vytvorenia.

        Raises:
            RuntimeError: ak sa ešte nevyhodnotil žiadny kandidát.
        """
        if self.najlepsi is None:
            raise RuntimeError("Rozpocet.vysledok: nevyhodnotil sa žiadny kandidát")
        return VysledokMetody(
            metoda=metoda,
            kandidat=self.najlepsi,
            hodnotenie=self.najlepsie_hodnotenie,
            pocet_vyhodnoteni=self.pocet,
            cas_behu_s=time.perf_counter() - self._t_start,
            vyhodnotenie_najlepsieho=self.vyhodnotenie_najlepsieho,
            historia=list(self.historia),
            pocet_pripustnych=self.pripustne,
            pocet_nepripustnych=self.nepripustne,
            pocet_nedekodovatelnych=self.nedekodovatelne,
            porusenia=Counter(self.porusenia),
            info=dict(info or {}),
        )


class CestovnyPoriadokPamat:
    """Pamäť odpovedí CestovnyPoriadok pre opakované dotazy (zrýchlenie metód).

    Operátory okolia sa pýtajú stále na to isté (napr. zmen_nastup na zastávky
    v okolí štartu); jeden dotaz do priestorového indexu trvá ~0,25 ms. Obal
    vráti rovnaké odpovede ako cp (kópie zoznamov, aby ich volajúci mohol
    meniť), iba ich nepočíta znova. Ostatné atribúty a metódy deleguje na cp.
    Výsledky metód s obalom a bez neho sú totožné.
    """

    def __init__(self, cp):
        self._cp = cp
        self._okolie: dict = {}
        self._linky: dict = {}
        self._za: dict = {}

    def __getattr__(self, nazov):
        # volá sa iba pre chýbajúce atribúty; súkromné nedelegujeme, inak by
        # copy/pickle (objekt bez __init__, bez _cp) skončili nekonečnou rekurziou
        if nazov.startswith("_"):
            raise AttributeError(nazov)
        return getattr(self._cp, nazov)

    def zastavky_v_okoli(self, bod, max_m):
        kluc = (bod, max_m)
        if kluc not in self._okolie:
            self._okolie[kluc] = self._cp.zastavky_v_okoli(bod, max_m)
        return list(self._okolie[kluc])

    def linky_na_zastavke(self, stop_id, datum):
        kluc = (stop_id, datum)
        if kluc not in self._linky:
            self._linky[kluc] = self._cp.linky_na_zastavke(stop_id, datum)
        return list(self._linky[kluc])

    def zastavky_za(self, linka, stop_id, datum):
        kluc = (linka, stop_id, datum)
        if kluc not in self._za:
            self._za[kluc] = self._cp.zastavky_za(linka, stop_id, datum)
        return list(self._za[kluc])


class HodnotitelCezRozpocet:
    """Náhrada Hodnotitela pre existujúci kód, ktorý volá hodnotitel.ohodnot(k, p).

    Presmeruje každé vyhodnotenie do Rozpocet.ohodnot, takže aj greedy z
    2. fázy (bez úprav) míňa spoločný rozpočet. Požiadavka musí byť tá istá
    ako v Rozpocte.
    """

    def __init__(self, rozpocet: Rozpocet):
        self.rozpocet = rozpocet
        self.cp = rozpocet.hodnotitel.cp
        self.par = rozpocet.hodnotitel.par

    @property
    def pocet_vyhodnoteni(self) -> int:
        """Použité vyhodnotenia rozpočtu (greedy z neho počíta svoje vyhodnotenia)."""
        return self.rozpocet.pocet

    def ohodnot(self, k: Kandidat, p: Poziadavka) -> Hodnotenie:
        if p != self.rozpocet.p:
            raise ValueError("HodnotitelCezRozpocet: iná požiadavka ako v Rozpocte")
        return self.rozpocet.ohodnot(k)
