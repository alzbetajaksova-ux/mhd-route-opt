"""Vygeneruje testovacie, ladiace a neriešiteľné inštancie z data/gtfs/.

4. fáza: inštancia sa prijme, iba ak presná referencia (RAPTOR,
mhd.referencia.optimum) nájde prípustnú trasu (konečné f_opt).

1. Testovacie (data/instances.json, 60 inštancií): 20 dvojíc štart–cieľ (seed 42)
   v troch časoch odchodu, rovnako ako v 2. a 3. fáze. Inštanciu bez prípustnej
   trasy nahradí nová dvojica tej istej skupiny v tom istom čase (napr.
   D04-so2200 → D07-so2200); ostatné inštancie sa nemenia, aby sa výsledky dali
   porovnať s 3. fázou.
2. Neriešiteľné (data/instances_nepripustne.json): nahradené inštancie. Testy
   overujú, že metódy na nich vrátia neprípustný výsledok a nespadnú.
3. Ladiace (data/instances_ladenie.json, 12 inštancií): 4 K, 4 S a 4 D dvojice
   z iného seedu (predvolene 4242), každá v jednom čase odchodu (časy sa
   striedajú); id má za číslom „L“, napr. K01L-ut0730. Žiadna dvojica nie je spoločná s testovacími. Na nich sa ladia
   parametre metód, aby sa metódy neprispôsobili testu.

Spustenie (z koreňa repozitára):
    python scripts/make_instances.py                 # všetky tri súbory
    python scripts/make_instances.py --seed 42 --seed-ladenie 4242
"""

import argparse
import math
import random
import sys
from collections import Counter
from pathlib import Path

from mhd import geo
from mhd.gtfs import CestovnyPoriadok
from mhd.instances import (
    CASY,
    PASMA,
    Pasmo,
    generuj_instancie,
    kod_casu,
    nahodna_dvojica,
    obsluhovane_zastavky,
    skupina,
    uloz_instancie,
)
from mhd.model import Poziadavka
from mhd.params import Parametre
from mhd.referencia import optimum

KOREN = Path(__file__).resolve().parent.parent
LADENIE_POCET = 4        # dvojíc na skupinu v ladiacej sade
MAX_NAHRAD = 200         # poistka: koľko nových dvojíc sa skúsi pri náhrade


def riesitelna(cp: CestovnyPoriadok, p: Poziadavka, par: Parametre) -> bool:
    """True, ak RAPTOR nájde prípustnú trasu (konečné f_opt)."""
    return math.isfinite(optimum(cp, p, par).f_opt)


def _bod_kluc(p: Poziadavka) -> tuple:
    return (p.start, p.ciel)


def nova_riesitelna(cp, par, zastavky, pasmo: Pasmo, cas, rng, obsadene: set,
                    cislo: int) -> Poziadavka:
    """Nová riešiteľná inštancia skupiny `pasmo` v čase `cas` s id {prefix}{cislo}-{kod}."""
    for _ in range(MAX_NAHRAD):
        start, ciel = nahodna_dvojica(cp, zastavky, par, pasmo, rng)
        p = Poziadavka(f"{pasmo.prefix}{cislo:02d}-{cas.kod}", start, ciel, cas.datum, cas.cas_s)
        if (start, ciel) not in obsadene and riesitelna(cp, p, par):
            return p
    raise RuntimeError(f"nenašla sa riešiteľná inštancia pre {pasmo.prefix} {cas.kod}")


def testovacie(cp, par, seed: int) -> tuple[list[Poziadavka], list[Poziadavka]]:
    """(60 riešiteľných testovacích inštancií, nahradené neriešiteľné)."""
    instancie = generuj_instancie(cp, par, seed=seed)
    zastavky = obsluhovane_zastavky(cp)
    rng = random.Random(seed + 1)  # náhrady: iný prúd čísel, pôvodné inštancie sa nemenia
    obsadene = {_bod_kluc(p) for p in instancie}
    pasma = {ps.prefix: ps for ps in PASMA}
    casy = {c.kod: c for c in CASY}
    cisla = Counter(skupina(p.id) for p in instancie if kod_casu(p.id) == CASY[0].kod)
    vysledok, nahradene = [], []
    for p in instancie:
        if riesitelna(cp, p, par):
            vysledok.append(p)
            continue
        sk = skupina(p.id)
        cisla[sk] += 1
        novy = nova_riesitelna(cp, par, zastavky, pasma[sk], casy[kod_casu(p.id)], rng,
                               obsadene, cisla[sk])
        obsadene.add(_bod_kluc(novy))
        print(f"  {p.id} nemá prípustnú trasu → nahradená {novy.id} "
              f"({geo.haversine_m(novy.start, novy.ciel) / 1000:.1f} km vzdušne)")
        nahradene.append(p)
        vysledok.append(novy)
    return vysledok, nahradene


def ladiace(cp, par, seed: int, test: list[Poziadavka]) -> list[Poziadavka]:
    """12 riešiteľných ladiacich inštancií (4 K, 4 S, 4 D) bez dvojíc z testovacej sady."""
    zastavky = obsluhovane_zastavky(cp)
    rng = random.Random(seed)
    obsadene = {_bod_kluc(p) for p in test}
    vysledok = []
    i = 0
    for pasmo in PASMA:
        for n in range(1, LADENIE_POCET + 1):
            cas = CASY[i % len(CASY)]
            i += 1
            p = nova_riesitelna(cp, par, zastavky, pasmo, cas, rng, obsadene, n)
            kod, cas_kod = p.id.split("-", 1)  # K01-ut0730 → K01L-ut0730 (skupina ostáva prvý znak)
            p = Poziadavka(f"{kod}L-{cas_kod}", p.start, p.ciel, p.datum, p.cas_odchodu)
            obsadene.add(_bod_kluc(p))
            vysledok.append(p)
    return vysledok


def _vypis(nazov: str, instancie: list[Poziadavka], cesta: str) -> None:
    print(f"Uložených {len(instancie)} {nazov} inštancií do {cesta}")
    print("  skupiny:", dict(Counter(skupina(p.id) for p in instancie)),
          " časy:", dict(Counter(kod_casu(p.id) for p in instancie)))


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")  # diakritika aj vo Windows konzole / pri presmerovaní
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--seed-ladenie", type=int, default=4242)
    ap.add_argument("--gtfs", default=str(KOREN / "data" / "gtfs"))
    ap.add_argument("--vystup", default=str(KOREN / "data" / "instances.json"))
    ap.add_argument("--ladenie", default=str(KOREN / "data" / "instances_ladenie.json"))
    ap.add_argument("--nepripustne", default=str(KOREN / "data" / "instances_nepripustne.json"))
    a = ap.parse_args()

    cp = CestovnyPoriadok.nacitaj(a.gtfs)
    par = Parametre()

    print("Testovacie inštancie (overenie riešiteľnosti cez RAPTOR) …")
    test, nahradene = testovacie(cp, par, a.seed)
    uloz_instancie(test, a.vystup, cp, par, seed=a.seed)
    _vypis("testovacích", test, a.vystup)
    uloz_instancie(nahradene, a.nepripustne, cp, par, seed=a.seed)
    print(f"Uložených {len(nahradene)} neriešiteľných inštancií do {a.nepripustne}")

    print("Ladiace inštancie …")
    lad = ladiace(cp, par, a.seed_ladenie, test)
    uloz_instancie(lad, a.ladenie, cp, par, seed=a.seed_ladenie)
    _vypis("ladiacich", lad, a.ladenie)
    return 0


if __name__ == "__main__":
    sys.exit(main())
