"""Zloží 2 – 3-stranový report odovzdávky 3 z report/report3.md.

Ako šablónu použije dokument odovzdávky 3 (titulný blok, štýly, hlavička a päta),
telo dokumentu nahradí obsahom reportu. Formát markdownu je rovnaký ako pri
scripts/zloz_dokument.py.

Spustenie (z koreňa repozitára):
    python scripts/zloz_report.py
"""

import re
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from zloz_dokument import (_PARA, _text, kapitola_xml, pridaj_obrazky,  # noqa: E402
                           precisluj)

KOREN = Path(__file__).resolve().parent.parent
SABLONA = KOREN / "Zadanie2_Odovzdavka3_Prve_vysledky.docx"
VYSTUP = KOREN / "Zadanie2_Odovzdavka3_Report.docx"
REPORT = KOREN / "report" / "report3.md"

TITUL = {
    "Moderné prístupy v optimalizácii · Zadanie 2 – odovzdávka 3":
        "Moderné prístupy v optimalizácii · Zadanie 2 – odovzdávka 3 (report)",
    "Analýza problému optimalizácie cesty mestskou hromadnou dopravou":
        "Prvé výsledky metód pre optimalizáciu cesty MHD",
}


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    md = REPORT.read_text(encoding="utf-8")
    telo, obrazky = kapitola_xml(md, REPORT.parent)

    with zipfile.ZipFile(SABLONA) as z:
        poradie = z.namelist()
        subory = {n: z.read(n) for n in poradie}
    doc = subory["word/document.xml"].decode("utf-8")

    # titulný blok = odseky pred prvým nadpisom 1. úrovne
    prvy_h1 = next(m.start() for m in _PARA.finditer(doc)
                   if '<w:pStyle w:val="1Nadpis"/>' in m.group(0))
    titul = doc[:prvy_h1]
    for stary, novy in TITUL.items():
        if stary not in _text(titul):
            raise SystemExit(f"v titulnom bloku chýba „{stary}“")
        titul = titul.replace(stary, novy, 1)
    sect = doc.rindex("<w:sectPr")
    doc = precisluj(titul + telo + doc[sect:])
    subory["word/document.xml"] = doc.encode("utf-8")

    # obrázky šablóny, na ktoré sa nový text neodkazuje, odstrániť
    rels_cesta = "word/_rels/document.xml.rels"
    rels = subory[rels_cesta].decode("utf-8")
    for m in re.finditer(r'<Relationship Id="([^"]+)"[^>]*Target="(media/[^"]+)"[^>]*/>', rels):
        if f'r:embed="{m.group(1)}"' not in doc:
            rels = rels.replace(m.group(0), "")
            subory.pop("word/" + m.group(2), None)
    subory[rels_cesta] = rels.encode("utf-8")
    pridaj_obrazky(subory, obrazky)
    poradie = [n for n in poradie if n in subory]

    with zipfile.ZipFile(VYSTUP, "w", zipfile.ZIP_DEFLATED) as z:
        for n in poradie + [n for n in subory if n not in poradie]:
            z.writestr(n, subory[n])
    print(f"Uložené: {VYSTUP}")


if __name__ == "__main__":
    main()
