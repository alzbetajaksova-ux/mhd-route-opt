"""Čitateľný výpis trasy (pre notebooky a ladenie).

trasa_text(h, cp) vypíše itinerár z Hodnotenie po riadkoch: čas, druh (chôdza,
čakanie, jazda), odkiaľ a kam, a na konci f, g a porušené obmedzenia.
"""

from mhd.gtfs import CestovnyPoriadok
from mhd.model import Hodnotenie


def cas_text(s: int) -> str:
    """Sekundy od polnoci ako HH:MM (po polnoci 24:xx)."""
    return f"{s // 3600:02d}:{s % 3600 // 60:02d}"


def trasa_text(h: Hodnotenie, cp: CestovnyPoriadok) -> str:
    """Itinerár po riadkoch + súhrn (f, g, prestupy, chôdza, porušenia)."""
    def nazov(z: str) -> str:
        return z if z in ("start", "ciel") else cp.nazov(z)

    riadky = []
    for c in h.itinerar:
        druh = {"chodza": "chôdza", "cakanie": "čakanie", "jazda": "jazda"}[c.typ]
        extra = f" linka {c.linka}" if c.typ == "jazda" else (
            f" {c.vzdialenost_m:.0f} m" if c.typ == "chodza" else "")
        riadky.append(f"{cas_text(c.cas_od)}–{cas_text(c.cas_do)}  {druh:7s} "
                      f"{nazov(c.od)} → {nazov(c.do)}{extra}")
    if not h.dekodovatelny:
        riadky.append(f"nedekódovateľný kandidát ({', '.join(h.porusenia)})")
    else:
        riadky.append(f"f = {h.f:.1f} min, g = {h.g:.1f}, prestupy {h.prestupy}, "
                      f"chôdza {h.chodza_m:.0f} m, "
                      f"{'prípustná' if h.pripustny else 'NEPRÍPUSTNÁ: ' + ', '.join(h.porusenia)}")
    return "\n".join(riadky)
