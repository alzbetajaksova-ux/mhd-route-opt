"""Iteratívne vylepšovanie s náhodnými reštartmi (IV-R), návrh v kap. 5.6.

Implementuje osoba A.

Postup:
1. Štart: prvý beh začne z výsledku greedy (2 vyhodnotenia: greedy trasa a iba
   pešo), každý ďalší z nahodny_kandidat. Nedekódovateľného štartovacieho
   kandidáta (g = inf) nahradí novým, najviac max_pokusov_start pokusov;
   ak ani posledný nie je dekódovateľný, začne z neho.
2. Krok: vzorka najviac `vzorka` rôznych susedov (rovnaké vzorkovanie ako
   neighborhood.susedia – náhodný operátor, pri None ďalší). Ohodnotí ich a
   presunie sa k najlepšiemu, ak má g ≤ g aktuálneho (rovnako dobrý sa
   prijme kvôli plošinám, kde veľa kandidátov vedie na ten istý spoj).
   Ak je najlepší sused horší, ostane a vyberie novú vzorku.
3. Reštart: po `stagnacia` vyhodnoteniach bez ostrého zlepšenia najlepšieho g
   behu (aj uprostred vzorky, ak v nej zatiaľ nebolo zlepšenie – zlepšujúci
   sused sa nikdy nezahodí: vzorka sa dokončí a metóda sa k nemu presunie)
   alebo keď je okolie prázdne (napr. trasa iba pešo – žiadny operátor sa
   nedá použiť).
4. Koniec: pri RozpocetMinuty; vráti najlepšieho zo všetkých behov (drží ho
   Rozpocet).

Každé vyhodnotenie – aj greedy a štartovacie pokusy – ide cez Rozpocet.ohodnot.
Aktuálny kandidát je na konci každej vzorky najlepší vo svojom behu (presúva
sa iba k g ≤ g aktuálneho), takže „zlepšenie behu" = sused s ostro menším g
ako aktuálny aj ako doterajší susedia v tej istej vzorke.

info (pre rozbor problémov, JSON):
    restarty            – počet reštartov (bez prvého štartu z greedy); ráta sa
                          až po prvom vyhodnotení nového štartu,
    kroky               – počet presunov k susedovi = rovnake_kroky +
                          zlepsujuce_kroky + nedekodovatelne_kroky,
    rovnake_kroky       – presuny k susedovi s rovnakým (konečným) g,
    zlepsujuce_kroky    – presuny k ostro lepšiemu susedovi,
    nedekodovatelne_kroky – presuny medzi nedekódovateľnými (g = inf),
    prazdne_okolia      – behy ukončené prázdnou vzorkou susedov,
    restarty_stagnacia  – behy ukončené stagnáciou,
    volania_operatorov  – volania operátorov okolia,
    none_z_operatorov   – z nich vrátilo None,
    operatory           – {operátor: [volania, None]},
    nedekodovatelne_starty – štartovacie pokusy s g = inf,
    starty_bez_dekodovatelneho – štarty, kde ani jeden pokus nebol dekódovateľný,
    beh_najlepsieho     – v ktorom behu sa našlo najlepšie riešenie (0 = greedy),
    parametre           – použité vzorka, stagnacia, max_pokusov_start.
"""

import math
import operator
import random

from mhd.baselines.greedy import greedy
from mhd.baselines.random_search import Pamat, nahodny_kandidat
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
from mhd.neighborhood import MAX_POKUSOV, OPERATORY
from mhd.params import Parametre

PREDVOLENE = {"vzorka": 15, "stagnacia": 100, "max_pokusov_start": 20}
INF = math.inf


def _cele_cislo(kluc: str, v) -> int:
    """Nastavenie ako int ≥ 1 (prijme aj numpy celé čísla, odmietne bool a float)."""
    try:
        if isinstance(v, bool):
            raise TypeError
        c = operator.index(v)
    except TypeError:
        raise ValueError(f"ivr: nastavenie {kluc} musí byť celé číslo, nie {v!r}") from None
    if c < 1:
        raise ValueError(f"ivr: nastavenie {kluc} musí byť ≥ 1, nie {c}")
    return c


def spusti(
    hodnotitel: Hodnotitel,
    cp: CestovnyPoriadok,
    p: Poziadavka,
    par: Parametre,
    rozpocet: int = 1000,
    seed: int = 0,
    **nastavenia,
) -> VysledokMetody:
    """IV-R na požiadavke p s rozpočtom `rozpocet` vyhodnotení.

    Args:
        hodnotitel, cp, p, par: model a inštancia.
        rozpocet: počet vyhodnotení ohodnot (minie sa vždy celý).
        seed: seed generátora (rovnaký seed = rovnaký výsledok).
        **nastavenia: vzorka (15), stagnacia (100), max_pokusov_start (20).

    Returns:
        VysledokMetody s metoda = 'ivr'.

    Raises:
        TypeError: neznáme nastavenie.
        ValueError: nastavenie mimo povoleného rozsahu (všetky musia byť ≥ 1).
    """
    nezname = set(nastavenia) - set(PREDVOLENE)
    if nezname:
        raise TypeError(f"ivr: neznáme nastavenia {sorted(nezname)}")
    nast = {kluc: _cele_cislo(kluc, v) for kluc, v in {**PREDVOLENE, **nastavenia}.items()}
    vzorka, stagnacia, max_pokusov = nast["vzorka"], nast["stagnacia"], nast["max_pokusov_start"]

    rz = Rozpocet(hodnotitel, p, rozpocet)
    rng = random.Random(seed)
    cp = CestovnyPoriadokPamat(cp)  # rovnaké odpovede, iba bez opakovaných dotazov
    pamat = Pamat(cp, p)
    info: dict = {
        "restarty": 0, "kroky": 0, "rovnake_kroky": 0, "zlepsujuce_kroky": 0,
        "nedekodovatelne_kroky": 0,
        "prazdne_okolia": 0, "restarty_stagnacia": 0,
        "volania_operatorov": 0, "none_z_operatorov": 0,
        "operatory": {nazov: [0, 0] for nazov in OPERATORY},
        "nedekodovatelne_starty": 0, "starty_bez_dekodovatelneho": 0,
        "beh_najlepsieho": 0, "parametre": nast,
    }
    beh = 0

    def ohodnot(k: Kandidat) -> Hodnotenie:
        h = rz.ohodnot(k)
        if rz.vyhodnotenie_najlepsieho == rz.pocet:  # práve sa našlo nové najlepšie
            info["beh_najlepsieho"] = beh
        return h

    try:
        # 1. štart z greedy (jeho 2 vyhodnotenia idú cez Rozpocet)
        vg, _ = greedy(HodnotitelCezRozpocet(rz), cp, p, par)
        k, h = vg.kandidat, vg.hodnotenie
        while True:
            _lokalne_hladanie(k, h, p, cp, par, rng, ohodnot, info, vzorka, stagnacia)
            # 3. reštart z náhodného kandidáta
            beh += 1
            k, h = _nahodny_start(cp, p, par, rng, pamat, ohodnot, info, max_pokusov)
    except RozpocetMinuty:
        pass
    return rz.vysledok("ivr", info)


def _lokalne_hladanie(k, h, p, cp, par, rng, ohodnot, info, vzorka, stagnacia) -> None:
    """Jeden beh lokálneho hľadania od (k, h) po stagnáciu alebo prázdne okolie.

    Výsledok netreba vracať – najlepšieho drží Rozpocet. RozpocetMinuty
    prepúšťa volajúcemu.
    """
    bez_zlepsenia = 0
    while True:
        okolie = _susedia(k, p, cp, par, rng, vzorka, info)
        if not okolie:
            info["prazdne_okolia"] += 1
            return
        najlepsi, najlepsie_h = None, None
        for s in okolie:
            hs = ohodnot(s)
            g_behu = h.g if najlepsie_h is None else min(h.g, najlepsie_h.g)
            bez_zlepsenia = 0 if hs.g < g_behu else bez_zlepsenia + 1
            if najlepsie_h is None or hs.g < najlepsie_h.g:
                najlepsi, najlepsie_h = s, hs
            # reštart uprostred vzorky iba vtedy, keď v nej zatiaľ nebolo
            # zlepšenie – inak by sa lepší sused zahodil
            if bez_zlepsenia >= stagnacia and najlepsie_h.g >= h.g:
                info["restarty_stagnacia"] += 1
                return
        if najlepsie_h.g <= h.g:
            info["kroky"] += 1
            if najlepsie_h.g < h.g:
                info["zlepsujuce_kroky"] += 1
            elif h.g == INF:
                info["nedekodovatelne_kroky"] += 1
            else:
                info["rovnake_kroky"] += 1
            k, h = najlepsi, najlepsie_h


def _nahodny_start(cp, p, par, rng, pamat, ohodnot, info, max_pokusov) -> tuple[Kandidat, Hodnotenie]:
    """Štart reštartu: nahodny_kandidat, nedekódovateľného nahradí (max_pokusov)."""
    for i in range(max_pokusov):
        k = nahodny_kandidat(cp, p, par, rng, pamat)
        h = ohodnot(k)
        if i == 0:
            info["restarty"] += 1  # až keď reštart naozaj začal (rozpočet nestačil skôr)
        if h.dekodovatelny:
            return k, h
        info["nedekodovatelne_starty"] += 1
    info["starty_bez_dekodovatelneho"] += 1
    return k, h


# ------------------------------------------------------------ okolie s počítadlom
def _nahodny_sused(k, p, cp, par, rng, info) -> Kandidat | None:
    """Ako neighborhood.nahodny_sused (rovnaké volania rng), navyše počíta volania a None."""
    nazvy = list(OPERATORY)
    for _ in range(MAX_POKUSOV):
        nazov = rng.choice(nazvy)
        sused = OPERATORY[nazov](k, p, cp, par, rng)
        info["volania_operatorov"] += 1
        info["operatory"][nazov][0] += 1
        if sused is not None:
            return sused
        info["none_z_operatorov"] += 1
        info["operatory"][nazov][1] += 1
    return None


def _susedia(k, p, cp, par, rng, limit, info) -> list[Kandidat]:
    """Ako neighborhood.susedia (rovnaký výsledok pre rovnaký rng), s počítadlom."""
    vysledok: list[Kandidat] = []
    videne = {tuple(k.useky)}
    for _ in range(2 * limit):
        if len(vysledok) >= limit:
            break
        s = _nahodny_sused(k, p, cp, par, rng, info)
        if s is None:
            break
        kluc = tuple(s.useky)
        if kluc not in videne:
            videne.add(kluc)
            vysledok.append(s)
    return vysledok
