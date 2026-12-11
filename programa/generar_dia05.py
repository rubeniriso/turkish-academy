#!/usr/bin/env python3
"""Día 5: aoristo. Una visita a la madre, una acción por frase.

Escribe dia-05/ (historia, práctica rellenable, soluciones, meta), el léxico,
la copia de output/dia-05/ y programa/estado.json.
"""

from __future__ import annotations

import json
import re
import shutil
import sys
from pathlib import Path

import generar_practica as gp

ROOT = Path(__file__).resolve().parents[1]
DIA = ROOT / "dia-05"
OUT = ROOT / "output" / "dia-05"
LEX = ROOT / "programa" / "lexico" / "dia-05.json"

FRASES = 40
PERSONAS = ["ben", "sen", "o", "biz", "siz", "onlar"]
EXC = {"al", "bil", "bul", "dur", "gel", "gör", "kal", "ol", "öl", "san", "var", "ver", "vur"}
PARADIGMA = ["bak", "git", "gel", "getir"]
NEGATIVOS = [
    ("iç", "ben"),
    ("kal", "o"),
    ("gel", "siz"),
    ("bak", "onlar"),
    ("git", "biz"),
    ("gülümse", "sen"),
    ("al", "o"),
]

PARRAFOS = [
    "Her pazar anneme giderim. Kapıyı çalarım. Anne kapıyı açar. İçeri girerim. Ayakkabılarımı çıkarırım. Salona geçerim. Anne gülümser. Ben de gülümserim.",
    "Salonda otururuz. Anne çay getirir. Ben çay içerim. Kahve içmem. Anne bir soru sorar. Ben cevap veririm. Soru kısa. Cevap da kısa.",
    "Sonra pencereyi açarım. Temiz hava girer. Ben bahçeye bakarım. Anne de bahçeye bakar. Bahçede bir ağaç durur. Ağaç yeşil ve büyük. Bir kuş gelir. Kuş öter.",
    "Sonra sofraya geçeriz. Anne yemek koyar. Ben ekmek alırım. Anne peynir keser. Birlikte yeriz. Yemek biter. Ben tabakları toplarım. Anne «Sağ ol» der.",
    "Akşam olur. Ben kalkarım. Montumu giyerim. Anne «Kal» der. Ben kalmam. «Haftaya da gelirim» derim. Kapıyı açarım. Eve dönerim.",
]

INTRO = [
    "El día 4 sale con 45 de 47, un 9,6, y el cierre es «estoy a gusto». Cuenta como pasado. <em>-iyor</em> sube de medio a fácil. El foco pasa al aoristo, el siguiente de la secuencia. Rubén ya lo reconoce: está en medio, no en cero.",
    "La historia del mercado se le hizo complicada. Hoy es una sola visita: la casa de la madre, y cada frase es una acción que sigue a la anterior. Un plan que se repite no va en futuro. Va en aoristo: <em>Her pazar anneme giderim</em>.",
    "Si la raíz acaba en vocal, se añade solo <em>-r</em>: <em>gülümser</em>, <em>toplar</em>. Si es una sílaba y acaba en consonante, <em>-ar/-er</em>: <em>açar</em>, <em>kalkar</em>, <em>içer</em>, y <em>git-</em> ablanda la t, <em>gider</em>. Si tiene varias sílabas, vocal alta más <em>r</em>: <em>getirir</em>, <em>çıkarır</em>. <em>gel-</em>, <em>al-</em> y <em>dur-</em> son excepciones de una sílaba: <em>gelir</em>, <em>alır</em>, <em>durur</em>.",
    "La persona sigue a esa vocal: <em>giderim</em>, <em>bakarım</em>, <em>getiririm</em>. La negación no es <em>-miyor</em>. Es <em>-maz/-mez</em>, y <em>ben</em> es <em>-mam/-mem</em>: <em>içmem</em>, no <em>içmezim</em>. Ante esa m, la t se queda: <em>gitmeyiz</em>.",
]

TRAD = [
    "Cada domingo voy a casa de mi madre. Llamo a la puerta. Mi madre abre la puerta. Entro. Me quito los zapatos. Paso al salón. Mi madre sonríe. Yo también sonrío.",
    "Nos sentamos en el salón. Mi madre trae el té. Yo bebo té. No bebo café. Mi madre hace una pregunta. Yo doy la respuesta. La pregunta es corta. La respuesta también es corta.",
    "Luego abro la ventana. Entra aire limpio. Miro al jardín. Mi madre también mira al jardín. En el jardín hay un árbol. El árbol es verde y grande. Viene un pájaro. El pájaro canta.",
    "Luego pasamos a la mesa. Mi madre pone la comida. Yo cojo pan. Mi madre corta queso. Comemos juntos. La comida se acaba. Yo recojo los platos. Mi madre dice: «Gracias».",
    "Se hace de tarde. Me levanto. Me pongo el abrigo. Mi madre dice: «Quédate». Yo no me quedo. Digo: «La semana que viene también vengo». Abro la puerta. Vuelvo a casa.",
]

GLOSARIO = [
    ("açmak", "abrir"),
    ("ağaç", "árbol"),
    ("ayakkabı", "zapato"),
    ("bahçe", "jardín"),
    ("birlikte", "juntos"),
    ("büyük", "grande"),
    ("cevap", "respuesta"),
    ("çalmak", "llamar, tocar"),
    ("çıkarmak", "quitarse"),
    ("durmak", "estar, quedarse"),
    ("geçmek", "pasar"),
    ("getirmek", "traer"),
    ("girmek", "entrar"),
    ("giymek", "ponerse"),
    ("gülümsemek", "sonreír"),
    ("hafta", "semana"),
    ("her", "cada"),
    ("içeri", "adentro"),
    ("kahve", "café"),
    ("kalkmak", "levantarse"),
    ("kalmak", "quedarse"),
    ("kesmek", "cortar"),
    ("kısa", "corto"),
    ("kuş", "pájaro"),
    ("mont", "abrigo"),
    ("ötmek", "cantar"),
    ("sağ", "sano"),
    ("salon", "salón"),
    ("sofra", "mesa"),
    ("sormak", "preguntar"),
    ("soru", "pregunta"),
    ("tabak", "plato"),
    ("toplamak", "recoger"),
    ("yeşil", "verde"),
]

TRANS = [
    (
        "tr_01",
        "En «Her pazar anneme giderim.», cambia gitmek por gelmek.",
        "Her pazar anneme gelirim.",
        "gel",
        "git es una sílaba y no está en la lista de excepciones, así que lleva -er, y la t pasa a d: giderim. gel es la excepción y lleva la vocal alta i: gelirim. anneme no cambia.",
    ),
    (
        "tr_02",
        "En «Anne kapıyı açar.», cambia açmak por kapatmak.",
        "Anne kapıyı kapatır.",
        "kapat",
        "aç es una sílaba: açar. kapat tiene dos sílabas y acaba en consonante, así que lleva la vocal alta ı: kapatır. kapıyı no cambia.",
    ),
    (
        "tr_03",
        "En «Ben çay içerim.», cambia içmek por istemek.",
        "Ben çay isterim.",
        "iste",
        "iç es una sílaba: içerim. iste acaba en vocal, así que solo entra -r: isterim.",
    ),
    (
        "tr_04",
        "En «Kahve içmem.», cambia içmek por almak.",
        "Kahve almam.",
        "al",
        "iç acaba en i, vocal de delante, y ben en la negación es -mem: içmem. al acaba en a, vocal de atrás, así que ben es -mam: almam. No es almazım.",
    ),
    (
        "tr_05",
        "En «Anne peynir keser.», cambia kesmek por koymak.",
        "Anne peynir koyar.",
        "koy",
        "kes acaba en e: keser. koy acaba en o, vocal de atrás, y es una sílaba: koyar.",
    ),
    (
        "tr_06",
        "En «Birlikte yeriz.», cambia yemek por konuşmak.",
        "Birlikte konuşuruz.",
        "konuş",
        "ye acaba en vocal y solo lleva -r: yeriz. konuş tiene dos sílabas y acaba en u, así que la marca es -ur: konuşuruz.",
    ),
    (
        "tr_07",
        "En «Ben tabakları toplarım.», cambia toplamak por silmek.",
        "Ben tabakları silerim.",
        "sil",
        "topla acaba en vocal: toplarım. sil es una sílaba y acaba en i: silerim. tabakları no cambia.",
    ),
    (
        "tr_08",
        "En «Eve dönerim.», cambia dönmek por gitmek.",
        "Eve giderim.",
        "git",
        "dön acaba en ö: dönerim. git también es una sílaba de delante, y la t pasa a d ante la vocal: giderim.",
    ),
]

PREG = [
    (
        "preg_01",
        "Rubén her pazar nereye gider?",
        ["Ofise", "Anneme", "Pazara", "Okula"],
        "b",
        "Cada domingo va a casa de su madre.",
    ),
    (
        "preg_02",
        "Rubén salonda ne içer?",
        ["Kahve", "Su", "Çay", "Süt"],
        "c",
        "Bebe té. El café lo niega.",
    ),
    (
        "preg_03",
        "Kahve içer mi?",
        ["Evet, içer", "Hayır, içmem", "Anne içer", "Kuş içer"],
        "b",
        "La frase es Kahve içmem.",
    ),
    (
        "preg_04",
        "Bahçede ne durur?",
        ["Bir kuş", "Bir ağaç", "Bir sofra", "Bir tabak"],
        "b",
        "En el jardín hay un árbol. El pájaro viene y canta.",
    ),
    (
        "preg_05",
        "Kuş ne yapar?",
        ["Öter", "Keser", "Toplar", "Açar"],
        "a",
        "El pájaro canta.",
    ),
    (
        "preg_06",
        "Anne sofrada ne keser?",
        ["Ekmek", "Peynir", "Elma", "Çay"],
        "b",
        "Corta queso. El pan lo coge Rubén.",
    ),
    (
        "preg_07",
        "Tabakları kim toplar?",
        ["Anne", "Kuş", "Rubén", "Kapı"],
        "c",
        "Ben tabakları toplarım: los recoge Rubén.",
    ),
    (
        "preg_08",
        "Akşam Rubén ne yapar?",
        ["Kalır", "Eve döner", "Bahçede durur", "Pencerede öter"],
        "b",
        "No se queda. Vuelve a casa.",
    ),
]


def last_vowel(word: str) -> str:
    return gp.last_vowel(word)


def aor_base(stem: str) -> tuple[str, str]:
    """Devuelve la base sin persona y la vocal que manda en la persona."""
    lv = last_vowel(stem)
    if stem[-1] in "aeıioöuü":
        return stem + "r", lv
    vocals = [c for c in stem if c in "aeıioöuü"]
    if len(vocals) == 1 and stem not in EXC:
        marca = "a" if lv in "aıou" else "e"
        base = stem[:-1] + "d" if stem.endswith("t") else stem
        return base + marca + "r", marca
    marca = gp.HIGH[lv]
    return stem + marca + "r", marca


def persona_pos(vocal: str, persona: str) -> str:
    alta = gp.HIGH[vocal]
    ancha = "a" if vocal in "aıou" else "e"
    return {
        "ben": alta + "m",
        "sen": "s" + alta + "n",
        "o": "",
        "biz": alta + "z",
        "siz": "s" + alta + "n" + alta + "z",
        "onlar": "l" + ancha + "r",
    }[persona]


def forma_aoristo(stem: str, persona: str, negativo: bool = False) -> str:
    if not negativo:
        base, vocal = aor_base(stem)
        return base + persona_pos(vocal, persona)
    lv = last_vowel(stem)
    ancha = "a" if lv in "aıou" else "e"
    # La persona sigue a la vocal de -maz/-mez, no a la de la raíz: uyumazsın.
    alta = gp.HIGH[ancha]
    cola = {
        "ben": "m" + ancha + "m",
        "sen": "m" + ancha + "zs" + alta + "n",
        "o": "m" + ancha + "z",
        "biz": "m" + ancha + "y" + alta + "z",
        "siz": "m" + ancha + "zs" + alta + "n" + alta + "z",
        "onlar": "m" + ancha + "zl" + ancha + "r",
    }[persona]
    return stem + cola


def regla_marca(stem: str) -> str:
    lv = last_vowel(stem)
    if stem[-1] in "aeıioöuü":
        return f"{stem} acaba en vocal, así que solo entra -r"
    vocals = [c for c in stem if c in "aeıioöuü"]
    if stem in EXC:
        return f"{stem} es excepción de una sílaba y lleva la vocal alta {gp.HIGH[lv]}"
    if len(vocals) == 1:
        extra = ", y la t pasa a d" if stem.endswith("t") else ""
        return f"{stem} es una sílaba y acaba en {lv}{extra}"
    return f"{stem} tiene varias sílabas y acaba en {lv}, así que lleva la vocal alta {gp.HIGH[lv]}"


def explicar_forma(stem: str, persona: str, negativo: bool, forma: str) -> str:
    if negativo:
        lv = last_vowel(stem)
        ancha = "a" if lv in "aıou" else "e"
        nota = ""
        if stem.endswith("t"):
            nota = " Ante la m la t se queda."
        if persona == "ben":
            return (
                f"{stem} acaba en {lv}, así que la negación lleva {ancha}. "
                f"ben es -m{ancha}m, no -m{ancha}zım: {forma}.{nota}"
            )
        if persona == "biz":
            return (
                f"{stem} acaba en {lv}, así que la negación lleva {ancha}. "
                f"biz es -m{ancha}y{gp.HIGH[lv]}z: {forma}.{nota}"
            )
        return f"{stem} acaba en {lv}, así que la negación es -m{ancha}z y la persona sigue: {forma}.{nota}"
    return f"{regla_marca(stem)}. {persona} da {forma}."


def e(lema: str, es: str, gram: str = "") -> dict:
    dato = {"lema": lema, "es": es}
    if gram:
        dato["gram"] = gram
    return dato


def lexico() -> dict:
    return {
        "her": e("her", "cada"),
        "pazar": e("pazar", "domingo"),
        "anneme": e("anne", "a mi madre", "posesivo · dativo"),
        "giderim": e("gitmek", "voy", "aoristo · 1.ª sg. · t → d"),
        "kapıyı": e("kapı", "la puerta", "acusativo"),
        "çalarım": e("çalmak", "llamo", "aoristo · 1.ª sg."),
        "anne": e("anne", "madre"),
        "açar": e("açmak", "abre", "aoristo"),
        "açarım": e("açmak", "abro", "aoristo · 1.ª sg."),
        "içeri": e("içeri", "adentro"),
        "girerim": e("girmek", "entro", "aoristo · 1.ª sg."),
        "ayakkabılarımı": e("ayakkabı", "mis zapatos", "plural · posesivo · acusativo"),
        "çıkarırım": e("çıkarmak", "me quito", "aoristo · 1.ª sg."),
        "salona": e("salon", "al salón", "dativo"),
        "geçerim": e("geçmek", "paso", "aoristo · 1.ª sg."),
        "gülümser": e("gülümsemek", "sonríe", "aoristo"),
        "ben": e("ben", "yo"),
        "de": e("de", "también"),
        "gülümserim": e("gülümsemek", "sonrío", "aoristo · 1.ª sg."),
        "salonda": e("salon", "en el salón", "locativo"),
        "otururuz": e("oturmak", "nos sentamos", "aoristo · 1.ª pl."),
        "çay": e("çay", "té"),
        "getirir": e("getirmek", "trae", "aoristo"),
        "içerim": e("içmek", "bebo", "aoristo · 1.ª sg."),
        "kahve": e("kahve", "café"),
        "içmem": e("içmek", "no bebo", "aoristo negativo · 1.ª sg."),
        "bir": e("bir", "un"),
        "soru": e("soru", "pregunta"),
        "sorar": e("sormak", "pregunta", "aoristo"),
        "cevap": e("cevap", "respuesta"),
        "veririm": e("vermek", "doy", "aoristo · 1.ª sg."),
        "kısa": e("kısa", "corta"),
        "da": e("da", "también"),
        "sonra": e("sonra", "luego"),
        "pencereyi": e("pencere", "la ventana", "acusativo"),
        "temiz": e("temiz", "limpio"),
        "hava": e("hava", "aire"),
        "girer": e("girmek", "entra", "aoristo"),
        "bahçeye": e("bahçe", "al jardín", "dativo"),
        "bakarım": e("bakmak", "miro", "aoristo · 1.ª sg."),
        "bakar": e("bakmak", "mira", "aoristo"),
        "bahçede": e("bahçe", "en el jardín", "locativo"),
        "ağaç": e("ağaç", "árbol"),
        "durur": e("durmak", "está", "aoristo"),
        "yeşil": e("yeşil", "verde"),
        "ve": e("ve", "y"),
        "büyük": e("büyük", "grande"),
        "kuş": e("kuş", "pájaro"),
        "gelir": e("gelmek", "viene", "aoristo"),
        "öter": e("ötmek", "canta", "aoristo"),
        "sofraya": e("sofra", "a la mesa", "dativo"),
        "geçeriz": e("geçmek", "pasamos", "aoristo · 1.ª pl."),
        "yemek": e("yemek", "comida"),
        "koyar": e("koymak", "pone", "aoristo"),
        "ekmek": e("ekmek", "pan"),
        "alırım": e("almak", "cojo", "aoristo · 1.ª sg."),
        "peynir": e("peynir", "queso"),
        "keser": e("kesmek", "corta", "aoristo"),
        "birlikte": e("birlikte", "juntos"),
        "yeriz": e("yemek", "comemos", "aoristo · 1.ª pl."),
        "biter": e("bitmek", "se acaba", "aoristo"),
        "tabakları": e("tabak", "los platos", "plural · acusativo"),
        "toplarım": e("toplamak", "recojo", "aoristo · 1.ª sg."),
        "sağ": e("sağ", "sano"),
        "ol": e("olmak", "sé", "imperativo"),
        "der": e("demek", "dice", "aoristo"),
        "akşam": e("akşam", "por la tarde"),
        "olur": e("olmak", "se hace", "aoristo"),
        "kalkarım": e("kalkmak", "me levanto", "aoristo · 1.ª sg."),
        "montumu": e("mont", "mi abrigo", "posesivo · acusativo"),
        "giyerim": e("giymek", "me pongo", "aoristo · 1.ª sg."),
        "kal": e("kalmak", "quédate", "imperativo"),
        "kalmam": e("kalmak", "no me quedo", "aoristo negativo · 1.ª sg."),
        "haftaya": e("hafta", "a la semana", "dativo"),
        "gelirim": e("gelmek", "vengo", "aoristo · 1.ª sg."),
        "derim": e("demek", "digo", "aoristo · 1.ª sg."),
        "eve": e("ev", "a casa", "dativo"),
        "dönerim": e("dönmek", "vuelvo", "aoristo · 1.ª sg."),
    }


def items() -> list[dict]:
    out = []
    for stem in PARADIGMA:
        for persona in PERSONAS:
            respuesta = forma_aoristo(stem, persona)
            out.append(
                {
                    "id": f"par_{stem}_{persona}",
                    "enunciado": f"{gp.infinitivo(stem)} · {persona}",
                    "respuesta": respuesta,
                    "tipo": "paradigma de aoristo",
                    "bloque": "paradigma",
                    "raiz": stem,
                    "vocal": aor_base(stem)[1],
                    "verbo": stem,
                    "persona": persona,
                    "explicacion": explicar_forma(stem, persona, False, respuesta),
                }
            )
    for stem, persona in NEGATIVOS:
        respuesta = forma_aoristo(stem, persona, True)
        out.append(
            {
                "id": f"neg_{stem}_{persona}",
                "enunciado": f"{gp.infinitivo(stem)}, {persona}, negativo",
                "respuesta": respuesta,
                "tipo": "paradigma de aoristo",
                "bloque": "sufijo",
                "raiz": stem,
                "vocal": last_vowel(stem),
                "explicacion": explicar_forma(stem, persona, True, respuesta),
            }
        )
    for fid, enunciado, respuesta, raiz, expl in TRANS:
        out.append(
            {
                "id": fid,
                "enunciado": enunciado,
                "respuesta": respuesta,
                "tipo": "transformación",
                "bloque": "transformacion",
                "raiz": raiz,
                "vocal": last_vowel(raiz),
                "explicacion": expl,
            }
        )
    for fid, enunciado, opciones, letra, porque in PREG:
        out.append(
            {
                "id": fid,
                "enunciado": enunciado,
                "opciones": opciones,
                "respuesta": letra,
                "tipo": "comprensión",
                "bloque": "comprension",
                "explicacion": porque,
            }
        )
    out.append({"id": "nota", "enunciado": "Nota de comprensión", "respuesta": None, "tipo": "nota", "bloque": "cierre", "explicacion": ""})
    out.append({"id": "cierre", "enunciado": "Cómo me veo", "respuesta": None, "tipo": "cierre", "bloque": "cierre", "explicacion": ""})
    return out


def soluciones(filas: list[dict]) -> dict:
    data = {}
    for item in filas:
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


def tr_key(s: str):
    alfabeto = "abcçdefgğhıijklmnoöprsştuüvyz"
    bajo = s.replace("I", "ı").replace("İ", "i").lower()
    return [alfabeto.index(c) if c in alfabeto else 100 + ord(c) for c in bajo]


def html_historia() -> str:
    glos = sorted(GLOSARIO, key=lambda par: tr_key(par[0]))
    filas = "\n".join(f"      <div><strong>{lema}</strong><span>{es}</span></div>" for lema, es in glos)
    intro = "\n".join(f"    <p>{p}</p>" for p in INTRO)
    cuento = "\n".join(f"    <p>{p}</p>" for p in PARRAFOS)
    trad = "\n".join(f"    <p>{p}</p>" for p in TRAD)
    return f"""<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8" />
  <title>Día 5 · Anneme · Aoristo</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500;9..144,650&family=Nunito:wght@500;700&family=Source+Serif+4:opsz,wght@8..60,500;8..60,600&display=swap" rel="stylesheet" />
  <link rel="stylesheet" href="../programa/academy.css" />
</head>
<body>
  <header class="sheet-head">
    <p class="kicker">Turkish Academy · Día 5 · Propuesta y plan · Familia y visitas</p>
    <h1>Anneme</h1>
    <p class="clock">0:00 a 0:15 esta página. 0:15 a 0:40 la historia. La traducción va al final: se mira después.</p>
  </header>

  <section class="intro">
    <h2>Antes de leer · aoristo</h2>
{intro}
  </section>

  <section class="lectura page-break">
  <div class="lectura-grid">
  <section class="story" lang="tr">
    <h2>Anneme</h2>
{cuento}
  </section>

  <aside class="palabras" lang="es">
    <h2>Kelimeler</h2>
    <div class="gloss">
{filas}
    </div>
  </aside>
  </div>
  </section>

  <section class="translation page-break">
    <h2>Traducción</h2>
    <p class="note">Léela cuando hayas entendido el turco, no antes. Cada domingo Rubén va a casa de su madre.</p>
{trad}
  </section>
</body>
</html>
"""


INSTR = {
    "paradigma": {
        "titulo": "1 · Paradigma de aoristo",
        "instruccion": "Escribe las seis personas. Vocal final: solo -r. Una sílaba: -ar/-er, y git ablanda la t. Varias sílabas: vocal alta más r, como getiririm. gel es excepción: gelirim. La persona sigue a esa vocal.",
    },
    "sufijo": {
        "titulo": "2 · Negación",
        "instruccion": "Escribe la forma negativa. Es -maz/-mez, no -miyor. ben es -mam/-mem, no -mazım. biz es -mayız/-meyiz. Ante la m, la t de git se queda.",
    },
    "transformacion": {
        "titulo": "3 · Transformación",
        "instruccion": "Cambia solo el verbo indicado. El resto de la frase se queda. Mira si la raíz acaba en vocal, si es una sílaba o varias, y si es una excepción.",
    },
    "comprension": {
        "titulo": "4 · Comprensión",
        "instruccion": "Escribe la letra de la respuesta.",
    },
    "cierre": {
        "titulo": "5 · Cierre",
        "instruccion": "Escribe la nota sobre 8 y una de estas frases: perdido, lo reconozco, lo uso con pausas, estoy a gusto.",
    },
}


class Hoja(gp.Sheet):
    def __init__(self, path: Path):
        super().__init__(path)
        self.c.setTitle("Día 5 · Práctica · Aoristo")
        self.c.setAuthor("Turkish Academy")

    def new_page(self, first=False):
        if not first:
            self.c.showPage()
        self.page += 1
        self.c.setFillColor(gp.PAPER)
        self.c.rect(0, 0, gp.PAGE_W, gp.PAGE_H, fill=1, stroke=0)
        self.c.setFillColor(gp.SAGE)
        self.c.setFont("Sans", 8)
        self.c.drawString(gp.ML, 22, "Turkish Academy · Día 5 · Aoristo")
        self.c.drawRightString(gp.PAGE_W - gp.MR, 22, str(self.page))
        self.y = gp.PAGE_H - 36


def draw(filas: list[dict], path: Path) -> int:
    sheet = Hoja(path)
    sheet.heading("TURKISH ACADEMY  ·  DÍA 5  ·  PRÁCTICA", "Aoristo")
    sheet.c.setFillColor(gp.SAGE)
    sheet.c.setFont("Sans", 9.5)
    sheet.c.drawString(gp.ML, sheet.y, "0:40 a 0:55 preguntas.  0:55 a 1:25 drill.  1:25 a 1:30 cierre.")
    sheet.y -= 18
    for clave in ("paradigma", "sufijo", "transformacion", "comprension", "cierre"):
        sheet.block_title(INSTR[clave]["titulo"], INSTR[clave]["instruccion"])
        if clave == "cierre":
            sheet.closing()
        elif clave == "paradigma":
            sheet.paradigm([item for item in filas if item["bloque"] == "paradigma"])
        else:
            n = 1
            for item in filas:
                if item["bloque"] != clave:
                    continue
                if clave == "sufijo":
                    sheet.suffix_row(item)
                elif clave == "transformacion":
                    sheet.transformation(item, n)
                    n += 1
                else:
                    sheet.question(item, n)
                    n += 1
        sheet.y -= 8
    sheet.save()
    return sheet.page


def tr_lower(s: str) -> str:
    return s.replace("I", "ı").replace("İ", "i").lower().replace("’", "'")


def comprobar(filas: list[dict]) -> None:
    texto = " ".join(PARRAFOS)
    frases = sum(len(re.findall(r"[.?!](\s|$)", p)) for p in PARRAFOS)
    if frases != FRASES:
        raise SystemExit(f"frases {frases}, se esperaban {FRASES}")
    if len(TRAD) != len(PARRAFOS):
        raise SystemExit("la traducción no tiene los mismos párrafos")
    for _, enunc, *_rest in TRANS:
        citado = re.search(r"«(.+?)»", enunc)
        if not citado or citado.group(1) not in texto:
            raise SystemExit(f"la transformación no está en la historia: {enunc}")
    esperadas = {
        "bak": ["bakarım", "bakarsın", "bakar", "bakarız", "bakarsınız", "bakarlar"],
        "git": ["giderim", "gidersin", "gider", "gideriz", "gidersiniz", "giderler"],
        "gel": ["gelirim", "gelirsin", "gelir", "geliriz", "gelirsiniz", "gelirler"],
        "getir": ["getiririm", "getirirsin", "getirir", "getiririz", "getirirsiniz", "getirirler"],
    }
    for stem, formas in esperadas.items():
        for persona, forma in zip(PERSONAS, formas):
            got = forma_aoristo(stem, persona)
            if got != forma:
                raise SystemExit(f"{stem} {persona}: {got} != {forma}")
    negativas = {
        ("iç", "ben"): "içmem",
        ("kal", "o"): "kalmaz",
        ("gel", "siz"): "gelmezsiniz",
        ("bak", "onlar"): "bakmazlar",
        ("git", "biz"): "gitmeyiz",
        ("gülümse", "sen"): "gülümsemezsin",
        ("al", "o"): "almaz",
    }
    for (stem, persona), forma in negativas.items():
        got = forma_aoristo(stem, persona, True)
        if got != forma:
            raise SystemExit(f"neg {stem} {persona}: {got} != {forma}")
    ids = [i["id"] for i in filas]
    if len(ids) != len(set(ids)):
        raise SystemExit("ids repetidos")
    malos = [i["id"] for i in filas if not re.fullmatch(r"[a-z0-9_çğıöşü]+", i["id"])]
    if malos:
        raise SystemExit(f"ids no válidos: {malos}")
    dominadas = set(json.loads((ROOT / "analitica" / "dominadas.json").read_text(encoding="utf-8")))
    cruce = sorted(dominadas & {lema for lema, _ in GLOSARIO}, key=tr_key)
    if cruce:
        raise SystemExit(f"el glosario incluye dominadas: {cruce}")
    if GLOSARIO != sorted(GLOSARIO, key=lambda par: tr_key(par[0])):
        buena = [par[0] for par in sorted(GLOSARIO, key=lambda par: tr_key(par[0]))]
        raise SystemExit(f"el glosario no está en orden alfabético turco: {buena}")
    prohibidas = re.findall(
        r"\b(için|ile|kadar|gibi|göre)\b|(miş|mış|muş|müş)|(meden|madan)\b|(erek|arak)\b",
        texto,
    )
    if prohibidas:
        raise SystemExit(f"gramática no estudiada: {prohibidas}")
    word = re.compile(r"[A-Za-zÂÎÛâîûÇĞİÖŞÜçğıöşü'’]+")
    lex = lexico()
    faltan = sorted({tr_lower(m.group(0)) for m in word.finditer(texto) if tr_lower(m.group(0)) not in lex})
    if faltan:
        raise SystemExit(f"faltan en el léxico: {faltan}")
    sospechosos = []
    for token in word.findall(texto):
        bajo = tr_lower(token)
        if bajo.endswith(("ince", "ınca", "unce", "unca", "ip", "ıp", "up", "üp", "ken")) and bajo not in {"içeri"}:
            sospechosos.append(token)
    if sospechosos:
        raise SystemExit(f"revisar sufijos: {sospechosos}")


def actualizar_estado() -> None:
    path = ROOT / "programa" / "estado.json"
    estado = json.loads(path.read_text(encoding="utf-8"))
    if int(estado.get("dia_escrito") or 0) < 5:
        estado["frases_escritas"] = int(estado["frases_escritas"]) + FRASES
        estado["dia_escrito"] = 5
    estado["foco_drill"] = "aoristo"
    estado["tipo_dia_5"] = "propuesta y plan"
    estado["tematica_dia_5"] = "familia y visitas"
    estado["dia_siguiente"] = (
        "No escribir el día 6 hasta corregir la hoja del día 5. "
        "El foco es el aoristo. El día 4 pasó con un 9,6 y -iyor quedó en fácil."
    )
    path.write_text(json.dumps(estado, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    filas = items()
    comprobar(filas)
    DIA.mkdir(parents=True, exist_ok=True)
    LEX.parent.mkdir(parents=True, exist_ok=True)
    (DIA / "historia.html").write_text(html_historia(), encoding="utf-8")
    (DIA / "soluciones.json").write_text(
        json.dumps(soluciones(filas), ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (DIA / "meta.json").write_text(
        json.dumps(
            {
                "fecha": "2026-12-08",
                "foco": "aoristo",
                "tipo": "propuesta y plan",
                "tematica": "familia y visitas",
                "guia": ["armonia-vocalica", "consonantes", "aoristo"],
                "instrucciones": INSTR,
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    LEX.write_text(json.dumps(lexico(), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    pdf = DIA / "practica.pdf"
    pages = draw(filas, pdf)
    gp.marcar_apariencias(pdf)
    from pypdf import PdfReader

    fields = PdfReader(str(pdf)).get_fields() or {}
    missing = [item["id"] for item in filas if item["id"] not in fields]
    if missing or len(fields) != len(filas):
        raise SystemExit(f"campos del PDF: {len(fields)} de {len(filas)}; faltan {missing}")
    OUT.mkdir(parents=True, exist_ok=True)
    html = (DIA / "historia.html").read_text(encoding="utf-8").replace(
        'href="../programa/academy.css"', 'href="../../programa/academy.css"', 1
    )
    (OUT / "historia.html").write_text(html, encoding="utf-8")
    shutil.copy(pdf, OUT / "practica.pdf")
    shutil.copy(DIA / "soluciones.json", OUT / "soluciones.json")
    shutil.copy(DIA / "meta.json", OUT / "meta.json")
    actualizar_estado()
    print(f"frases {FRASES}")
    print(f"campos {len(fields)}")
    print(f"paginas {pages}")
    print(f"glosario {len(GLOSARIO)}")


if __name__ == "__main__":
    sys.exit(main())
