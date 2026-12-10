"""Iterované lokálne hľadanie (ILS) – vlastný prístup 1 vo 4. fáze.

Implementuje osoba B. Nahrádza IV-R z 3. fázy (ivr.py ostáva ako „verzia 3“):
IV-R po stagnácii začínalo z náhodného kandidáta a v 96 % behov skončilo pri
riešení greedy. ILS namiesto toho perturbuje najlepšie doteraz nájdené riešenie,
takže hľadanie ostáva v dobrej oblasti, ale z lokálneho optima sa dostane.

Postup:
1. Štart: greedy (2 vyhodnotenia) a `starty` kandidátov generátora (v2: iba
   dekódovateľné trasy smerom k cieľu); začne z najlepšieho podľa g. Generátor
   sa používa vždy, nielen pri neprípustnom greedy: greedy často vráti
   prípustnú trasu iba pešo (napr. D01L-so2200: 149 min pri optime 62 min),
   ktorej každý sused s jedným úsekom porušuje O1 (g ≥ 450), takže z nej
   lokálne hľadanie ani perturbácia neuniknú.
2. Lokálne hľadanie: vzorka najviac `vzorka` rôznych susedov z operátorov
   (v2: OPERATORY_V2), všetci sa vyhodnotia. Presun k najlepšiemu susedovi y
   z aktuálneho x podľa kritéria `prijatie`:
   - 'lepsi': ak g(y) ≤ g(x) (rovnako dobrý kvôli plošinám),
   - 'metropolis' (simulované žíhanie): ak g(y) ≤ g(x), inak s
     pravdepodobnosťou exp(−(g(y) − g(x)) / T); teplota T klesá geometricky
     z T0 na T0 / 100 na konci rozpočtu (T = T0 · 0,01^(n / rozpočet), n =
     použité vyhodnotenia). Nedekódovateľný sused (g = inf) sa neprijme.
3. Perturbácia: po `stagnacia` vyhodnoteniach bez zlepšenia najlepšieho g
   behu (alebo pri prázdnom okolí) sa zmení najlepšie doteraz nájdené riešenie:
   - `perturbacia='dostavanie'` (predvolené, iba so sadou v2): „rozbi a
     dostavaj“ – odoberie posledných r úsekov (r náhodne z 1 … `sila`) a trasu
     dostavia ako generátor v2 (pomocne.rozbi_a_dostavaj),
   - `perturbacia='operatory'`: `sila` náhodných operátorov za sebou (bez
     vyhodnocovania medzikrokov).
   Výsledok sa vyhodnotí a lokálne hľadanie pokračuje z neho. Ak sa kandidát
   nezmenil, perturbáciou je nový kandidát z generátora.
4. Koniec: pri RozpocetMinuty; vráti najlepšieho zo všetkých vyhodnotených
   (drží ho Rozpocet).

Každé vyhodnotenie – greedy, štarty, susedia aj perturbácia – ide cez
Rozpocet.ohodnot. Operátory v2 a generátor v2 overujú spoje dotazmi na
cestovný poriadok, nie vyhodnotením, takže rozpočet nemíňajú (čas behu áno).

info (JSON):
    start                 – 'greedy' alebo 'generator' (odkiaľ začalo hľadanie),
    perturbacie           – počet perturbácií,
    kroky                 – presuny k susedovi (zlepsujuce_kroky + rovnaké + horsie_prijate),
    zlepsujuce_kroky      – presuny k ostro lepšiemu susedovi,
    horsie_prijate        – presuny k horšiemu susedovi (iba 'metropolis'),
    prazdne_okolia        – vzorky bez jediného suseda,
    povod_najlepsieho     – 'greedy', 'generator', 'lokalne' (lokálne hľadanie
                            pred prvou perturbáciou) alebo 'perturbacia' (po nej),
    perturbacia_najlepsieho – po koľkej perturbácii sa našlo najlepšie (0 = pred prvou),
    volania_operatorov, none_z_operatorov, operatory – štatistika operátorov,
    parametre             – použité nastavenia.
"""

import math
import random

from mhd.baselines.greedy import greedy
from mhd.evaluate import Hodnotitel
from mhd.gtfs import CestovnyPoriadok
from mhd.metody import pomocne
from mhd.metody.zaklad import (
    CestovnyPoriadokPamat,
    HodnotitelCezRozpocet,
    Rozpocet,
    RozpocetMinuty,
    VysledokMetody,
)
from mhd.model import Hodnotenie, Kandidat, Poziadavka
from mhd.params import Parametre

PREDVOLENE = {
    "vzorka": 15,
    "stagnacia": 30,
    "sila": 3,
    "prijatie": "lepsi",
    "T0": 10.0,
    "starty": 20,
    "perturbacia": "dostavanie",
    "operatory": "v2",
}
PRIJATIA = ("lepsi", "metropolis")
PERTURBACIE = ("dostavanie", "operatory")
KONCOVA_TEPLOTA = 0.01  # T na konci rozpočtu = T0 · 0,01
INF = math.inf


def _nastavenia(nastavenia: dict) -> dict:
    nezname = set(nastavenia) - set(PREDVOLENE)
    if nezname:
        raise TypeError(f"ils: neznáme nastavenia {sorted(nezname)}")
    n = {**PREDVOLENE, **nastavenia}
    return {
        "vzorka": pomocne.cele_cislo("ils", "vzorka", n["vzorka"], 1),
        "stagnacia": pomocne.cele_cislo("ils", "stagnacia", n["stagnacia"], 1),
        "sila": pomocne.cele_cislo("ils", "sila", n["sila"], 1),
        "prijatie": pomocne.vyber("ils", "prijatie", n["prijatie"], PRIJATIA),
        "T0": pomocne.cislo("ils", "T0", n["T0"], 0.0, ostro=True),
        "starty": pomocne.cele_cislo("ils", "starty", n["starty"], 0),
        "perturbacia": pomocne.vyber("ils", "perturbacia", n["perturbacia"], PERTURBACIE),
        "operatory": pomocne.vyber("ils", "operatory", n["operatory"], pomocne.SADY),
    }


def teplota(T0: float, pouzite: int, rozpocet: int) -> float:
    """Geometrické chladenie: T0 na začiatku, T0 · 0,01 po celom rozpočte."""
    return T0 * KONCOVA_TEPLOTA ** (pouzite / rozpocet)


def prijmi(g_x: float, g_y: float, T: float, prijatie: str, rng: random.Random) -> bool:
    """Kritérium prijatia suseda y z aktuálneho x.

    'lepsi': g(y) ≤ g(x). 'metropolis': aj horší s pravdepodobnosťou
    exp(−(g(y) − g(x)) / T); rng sa volá iba v tomto prípade. Sused s g = inf sa
    prijme iba z x s g = inf.
    """
    if g_y <= g_x:
        return True
    if prijatie == "lepsi" or g_y == INF:
        return False
    return rng.random() < math.exp(-(g_y - g_x) / T)


def spusti(
    hodnotitel: Hodnotitel,
    cp: CestovnyPoriadok,
    p: Poziadavka,
    par: Parametre,
    rozpocet: int = 1000,
    seed: int = 0,
    **nastavenia,
) -> VysledokMetody:
    """ILS na požiadavke p s rozpočtom `rozpocet` vyhodnotení.

    Args:
        hodnotitel, cp, p, par: model a inštancia (pokutu určuje par.penalizacia).
        rozpocet: počet vyhodnotení ohodnot (minie sa vždy celý).
        seed: seed generátora (rovnaký seed = rovnaký výsledok).
        **nastavenia: vzorka (15), stagnacia (30), sila (3), prijatie ('lepsi'
            alebo 'metropolis'), T0 (10,0 min), starty (20), operatory ('v2'
            alebo 'v1' – pre abláciu, mení aj generátor).

    Returns:
        VysledokMetody s metoda = 'ils'.

    Raises:
        TypeError: neznáme nastavenie.
        ValueError: nastavenie mimo povoleného rozsahu.
    """
    nast = _nastavenia(nastavenia)
    rz = Rozpocet(hodnotitel, p, rozpocet)
    rng = random.Random(seed)
    cp = CestovnyPoriadokPamat(cp)  # rovnaké odpovede, iba bez opakovaných dotazov
    operatory = pomocne.sada_operatorov(nast["operatory"])
    gen, pamat = pomocne.generator(nast["operatory"], cp, p, par)
    dostavanie = nast["perturbacia"] == "dostavanie" and nast["operatory"] in ("v2", "v3")
    info: dict = {
        "start": "greedy", "perturbacie": 0, "kroky": 0, "zlepsujuce_kroky": 0,
        "horsie_prijate": 0, "prazdne_okolia": 0,
        "povod_najlepsieho": "greedy", "perturbacia_najlepsieho": 0,
        **pomocne.nove_statistiky(operatory),
        "parametre": nast,
    }
    # bez_zlepsenia: vyhodnotenia bez zlepšenia najlepšieho g aktuálneho behu
    # (od štartu alebo poslednej perturbácie) – lokálne hľadanie z perturbovaného
    # riešenia teda beží, kým samo klesá, aj keď je ešte horšie ako najlepšie
    stav = {"faza": "generator", "bez_zlepsenia": 0, "g_behu": INF}

    def ohodnot(k: Kandidat) -> Hodnotenie:
        h = rz.ohodnot(k)
        if rz.vyhodnotenie_najlepsieho == rz.pocet:  # práve sa našlo nové najlepšie
            info["povod_najlepsieho"] = stav["faza"]
            info["perturbacia_najlepsieho"] = info["perturbacie"]
        if h.g < stav["g_behu"]:
            stav["g_behu"], stav["bez_zlepsenia"] = h.g, 0
        else:
            stav["bez_zlepsenia"] += 1
        return h

    def perturbuj() -> tuple[Kandidat, Hodnotenie]:
        info["perturbacie"] += 1
        stav["faza"] = "perturbacia"
        najlepsi = rz.najlepsi
        y = najlepsi
        if dostavanie:
            y = pomocne.rozbi_a_dostavaj(najlepsi, p, cp, par, rng, pamat, nast["sila"])
        else:
            for _ in range(nast["sila"]):
                s = pomocne.nahodny_sused(y, p, cp, par, rng, operatory, info)
                if s is not None:
                    y = s
        if y.useky == najlepsi.useky:  # perturbácia nič nezmenila
            y = gen(par, rng)
        hy = ohodnot(y)
        stav["g_behu"], stav["bez_zlepsenia"] = hy.g, 0  # nový beh lokálneho hľadania
        return y, hy

    try:
        # 1. štart
        vg, _ = greedy(HodnotitelCezRozpocet(rz), cp, p, par)
        x, hx = vg.kandidat, vg.hodnotenie
        for _ in range(nast["starty"]):
            k = gen(par, rng)
            h = ohodnot(k)
            if h.g < hx.g:
                x, hx = k, h
                info["start"] = "generator"
        stav["faza"] = "lokalne"
        stav["g_behu"], stav["bez_zlepsenia"] = hx.g, 0

        # 2. – 3. lokálne hľadanie s perturbáciami
        while True:
            okolie = pomocne.susedia(x, p, cp, par, rng, nast["vzorka"], operatory, info)
            if not okolie:
                info["prazdne_okolia"] += 1
                x, hx = perturbuj()
                continue
            y, hy = None, None
            for s in okolie:
                hs = ohodnot(s)
                if hy is None or hs.g < hy.g:
                    y, hy = s, hs
            T = teplota(nast["T0"], rz.pocet, rozpocet)
            if prijmi(hx.g, hy.g, T, nast["prijatie"], rng):
                info["kroky"] += 1
                if hy.g < hx.g:
                    info["zlepsujuce_kroky"] += 1
                elif hy.g > hx.g:
                    info["horsie_prijate"] += 1
                x, hx = y, hy
            if stav["bez_zlepsenia"] >= nast["stagnacia"]:
                x, hx = perturbuj()
    except RozpocetMinuty:
        pass
    return rz.vysledok("ils", info)
