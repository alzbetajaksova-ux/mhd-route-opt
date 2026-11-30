"""Presná referencia optima – algoritmus po kolách (RAPTOR, Delling et al. 2015).

Implementuje osoba C. Pre požiadavku p nájde prípustnú trasu s najmenším f pri
rovnakých pravidlách, aké používa Hodnotitel.ohodnot:

- kolo 0: zastávky do d_max od štartu, pripravený na nástup v čase t0 + chôdza
  (bez τ),
- kolo k = 1 … K_max + 1: zo zastávok, ktorých čas pripravenosti sa zlepšil
  v predošlom kole, každou linkou (linky_na_zastavke) na každú zastávku za
  nástupom (zastavky_za); príchod určí najblizsi_odchod presne ako v dekóderi
  (odchod najneskôr t0 + H); na zastávke sa ponechá najskorší príchod v kole
  a rodič na rekonštrukciu,
- prestup: z výstupu na zastávky do d_prestup (aj tú istú) s časom
  príchod + chôdza + τ,
- cieľ: zo zastávok do d_max od cieľa + chôdza, príchod najneskôr t0 + H (O6).

Optimum = min cez k z (príchod_k − t0)/60 + α · (k − 1), porovnané s trasou iba
pešo. Optimálna trasa sa prepíše na Kandidat; Hodnotitel.ohodnot(kandidat) dá
presne f_opt, lebo dekóder volá tie isté funkcie s tými istými časmi.

Používa iba verejné metódy CestovnyPoriadok a geo, model nemení.

Predpoklad presnosti: skorší čas pripravenosti na zastávke nikdy nevedie
k neskoršiemu príchodu (FIFO). Ak by spoj linky predbiehal iný spoj tej istej
linky, dekóder nastúpi na prvý odchádzajúci a referencia by mohla vrátiť
f_opt o niečo väčšie ako skutočné minimum dekódera. Kontrola: žiadna metóda
nesmie nájsť f < f_opt (run_experiments.py to overuje).
"""

import math
import time
from dataclasses import dataclass, field

from mhd import geo
from mhd.gtfs import CestovnyPoriadok
from mhd.model import Kandidat, Poziadavka, Usek
from mhd.params import Parametre

INF = math.inf
_REZERVA_M = 1.0  # okolie z priestorového indexu o trochu väčšie; filtruje sa presnou geo


@dataclass
class Referencia:
    """Presné optimum inštancie.

    Atribúty:
        f_opt: najmenšie f prípustnej trasy [min]; inf, ak prípustná trasa neexistuje.
        kandidat: optimálna trasa v reprezentácii modelu ([] = iba pešo).
        prestupy: počet prestupov optimálnej trasy.
        cas_s: čas výpočtu [s].
        info: doplnkové údaje – f_po_kolach {počet jázd: najlepšie f},
            zlepsene_zastavky [počet zastávok s novým časom pripravenosti v kole],
            volani_najblizsi_odchod.
    """

    f_opt: float
    kandidat: Kandidat
    prestupy: int
    cas_s: float
    info: dict = field(default_factory=dict)


def _okolie(cp: CestovnyPoriadok, bod: tuple[float, float], max_m: float,
            par: Parametre, do_bodu: bool = False) -> list[tuple[str, int]]:
    """[(stop_id, čas chôdze [s])] pre zastávky do max_m pešej vzdialenosti.

    Vzdialenosť sa počíta rovnako ako v dekóderi (geo.pesia_vzdialenost_m,
    rovnaké poradie argumentov): od bodu k zastávke, pri do_bodu od zastávky k bodu.
    """
    vysledok = []
    for z, _ in cp.zastavky_v_okoli(bod, max_m + _REZERVA_M):
        s = cp.suradnice(z)
        d = geo.pesia_vzdialenost_m(s, bod, par) if do_bodu else geo.pesia_vzdialenost_m(bod, s, par)
        if d <= max_m:
            vysledok.append((z, geo.cas_chodze_s(d, par)))
    return vysledok


def optimum(cp: CestovnyPoriadok, p: Poziadavka, par: Parametre) -> Referencia:
    """Presné optimum f pre požiadavku p (RAPTOR s pravidlami dekódera).

    Args:
        cp: cestovný poriadok.
        p: požiadavka (štart, cieľ, dátum, t0).
        par: parametre modelu.

    Returns:
        Referencia s f_opt, optimálnym kandidátom, počtom prestupov a časom výpočtu.
    """
    t_start = time.perf_counter()
    t0, datum = p.cas_odchodu, p.datum
    limit = t0 + par.horizont
    alfa = par.penalizacia_prestupu
    max_jazd = par.max_prestupov + 1
    volani = 0

    # trasa iba pešo (kontroluje sa iba O6)
    d_peso = geo.pesia_vzdialenost_m(p.start, p.ciel, par)
    s_peso = geo.cas_chodze_s(d_peso, par)
    najlepsie_f = s_peso / 60 if t0 + s_peso <= limit else INF
    najlepsi: tuple[int, str] | None = None  # (kolo, posledný výstup); None = iba pešo
    f_po_kolach = {0: najlepsie_f}

    pri_cieli = dict(_okolie(cp, p.ciel, par.d_max, par, do_bodu=True))

    # kolo 0: pripravenosť na prvý nástup
    pripraveny: dict[str, tuple[int, str | None]] = {
        z: (t0 + s, None) for z, s in _okolie(cp, p.start, par.d_max, par) if t0 + s <= limit
    }
    najlepsia_pripravenost = {z: t for z, (t, _) in pripraveny.items()}
    najlepsi_prichod: dict[str, int] = {}
    # po kolách: prichody[k][v] = (príchod, linka, nástup); pripravenosti[k][z] = (čas, výstup)
    prichody: list[dict[str, tuple[int, str, str]]] = [{}]
    pripravenosti: list[dict[str, tuple[int, str | None]]] = [pripraveny]
    zlepsene = [len(pripraveny)]

    for k in range(1, max_jazd + 1):
        # jazda: zo zastávok zlepšených v kole k − 1
        prichod_k: dict[str, tuple[int, str, str]] = {}
        for z in sorted(pripravenosti[k - 1]):
            t_z = pripravenosti[k - 1][z][0]
            for linka in cp.linky_na_zastavke(z, datum):
                for v in cp.zastavky_za(linka, z, datum):
                    volani += 1
                    spoj = cp.najblizsi_odchod(linka, z, v, t_z, datum)
                    if spoj is None or spoj[1] > limit:
                        continue
                    a = spoj[2]
                    if a > limit or a >= najlepsi_prichod.get(v, INF):
                        continue
                    if v not in prichod_k or a < prichod_k[v][0]:
                        prichod_k[v] = (a, linka, z)
        for v, (a, _, _) in prichod_k.items():
            najlepsi_prichod[v] = a
        prichody.append(prichod_k)

        # cieľ
        f_k = INF
        for v in sorted(prichod_k.keys() & pri_cieli.keys()):
            t = prichod_k[v][0] + pri_cieli[v]
            if t <= limit:
                f = (t - t0) / 60 + alfa * (k - 1)
                f_k = min(f_k, f)
                if f < najlepsie_f:
                    najlepsie_f, najlepsi = f, (k, v)
        f_po_kolach[k] = f_k

        if k == max_jazd or not prichod_k:
            break
        # prestup: z výstupu na zastávky do d_prestup (aj tú istú) + τ
        pripraveny_k: dict[str, tuple[int, str]] = {}
        for v in sorted(prichod_k):
            a = prichod_k[v][0]
            for z, s in _okolie(cp, cp.suradnice(v), par.d_prestup, par):
                t = a + s + par.min_prestup
                if t > limit or t >= najlepsia_pripravenost.get(z, INF):
                    continue
                if z not in pripraveny_k or t < pripraveny_k[z][0]:
                    pripraveny_k[z] = (t, v)
        for z, (t, _) in pripraveny_k.items():
            najlepsia_pripravenost[z] = t
        pripravenosti.append(pripraveny_k)
        zlepsene.append(len(pripraveny_k))
        if not pripraveny_k:
            break

    # rekonštrukcia
    useky: list[Usek] = []
    if najlepsi is not None:
        k, v = najlepsi
        while k >= 1:
            _, linka, z = prichody[k][v]
            useky.append(Usek(linka, z, v))
            v = pripravenosti[k - 1][z][1]
            k -= 1
        useky.reverse()

    return Referencia(
        f_opt=najlepsie_f,
        kandidat=Kandidat(useky),
        prestupy=max(0, len(useky) - 1),
        cas_s=time.perf_counter() - t_start,
        info={"f_po_kolach": f_po_kolach, "zlepsene_zastavky": zlepsene,
              "volani_najblizsi_odchod": volani},
    )
