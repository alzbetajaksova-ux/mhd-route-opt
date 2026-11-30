"""Genetický algoritmus s reprezentáciou premenlivej dĺžky (návrh v kap. 5.6).

Implementuje osoba B.

Jedinec = Kandidat (0 – 4 úseky), fitnes = g (menšie je lepšie, inf najhoršie).

Postup:
1. Populácia: `velkost_populacie` jedincov – výsledok greedy (2 vyhodnotenia:
   greedy trasa a iba pešo) a ďalší z nahodny_kandidat. Nedekódovateľného
   jedinca nahradí novým, najviac `max_pokusov_jedinec` pokusov (ak ani
   posledný nie je dekódovateľný, ostane). Genotyp, ktorý už v populácii je,
   sa vylosuje znova (bez vyhodnotenia, najviac MAX_LOSOVANI-krát).
2. Generácia: `elita` najlepších prejde bez zmeny; zvyšok tvoria potomkovia:
   - selekcia: dvaja rodičia turnajom veľkosti `turnaj` podľa g,
   - kríženie (pravdepodobnosť `p_krizenia`) v prestupnom bode: úseky rodiča 1
     po výstup a_i, ku ktorému existuje nástup b_j rodiča 2 do d_prestup pešej
     vzdialenosti, + úseky rodiča 2 od j; bod sa vyberie náhodne zo všetkých
     takých dvojíc (i, j). Ak bod neexistuje, potomok je kópia rodiča 1,
   - oprava: potomok s viac ako 4 úsekmi sa skracuje cez odober_prestup; ak to
     nejde, potomok je kópia rodiča 1,
   - mutácia (pravdepodobnosť `p_mutacie`): nahodny_sused (operátory okolia),
   - duplicitný genotyp (už je v novej populácii) sa nahradí novým jedincom
     z nahodny_kandidat ako v bode 1.
   Potomok, ktorý je nezmenenou kópiou rodiča, prevezme jeho hodnotenie bez
   vyhodnotenia (dekóder je deterministický) – rozpočet sa míňa iba na nové
   genotypy.
3. Koniec: pri RozpocetMinuty; vráti najlepšieho zo všetkých vyhodnotených
   (drží ho Rozpocet).

Kríženie, oprava aj mutácia zachovávajú O2 (úseky sa iba skladajú, operátory
okolia O2 zaručujú) a dĺžku najviac 4 úseky. Každé vyhodnotenie ide cez
Rozpocet.ohodnot.

info (pre rozbor problémov, JSON):
    generacie                  – počet dokončených generácií,
    generacia_najlepsieho      – v ktorej generácii sa našlo najlepšie riešenie
                                 (0 = počiatočná populácia),
    krizenia_s_bodom           – kríženia, pri ktorých sa našiel prestupný bod,
    krizenia_bez_bodu          – kríženia bez bodu (potomok = kópia rodiča 1),
    opravene                   – potomkovia skrátení na ≤ 4 úseky,
    opravy_neuspesne           – potomkovia, ktorých sa skrátiť nepodarilo,
    mutacie                    – úspešné mutácie (operátor vrátil suseda),
    mutacie_bez_suseda         – mutácie, pri ktorých žiadny operátor neuspel,
    volania_operatorov         – volania operátorov okolia pri mutácii,
    none_z_operatorov          – z nich vrátilo None,
    potomkovia_vyhodnoteni     – vyhodnotení potomkovia (bez prevzatých kópií),
    potomkovia_lepsi_ako_rodicia – vyhodnotení potomkovia s g ostro menším ako
                                 oba rodičia,
    kopie_bez_vyhodnotenia     – potomkovia, ktorí prevzali hodnotenie rodiča,
    nahradene_duplicity        – duplicitní potomkovia nahradení novým jedincom,
    nedekodovatelne_nove       – nedekódovateľné pokusy pri tvorbe nových jedincov,
    imigranti                  – noví jedinci pridaní v generácii bez
                                 vyhodnotenia (poistka proti zacykleniu),
    parametre                  – použité nastavenia.
"""

import math
import operator
import random

from mhd import geo
from mhd.baselines.greedy import greedy
from mhd.baselines.random_search import MAX_USEKOV, Pamat, nahodny_kandidat
from mhd.evaluate import Hodnotitel
from mhd.gtfs import CestovnyPoriadok
from mhd.metody.zaklad import (
    CestovnyPoriadokPamat,
    HodnotitelCezRozpocet,
    Rozpocet,
    RozpocetMinuty,
    VysledokMetody,
)
from mhd.model import Hodnotenie, Kandidat, Poziadavka
from mhd.neighborhood import MAX_POKUSOV, OPERATORY, odober_prestup
from mhd.params import Parametre

PREDVOLENE = {
    "velkost_populacie": 40,
    "turnaj": 3,
    "p_krizenia": 0.8,
    "p_mutacie": 0.25,
    "elita": 2,
    "max_pokusov_jedinec": 3,
}
MAX_LOSOVANI = 10  # koľkokrát sa vylosuje nový genotyp, ak je už v populácii
INF = math.inf

Jedinec = tuple[Kandidat, Hodnotenie]


# ------------------------------------------------------------ nastavenia
def _cele_cislo(kluc: str, v, minimum: int) -> int:
    """Nastavenie ako int ≥ minimum (prijme aj numpy celé čísla, odmietne bool a float)."""
    try:
        if isinstance(v, bool):
            raise TypeError
        c = operator.index(v)
    except TypeError:
        raise ValueError(f"ga: nastavenie {kluc} musí byť celé číslo, nie {v!r}") from None
    if c < minimum:
        raise ValueError(f"ga: nastavenie {kluc} musí byť ≥ {minimum}, nie {c}")
    return c


def _pravdepodobnost(kluc: str, v) -> float:
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not 0.0 <= v <= 1.0:
        raise ValueError(f"ga: nastavenie {kluc} musí byť číslo z [0, 1], nie {v!r}")
    return float(v)


def _nastavenia(nastavenia: dict) -> dict:
    nezname = set(nastavenia) - set(PREDVOLENE)
    if nezname:
        raise TypeError(f"ga: neznáme nastavenia {sorted(nezname)}")
    n = {**PREDVOLENE, **nastavenia}
    vysledok = {
        "velkost_populacie": _cele_cislo("velkost_populacie", n["velkost_populacie"], 2),
        "turnaj": _cele_cislo("turnaj", n["turnaj"], 1),
        "p_krizenia": _pravdepodobnost("p_krizenia", n["p_krizenia"]),
        "p_mutacie": _pravdepodobnost("p_mutacie", n["p_mutacie"]),
        "elita": _cele_cislo("elita", n["elita"], 0),
        "max_pokusov_jedinec": _cele_cislo("max_pokusov_jedinec", n["max_pokusov_jedinec"], 1),
    }
    if vysledok["elita"] >= vysledok["velkost_populacie"]:
        raise ValueError("ga: elita musí byť menšia ako velkost_populacie")
    return vysledok


# ------------------------------------------------------------ hlavná funkcia
def spusti(
    hodnotitel: Hodnotitel,
    cp: CestovnyPoriadok,
    p: Poziadavka,
    par: Parametre,
    rozpocet: int = 1000,
    seed: int = 0,
    **nastavenia,
) -> VysledokMetody:
    """GA na požiadavke p s rozpočtom `rozpocet` vyhodnotení.

    Args:
        hodnotitel, cp, p, par: model a inštancia.
        rozpocet: počet vyhodnotení ohodnot (minie sa vždy celý).
        seed: seed generátora (rovnaký seed = rovnaký výsledok).
        **nastavenia: velkost_populacie (40), turnaj (3), p_krizenia (0,8),
            p_mutacie (0,25), elita (2), max_pokusov_jedinec (3).

    Returns:
        VysledokMetody s metoda = 'ga'.

    Raises:
        TypeError: neznáme nastavenie.
        ValueError: nastavenie mimo povoleného rozsahu.
    """
    nast = _nastavenia(nastavenia)
    n_pop = nast["velkost_populacie"]

    rz = Rozpocet(hodnotitel, p, rozpocet)
    rng = random.Random(seed)
    cp = CestovnyPoriadokPamat(cp)  # rovnaké odpovede, iba bez opakovaných dotazov
    pamat = Pamat(cp, p)
    info: dict = {
        "generacie": 0, "generacia_najlepsieho": 0,
        "krizenia_s_bodom": 0, "krizenia_bez_bodu": 0,
        "opravene": 0, "opravy_neuspesne": 0,
        "mutacie": 0, "mutacie_bez_suseda": 0,
        "volania_operatorov": 0, "none_z_operatorov": 0,
        "potomkovia_vyhodnoteni": 0, "potomkovia_lepsi_ako_rodicia": 0,
        "kopie_bez_vyhodnotenia": 0, "nahradene_duplicity": 0,
        "nedekodovatelne_nove": 0, "imigranti": 0,
        "parametre": nast,
    }

    def ohodnot(k: Kandidat) -> Hodnotenie:
        h = rz.ohodnot(k)
        if rz.vyhodnotenie_najlepsieho == rz.pocet:  # práve sa našlo nové najlepšie
            info["generacia_najlepsieho"] = info["generacie"]
        return h

    def novy_jedinec(videne: set) -> Jedinec:
        """Nový jedinec z nahodny_kandidat (genotyp mimo `videne`, ak sa dá)."""
        for _ in range(nast["max_pokusov_jedinec"]):
            k = _losuj_novy(cp, p, par, rng, pamat, videne)
            h = ohodnot(k)
            if h.dekodovatelny:
                break
            info["nedekodovatelne_nove"] += 1
        return k, h

    try:
        # 1. počiatočná populácia
        vg, _ = greedy(HodnotitelCezRozpocet(rz), cp, p, par)
        populacia: list[Jedinec] = [(vg.kandidat, vg.hodnotenie)]
        videne = {_genotyp(vg.kandidat)}
        while len(populacia) < n_pop:
            j = novy_jedinec(videne)
            populacia.append(j)
            videne.add(_genotyp(j[0]))

        # 2. generácie
        while True:
            pocet_na_zaciatku = rz.pocet
            nova = sorted(populacia, key=lambda j: j[1].g)[:nast["elita"]]  # stabilné
            videne = {_genotyp(k) for k, _ in nova}
            while len(nova) < n_pop:
                j = _potomok(populacia, videne, p, cp, par, rng, nast, info, ohodnot)
                if j is None:  # duplicita
                    info["nahradene_duplicity"] += 1
                    j = novy_jedinec(videne)
                nova.append(j)
                videne.add(_genotyp(j[0]))
            if rz.pocet == pocet_na_zaciatku:
                # celá generácia z kópií – pridaj jedného nového jedinca, aby
                # sa rozpočet míňal a cyklus skončil
                info["imigranti"] += 1
                najhorsi = max(range(nast["elita"], n_pop), key=lambda i: nova[i][1].g)
                videne.discard(_genotyp(nova[najhorsi][0]))
                nova[najhorsi] = novy_jedinec(videne)
            populacia = nova
            info["generacie"] += 1
    except RozpocetMinuty:
        pass
    return rz.vysledok("ga", info)


# ------------------------------------------------------------ operátory GA
def _genotyp(k: Kandidat) -> tuple:
    return tuple(k.useky)


def _losuj_novy(cp, p, par, rng, pamat, videne: set) -> Kandidat:
    """nahodny_kandidat s genotypom mimo `videne` (najviac MAX_LOSOVANI pokusov)."""
    for _ in range(MAX_LOSOVANI):
        k = nahodny_kandidat(cp, p, par, rng, pamat)
        if _genotyp(k) not in videne:
            break
    return k


def turnaj(populacia: list[Jedinec], velkost: int, rng: random.Random) -> Jedinec:
    """Najlepší (najmenšie g) z `velkost` náhodne vybraných jedincov (s opakovaním).

    Pri rovnakom g vyhrá skôr vybraný.
    """
    vyber = [populacia[rng.randrange(len(populacia))] for _ in range(velkost)]
    return min(vyber, key=lambda j: j[1].g)


def prestupne_body(r1: Kandidat, r2: Kandidat, cp, par: Parametre) -> list[tuple[int, int]]:
    """Dvojice (i, j): výstup úseku i rodiča 1 je do d_prestup od nástupu úseku j rodiča 2."""
    return [
        (i, j)
        for i, a in enumerate(r1.useky)
        for j, b in enumerate(r2.useky)
        if geo.pesia_vzdialenost_m(cp.suradnice(a.vystup), cp.suradnice(b.nastup), par)
        <= par.d_prestup
    ]


def krizenie(r1: Kandidat, r2: Kandidat, cp, par: Parametre,
             rng: random.Random) -> Kandidat | None:
    """Kríženie v prestupnom bode: r1.useky[:i + 1] + r2.useky[j:].

    Bod (i, j) sa vyberie náhodne z prestupne_body. Potomok môže mať viac ako
    4 úseky (opraví ho oprav).

    Returns:
        Potomok alebo None, ak prestupný bod neexistuje.
    """
    body = prestupne_body(r1, r2, cp, par)
    if not body:
        return None
    i, j = body[rng.randrange(len(body))]
    return Kandidat(r1.useky[:i + 1] + r2.useky[j:])


def oprav(k: Kandidat, p: Poziadavka, cp, par: Parametre,
          rng: random.Random) -> Kandidat | None:
    """Skracuje kandidáta cez odober_prestup, kým nemá najviac 4 úseky.

    Returns:
        Kandidát s ≤ 4 úsekmi (k, ak už je dosť krátky) alebo None, ak sa
        skrátiť nedá.
    """
    while len(k.useky) > MAX_USEKOV:
        k = odober_prestup(k, p, cp, par, rng)
        if k is None:
            return None
    return k


def _mutuj(k: Kandidat, p, cp, par, rng, info) -> Kandidat | None:
    """Ako neighborhood.nahodny_sused (rovnaké volania rng), navyše počíta volania a None."""
    nazvy = list(OPERATORY)
    for _ in range(MAX_POKUSOV):
        sused = OPERATORY[rng.choice(nazvy)](k, p, cp, par, rng)
        info["volania_operatorov"] += 1
        if sused is not None:
            return sused
        info["none_z_operatorov"] += 1
    return None


def _potomok(populacia, videne, p, cp, par, rng, nast, info, ohodnot) -> Jedinec | None:
    """Jeden potomok (selekcia, kríženie, oprava, mutácia, vyhodnotenie).

    Returns:
        (kandidát, hodnotenie) alebo None, ak je genotyp potomka už vo `videne`.
    """
    k1, h1 = turnaj(populacia, nast["turnaj"], rng)
    k2, h2 = turnaj(populacia, nast["turnaj"], rng)
    dieta = k1

    if rng.random() < nast["p_krizenia"]:
        kriz = krizenie(k1, k2, cp, par, rng)
        if kriz is None:
            info["krizenia_bez_bodu"] += 1
        else:
            info["krizenia_s_bodom"] += 1
            if len(kriz.useky) > MAX_USEKOV:
                opraveny = oprav(kriz, p, cp, par, rng)
                if opraveny is None:
                    info["opravy_neuspesne"] += 1
                else:
                    info["opravene"] += 1
                kriz = opraveny
            if kriz is not None:
                dieta = kriz

    if rng.random() < nast["p_mutacie"]:
        m = _mutuj(dieta, p, cp, par, rng, info)
        if m is None:
            info["mutacie_bez_suseda"] += 1
        else:
            info["mutacie"] += 1
            dieta = m

    gen = _genotyp(dieta)
    if gen in videne:
        return None
    # potomok zhodný s rodičom (nezmenená kópia) – hodnotenie je známe
    if gen == _genotyp(k1):
        info["kopie_bez_vyhodnotenia"] += 1
        return dieta, h1
    if gen == _genotyp(k2):
        info["kopie_bez_vyhodnotenia"] += 1
        return dieta, h2
    h = ohodnot(dieta)
    info["potomkovia_vyhodnoteni"] += 1
    if h.g < min(h1.g, h2.g):
        info["potomkovia_lepsi_ako_rodicia"] += 1
    return dieta, h
