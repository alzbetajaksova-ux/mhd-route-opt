"""Operátory okolia kandidáta pre metódy 3. fázy.

Implementuje osoba C.

Každý operátor má tvar op(k, p, cp, par, rng) -> Kandidat | None. Vráti nového
kandidáta, ktorý sa od k líši v malom kroku, spĺňa O2 (výstup každého úseku
leží za nástupom v smere jazdy linky, ktorá v deň p.datum premáva) a má
najviac 4 úseky. Ak zmena nie je možná, vráti None. Pôvodného kandidáta
nemení (Usek je nemenný, zoznam úsekov sa vždy kopíruje).

O3 (spoj v časovom okne), O1, O5 a O6 operátory nezaručujú – to posúdi
dekóder cez g. Kde je to lacné, operátory uprednostnia zmeny, ktoré O1 a O5
zachovajú (nástup do d_max od štartu, prestup do d_prestup).

Determinizmus: všetky zoznamy z cestovného poriadku sú zoradené a náhoda ide
iba cez rng, takže rovnaký seed dá rovnakých susedov.

4. fáza – OPERATORY_V2 (osoba A): operátory, ktoré vracajú iba dekódovateľných
susedov s nástupom do d_max od štartu a prestupmi do d_prestup. Spoj v časovom
okne overia rovnako ako dekóder (najblizsi_odchod, odchod najneskôr t0 + H) –
iba dotazmi na cestovný poriadok, bez Hodnotitel.ohodnot, takže rozpočet
vyhodnotení nemíňajú (rovnako ako greedy). Pôvodné OPERATORY sa nemenia.
"""

import random
from collections.abc import Callable

from mhd import geo
from mhd.gtfs import CestovnyPoriadok
from mhd.model import Kandidat, Poziadavka, Usek
from mhd.params import Parametre

MAX_USEKOV = 4
MAX_POKUSOV = 10      # nahodny_sused: počet pokusov pri None
SUSEDNE_ZASTAVKY = 2  # posun_prestupu: koľko najbližších zastávok linky sa skúša

Operator = Callable[
    [Kandidat, Poziadavka, CestovnyPoriadok, Parametre, random.Random], Kandidat | None
]


# ------------------------------------------------------------ pomocné funkcie
def splna_o2(k: Kandidat, p: Poziadavka, cp: CestovnyPoriadok) -> bool:
    """True, ak každý úsek kandidáta spĺňa O2 v deň p.datum."""
    return all(
        cp.je_zastavka(u.nastup) and u.vystup in cp.zastavky_za(u.linka, u.nastup, p.datum)
        for u in k.useky
    )


def _za(cp: CestovnyPoriadok, linka: str, zastavka: str, p: Poziadavka) -> set[str]:
    return set(cp.zastavky_za(linka, zastavka, p.datum))


def _linky_do(cp: CestovnyPoriadok, nastup: str, vystup: str, p: Poziadavka) -> list[str]:
    """Linky, ktoré v deň p.datum idú zo zastávky nastup na vystup (O2), zoradené."""
    return [
        l for l in cp.linky_na_zastavke(nastup, p.datum)
        if vystup in _za(cp, l, nastup, p)
    ]


def _nahrad(k: Kandidat, i: int, nove: list[Usek], pocet: int = 1) -> Kandidat:
    """Nový kandidát: úseky k.useky[i : i + pocet] nahradené zoznamom nove."""
    return Kandidat(k.useky[:i] + nove + k.useky[i + pocet:])


def _dist(cp: CestovnyPoriadok, a: str, b: str, par: Parametre) -> float:
    return geo.pesia_vzdialenost_m(cp.suradnice(a), cp.suradnice(b), par)


# ------------------------------------------------------------ operátory
def zmen_nastup(k, p, cp, par, rng):
    """Iná nástupná zastávka prvého úseku do d_max od štartu.

    Z novej zastávky musí ísť linka prvého úseku alebo iná linka na pôvodný
    výstup. Ak taká zastávka nie je, skúsi inú linku na náhodný výstup; pri
    viacúsekovom kandidátovi iba na výstup do d_prestup od nástupu druhého
    úseku, aby prestup ostal pešo dosiahnuteľný.

    Returns:
        Nový kandidát alebo None (iba pešo / žiadna iná zastávka s vhodnou linkou).
    """
    if not k.useky:
        return None
    u = k.useky[0]
    okolie = [z for z, _ in cp.zastavky_v_okoli(p.start, par.d_max) if z != u.nastup]

    # 1) rovnaký výstup, prednostne rovnaká linka
    moznosti = []
    for z in okolie:
        linky = _linky_do(cp, z, u.vystup, p)
        if linky:
            moznosti.append(Usek(u.linka if u.linka in linky else rng.choice(linky), z, u.vystup))
    if moznosti:
        return _nahrad(k, 0, [rng.choice(moznosti)])

    # 2) náhodný výstup (pri prestupe do d_prestup od ďalšieho nástupu)
    dalsi = k.useky[1].nastup if len(k.useky) > 1 else None
    moznosti = []
    for z in okolie:
        for l in cp.linky_na_zastavke(z, p.datum):
            za = cp.zastavky_za(l, z, p.datum)
            if dalsi is not None:
                za = [v for v in za if _dist(cp, v, dalsi, par) <= par.d_prestup]
            moznosti.extend(Usek(l, z, v) for v in za)
    if not moznosti:
        return None
    return _nahrad(k, 0, [rng.choice(moznosti)])


def zmen_vystup(k, p, cp, par, rng):
    """Iná výstupná zastávka posledného úseku na tej istej linke.

    Prednostne zastávka do d_max od cieľa (zachová O1); ak taká nie je,
    ľubovoľná iná zastávka za nástupom.

    Returns:
        Nový kandidát alebo None (iba pešo / linka nemá iné zastávky za nástupom).
    """
    if not k.useky:
        return None
    i = len(k.useky) - 1
    u = k.useky[i]
    za = [v for v in cp.zastavky_za(u.linka, u.nastup, p.datum) if v != u.vystup]
    if not za:
        return None
    blizko = [v for v in za
              if geo.pesia_vzdialenost_m(cp.suradnice(v), p.ciel, par) <= par.d_max]
    v = rng.choice(blizko or za)
    return _nahrad(k, i, [Usek(u.linka, u.nastup, v)])


def posun_prestupu(k, p, cp, par, rng):
    """Posunie prestup medzi úsekmi i a i + 1 o zastávku skôr alebo neskôr.

    Nový výstup úseku i je jedna z SUSEDNE_ZASTAVKY zastávok linky i (za
    nástupom) najbližších k pôvodnému výstupu – v praxi predošlá alebo
    nasledujúca zastávka. K nemu sa vyberie nástup úseku i + 1 do d_prestup
    (aj tá istá zastávka), z ktorého linka i + 1 stále dosiahne svoj výstup.

    Returns:
        Nový kandidát alebo None (menej ako 2 úseky / linka i + 1 sa z okolia
        nového výstupu nedá chytiť).
    """
    if len(k.useky) < 2:
        return None
    poradie = list(range(len(k.useky) - 1))
    rng.shuffle(poradie)
    for i in poradie:
        a, b = k.useky[i], k.useky[i + 1]
        za = [v for v in cp.zastavky_za(a.linka, a.nastup, p.datum) if v != a.vystup]
        za.sort(key=lambda v: (_dist(cp, v, a.vystup, par), v))
        moznosti = []
        for v in za[:SUSEDNE_ZASTAVKY]:
            for z, _ in cp.zastavky_v_okoli(cp.suradnice(v), par.d_prestup):
                if b.vystup in _za(cp, b.linka, z, p):
                    moznosti.append((v, z))
        if moznosti:
            v, z = rng.choice(moznosti)
            return _nahrad(k, i, [Usek(a.linka, a.nastup, v), Usek(b.linka, z, b.vystup)], 2)
    return None


def vymen_linku(k, p, cp, par, rng):
    """Iná linka náhodného úseku z tej istej nástupnej na tú istú výstupnú zastávku.

    Returns:
        Nový kandidát alebo None (žiadny úsek nemá inú takú linku).
    """
    poradie = list(range(len(k.useky)))
    rng.shuffle(poradie)
    for i in poradie:
        u = k.useky[i]
        ine = [l for l in _linky_do(cp, u.nastup, u.vystup, p) if l != u.linka]
        if ine:
            return _nahrad(k, i, [Usek(rng.choice(ine), u.nastup, u.vystup)])
    return None


def pridaj_prestup(k, p, cp, par, rng):
    """Rozdelí náhodný úsek v medzizastávke m na dva: linka po m, iná linka z m.

    Medzizastávka m leží za nástupom a výstup leží za m (na tej istej linke);
    druhá časť ide z m na pôvodný výstup inou linkou (prestup bez chôdze).

    Returns:
        Nový kandidát alebo None (už 4 úseky / iba pešo / žiadna iná linka).
    """
    if not k.useky or len(k.useky) >= MAX_USEKOV:
        return None
    poradie = list(range(len(k.useky)))
    rng.shuffle(poradie)
    for i in poradie:
        u = k.useky[i]
        medzi = [m for m in cp.zastavky_za(u.linka, u.nastup, p.datum)
                 if m != u.vystup and u.vystup in _za(cp, u.linka, m, p)]
        rng.shuffle(medzi)
        for m in medzi:
            ine = [l for l in _linky_do(cp, m, u.vystup, p) if l != u.linka]
            if ine:
                return _nahrad(k, i, [Usek(u.linka, u.nastup, m),
                                      Usek(rng.choice(ine), m, u.vystup)])
    return None


def odober_prestup(k, p, cp, par, rng):
    """Zlúči susedné úseky i, i + 1 do jedného, ak jedna linka spojí nástup i
    s výstupom i + 1. Prednostne sa použije linka jedného z oboch úsekov.

    Returns:
        Nový kandidát alebo None (menej ako 2 úseky / žiadna taká linka).
    """
    if len(k.useky) < 2:
        return None
    poradie = list(range(len(k.useky) - 1))
    rng.shuffle(poradie)
    for i in poradie:
        a, b = k.useky[i], k.useky[i + 1]
        linky = _linky_do(cp, a.nastup, b.vystup, p)
        if linky:
            vlastne = [l for l in linky if l in (a.linka, b.linka)]
            l = rng.choice(vlastne or linky)
            return _nahrad(k, i, [Usek(l, a.nastup, b.vystup)], 2)
    return None


OPERATORY: dict[str, Operator] = {
    "zmen_nastup": zmen_nastup,
    "zmen_vystup": zmen_vystup,
    "posun_prestupu": posun_prestupu,
    "vymen_linku": vymen_linku,
    "pridaj_prestup": pridaj_prestup,
    "odober_prestup": odober_prestup,
}


# ------------------------------------------------------------ vzorkovanie
def nahodny_sused(
    k: Kandidat,
    p: Poziadavka,
    cp: CestovnyPoriadok,
    par: Parametre,
    rng: random.Random,
    operatory: dict[str, Operator] | None = None,
) -> Kandidat | None:
    """Sused z náhodného operátora; pri None skúsi ďalší (najviac MAX_POKUSOV).

    Args:
        operatory: sada operátorov; predvolene OPERATORY (v1), pre 4. fázu
            OPERATORY_V2.

    Returns:
        Nový kandidát alebo None, ak žiadny pokus neuspel (napr. trasa iba pešo).
    """
    operatory = OPERATORY if operatory is None else operatory
    # operátory s atribútom `pouzitelny` (v2) sa ponúknu iba kandidátovi, na ktorého
    # sa dajú použiť (napr. pridaj_prvy_usek iba trase iba pešo); v1 ho nemajú,
    # takže ich výber aj volania rng ostávajú ako v 3. fáze
    nazvy = [n for n in operatory
             if getattr(operatory[n], "pouzitelny", None) is None or operatory[n].pouzitelny(k)]
    if not nazvy:
        return None
    for _ in range(MAX_POKUSOV):
        sused = operatory[rng.choice(nazvy)](k, p, cp, par, rng)
        if sused is not None:
            return sused
    return None


def susedia(
    k: Kandidat,
    p: Poziadavka,
    cp: CestovnyPoriadok,
    par: Parametre,
    rng: random.Random,
    limit: int = 20,
    operatory: dict[str, Operator] | None = None,
) -> list[Kandidat]:
    """Vzorka najviac `limit` rôznych susedov (bez k), v poradí vzniku.

    Volá nahodny_sused najviac 2 · limit-krát; duplicitní susedia sa vynechajú.
    operatory: ako pri nahodny_sused (predvolene v1).
    """
    vysledok: list[Kandidat] = []
    videne = {tuple(k.useky)}
    for _ in range(2 * limit):
        if len(vysledok) >= limit:
            break
        s = nahodny_sused(k, p, cp, par, rng, operatory)
        if s is None:
            break  # ani 10 pokusov neuspelo – okolie je prázdne
        kluc = tuple(s.useky)
        if kluc not in videne:
            videne.add(kluc)
            vysledok.append(s)
    return vysledok


# ============================================================ 4. fáza: operátory v2
MAX_KONTROL = 40  # koľko kandidátov najviac operátor v2 overí, kým vráti None
K_CIELU = 5       # pridaj_prvy_usek: koľko výstupov najbližších k cieľu uprednostní
MAX_MOZNOSTI = 200  # nahrad_dva_prestupy: po koľkých nájdených dvojiciach liniek prestane hľadať


def casy_usekov(
    k: Kandidat, p: Poziadavka, cp: CestovnyPoriadok, par: Parametre
) -> list[tuple[int, int, int]] | None:
    """Časy úsekov presne ako v dekóderi: [(pripravený na nástup, odchod, príchod)].

    Chôdza a min_prestup sa počítajú rovnako ako v Hodnotitel.ohodnot (aj
    poradie argumentov vzdialenosti). Iba dotazy na cestovný poriadok – nemíňa
    rozpočet vyhodnotení.

    Returns:
        Zoznam pre každý úsek, alebo None, ak je kandidát nedekódovateľný
        (neznáma zastávka, linka v ten deň nespojí zastávky, spoj nie je v okne
        [čas pripravenosti, t0 + H]).
    """
    t = p.cas_odchodu
    limit = t + par.horizont
    vysledok = []
    predosla: str | None = None
    for i, u in enumerate(k.useky):
        if not cp.je_zastavka(u.nastup) or not cp.je_zastavka(u.vystup):
            return None
        if predosla is None:
            s = geo.cas_chodze_s(geo.pesia_vzdialenost_m(p.start, cp.suradnice(u.nastup), par), par)
        elif predosla == u.nastup:
            s = 0
        else:
            s = geo.cas_chodze_s(_dist(cp, predosla, u.nastup, par), par)
        t += s
        pripraveny = t + (par.min_prestup if i > 0 else 0)
        spoj = cp.najblizsi_odchod(u.linka, u.nastup, u.vystup, pripraveny, p.datum)
        if spoj is None or spoj[1] > limit:
            return None
        vysledok.append((pripraveny, spoj[1], spoj[2]))
        t = spoj[2]
        predosla = u.vystup
    return vysledok


def dekodovatelny(k: Kandidat, p: Poziadavka, cp: CestovnyPoriadok, par: Parametre) -> bool:
    """True, ak dekóder nájde spoj pre každý úsek (O2 – O4), bez vyhodnotenia."""
    return casy_usekov(k, p, cp, par) is not None


def splna_v2(k: Kandidat, p: Poziadavka, cp: CestovnyPoriadok, par: Parametre) -> bool:
    """Podmienky operátorov v2: ≤ 4 úseky, O2, nástup do d_max od štartu,
    prestupy do d_prestup a dekódovateľnosť (spoj v časovom okne)."""
    if len(k.useky) > MAX_USEKOV:
        return False
    if not k.useky:
        return True
    if not splna_o2(k, p, cp):
        return False
    if geo.pesia_vzdialenost_m(p.start, cp.suradnice(k.useky[0].nastup), par) > par.d_max:
        return False
    for a, b in zip(k.useky, k.useky[1:]):
        if a.vystup != b.nastup and _dist(cp, a.vystup, b.nastup, par) > par.d_prestup:
            return False
    return dekodovatelny(k, p, cp, par)


def _prvy_platny(moznosti, p, cp, par, rng: random.Random) -> Kandidat | None:
    """Zamieša kandidátov a vráti prvého, ktorý spĺňa splna_v2 (najviac MAX_KONTROL)."""
    rng.shuffle(moznosti)
    for k in moznosti[:MAX_KONTROL]:
        if splna_v2(k, p, cp, par):
            return k
    return None


def _dist_ciel(cp, v: str, p: Poziadavka, par: Parametre) -> float:
    return geo.pesia_vzdialenost_m(cp.suradnice(v), p.ciel, par)


def _okolie_v2(cp, bod, polomer, par) -> list[str]:
    """Zastávky do polomer [m] pešo od bodu, vzdialenosť rovnako ako v dekóderi."""
    return [z for z, _ in cp.zastavky_v_okoli(bod, polomer + 1.0)
            if geo.pesia_vzdialenost_m(bod, cp.suradnice(z), par) <= polomer]


def zmen_nastup_v2(k, p, cp, par, rng):
    """Iná nástupná zastávka prvého úseku do d_max od štartu (dekódovateľný sused).

    Najprv iná linka/zastávka na pôvodný výstup, potom iný výstup (pri
    viacúsekovom kandidátovi do d_prestup od ďalšieho nástupu).
    """
    if not k.useky:
        return None
    u = k.useky[0]
    okolie = [z for z in _okolie_v2(cp, p.start, par.d_max, par) if z != u.nastup]
    rovnaky = [_nahrad(k, 0, [Usek(l, z, u.vystup)]) for z in okolie
               for l in _linky_do(cp, z, u.vystup, p)]
    vysledok = _prvy_platny(rovnaky, p, cp, par, rng)
    if vysledok is not None:
        return vysledok
    dalsi = k.useky[1].nastup if len(k.useky) > 1 else None
    iny = []
    for z in okolie:
        for l in cp.linky_na_zastavke(z, p.datum):
            for v in cp.zastavky_za(l, z, p.datum):
                if dalsi is None or v == dalsi or _dist(cp, v, dalsi, par) <= par.d_prestup:
                    iny.append(_nahrad(k, 0, [Usek(l, z, v)]))
    return _prvy_platny(iny, p, cp, par, rng)


def zmen_vystup_v2(k, p, cp, par, rng):
    """Iný výstup posledného úseku na tej istej linke; prednostne do d_max od cieľa."""
    if not k.useky:
        return None
    i = len(k.useky) - 1
    u = k.useky[i]
    za = [v for v in cp.zastavky_za(u.linka, u.nastup, p.datum) if v != u.vystup]
    blizko = [v for v in za if _dist_ciel(cp, v, p, par) <= par.d_max]
    for vyber in (blizko, [v for v in za if v not in blizko]):
        vysledok = _prvy_platny([_nahrad(k, i, [Usek(u.linka, u.nastup, v)]) for v in vyber],
                                p, cp, par, rng)
        if vysledok is not None:
            return vysledok
    return None


def posun_prestupu_v2(k, p, cp, par, rng):
    """Posun prestupu medzi úsekmi i, i + 1 o zastávku (ako v1), iba dekódovateľne."""
    if len(k.useky) < 2:
        return None
    moznosti = []
    for i in range(len(k.useky) - 1):
        a, b = k.useky[i], k.useky[i + 1]
        za = [v for v in cp.zastavky_za(a.linka, a.nastup, p.datum) if v != a.vystup]
        za.sort(key=lambda v: (_dist(cp, v, a.vystup, par), v))
        for v in za[:SUSEDNE_ZASTAVKY]:
            for z in _okolie_v2(cp, cp.suradnice(v), par.d_prestup, par):
                if b.vystup in _za(cp, b.linka, z, p):
                    moznosti.append(_nahrad(k, i, [Usek(a.linka, a.nastup, v),
                                                   Usek(b.linka, z, b.vystup)], 2))
    return _prvy_platny(moznosti, p, cp, par, rng)


def vymen_linku_v2(k, p, cp, par, rng):
    """Iná linka niektorého úseku medzi tými istými zastávkami (dekódovateľne)."""
    moznosti = [_nahrad(k, i, [Usek(l, u.nastup, u.vystup)])
                for i, u in enumerate(k.useky)
                for l in _linky_do(cp, u.nastup, u.vystup, p) if l != u.linka]
    return _prvy_platny(moznosti, p, cp, par, rng)


def pridaj_prestup_v2(k, p, cp, par, rng):
    """Rozdelí úsek v medzizastávke m na dva (iná linka z m); iba dekódovateľne."""
    if not k.useky or len(k.useky) >= MAX_USEKOV:
        return None
    moznosti = []
    for i, u in enumerate(k.useky):
        for m in cp.zastavky_za(u.linka, u.nastup, p.datum):
            if m == u.vystup or u.vystup not in _za(cp, u.linka, m, p):
                continue
            for l in _linky_do(cp, m, u.vystup, p):
                if l != u.linka:
                    moznosti.append(_nahrad(k, i, [Usek(u.linka, u.nastup, m),
                                                   Usek(l, m, u.vystup)]))
    return _prvy_platny(moznosti, p, cp, par, rng)


def odober_prestup_v2(k, p, cp, par, rng):
    """Zlúči susedné úseky jednou linkou (ako v1); prednostne vlastná linka, dekódovateľne."""
    if len(k.useky) < 2:
        return None
    vlastne, ine = [], []
    for i in range(len(k.useky) - 1):
        a, b = k.useky[i], k.useky[i + 1]
        for l in _linky_do(cp, a.nastup, b.vystup, p):
            (vlastne if l in (a.linka, b.linka) else ine).append(
                _nahrad(k, i, [Usek(l, a.nastup, b.vystup)], 2))
    return _prvy_platny(vlastne, p, cp, par, rng) or _prvy_platny(ine, p, cp, par, rng)


def oprav_o1(k, p, cp, par, rng):
    """Posledný výstup nahradí zastávkou tej istej linky bližšie k cieľu.

    Skúša zastávky za nástupom od najbližšej k cieľu; vráti prvú dekódovateľnú,
    ktorá je bližšie k cieľu ako súčasný výstup. Cieli na O1 pri cieli – v 3.
    fáze najčastejšie porušené obmedzenie.

    Returns:
        Nový kandidát alebo None (iba pešo / žiadna bližšia dekódovateľná zastávka).
    """
    if not k.useky:
        return None
    i = len(k.useky) - 1
    u = k.useky[i]
    teraz = _dist_ciel(cp, u.vystup, p, par)
    za = sorted((v for v in cp.zastavky_za(u.linka, u.nastup, p.datum)
                 if _dist_ciel(cp, v, p, par) < teraz),
                key=lambda v: (_dist_ciel(cp, v, p, par), v))
    for v in za[:MAX_KONTROL]:
        kand = _nahrad(k, i, [Usek(u.linka, u.nastup, v)])
        if splna_v2(kand, p, cp, par):
            return kand
    return None


def pridaj_prvy_usek(k, p, cp, par, rng):
    """Trase iba pešo pridá jeden dekódovateľný úsek z okolia štartu.

    Výstup prednostne do d_max od cieľa, inak jeden z K_CIELU zastávok linky
    najbližších k cieľu. Trasa iba pešo v 3. fáze nemala žiadneho suseda.

    Returns:
        Kandidát s jedným úsekom alebo None (kandidát už má úseky / v okolí
        štartu nie je dekódovateľný spoj).
    """
    if k.useky:
        return None
    moznosti = []
    for z in _okolie_v2(cp, p.start, par.d_max, par):
        for l in cp.linky_na_zastavke(z, p.datum):
            za = sorted(cp.zastavky_za(l, z, p.datum), key=lambda v: (_dist_ciel(cp, v, p, par), v))
            blizko = [v for v in za if _dist_ciel(cp, v, p, par) <= par.d_max]
            moznosti.extend(Kandidat([Usek(l, z, v)]) for v in (blizko or za[:K_CIELU]))
    return _prvy_platny(moznosti, p, cp, par, rng)


def nahrad_dva_prestupy(k, p, cp, par, rng):
    """Tri po sebe idúce úseky (dva prestupy) nahradí dvoma úsekmi (jeden prestup).

    Úseky i, i + 1, i + 2 nahradí trasou nástup_i –(linka l1)→ m, peší prestup
    do d_prestup na m', m' –(linka l2)→ výstup_{i+2}. Ak jedna linka spojí
    nástup_i priamo s výstupom_{i+2}, skúsi aj jeden úsek. Optimum má na dlhých
    trasách väčšinou 1 prestup, riešenia z 3. fázy často 2 – 3.

    Returns:
        Nový kandidát alebo None (menej ako 3 úseky / žiadna taká dvojica liniek).
    """
    if len(k.useky) < 3:
        return None
    moznosti = []
    for i in range(len(k.useky) - 2):
        a, c = k.useky[i], k.useky[i + 2]
        moznosti.extend(_nahrad(k, i, [Usek(l, a.nastup, c.vystup)], 3)
                        for l in _linky_do(cp, a.nastup, c.vystup, p))
        # dvojice (linka, prestupná zastávka) v náhodnom poradí; po MAX_MOZNOSTI
        # nájdených možnostiach stačí (úplný výpočet trval ~3 ms na volanie)
        prechody = [(l1, m) for l1 in cp.linky_na_zastavke(a.nastup, p.datum)
                    for m in cp.zastavky_za(l1, a.nastup, p.datum) if m != c.vystup]
        rng.shuffle(prechody)
        najdene = 0
        for l1, m in prechody:
            if najdene >= MAX_MOZNOSTI:
                break
            for m2 in _okolie_v2(cp, cp.suradnice(m), par.d_prestup, par):
                for l2 in _linky_do(cp, m2, c.vystup, p):
                    if l2 != l1:
                        moznosti.append(_nahrad(k, i, [Usek(l1, a.nastup, m),
                                                       Usek(l2, m2, c.vystup)], 3))
                        najdene += 1
    return _prvy_platny(moznosti, p, cp, par, rng)


# kedy sa operátor v2 dá použiť (podľa počtu úsekov); nahodny_sused ponúkne iba tieto
_POUZITELNOST = {
    zmen_nastup_v2: lambda n: n >= 1,
    zmen_vystup_v2: lambda n: n >= 1,
    vymen_linku_v2: lambda n: n >= 1,
    oprav_o1: lambda n: n >= 1,
    posun_prestupu_v2: lambda n: n >= 2,
    odober_prestup_v2: lambda n: n >= 2,
    pridaj_prestup_v2: lambda n: 1 <= n < MAX_USEKOV,
    pridaj_prvy_usek: lambda n: n == 0,
    nahrad_dva_prestupy: lambda n: n >= 3,
}
for _op, _podmienka in _POUZITELNOST.items():
    _op.pouzitelny = (lambda podm: lambda k: podm(len(k.useky)))(_podmienka)

OPERATORY_V2: dict[str, Operator] = {
    "zmen_nastup": zmen_nastup_v2,
    "zmen_vystup": zmen_vystup_v2,
    "posun_prestupu": posun_prestupu_v2,
    "vymen_linku": vymen_linku_v2,
    "pridaj_prestup": pridaj_prestup_v2,
    "odober_prestup": odober_prestup_v2,
    "oprav_o1": oprav_o1,
    "pridaj_prvy_usek": pridaj_prvy_usek,
    "nahrad_dva_prestupy": nahrad_dva_prestupy,
}
