"""Náhodná baseline: konštruktívne náhodné generovanie kandidátov, najlepší z N.

Implementuje osoba B.

nahodny_kandidat skladá trasu tak, aby vždy spĺňala O2 (výstup leží za
nástupom v smere jazdy linky, ktorá v daný deň premáva). O1 a O5 sú tiež
splnené konštrukciou (nástup do d_max od štartu, prestup do d_prestup), O1 pri
cieli a O6 (príchod do t0 + H) porušené byť môžu; O3 (žiadny spoj v časovom
okne) spôsobí nedekódovateľnosť – to odhalí až dekóder.
nahodne_hladanie generuje a hodnotí kandidátov cez Hodnotitel.ohodnot, kým
neminie rozpočet, a vráti najlepšieho podľa g.
"""

import random
import time
from collections import Counter
from dataclasses import dataclass, field

from mhd import geo
from mhd.dosah import Dosah
from mhd.evaluate import Hodnotitel
from mhd.gtfs import CestovnyPoriadok
from mhd.model import Hodnotenie, Kandidat, Poziadavka, Usek
from mhd.params import Parametre

MAX_USEKOV = 4
P_IBA_PESO = 0.05         # pravdepodobnosť trasy iba pešo
P_KONIEC_PRI_CIELI = 0.5  # pravdepodobnosť skončiť, ak je výstup do d_max od cieľa

# generátor v2 (4. fáza, osoba A)
MAX_POKUSOV_USEK = 30     # koľko (nástup, linka, výstup) skúsi, kým nájde spoj v okne
P_K_CIELU = 0.7           # pravdepodobnosť ťahu smerom k cieľu (inak úplne náhodný úsek)
K_LINIEK = 5              # ťah k cieľu: jedna z K_LINIEK dvojíc (nástup, linka) najbližšie k cieľu
K_CIELU = 3               # ťah k cieľu: jeden z K_CIELU výstupov linky najbližších k cieľu
GENERATORY = ("v1", "v2", "v3")


class Pamat:
    """Pamäť odpovedí cestovného poriadku pre jednu požiadavku (zrýchlenie).

    Nemení výsledok – iba nepočíta znova to isté okolie, linky a zastávky za.
    Platí len pre jeden dátum (p.datum).
    """

    def __init__(self, cp: CestovnyPoriadok, p: Poziadavka):
        self.cp, self.p = cp, p
        self._okolie: dict[tuple, list[str]] = {}
        self._moznosti: dict[str, list[tuple[str, list[str]]]] = {}

    def okolie(self, bod: tuple[float, float], max_m: float) -> list[str]:
        """stop_id do pešej vzdialenosti max_m od bodu (od najbližšej)."""
        kluc = (bod, max_m)
        if kluc not in self._okolie:
            self._okolie[kluc] = [z for z, _ in self.cp.zastavky_v_okoli(bod, max_m)]
        return self._okolie[kluc]

    def moznosti(self, zastavka: str) -> list[tuple[str, list[str]]]:
        """[(linka, zastávky za nástupom)] – iba linky s neprázdnym zoznamom za."""
        if zastavka not in self._moznosti:
            d = self.p.datum
            self._moznosti[zastavka] = [
                (l, za) for l in self.cp.linky_na_zastavke(zastavka, d)
                if (za := self.cp.zastavky_za(l, zastavka, d))
            ]
        return self._moznosti[zastavka]


def nahodny_kandidat(
    cp: CestovnyPoriadok,
    p: Poziadavka,
    par: Parametre,
    rng: random.Random,
    pamat: Pamat | None = None,
) -> Kandidat:
    """Náhodný kandidát, ktorý vždy spĺňa O2 a má najviac 4 úseky.

    Postup: s pravdepodobnosťou 0,05 trasa iba pešo. Inak náhodná zastávka do
    d_max od štartu (z tých, kde v deň p.datum stojí linka so zastávkami za
    nástupom) → náhodná taká linka → náhodná zastávka za nástupom. Ak je výstup
    do d_max od cieľa, s pravdepodobnosťou 0,5 skončí (po 4. úseku vždy); inak
    prestúpi na náhodnú zastávku do d_prestup od výstupu a pokračuje. Ak sa
    z aktuálnej polohy nedá pokračovať, skončí s doterajšími úsekmi (bez úsekov
    vráti trasu iba pešo).

    Args:
        cp: cestovný poriadok.
        p: požiadavka (štart, cieľ, dátum).
        par: parametre (d_max, d_prestup).
        rng: generátor náhodných čísel (determinizmus cez seed).
        pamat: voliteľná Pamat pre opakované volania s tou istou požiadavkou.

    Returns:
        Kandidat s 0 až 4 úsekmi.
    """
    if pamat is None:
        pamat = Pamat(cp, p)
    if rng.random() < P_IBA_PESO:
        return Kandidat([])

    useky: list[Usek] = []
    bod, polomer = p.start, par.d_max
    while len(useky) < MAX_USEKOV:
        zastavky = [z for z in pamat.okolie(bod, polomer) if pamat.moznosti(z)]
        if not zastavky:
            break
        nastup = rng.choice(zastavky)
        linka, za = rng.choice(pamat.moznosti(nastup))
        vystup = rng.choice(za)
        useky.append(Usek(linka, nastup, vystup))

        bod = cp.suradnice(vystup)
        pri_cieli = geo.pesia_vzdialenost_m(bod, p.ciel, par) <= par.d_max
        if pri_cieli and rng.random() < P_KONIEC_PRI_CIELI:
            break
        polomer = par.d_prestup
    return Kandidat(useky)


# ------------------------------------------------------------ generátor v2 (4. fáza)
class PamatV2(Pamat):
    """Pamat doplnená o zoznamy výstupov zoradené podľa vzdialenosti k cieľu.

    Dá sa použiť aj s nahodny_kandidat (v1) – správa sa rovnako ako Pamat.
    """

    def __init__(self, cp: CestovnyPoriadok, p: Poziadavka):
        super().__init__(cp, p)
        self.dosah = None  # PamatV3 nastaví Dosah; None = bez orezávania (v2)
        self._k_cielu: dict[tuple[str, str], list[str]] = {}
        self._okolie_presne: dict[tuple, list[tuple[str, float]]] = {}

    def k_cielu(self, linka: str, zastavka: str, za: list[str], par: Parametre) -> list[str]:
        """Zastávky za nástupom zoradené od najbližšej k cieľu (pešia vzdialenosť)."""
        kluc = (linka, zastavka)
        if kluc not in self._k_cielu:
            self._k_cielu[kluc] = sorted(
                za, key=lambda v: (geo.pesia_vzdialenost_m(self.cp.suradnice(v), self.p.ciel, par), v))
        return self._k_cielu[kluc]

    def moznosti_k_cielu(self, bod: tuple[float, float], max_m: float, par: Parametre,
                         zostava: int | None = None) -> list[tuple[str, float, str, list[str]]]:
        """[(nástup, vzdialenosť, linka, zastávky za)] z okolia bodu, zoradené podľa toho,
        ako blízko k cieľu sa linka z nástupu dostane (najbližšia zastávka za nástupom).

        zostava: iba pre PamatV3 (orezávanie podľa dosiahnuteľnosti); PamatV2 ju ignoruje."""
        kluc = ("k_cielu", bod, max_m)
        if kluc not in self._okolie_presne:
            moz = [(z, d, l, za) for z, d in self.okolie_presne(bod, max_m, par)
                   for l, za in self.moznosti(z)]
            ciel = self.p.ciel
            moz.sort(key=lambda m: (geo.pesia_vzdialenost_m(
                self.cp.suradnice(self.k_cielu(m[2], m[0], m[3], par)[0]), ciel, par), m[0], m[2]))
            self._okolie_presne[kluc] = moz
        return self._okolie_presne[kluc]

    def okolie_presne(self, bod: tuple[float, float], max_m: float,
                      par: Parametre) -> list[tuple[str, float]]:
        """[(stop_id, pešia vzdialenosť)] do max_m, vzdialenosť ako v dekóderi (bod → zastávka)."""
        kluc = (bod, max_m)
        if kluc not in self._okolie_presne:
            self._okolie_presne[kluc] = [
                (z, d) for z in self.okolie(bod, max_m + 1.0)
                if (d := geo.pesia_vzdialenost_m(bod, self.cp.suradnice(z), par)) <= max_m]
        return self._okolie_presne[kluc]


def nahodny_kandidat_v2(
    cp: CestovnyPoriadok,
    p: Poziadavka,
    par: Parametre,
    rng: random.Random,
    pamat: Pamat | None = None,
) -> Kandidat:
    """Náhodný kandidát iba z dekódovateľných úsekov (4. fáza).

    Postup: s pravdepodobnosťou 0,05 trasa iba pešo. Inak od štartu po úsekoch
    z okolia aktuálnej polohy (do d_max od štartu, pri prestupe do d_prestup od
    výstupu). S pravdepodobnosťou P_K_CIELU ťah k cieľu: jedna z K_LINIEK dvojíc
    (nástup, linka), ktorých linka sa dostane najbližšie k cieľu, a jeden z
    K_CIELU jej výstupov najbližších k cieľu; inak náhodná zastávka, linka a
    výstup. (Smerovanie zvýšilo podiel prípustných kandidátov na testovacích
    inštanciách z 15 % na 44 %, výsledky v results/final/operatory.md.)
    Úsek sa prijme, iba ak má spoj
    v časovom okne rovnako ako v dekóderi (chôdza, min_prestup, odchod aj
    príchod najneskôr t0 + H); inak skúsi inú trojicu (najviac MAX_POKUSOV_USEK).
    Skončí, keď je výstup do d_max od cieľa, po 4 úsekoch alebo keď sa už nedá
    pokračovať (bez úsekov vráti trasu iba pešo).

    Kandidát je teda vždy dekódovateľný a spĺňa O1 pri štarte aj O5; porušiť
    môže iba O1 pri cieli alebo O6 (príchod po chôdzi do cieľa). Spoje overuje
    dotazmi na cestovný poriadok, nevolá Hodnotitel.ohodnot (rozpočet nemíňa).

    Args:
        cp, p, par, rng: ako nahodny_kandidat.
        pamat: PamatV2 pre opakované volania (Pamat sa nahradí novou PamatV2).
    """
    if not isinstance(pamat, PamatV2):
        pamat = PamatV2(cp, p)
    if rng.random() < P_IBA_PESO:
        return Kandidat([])

    limit = p.cas_odchodu + par.horizont
    useky: list[Usek] = []
    bod, polomer, t = p.start, par.d_max, p.cas_odchodu
    predosla: str | None = None
    while len(useky) < MAX_USEKOV:
        moznosti = pamat.moznosti_k_cielu(bod, polomer, par, zostava_dosahu(pamat, useky))
        if not moznosti:
            break
        zvoleny = None
        for _ in range(MAX_POKUSOV_USEK):
            if rng.random() < P_K_CIELU:
                z, d, linka, za = rng.choice(moznosti[:K_LINIEK])
                v = rng.choice(pamat.k_cielu(linka, z, za, par)[:K_CIELU])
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


class PamatV3(PamatV2):
    """PamatV2 s orezávaním podľa dosiahnuteľnosti cieľa (generátor v3, 4. fáza).

    Jednorazovo na inštanciu spočíta mhd.dosah.Dosah (~0,05 – 0,5 s, nemíňa
    rozpočet vyhodnotení). nahodny_kandidat_v2 a metody.pomocne.dostavaj s ňou
    ponúkajú iba (nástup, linka, výstup), po ktorých sa dá cieľ dosiahnuť v
    zostávajúcom počte úsekov. Ak sa cieľ zo štartu nedá dosiahnuť ani podľa
    topológie liniek (napr. v deň bez spojov), orezávanie sa vypne a generátor sa
    správa ako v2. Inštancia, ktorá je neriešiteľná až kvôli časom (D04-so2200),
    orezávanie nevypne – topologicky je cieľ dosiahnuteľný.
    """

    def __init__(self, cp: CestovnyPoriadok, p: Poziadavka, par: Parametre):
        super().__init__(cp, p)
        t = time.perf_counter()
        dosah = Dosah(cp, p, par, MAX_USEKOV)
        self.cas_dosah_s = time.perf_counter() - t
        self.dosah = dosah if dosah.aktivne else None
        self._orezane: dict[tuple, list] = {}

    def moznosti_k_cielu(self, bod, max_m, par, zostava=None):
        """Ako PamatV2, ale iba výstupy s po_vystupe ≤ zostava (zoradené podľa blízkosti k cieľu)."""
        zaklad = super().moznosti_k_cielu(bod, max_m, par)
        if zostava is None or self.dosah is None:
            return zaklad
        kluc = (bod, max_m, zostava)
        if kluc not in self._orezane:
            vysledok = []
            for z, d, linka, za in zaklad:
                ok = [v for v in za if self.dosah.po_vystupe(v) <= zostava]
                if ok:
                    vysledok.append((z, d, linka, self.k_cielu(linka, z, ok, par)))
            vysledok.sort(key=lambda m: (self.dosah.po_vystupe(m[3][0]), geo.pesia_vzdialenost_m(
                self.cp.suradnice(m[3][0]), self.p.ciel, par), m[0], m[2]))
            self._orezane[kluc] = vysledok
        return self._orezane[kluc]

    def k_cielu(self, linka, zastavka, za, par):
        """Zoradí odovzdaný zoznam `za`: najprv výstupy s najmenším počtom zostávajúcich
        jázd, potom od najbližšej k cieľu (bez pamäte – zoznam je orezaný)."""
        if len(za) < 2:
            return list(za)
        po = self.dosah.po_vystupe if self.dosah is not None else (lambda v: 0)
        return sorted(za, key=lambda v: (po(v), geo.pesia_vzdialenost_m(
            self.cp.suradnice(v), self.p.ciel, par), v))


def zostava_dosahu(pamat, useky: list[Usek]) -> int | None:
    """Koľko úsekov možno ešte pridať za aktuálny (pre orezávanie), alebo None = bez orezávania.

    None, ak pamäť dosiahnuteľnosť nepoužíva (v1, v2) alebo ak už doterajší prefix
    cieľ v zostávajúcom počte úsekov nedosiahne – vtedy sa trasa dokončí bez filtra.
    """
    dosah = getattr(pamat, "dosah", None)
    if dosah is None:
        return None
    zostava = MAX_USEKOV - len(useky) - 1
    if useky and dosah.po_vystupe(useky[-1].vystup) > zostava + 1:
        return None
    return zostava


def vytvor_pamat(generator: str, cp: CestovnyPoriadok, p: Poziadavka, par: Parametre):
    """Pamäť pre generátor: 'v3' → PamatV3, 'v2' → PamatV2, 'v1' → Pamat."""
    if generator == "v3":
        return PamatV3(cp, p, par)
    return PamatV2(cp, p) if generator == "v2" else Pamat(cp, p)


def vyber_generator(nazov: str):
    """Generátor kandidátov podľa názvu: 'v1' (nahodny_kandidat) alebo 'v2'."""
    if nazov not in GENERATORY:
        raise ValueError(f"generator musí byť jeden z {GENERATORY}, nie {nazov!r}")
    return nahodny_kandidat if nazov == "v1" else nahodny_kandidat_v2  # v3 = v2 s PamatV3


@dataclass
class VysledokHladania:
    """Výsledok baseline metódy na jednej inštancii.

    Atribúty:
        kandidat: najlepší kandidát podľa g.
        hodnotenie: jeho Hodnotenie.
        pocet_vyhodnoteni: počet volaní Hodnotitel.ohodnot počas behu.
        pocet_pripustnych: koľko vyhodnotených kandidátov bolo prípustných.
        pocet_nepripustnych: dekódovateľných, ale s porušením O1/O5/O6.
        pocet_nedekodovatelnych: s g = inf (O2 – O4).
        porusenia: početnosť porušení cez všetkých kandidátov (napr. {'O3': 120}).
        cas_behu_s: čas behu [s].
    """

    kandidat: Kandidat
    hodnotenie: Hodnotenie
    pocet_vyhodnoteni: int
    pocet_pripustnych: int = 0
    pocet_nepripustnych: int = 0
    pocet_nedekodovatelnych: int = 0
    porusenia: Counter = field(default_factory=Counter)
    cas_behu_s: float = 0.0

    @property
    def pripustny(self) -> bool:
        """True, ak vrátené riešenie spĺňa všetky obmedzenia."""
        return self.hodnotenie.pripustny


def nahodne_hladanie(
    hodnotitel: Hodnotitel,
    cp: CestovnyPoriadok,
    p: Poziadavka,
    par: Parametre,
    rozpocet: int = 1000,
    seed: int = 0,
    generator: str = "v1",
) -> VysledokHladania:
    """Generuje náhodných kandidátov, kým neminie rozpočet; vráti najlepšieho podľa g.

    Rozpočet = počet volaní hodnotitel.ohodnot. Neprípustní kandidáti sa
    nezahadzujú – porovnávajú sa podľa g, takže prípustný (g < λ) vždy vyhrá nad
    neprípustným; ak žiadny prípustný nie je, vráti sa najmenej porušujúci
    (hodnotenie.pripustny = False). Nedekódovateľní (g = inf) sa iba započítajú;
    ak sú nedekódovateľní všetci, vráti sa prvý z nich.

    Args:
        hodnotitel: Hodnotitel (jeho počítadlo sa zvýši presne o rozpocet).
        cp: cestovný poriadok.
        p: požiadavka.
        par: parametre.
        rozpocet: počet vyhodnotení (≥ 1).
        seed: seed generátora (rovnaký seed = rovnaký výsledok).
        generator: 'v1' = nahodny_kandidat (2. a 3. fáza), 'v2' =
            nahodny_kandidat_v2 (iba dekódovateľné úseky, 4. fáza).
    """
    if rozpocet < 1:
        raise ValueError("rozpocet musí byť aspoň 1")
    gen = vyber_generator(generator)
    t = time.perf_counter()
    rng = random.Random(seed)
    pamat = vytvor_pamat(generator, cp, p, par)
    zaciatok = hodnotitel.pocet_vyhodnoteni

    najlepsi: Kandidat | None = None
    najlepsie_h: Hodnotenie | None = None
    pripustne = nepripustne = nedekodovatelne = 0
    porusenia: Counter = Counter()

    while hodnotitel.pocet_vyhodnoteni - zaciatok < rozpocet:
        k = gen(cp, p, par, rng, pamat)
        h = hodnotitel.ohodnot(k, p)
        porusenia.update(h.porusenia)
        if not h.dekodovatelny:
            nedekodovatelne += 1
        elif h.pripustny:
            pripustne += 1
        else:
            nepripustne += 1
        if najlepsie_h is None or h.g < najlepsie_h.g:
            najlepsi, najlepsie_h = k, h

    return VysledokHladania(
        kandidat=najlepsi,
        hodnotenie=najlepsie_h,
        pocet_vyhodnoteni=hodnotitel.pocet_vyhodnoteni - zaciatok,
        pocet_pripustnych=pripustne,
        pocet_nepripustnych=nepripustne,
        pocet_nedekodovatelnych=nedekodovatelne,
        porusenia=porusenia,
        cas_behu_s=time.perf_counter() - t,
    )
