"""Zloží dokument odovzdávky 3: do Word dokumentu vloží kapitolu 6 z report/kap6.md.

Kapitola sa vloží pred kapitolu „Rozdelenie práce“ v rovnakom formáte ako zvyšok
dokumentu (štýly 1Nadpis / 2Nadpis, popisky „Tab. / Obr.“ s poľom SEQ, tabuľky
s modrou hlavičkou). Ak už dokument kapitolu 6 obsahuje, nahradí ju – po úprave
report/kap6.md stačí skript spustiť znova. Ďalej skript:

- prečísluje popisky tabuliek a obrázkov (hodnoty polí SEQ),
- zmení v titule „odovzdávka 2“ na „odovzdávka 3“,
- doplní do tabuľky „Rozdelenie práce“ prácu z 3. fázy (iba raz).

Používa iba štandardnú knižnicu (docx = ZIP s XML).

Formát report/kap6.md (zjednodušený markdown):
    # nadpis kapitoly, ## podkapitola, prázdny riadok oddeľuje odseky,
    - odrážka, 1. číslovaná položka, **tučné**, `kód`,
    Tab: popisok  (riadok pred tabuľkou | a | b |),
    ![Obr: popisok](cesta k PNG relatívne k report/).

Spustenie (z koreňa repozitára):
    python scripts/zloz_dokument.py            # nahradí kapitolu 6 v dokumente odovzdávky 3
    python scripts/zloz_dokument.py --vstup povodny.docx   # iný vstupný dokument

Dokument 2. odovzdávky (bez kapitoly 6) je v histórii gitu:
    git show 6af7767:Zadanie2_Odovzdavka2_Analyza_a_baseline.docx > povodny.docx

PDF: dokument otvoriť vo Worde a uložiť ako PDF (Súbor → Uložiť ako → PDF).
"""

import argparse
import re
import struct
import sys
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

KOREN = Path(__file__).resolve().parent.parent
VYSTUP = KOREN / "Zadanie2_Odovzdavka3_Prve_vysledky.docx"
KAPITOLA = KOREN / "report" / "kap6.md"

SIRKA_TEXTU = 8787  # šírka textu v dokumente [twip] (A4, okraje 1701 / 1418)
EMU_NA_TWIP = 635
ID_OBRAZKA = 950    # wp:docPr id pre nové obrázky (v dokumente sú 901 – 904)
NUM_ODRAZKY = 5     # numId odrážkového zoznamu v numbering.xml (ako v kap. 5.6)

PRACA_3 = {
    "A – ": "spoločné rozhranie metód a rozpočet, IV-R a jeho testy, zloženie kapitoly 6 "
            "a dokumentu",
    "B – ": "genetický algoritmus a jeho testy, skript experimentu, tabuľky a grafy, "
            "kapitoly 6.2 – 6.5",
    "C – ": "presná referencia RAPTOR a jej testy, zhodnotenie vhodnosti, problémy a plán "
            "(6.6 – 6.8), README",
}


# ------------------------------------------------------------ text a runy
def _run(text: str, b: bool = False, kod: bool = False, sz: int | None = None) -> str:
    rpr = ""
    if b:
        rpr += "<w:b/><w:bCs/>"
    if kod:
        rpr += '<w:rFonts w:ascii="Consolas" w:hAnsi="Consolas" w:cs="Consolas"/>'
        sz = (sz - 2 if sz else 20)
    if sz:
        rpr += f'<w:sz w:val="{sz}"/><w:szCs w:val="{sz}"/>'
    rpr = f"<w:rPr>{rpr}</w:rPr>" if rpr else ""
    return f'<w:r>{rpr}<w:t xml:space="preserve">{escape(text)}</w:t></w:r>'


def _runy(text: str, sz: int | None = None, b: bool = False) -> str:
    """Inline formát: **tučné** a `kód`."""
    out = []
    for cast in re.split(r"(\*\*.+?\*\*|`[^`]+`)", text):
        if not cast:
            continue
        if cast.startswith("**"):
            out.append(_runy(cast[2:-2], sz, b=True))
        elif cast.startswith("`"):
            out.append(_run(cast[1:-1], b=b, kod=True, sz=sz))
        else:
            out.append(_run(cast, b=b, sz=sz))
    return "".join(out)


# ------------------------------------------------------------ bloky
def h1(text: str) -> str:
    return ('<w:p><w:pPr><w:pStyle w:val="1Nadpis"/><w:pageBreakBefore w:val="0"/>'
            '<w:spacing w:before="200" w:after="80" w:line="240" w:lineRule="auto"/></w:pPr>'
            f'{_run(text, sz=26)}</w:p>')


def h2(text: str) -> str:
    return ('<w:p><w:pPr><w:pStyle w:val="2Nadpis"/>'
            '<w:spacing w:before="120" w:after="60" w:line="240" w:lineRule="auto"/></w:pPr>'
            f'{_run(text, sz=22)}</w:p>')


def odsek(text: str, dalsi_drz: bool = False) -> str:
    keep = "<w:keepNext/>" if dalsi_drz else ""
    return (f'<w:p><w:pPr>{keep}<w:spacing w:after="100" w:line="252" w:lineRule="auto"/>'
            f'<w:jc w:val="both"/></w:pPr>{_runy(text)}</w:p>')


def odrazka(text: str) -> str:
    return ('<w:p><w:pPr><w:pStyle w:val="Odsekzoznamu"/><w:numPr><w:ilvl w:val="0"/>'
            f'<w:numId w:val="{NUM_ODRAZKY}"/></w:numPr>'
            '<w:spacing w:after="40" w:line="252" w:lineRule="auto"/>'
            '<w:ind w:left="426" w:hanging="284"/><w:jc w:val="both"/></w:pPr>'
            f'{_runy(text)}</w:p>')


def cislovana(cislo: str, text: str) -> str:
    return ('<w:p><w:pPr><w:spacing w:after="40" w:line="252" w:lineRule="auto"/>'
            '<w:ind w:left="284" w:hanging="284"/><w:jc w:val="both"/></w:pPr>'
            f'{_run(cislo)}<w:r><w:tab/></w:r>{_runy(text)}</w:p>')


def popisok(druh: str, text: str, pred_tabulkou: bool) -> str:
    """Popisok „Tab. n …“ / „Obr. n …“ s poľom SEQ (číslo doplní precisluj)."""
    keep = "<w:keepNext/>" if pred_tabulkou else ""
    medzery = '<w:spacing w:before="100" w:after="60"/>' if pred_tabulkou else \
        '<w:spacing w:before="40" w:after="120"/>'
    r = '<w:rPr><w:sz w:val="18"/></w:rPr>'
    return (f'<w:p><w:pPr><w:pStyle w:val="Popis"/>{keep}{medzery}</w:pPr>'
            f'<w:r>{r}<w:t xml:space="preserve">{druh}. </w:t></w:r>'
            f'<w:r>{r}<w:fldChar w:fldCharType="begin"/></w:r>'
            f'<w:r>{r}<w:instrText xml:space="preserve"> SEQ {druh}. \\* ARABIC </w:instrText></w:r>'
            f'<w:r>{r}<w:fldChar w:fldCharType="separate"/></w:r>'
            f'<w:r><w:rPr><w:noProof/><w:sz w:val="18"/></w:rPr><w:t>0</w:t></w:r>'
            f'<w:r>{r}<w:fldChar w:fldCharType="end"/></w:r>'
            f'<w:r>{r}<w:t xml:space="preserve"> {escape(text)}</w:t></w:r></w:p>')


def _sirky_stlpcov(riadky: list[list[str]]) -> list[int]:
    n = len(riadky[0])
    vahy = []
    for j in range(n):
        texty = [re.sub(r"[*`]", "", r[j]) for r in riadky]
        priemer = sum(map(len, texty)) / len(texty)
        najdlhsie_slovo = max(len(w) for t in texty for w in t.split() or [""])
        # stĺpec musí pojať aj najdlhšie slovo, inak by ho Word rozdelil
        vahy.append(max(8.0, priemer, 1.7 * najdlhsie_slovo) ** 0.75)
    sirky = [int(SIRKA_TEXTU * v / sum(vahy)) for v in vahy]
    sirky[-1] += SIRKA_TEXTU - sum(sirky)
    return sirky


def tabulka(riadky: list[list[str]]) -> str:
    sirky = _sirky_stlpcov(riadky)
    okraj = 'w:val="single" w:sz="4" w:space="0" w:color="8C8C8C"'
    xml = ['<w:tbl><w:tblPr>'
           f'<w:tblW w:w="{SIRKA_TEXTU}" w:type="dxa"/><w:jc w:val="center"/><w:tblBorders>'
           + "".join(f"<w:{s} {okraj}/>" for s in
                     ("top", "left", "bottom", "right", "insideH", "insideV"))
           + '</w:tblBorders><w:tblLayout w:type="fixed"/><w:tblCellMar>'
           '<w:left w:w="85" w:type="dxa"/><w:right w:w="85" w:type="dxa"/></w:tblCellMar>'
           '<w:tblLook w:val="0420" w:firstRow="1" w:lastRow="0" w:firstColumn="0" '
           'w:lastColumn="0" w:noHBand="0" w:noVBand="1"/></w:tblPr><w:tblGrid>'
           + "".join(f'<w:gridCol w:w="{s}"/>' for s in sirky) + "</w:tblGrid>"]
    posledny = len(riadky) - 1
    for i, riadok in enumerate(riadky):
        hlavicka = i == 0
        # keepNext vo všetkých riadkoch okrem posledného: krátka tabuľka sa nerozdelí
        drz = "<w:keepNext/>" if i < posledny else ""
        trpr = "<w:cantSplit/>" + ("<w:tblHeader/>" if hlavicka else "") + '<w:jc w:val="center"/>'
        xml.append(f"<w:tr><w:trPr>{trpr}</w:trPr>")
        for s, bunka in zip(sirky, riadok):
            tien = '<w:shd w:val="clear" w:color="auto" w:fill="E7EDF5"/>' if hlavicka else ""
            xml.append(f'<w:tc><w:tcPr><w:tcW w:w="{s}" w:type="dxa"/>{tien}'
                       f'<w:vAlign w:val="center"/></w:tcPr><w:p><w:pPr>{drz}'
                       '<w:spacing w:before="30" w:after="30" w:line="240" w:lineRule="auto"/>'
                       f'</w:pPr>{_runy(bunka, sz=17, b=hlavicka)}</w:p></w:tc>')
        xml.append("</w:tr>")
    xml.append("</w:tbl>")
    # malá medzera za tabuľkou (6 pt), aby text nezačínal hneď pod jej okrajom
    xml.append('<w:p><w:pPr><w:spacing w:before="0" w:after="0" w:line="120" '
               'w:lineRule="exact"/></w:pPr></w:p>')
    return "".join(xml)


def _rozmer_png(data: bytes) -> tuple[int, int]:
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("obrázok musí byť PNG")
    return struct.unpack(">II", data[16:24])


def obrazok(rid: str, cislo: int, nazov: str, data: bytes) -> str:
    w, h = _rozmer_png(data)
    cx = SIRKA_TEXTU * EMU_NA_TWIP
    cy = int(cx * h / w)
    a = "http://schemas.openxmlformats.org/drawingml/2006/main"
    pic = "http://schemas.openxmlformats.org/drawingml/2006/picture"
    return ('<w:p><w:pPr><w:keepNext/><w:spacing w:before="120" w:after="0" w:line="240" '
            'w:lineRule="auto"/><w:jc w:val="center"/></w:pPr><w:r><w:rPr><w:noProof/></w:rPr>'
            f'<w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0">'
            f'<wp:extent cx="{cx}" cy="{cy}"/><wp:effectExtent l="0" t="0" r="0" b="0"/>'
            f'<wp:docPr id="{cislo}" name="Obrázok {cislo}"/><wp:cNvGraphicFramePr>'
            f'<a:graphicFrameLocks xmlns:a="{a}" noChangeAspect="1"/></wp:cNvGraphicFramePr>'
            f'<a:graphic xmlns:a="{a}"><a:graphicData uri="{pic}"><pic:pic xmlns:pic="{pic}">'
            f'<pic:nvPicPr><pic:cNvPr id="{cislo}" name="{escape(nazov)}"/><pic:cNvPicPr>'
            '<a:picLocks noChangeAspect="1"/></pic:cNvPicPr></pic:nvPicPr><pic:blipFill>'
            f'<a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
            f'<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>'
            '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic>'
            '</a:graphicData></a:graphic></wp:inline></w:drawing></w:r></w:p>')


# ------------------------------------------------------------ markdown → XML
def kapitola_xml(md: str, zaklad: Path) -> tuple[str, list[tuple[str, str, bytes]]]:
    """(XML kapitoly, [(rId, cieľ v media/, dáta PNG)])."""
    md = re.sub(r"<!--.*?-->", "", md, flags=re.S)
    riadky = md.splitlines()
    xml: list[str] = []
    obrazky: list[tuple[str, str, bytes]] = []
    i = 0

    def zber(i: int, prvy: str) -> tuple[str, int]:
        """Text položky / odseku vrátane pokračovacích riadkov."""
        casti = [prvy.strip()]
        while i + 1 < len(riadky) and riadky[i + 1].strip() and not re.match(
                r"\s*(- |\d+\. |#|\||Tab: |!\[)", riadky[i + 1]):
            i += 1
            casti.append(riadky[i].strip())
        return " ".join(casti), i

    while i < len(riadky):
        r = riadky[i]
        s = r.strip()
        if not s:
            pass
        elif s.startswith("## "):
            xml.append(h2(s[3:]))
        elif s.startswith("# "):
            xml.append(h1(s[2:]))
        elif s.startswith("Tab: "):
            xml.append(popisok("Tab", s[5:], pred_tabulkou=True))
        elif s.startswith("|"):
            tab = []
            while i < len(riadky) and riadky[i].strip().startswith("|"):
                bunky = [c.strip() for c in riadky[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-+:?", c) for c in bunky):
                    tab.append(bunky)
                i += 1
            xml.append(tabulka(tab))
            continue
        elif m := re.match(r"!\[Obr: (.+)\]\((.+)\)", s):
            subor = (zaklad / m.group(2)).resolve()
            data = subor.read_bytes()
            n = len(obrazky) + 1
            rid, ciel = f"rIdKap6Obr{n}", f"media/kap6_obr{n}.png"
            obrazky.append((rid, ciel, data))
            xml.append(obrazok(rid, ID_OBRAZKA + n, subor.name, data))
            xml.append(popisok("Obr", m.group(1), pred_tabulkou=False))
        elif s.startswith("- "):
            text, i = zber(i, s[2:])
            xml.append(odrazka(text))
        elif m := re.match(r"(\d+\.)\s+(.*)", s):
            text, i = zber(i, m.group(2))
            xml.append(cislovana(m.group(1), text))
        else:
            text, i = zber(i, s)
            # odsek pred tabuľkou / obrázkom / zoznamom drž s nasledujúcim
            j = i + 1
            while j < len(riadky) and not riadky[j].strip():
                j += 1
            nasl = riadky[j].strip() if j < len(riadky) else ""
            xml.append(odsek(text, dalsi_drz=text.endswith(":") or nasl.startswith(("1.",))))
        i += 1
    return "".join(xml), obrazky


# ------------------------------------------------------------ úpravy dokumentu
_PARA = re.compile(r"<w:p[ >].*?</w:p>", re.S)


def _text(xml: str) -> str:
    return "".join(re.findall(r"<w:t[^>]*>([^<]*)</w:t>", xml))


def _h1_pozicie(doc: str) -> list[tuple[int, int, str]]:
    return [(m.start(), m.end(), _text(m.group(0))) for m in _PARA.finditer(doc)
            if '<w:pStyle w:val="1Nadpis"/>' in m.group(0)]


def vloz_kapitolu(doc: str, kap_xml: str, nadpis: str) -> str:
    h1s = _h1_pozicie(doc)
    nazvy = [t for _, _, t in h1s]
    if "Rozdelenie práce" not in nazvy:
        raise SystemExit("v dokumente chýba kapitola „Rozdelenie práce“")
    koniec = h1s[nazvy.index("Rozdelenie práce")][0]
    zaciatok = h1s[nazvy.index(nadpis)][0] if nadpis in nazvy else koniec
    return doc[:zaciatok] + kap_xml + doc[koniec:]


def precisluj(doc: str) -> str:
    """Nastaví zobrazené čísla polí SEQ Tab. / Obr. podľa poradia v dokumente."""
    pocitadla = {"Tab": 0, "Obr": 0}
    vzor = re.compile(r"(<w:instrText[^>]*> SEQ (Tab|Obr)\. \\\* ARABIC </w:instrText></w:r>"
                      r".*?<w:fldChar w:fldCharType=\"separate\"/></w:r>\s*<w:r[^>]*>"
                      r"(?:<w:rPr>.*?</w:rPr>)?<w:t>)(\d+)(</w:t>)", re.S)

    def nahrad(m):
        pocitadla[m.group(2)] += 1
        return f"{m.group(1)}{pocitadla[m.group(2)]}{m.group(4)}"

    return vzor.sub(nahrad, doc)


def uprav_titul(doc: str) -> str:
    return doc.replace("Zadanie 2 – odovzdávka 2", "Zadanie 2 – odovzdávka 3", 1)


def dopln_pracu(doc: str) -> str:
    """Do tabuľky „Rozdelenie práce“ pridá ku každému členovi riadok „3. fáza: …“."""
    for prefix, praca in PRACA_3.items():
        i = doc.find(f"<w:t>{prefix}")
        if i < 0:
            i = doc.find(f'<w:t xml:space="preserve">{prefix}')
        if i < 0:
            raise SystemExit(f"v tabuľke rozdelenia práce chýba riadok „{prefix}…“")
        tr_kon = doc.find("</w:tr>", i)
        riadok = doc[doc.rfind("<w:tr ", 0, i):tr_kon]
        if "3. fáza:" in _text(riadok):
            continue
        # druhá bunka: pred prvý text „2. fáza: “, za odsek nový odsek „3. fáza: …“
        tc2 = doc.rfind("<w:tc>", 0, tr_kon)
        p_zac = doc.find("<w:p ", tc2)
        r_zac = doc.find("<w:r>", p_zac)
        p_kon = doc.find("</w:p>", p_zac) + len("</w:p>")
        novy_p = ('<w:p><w:pPr><w:spacing w:before="30" w:after="30" w:line="240" '
                  'w:lineRule="auto"/></w:pPr>' + _run("3. fáza: ", b=True, sz=17)
                  + _runy(praca, sz=17) + "</w:p>")
        doc = (doc[:r_zac] + _run("2. fáza: ", b=True, sz=17) + doc[r_zac:p_kon]
               + novy_p + doc[p_kon:])
    return doc


def pridaj_obrazky(subory: dict[str, bytes], obrazky) -> None:
    rels_cesta = "word/_rels/document.xml.rels"
    rels = subory[rels_cesta].decode("utf-8")
    rels = re.sub(r'<Relationship Id="rIdKap6Obr\d+"[^>]*/>', "", rels)
    for rid, ciel, data in obrazky:
        subory["word/" + ciel] = data
        rels = rels.replace("</Relationships>", f'<Relationship Id="{rid}" Type="http://'
                            'schemas.openxmlformats.org/officeDocument/2006/relationships/image"'
                            f' Target="{ciel}"/></Relationships>')
    subory[rels_cesta] = rels.encode("utf-8")


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--vstup", default=str(VYSTUP), help="pôvodný dokument (.docx)")
    ap.add_argument("--vystup", default=str(VYSTUP))
    ap.add_argument("--kapitola", default=str(KAPITOLA))
    a = ap.parse_args()

    kap = Path(a.kapitola)
    md = kap.read_text(encoding="utf-8")
    nadpis = next(r[2:].strip() for r in md.splitlines() if r.startswith("# "))
    kap_xml, obrazky = kapitola_xml(md, kap.parent)

    with zipfile.ZipFile(a.vstup) as z:
        poradie = z.namelist()
        subory = {n: z.read(n) for n in poradie}
    # staré obrázky kapitoly 6 (pri opakovanom spustení) zahodiť
    for n in [n for n in subory if re.fullmatch(r"word/media/kap6_obr\d+\.png", n)]:
        del subory[n]
        poradie.remove(n)

    doc = subory["word/document.xml"].decode("utf-8")
    doc = vloz_kapitolu(doc, kap_xml, nadpis)
    doc = dopln_pracu(uprav_titul(doc))
    doc = precisluj(doc)
    subory["word/document.xml"] = doc.encode("utf-8")
    pridaj_obrazky(subory, obrazky)

    docasny = Path(a.vystup).with_suffix(".tmp.docx")
    with zipfile.ZipFile(docasny, "w", zipfile.ZIP_DEFLATED) as z:
        for n in poradie + [n for n in subory if n not in poradie]:
            z.writestr(n, subory[n])
    docasny.replace(a.vystup)
    tab = len(re.findall(r"SEQ Tab\.", doc))
    obr = len(re.findall(r"SEQ Obr\.", doc))
    print(f"Uložené: {a.vystup} (kapitola „{nadpis}“, tabuliek {tab}, obrázkov {obr})")


if __name__ == "__main__":
    main()
