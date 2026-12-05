#!/usr/bin/env python3
"""Genera dia-01/practica.pdf (AcroForm vacío) y dia-01/soluciones.json.

La hoja del alumno no lleva soluciones. Cada campo de texto tiene el id
que soluciones.json usa como clave.
"""

from __future__ import annotations

import json
from pathlib import Path

from reportlab.lib.colors import HexColor, white
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

ROOT = Path(__file__).resolve().parents[1]
PDF_PATH = ROOT / "dia-01" / "practica.pdf"
JSON_PATH = ROOT / "dia-01" / "soluciones.json"

SANS = "/usr/share/fonts/liberation-sans-fonts/LiberationSans-Regular.ttf"
SANS_BOLD = "/usr/share/fonts/liberation-sans-fonts/LiberationSans-Bold.ttf"
SERIF = "/usr/share/fonts/liberation-serif-fonts/LiberationSerif-Regular.ttf"
SERIF_BOLD = "/usr/share/fonts/liberation-serif-fonts/LiberationSerif-Bold.ttf"

PAPER = HexColor("#f3ead6")
INK = HexColor("#2a2118")
SAGE = HexColor("#3d5a4c")
SAGE_DEEP = HexColor("#2c4338")
TERRACOTTA = HexColor("#b85c38")
RULE = HexColor("#c9b89a")

ML = 40
MR = 40
PAGE_W, PAGE_H = A4
CONTENT_W = PAGE_W - ML - MR

VOWELS = "aeıioöuüâîû"
HIGH = {
    "a": "ı",
    "ı": "ı",
    "e": "i",
    "i": "i",
    "o": "u",
    "u": "u",
    "ö": "ü",
    "ü": "ü",
}


def last_vowel(word: str) -> str:
    for ch in reversed(word):
        low = ch.lower()
        if low in "aeıioöuü":
            return low
    raise ValueError(f"sin vocal: {word}")


def infinitivo(stem: str) -> str:
    return stem + ("mak" if last_vowel(stem) in "aıou" else "mek")


def vocal_de(raiz: str, tipo: str) -> str:
    lv = last_vowel(raiz)
    if tipo in {"locativo", "ablativo", "dativo"}:
        return "e" if lv in "eiöü" else "a"
    return HIGH[lv]


def explicacion(raiz: str, tipo: str, vocal: str) -> str:
    lv = last_vowel(raiz)
    if tipo == "paradigma de -yor":
        return (
            f"La vocal no cuadra: {raiz} acaba en {lv}, "
            f"así que delante de -yor va {vocal}."
        )
    return (
        f"La vocal no cuadra: {raiz} acaba en {lv}, "
        f"así que el {tipo} lleva {vocal}."
    )


def campo(fid, enunciado, respuesta, tipo, raiz, explicacion_txt=None):
    vocal = vocal_de(raiz, tipo)
    return {
        "id": fid,
        "enunciado": enunciado,
        "respuesta": respuesta,
        "tipo": tipo,
        "raiz": raiz,
        "vocal": vocal,
        "explicacion": explicacion_txt or explicacion(raiz, tipo, vocal),
        "bloque": None,
    }


def sufijos():
    items = [
        ("loc_ev", "ev + locativo", "evde", "locativo", "ev"),
        ("loc_banyo", "banyo + locativo", "banyoda", "locativo", "banyo"),
        ("loc_mutfak", "mutfak + locativo", "mutfakta", "locativo", "mutfak"),
        ("loc_dokuz", "dokuz + locativo", "dokuzda", "locativo", "dokuz"),
        ("loc_bucuk", "buçuk + locativo", "buçukta", "locativo", "buçuk"),
        ("loc_yastik", "yastık + locativo", "yastıkta", "locativo", "yastık"),
        ("loc_otobus", "otobüs + locativo", "otobüste", "locativo", "otobüs"),
        ("loc_ofis", "ofis + locativo", "ofiste", "locativo", "ofis"),
        ("abl_ev", "ev + ablativo", "evden", "ablativo", "ev"),
        ("abl_yatak", "yatak + ablativo", "yataktan", "ablativo", "yatak"),
        ("abl_banyo", "banyo + ablativo", "banyodan", "ablativo", "banyo"),
        ("abl_kapi", "kapı + ablativo", "kapıdan", "ablativo", "kapı"),
        ("abl_dokuz", "dokuz + ablativo", "dokuzdan", "ablativo", "dokuz"),
        ("abl_otobus", "otobüs + ablativo", "otobüsten", "ablativo", "otobüs"),
        ("abl_ofis", "ofis + ablativo", "ofisten", "ablativo", "ofis"),
        (
            "abl_merdivenler",
            "merdiven + plural + ablativo",
            "merdivenlerden",
            "ablativo",
            "merdiven",
        ),
        ("dat_banyo", "banyo + dativo", "banyoya", "dativo", "banyo"),
        ("dat_mutfak", "mutfak + dativo", "mutfağa", "dativo", "mutfak"),
        ("dat_otobus", "otobüs + dativo", "otobüse", "dativo", "otobüs"),
        ("dat_sena", "Sena + dativo", "Sena'ya", "dativo", "Sena"),
        ("dat_kapi", "kapı + dativo", "kapıya", "dativo", "kapı"),
        ("dat_pencere", "pencere + dativo", "pencereye", "dativo", "pencere"),
        ("dat_ofis", "ofis + dativo", "ofise", "dativo", "ofis"),
        ("dat_goz", "göz + dativo", "göze", "dativo", "göz"),
        ("acu_kapi", "kapı + acusativo", "kapıyı", "acusativo", "kapı"),
        ("acu_pencere", "pencere + acusativo", "pencereyi", "acusativo", "pencere"),
        ("acu_isik", "ışık + acusativo", "ışığı", "acusativo", "ışık"),
        ("acu_tabak", "tabak + acusativo", "tabağı", "acusativo", "tabak"),
        ("acu_bardak", "bardak + acusativo", "bardağı", "acusativo", "bardak"),
        ("acu_mutfak", "mutfak + acusativo", "mutfağı", "acusativo", "mutfak"),
        ("acu_mont", "mont + acusativo", "montu", "acusativo", "mont"),
        ("acu_yuz", "yüz + acusativo", "yüzü", "acusativo", "yüz"),
        ("pos_anahtar", "anahtar + posesivo", "anahtarım", "posesivo", "anahtar"),
        ("pos_isik", "ışık + posesivo", "ışığım", "posesivo", "ışık"),
        ("pos_mont", "mont + posesivo", "montum", "posesivo", "mont"),
        ("pos_bucuk", "buçuk + posesivo", "buçuğum", "posesivo", "buçuk"),
        ("pos_dis", "diş + posesivo", "dişim", "posesivo", "diş"),
        ("pos_merdiven", "merdiven + posesivo", "merdivenim", "posesivo", "merdiven"),
        ("pos_goz", "göz + posesivo", "gözüm", "posesivo", "göz"),
        ("pos_yuz", "yüz + posesivo", "yüzüm", "posesivo", "yüz"),
    ]
    out = []
    for fid, enunciado, respuesta, tipo, raiz in items:
        extra = None
        if fid == "abl_merdivenler":
            extra = (
                "La vocal no cuadra: merdiven acaba en e, "
                "así que el plural lleva e y el ablativo lleva e."
            )
        item = campo(fid, enunciado, respuesta, tipo, raiz, extra)
        item["bloque"] = "sufijo"
        out.append(item)
    if len(out) != 40:
        raise SystemExit(f"se esperaban 40 sufijos, hay {len(out)}")
    return out


def paradigma():
    formas = {
        "kalk": [
            "kalkıyorum",
            "kalkıyorsun",
            "kalkıyor",
            "kalkıyoruz",
            "kalkıyorsunuz",
            "kalkıyorlar",
        ],
        "git": [
            "gidiyorum",
            "gidiyorsun",
            "gidiyor",
            "gidiyoruz",
            "gidiyorsunuz",
            "gidiyorlar",
        ],
        "iç": [
            "içiyorum",
            "içiyorsun",
            "içiyor",
            "içiyoruz",
            "içiyorsunuz",
            "içiyorlar",
        ],
        "giy": [
            "giyiyorum",
            "giyiyorsun",
            "giyiyor",
            "giyiyoruz",
            "giyiyorsunuz",
            "giyiyorlar",
        ],
    }
    personas = ["ben", "sen", "o", "biz", "siz", "onlar"]
    out = []
    for stem, words in formas.items():
        for persona, word in zip(personas, words):
            item = campo(
                f"par_{stem}_{persona}",
                f"{infinitivo(stem)} · {persona}",
                word,
                "paradigma de -yor",
                stem,
            )
            item["bloque"] = "paradigma"
            item["verbo"] = stem
            item["persona"] = persona
            out.append(item)
    if len(out) != 24:
        raise SystemExit(f"se esperaban 24 formas, hay {len(out)}")
    return out


def transformaciones():
    # Cada frase transformada tiene que tener sentido por sí sola (AGENTS.md).
    rows = [
        (
            "tr_01",
            "«Çantam kapıda duruyor.» Cambia kapı por masa.",
            "Çantam masada duruyor.",
            "locativo",
            "masa",
            "masa acaba en a, así que el locativo lleva a: masada.",
        ),
        (
            "tr_02",
            "«Elbiselerim sandalyede duruyor.» Cambia sandalye por yatak.",
            "Elbiselerim yatakta duruyor.",
            "locativo",
            "yatak",
            "yatak acaba en a, así que el locativo lleva a; y tras k sorda la d pasa a t: yatakta.",
        ),
        (
            "tr_03",
            "«Saat dokuzda evden çıkıyorum.» Cambia dokuz por sekiz.",
            "Saat sekizde evden çıkıyorum.",
            "locativo",
            "sekiz",
            "sekiz acaba en i, así que el locativo lleva e: sekizde.",
        ),
        (
            "tr_04",
            "«Sonra banyoya gidiyorum.» Cambia banyo por mutfak.",
            "Sonra mutfağa gidiyorum.",
            "dativo",
            "mutfak",
            "mutfak acaba en a, así que el dativo lleva a; ante vocal la k se ablanda en ğ: mutfağa.",
        ),
        (
            "tr_05",
            "«Kapıya yürüyorum ve çantamı alıyorum.» Cambia kapı por masa.",
            "Masaya yürüyorum ve çantamı alıyorum.",
            "dativo",
            "masa",
            "masa acaba en vocal a: el dativo lleva a y entra la y de unión: masaya.",
        ),
        (
            "tr_06",
            "«Kapıyı kapatıyorum, sonra merdivenlerden iniyorum.» Cambia kapı por pencere.",
            "Pencereyi kapatıyorum, sonra merdivenlerden iniyorum.",
            "acusativo",
            "pencere",
            "pencere acaba en vocal e: el acusativo lleva i y entra la y de unión: pencereyi.",
        ),
        (
            "tr_07",
            "«Montumu giyiyorum, çünkü montum kalın.» Cambia mont por gömlek.",
            "Gömleğimi giyiyorum, çünkü gömleğim kalın.",
            "posesivo",
            "gömlek",
            "gömlek acaba en e, así que el posesivo lleva i; ante vocal la k se ablanda en ğ: gömleğim, gömleğimi.",
        ),
        (
            "tr_08",
            "«Saat dokuzda evden çıkıyorum.» Cambia ev por ofis.",
            "Saat dokuzda ofisten çıkıyorum.",
            "ablativo",
            "ofis",
            "ofis acaba en i, así que el ablativo lleva e; tras s sorda la d pasa a t: ofisten.",
        ),
    ]
    out = []
    for fid, enunciado, respuesta, tipo, raiz, expl in rows:
        item = campo(fid, enunciado, respuesta, tipo, raiz, "La vocal no cuadra: " + expl)
        item["bloque"] = "transformacion"
        out.append(item)
    return out


def preguntas():
    rows = [
        (
            "preg_01",
            "Rubén bugün saat kaçta kalkıyor?",
            ["Yedide", "Sekiz buçukta", "Dokuzda", "On birde"],
            "b",
        ),
        (
            "preg_02",
            "Önce nereye gidiyor?",
            ["Mutfağa", "Otobüse", "Banyoya", "Sena'ya"],
            "c",
        ),
        (
            "preg_03",
            "Mutfakta ne var?",
            ["Kahve", "Çay", "Süt", "Su"],
            "b",
        ),
        (
            "preg_04",
            "Kahvaltıda ne yiyor?",
            ["Ekmek, peynir ve zeytin", "Yumurta", "Balık", "Elma"],
            "a",
        ),
        (
            "preg_05",
            "Anahtar nerede?",
            ["Mutfakta", "Çantada", "Otobüste", "Yatakta"],
            "b",
        ),
        (
            "preg_06",
            "Saat dokuzda nereden çıkıyor?",
            ["Okuldan", "Evden", "Ofisten", "Banyodan"],
            "b",
        ),
        (
            "preg_07",
            "Nereye biniyor?",
            ["Taksiye", "Trene", "Otobüse", "Uçağa"],
            "c",
        ),
        (
            "preg_08",
            "Kime günaydın diyor?",
            ["Annesine", "Sena'ya", "Şoföre", "Komşuya"],
            "b",
        ),
    ]
    out = []
    for fid, enunciado, opciones, letra in rows:
        out.append(
            {
                "id": fid,
                "enunciado": enunciado,
                "opciones": opciones,
                "respuesta": letra,
                "tipo": "comprensión",
                "bloque": "comprension",
                "explicacion": "",
            }
        )
    return out


def cierre():
    return [
        {
            "id": "nota",
            "enunciado": "Nota de comprensión",
            "respuesta": None,
            "tipo": "nota",
            "bloque": "cierre",
            "explicacion": "",
        },
        {
            "id": "cierre",
            "enunciado": "Cómo me veo",
            "respuesta": None,
            "tipo": "cierre",
            "bloque": "cierre",
            "explicacion": "",
        },
    ]


def hoja():
    items = sufijos() + paradigma() + transformaciones() + preguntas() + cierre()
    ids = [item["id"] for item in items]
    if len(ids) != len(set(ids)):
        raise SystemExit("hay ids de campo repetidos")
    return items


def soluciones(items):
    data = {}
    for item in items:
        data[item["id"]] = {
            "respuesta": item["respuesta"],
            "tipo": item["tipo"],
            "bloque": item["bloque"],
            "enunciado": item["enunciado"],
            "explicacion": item.get("explicacion") or "",
        }
        if "raiz" in item:
            data[item["id"]]["raiz"] = item["raiz"]
            data[item["id"]]["vocal"] = item["vocal"]
        if "opciones" in item:
            data[item["id"]]["opciones"] = item["opciones"]
    return data


class Sheet:
    def __init__(self, path: Path):
        pdfmetrics.registerFont(TTFont("Sans", SANS))
        pdfmetrics.registerFont(TTFont("Sans-Bold", SANS_BOLD))
        pdfmetrics.registerFont(TTFont("Serif", SERIF))
        pdfmetrics.registerFont(TTFont("Serif-Bold", SERIF_BOLD))
        self.c = canvas.Canvas(str(path), pagesize=A4)
        self.c.setTitle("Día 1 · Práctica · Armonía vocálica")
        self.c.setAuthor("Turkish Academy")
        self.form = self.c.acroForm
        self.page = 0
        self.y = 0
        self.new_page(first=True)

    def new_page(self, first=False):
        if not first:
            self.c.showPage()
        self.page += 1
        self.c.setFillColor(PAPER)
        self.c.rect(0, 0, PAGE_W, PAGE_H, fill=1, stroke=0)
        self.c.setFillColor(SAGE)
        self.c.setFont("Sans", 8)
        self.c.drawString(ML, 22, "Turkish Academy · Día 1 · Armonía vocálica")
        self.c.drawRightString(PAGE_W - MR, 22, str(self.page))
        self.y = PAGE_H - 36

    def need(self, height):
        if self.y - height < 42:
            self.new_page()

    def wrap(self, text, font, size, width):
        words = text.split()
        lines = []
        cur = ""
        for word in words:
            trial = word if not cur else f"{cur} {word}"
            if pdfmetrics.stringWidth(trial, font, size) <= width:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        return lines or [""]

    def heading(self, kicker, title):
        self.need(78)
        self.c.setFillColor(TERRACOTTA)
        self.c.setFont("Sans-Bold", 9)
        self.c.drawString(ML, self.y, kicker)
        self.y -= 26
        self.c.setFillColor(SAGE_DEEP)
        self.c.setFont("Serif-Bold", 22)
        self.c.drawString(ML, self.y, title)
        self.y -= 18
        self.c.setStrokeColor(SAGE)
        self.c.setLineWidth(1)
        self.c.line(ML, self.y, PAGE_W - MR, self.y)
        self.y -= 16

    def block_title(self, title, how):
        lines = self.wrap(how, "Sans", 9.5, CONTENT_W)
        self.need(28 + 13 * len(lines))
        self.c.setFillColor(SAGE_DEEP)
        self.c.setFont("Serif-Bold", 14)
        self.c.drawString(ML, self.y, title)
        self.y -= 16
        self.c.setFillColor(HexColor("#5a4c3d"))
        self.c.setFont("Sans", 9.5)
        for line in lines:
            self.c.drawString(ML, self.y, line)
            self.y -= 13
        self.y -= 6

    def field(self, name, x, y, w, h, size=9):
        self.form.textfield(
            name=name,
            x=x,
            y=y,
            width=w,
            height=h,
            borderWidth=0.7,
            borderColor=SAGE,
            fillColor=white,
            textColor=INK,
            forceBorder=True,
            fontSize=size,
            fontName="Helvetica",
            maxlen=180,
        )

    def suffix_row(self, item):
        self.need(22)
        self.c.setFillColor(INK)
        self.c.setFont("Sans", 10)
        self.c.drawString(ML, self.y - 11, item["enunciado"])
        self.field(item["id"], PAGE_W - MR - 168, self.y - 15, 168, 15, size=9)
        self.y -= 20

    def paradigm(self, items):
        personas = ["ben", "sen", "o", "biz", "siz", "onlar"]
        label_w = 58
        gap = 4
        col_w = (CONTENT_W - label_w - gap) / 6
        field_w = col_w - 4
        self.need(24)
        self.c.setFillColor(SAGE)
        self.c.setFont("Sans-Bold", 8)
        for i, persona in enumerate(personas):
            x = ML + label_w + gap + i * col_w
            self.c.drawString(x, self.y - 8, persona)
        self.y -= 16
        stems = []
        for item in items:
            if item["verbo"] not in stems:
                stems.append(item["verbo"])
        by_id = {item["id"]: item for item in items}
        for stem in stems:
            self.need(24)
            self.c.setFillColor(INK)
            self.c.setFont("Sans-Bold", 9)
            self.c.drawString(ML, self.y - 11, infinitivo(stem))
            for i, persona in enumerate(personas):
                item = by_id[f"par_{stem}_{persona}"]
                x = ML + label_w + gap + i * col_w
                self.field(item["id"], x, self.y - 15, field_w, 16, size=7)
            self.y -= 22

    def transformation(self, item, n):
        lines = self.wrap(f"{n}. {item['enunciado']}", "Sans", 10, CONTENT_W)
        self.need(14 * len(lines) + 28)
        self.c.setFillColor(INK)
        self.c.setFont("Sans", 10)
        for line in lines:
            self.c.drawString(ML, self.y - 11, line)
            self.y -= 13
        self.y -= 2
        self.field(item["id"], ML, self.y - 16, CONTENT_W, 16, size=9)
        self.y -= 26

    def question(self, item, n):
        letters = "abcd"
        q_lines = self.wrap(f"{n}. {item['enunciado']}", "Sans", 10.5, CONTENT_W - 70)
        choice_lines = []
        for letter, opcion in zip(letters, item["opciones"]):
            choice_lines.extend(self.wrap(f"{letter}) {opcion}", "Sans", 10, CONTENT_W - 16))
        self.need(14 * len(q_lines) + 13 * len(choice_lines) + 8)
        self.c.setFillColor(INK)
        self.c.setFont("Sans", 10.5)
        for line in q_lines:
            self.c.drawString(ML, self.y - 12, line)
            self.y -= 14
        self.field(item["id"], PAGE_W - MR - 42, self.y + 2, 42, 16, size=11)
        self.c.setFont("Sans", 10)
        for line in choice_lines:
            self.c.setFillColor(INK)
            self.c.drawString(ML + 12, self.y - 11, line)
            self.y -= 13
        self.y -= 8

    def closing(self):
        self.need(70)
        self.c.setFillColor(INK)
        self.c.setFont("Sans", 10.5)
        self.c.drawString(ML, self.y - 12, "Nota")
        self.field("nota", ML + 48, self.y - 16, 56, 16, size=11)
        self.c.setFont("Sans", 10)
        self.c.drawString(ML + 112, self.y - 12, "/ 8")
        self.y -= 28
        self.c.setFont("Sans", 10.5)
        self.c.drawString(ML, self.y - 12, "Me veo")
        self.field("cierre", ML + 58, self.y - 16, CONTENT_W - 58, 16, size=10)
        self.y -= 24

    def save(self):
        self.c.save()


def draw(items, path: Path):
    sheet = Sheet(path)
    sheet.heading(
        "TURKISH ACADEMY  ·  DÍA 1  ·  PRÁCTICA",
        "Armonía vocálica",
    )
    sheet.c.setFillColor(SAGE)
    sheet.c.setFont("Sans", 9.5)
    sheet.c.drawString(ML, sheet.y, "0:40 a 0:55 preguntas.  0:55 a 1:25 drill.  1:25 a 1:30 cierre.")
    sheet.y -= 18

    sheet.block_title(
        "1 · Sufijo suelto",
        "Escribe la palabra entera. La vocal sale de la última vocal de la palabra, y el mismo sufijo se repite con otra vocal.",
    )
    for item in items:
        if item["bloque"] == "sufijo":
            sheet.suffix_row(item)

    sheet.y -= 8
    sheet.block_title(
        "2 · Paradigma de -yor",
        "Cuatro verbos de la historia. Escribe las seis personas. La vocal delante de -yor es ı, i, u o ü.",
    )
    sheet.paradigm([item for item in items if item["bloque"] == "paradigma"])

    sheet.y -= 8
    sheet.block_title(
        "3 · Transformación",
        "Cambia solo la palabra indicada. El resto de la frase se queda. Solo cambia la vocal del sufijo.",
    )
    n = 1
    for item in items:
        if item["bloque"] == "transformacion":
            sheet.transformation(item, n)
            n += 1

    sheet.y -= 6
    sheet.block_title(
        "4 · Comprensión",
        "Escribe la letra de la respuesta.",
    )
    n = 1
    for item in items:
        if item["bloque"] == "comprension":
            sheet.question(item, n)
            n += 1

    sheet.y -= 4
    sheet.block_title(
        "5 · Cierre",
        "Escribe la nota sobre 8 y una de estas frases: perdido, lo reconozco, lo uso con pausas, estoy a gusto.",
    )
    sheet.closing()
    sheet.save()
    return sheet.page


def marcar_apariencias(path: Path):
    from pypdf import PdfReader, PdfWriter
    from pypdf.generic import BooleanObject, NameObject

    reader = PdfReader(str(path))
    writer = PdfWriter()
    writer.append(reader)
    writer.set_need_appearances_writer(True)
    acro = writer._root_object.get("/AcroForm")
    if acro is not None:
        acro = acro.get_object()
        acro[NameObject("/NeedAppearances")] = BooleanObject(True)
    with path.open("wb") as fh:
        writer.write(fh)
    return reader


def main():
    items = hoja()
    PDF_PATH.parent.mkdir(parents=True, exist_ok=True)
    pages = draw(items, PDF_PATH)
    marcar_apariencias(PDF_PATH)
    payload = soluciones(items)
    JSON_PATH.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    from pypdf import PdfReader

    fields = PdfReader(str(PDF_PATH)).get_fields() or {}
    print(f"{PDF_PATH}")
    print(f"paginas {pages}")
    print(f"campos {len(fields)}")
    missing = [item["id"] for item in items if item["id"] not in fields]
    extra = sorted(set(fields) - {item["id"] for item in items})
    if missing or extra or len(fields) != len(items):
        raise SystemExit(f"campos no coinciden missing={missing} extra={extra}")


if __name__ == "__main__":
    main()
