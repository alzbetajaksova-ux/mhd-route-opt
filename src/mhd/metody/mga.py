"""Memetický genetický algoritmus (mGA) – vlastný prístup 2 vo 4. fáze.

Implementuje osoba B. Pokračovanie GA z 3. fázy (ga.py ostáva ako „verzia 3“),
ktorý predčasne konvergoval: najlepšie riešenie našiel v priemere v 2,8.
generácii z 21, minul 524 vyhodnotení na nedekódovateľných nových jedincov a
iba 9 % potomkov bolo lepších ako oba rodičia.

Jedinec = Kandidat (0 – 4 úseky), fitnes = g (menšie je lepšie).

Postup:
1. Populácia: `velkost_populacie` jedincov – výsledok greedy (2 vyhodnotenia)
   a ďalší z generátora (v2: iba dekódovateľné trasy smerom k cieľu).
   Genotyp, ktorý už v populácii je, sa vylosuje znova (bez vyhodnotenia,
   najviac MAX_LOSOVANI-krát).
2. Generácia: `elita` najlepších prejde bez zmeny; zvyšok tvoria potomkovia:
   - selekcia: dvaja rodičia turnajom veľkosti `turnaj` podľa g,
   - kríženie (pravdepodobnosť `p_krizenia`) v prestupnom bode ako v GA
     (ga.krizenie); potomok s viac ako 4 úsekmi sa skráti operátorom
     odober_prestup. Pri sade v2 sa nedekódovateľný potomok kríženia
     (overené bez vyhodnotenia) zahodí a potomkom je kópia rodiča 1,
   - mutácia (pravdepodobnosť `p_mutacie`): v2 „rozbi a dostavaj“ (ponechá
     prvých j úsekov a zvyšok dostavia ako generátor v2), v1 náhodný sused,
   - lokálne vylepšenie (memetická časť): s pravdepodobnosťou `p_ls` každý
     vyhodnotený potomok, alebo pri p_ls = 'najlepsi' iba najlepší potomok
     generácie; `ls_krokov` krokov prvého zlepšenia (náhodný sused z
     operátorov, presun pri menšom g); každý krok je jedno vyhodnotenie,
   - duplicitný genotyp sa nahradí novým jedincom z generátora.
   Potomok, ktorý je nezmenenou kópiou rodiča, prevezme jeho hodnotenie bez
   vyhodnotenia (dekóder je deterministický).
3. Rozmanitosť: po `stagnacia_gen` generáciách bez zlepšenia najlepšieho g sa
   najhoršia polovica populácie nahradí novými jedincami z generátora.
4. Koniec: pri RozpocetMinuty; vráti najlepšieho zo všetkých vyhodnotených.

Každé vyhodnotenie – greedy, populácia, potomkovia, lokálne vylepšenie aj noví
jedinci – ide cez Rozpocet.ohodnot.

info (JSON):
    generacie, generacia_najlepsieho (0 = počiatočná populácia),
    povod_najlepsieho      – 'greedy', 'populacia', 'potomok', 'ls' (lokálne
                             vylepšenie) alebo 'novy' (nový jedinec za duplicitu
                             alebo pri obnove populácie),
    krizenia_s_bodom, krizenia_bez_bodu, krizenia_nedekodovatelne,
    opravene, opravy_neuspesne, mutacie, mutacie_bez_zmeny,
    ls_spustenia, ls_vyhodnotenia, ls_zlepsenia (spustenia, ktoré zlepšili potomka),
    potomkovia_vyhodnoteni, potomkovia_lepsi_ako_rodicia, kopie_bez_vyhodnotenia,
    nahradene_duplicity, obnovy_populacie, imigranti,
    volania_operatorov, none_z_operatorov, operatory – štatistika operátorov,
    parametre – použité nastavenia.
"""

import math
import random

from mhd.baselines.greedy import greedy
from mhd.evaluate import Hodnotitel
from mhd.gtfs import CestovnyPoriadok
from mhd.metody import pomocne
from mhd.metody.ga import krizenie, turnaj
from mhd.metody.zaklad import (
    CestovnyPoriadokPamat,
    HodnotitelCezRozpocet,
    Rozpocet,
    RozpocetMinuty,
    VysledokMetody,
)
from mhd.model import Hodnotenie, Kandidat, Poziadavka
from mhd.neighborhood import MAX_USEKOV, dekodovatelny
from mhd.params import Parametre

PREDVOLENE = {
    "velkost_populacie": 20,
    "turnaj": 3,
    "p_krizenia": 0.8,
    "p_mutacie": 0.25,
    "elita": 2,
    "p_ls": 0.1,
    "ls_krokov": 5,
    "stagnacia_gen": 5,
    "operatory": "v2",
}
MAX_LOSOVANI = 10  # koľkokrát sa vylosuje nový genotyp, ak je už v populácii
INF = math.inf

Jedinec = tuple[Kandidat, Hodnotenie]


def _nastavenia(nastavenia: dict) -> dict:
    nezname = set(nastavenia) - set(PREDVOLENE)
    if nezname:
        raise TypeError(f"mga: neznáme nastavenia {sorted(nezname)}")
    n = {**PREDVOLENE, **nastavenia}
    v = {
        "velkost_populacie": pomocne.cele_cislo("mga", "velkost_populacie", n["velkost_populacie"], 2),
        "turnaj": pomocne.cele_cislo("mga", "turnaj", n["turnaj"], 1),
        "p_krizenia": pomocne.pravdepodobnost("mga", "p_krizenia", n["p_krizenia"]),
        "p_mutacie": pomocne.pravdepodobnost("mga", "p_mutacie", n["p_mutacie"]),
        "elita": pomocne.cele_cislo("mga", "elita", n["elita"], 0),
        "p_ls": n["p_ls"] if n["p_ls"] == "najlepsi"
        else pomocne.pravdepodobnost("mga", "p_ls", n["p_ls"]),
        "ls_krokov": pomocne.cele_cislo("mga", "ls_krokov", n["ls_krokov"], 1),
        "stagnacia_gen": pomocne.cele_cislo("mga", "stagnacia_gen", n["stagnacia_gen"], 1),
        "operatory": pomocne.vyber("mga", "operatory", n["operatory"], pomocne.SADY),
    }
    if v["elita"] >= v["velkost_populacie"]:
        raise ValueError("mga: elita musí byť menšia ako velkost_populacie")
    return v


def _genotyp(k: Kandidat) -> tuple:
    return tuple(k.useky)


def spusti(
    hodnotitel: Hodnotitel,
    cp: CestovnyPoriadok,
    p: Poziadavka,
    par: Parametre,
    rozpocet: int = 1000,
    seed: int = 0,
    **nastavenia,
) -> VysledokMetody:
    """Memetický GA na požiadavke p s rozpočtom `rozpocet` vyhodnotení.

    Args:
        hodnotitel, cp, p, par: model a inštancia (pokutu určuje par.penalizacia).
        rozpocet: počet vyhodnotení ohodnot (minie sa vždy celý).
        seed: seed generátora (rovnaký seed = rovnaký výsledok).
        **nastavenia: velkost_populacie (20), turnaj (3), p_krizenia (0,8),
            p_mutacie (0,25), elita (2), p_ls (0,1 alebo 'najlepsi'),
            ls_krokov (5), stagnacia_gen (5), operatory ('v2' alebo 'v1' – pre
            abláciu, mení aj generátor a mutáciu).

    Returns:
        VysledokMetody s metoda = 'mga'.

    Raises:
        TypeError: neznáme nastavenie.
        ValueError: nastavenie mimo povoleného rozsahu.
    """
    nast = _nastavenia(nastavenia)
    n_pop, elita = nast["velkost_populacie"], nast["elita"]
    v2 = nast["operatory"] in ("v2", "v3")

    rz = Rozpocet(hodnotitel, p, rozpocet)
    rng = random.Random(seed)
    cp = CestovnyPoriadokPamat(cp)
    operatory = pomocne.sada_operatorov(nast["operatory"])
    odober = operatory["odober_prestup"]
    gen, pamat = pomocne.generator(nast["operatory"], cp, p, par)
    info: dict = {
        "generacie": 0, "generacia_najlepsieho": 0, "povod_najlepsieho": "greedy",
        "krizenia_s_bodom": 0, "krizenia_bez_bodu": 0, "krizenia_nedekodovatelne": 0,
        "opravene": 0, "opravy_neuspesne": 0, "mutacie": 0, "mutacie_bez_zmeny": 0,
        "ls_spustenia": 0, "ls_vyhodnotenia": 0, "ls_zlepsenia": 0,
        "potomkovia_vyhodnoteni": 0, "potomkovia_lepsi_ako_rodicia": 0,
        "kopie_bez_vyhodnotenia": 0, "nahradene_duplicity": 0,
        "obnovy_populacie": 0, "imigranti": 0,
        **pomocne.nove_statistiky(operatory),
        "parametre": nast,
    }

    def ohodnot(k: Kandidat, povod: str) -> Hodnotenie:
        h = rz.ohodnot(k)
        if rz.vyhodnotenie_najlepsieho == rz.pocet:  # práve sa našlo nové najlepšie
            info["generacia_najlepsieho"] = info["generacie"]
            info["povod_najlepsieho"] = povod
        return h

    def novy_jedinec(videne: set, povod: str) -> Jedinec:
        k = gen(par, rng)
        for _ in range(MAX_LOSOVANI - 1):
            if _genotyp(k) not in videne:
                break
            k = gen(par, rng)
        return k, ohodnot(k, povod)

    def lokalne_vylepsi(k: Kandidat, h: Hodnotenie) -> Jedinec:
        """ls_krokov krokov prvého zlepšenia (každý krok = jedno vyhodnotenie)."""
        info["ls_spustenia"] += 1
        g0 = h.g
        for _ in range(nast["ls_krokov"]):
            s = pomocne.nahodny_sused(k, p, cp, par, rng, operatory, info)
            if s is None:
                break
            hs = ohodnot(s, "ls")
            info["ls_vyhodnotenia"] += 1
            if hs.g < h.g:
                k, h = s, hs
        if h.g < g0:
            info["ls_zlepsenia"] += 1
        return k, h

    def potomok(populacia: list[Jedinec], videne: set) -> tuple[Jedinec | None, bool]:
        """(potomok, vyhodnotený); None pri duplicite."""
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
                    while kriz is not None and len(kriz.useky) > MAX_USEKOV:
                        kriz = odober(kriz, p, cp, par, rng)
                    info["opravene" if kriz is not None else "opravy_neuspesne"] += 1
                if kriz is None:
                    pass  # oprava zlyhala – potomok ostáva kópiou rodiča 1
                elif v2 and not dekodovatelny(kriz, p, cp, par):
                    info["krizenia_nedekodovatelne"] += 1
                else:
                    dieta = kriz
        if rng.random() < nast["p_mutacie"]:
            if v2:
                m = pomocne.rozbi_a_dostavaj(dieta, p, cp, par, rng, pamat)
            else:
                m = pomocne.nahodny_sused(dieta, p, cp, par, rng, operatory, info)
            if m is None or m.useky == dieta.useky:
                info["mutacie_bez_zmeny"] += 1
            else:
                info["mutacie"] += 1
                dieta = m
        gen_d = _genotyp(dieta)
        if gen_d in videne:
            return None, False
        if gen_d == _genotyp(k1):
            info["kopie_bez_vyhodnotenia"] += 1
            return (dieta, h1), False
        if gen_d == _genotyp(k2):
            info["kopie_bez_vyhodnotenia"] += 1
            return (dieta, h2), False
        h = ohodnot(dieta, "potomok")
        info["potomkovia_vyhodnoteni"] += 1
        if h.g < min(h1.g, h2.g):
            info["potomkovia_lepsi_ako_rodicia"] += 1
        return (dieta, h), True

    try:
        # 1. počiatočná populácia
        vg, _ = greedy(HodnotitelCezRozpocet(rz), cp, p, par)
        populacia: list[Jedinec] = [(vg.kandidat, vg.hodnotenie)]
        videne = {_genotyp(vg.kandidat)}
        while len(populacia) < n_pop:
            j = novy_jedinec(videne, "populacia")
            populacia.append(j)
            videne.add(_genotyp(j[0]))
        najlepsie_g, bez_zlepsenia = rz.najlepsie_g, 0

        # 2. generácie
        while True:
            pocet_na_zaciatku = rz.pocet
            nova = sorted(populacia, key=lambda j: j[1].g)[:elita]  # stabilné
            videne = {_genotyp(k) for k, _ in nova}
            vyhodnoteni: list[int] = []  # indexy vyhodnotených potomkov v `nova`
            while len(nova) < n_pop:
                j, vyhodnoteny = potomok(populacia, videne)
                if j is None:
                    info["nahradene_duplicity"] += 1
                    j = novy_jedinec(videne, "novy")
                elif vyhodnoteny and nast["p_ls"] != "najlepsi" and rng.random() < nast["p_ls"]:
                    videne.add(_genotyp(j[0]))
                    j = lokalne_vylepsi(*j)
                    vyhodnoteny = True
                if vyhodnoteny:
                    vyhodnoteni.append(len(nova))
                nova.append(j)
                videne.add(_genotyp(j[0]))
            if nast["p_ls"] == "najlepsi" and vyhodnoteni:
                i = min(vyhodnoteni, key=lambda i: nova[i][1].g)
                nova[i] = lokalne_vylepsi(*nova[i])
            if rz.pocet == pocet_na_zaciatku:
                # celá generácia z kópií – nový jedinec, aby sa rozpočet míňal
                info["imigranti"] += 1
                najhorsi = max(range(elita, n_pop), key=lambda i: nova[i][1].g)
                videne.discard(_genotyp(nova[najhorsi][0]))
                nova[najhorsi] = novy_jedinec(videne, "novy")
            populacia = nova
            info["generacie"] += 1

            # 3. obnova rozmanitosti pri stagnácii
            if rz.najlepsie_g < najlepsie_g:
                najlepsie_g, bez_zlepsenia = rz.najlepsie_g, 0
            else:
                bez_zlepsenia += 1
            if bez_zlepsenia >= nast["stagnacia_gen"]:
                info["obnovy_populacie"] += 1
                populacia.sort(key=lambda j: j[1].g)
                ponechat = max(elita, n_pop // 2)
                videne = {_genotyp(k) for k, _ in populacia[:ponechat]}
                for i in range(ponechat, n_pop):
                    j = novy_jedinec(videne, "novy")
                    populacia[i] = j
                    videne.add(_genotyp(j[0]))
                bez_zlepsenia = 0
    except RozpocetMinuty:
        pass
    return rz.vysledok("mga", info)
