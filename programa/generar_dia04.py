#!/usr/bin/env python3
"""Día 4: el día 3 pasó con un 9,0. El foco sigue en -iyor. Compras."""

from __future__ import annotations

import json
import re
import shutil
import sys
from pathlib import Path

import generar_practica as gp
from generar_dia02 import tr_key

ROOT = Path(__file__).resolve().parents[1]
DIA = ROOT / "dia-04"
OUT = ROOT / "output" / "dia-04"
LEX = ROOT / "programa" / "lexico" / "dia-04.json"
FRASES = 40

PARRAFOS = [
    "Pazarda geziyorum ve tezgahlara bakıyorum. Satıcı domates tartıyor. Domates kırmızı ve taze. Sena elma seçiyor. Elma küçük bir poşette duruyor. Poşet yeşil ve hafif. Bir adam fiyatı soruyor. Satıcı gülüyor ve fiyatı söylüyor.",
    "Ben de soğan alıyorum. Soğan taze ve beyaz. Sena «Bu elma tatlı mı?» soruyor. Satıcı «Evet, tatlı» diyor. Sena iki kilo istiyor. Satıcı tartıyor ve poşeti dolduruyor. Poşet ağır oluyor. Sena poşeti tutuyor.",
    "Ben biber seçiyorum. Biber kırmızı ve parlak. Kasada bir sıra var. İnsanlar bekliyor. Bir kadın peynir alıyor ve parasını uzatıyor. Kasiyer parayı alıyor ve bozuk veriyor. Kadın poşeti kapatıyor. Sena «Sen de ödüyor musun?» diye soruyor.",
    "«Evet, ödüyorum» diyorum. Kart çalışmıyor, çünkü kasa yavaş. Nakit veriyorum ve kasiyer bakıyor. Önde kalabalık var. Bir çocuk simit istiyor ama simit kalmamış ve simidi alamıyor. Sena «Simit kalmamış» diyor. Satıcı «Simit yok, ekmek var» diyor. Çocuk ekmeğe bakıyor ve gülüyor. Anne ekmek alıyor.",
    "Ekmek sıcak ve taze. Ben bir simit arıyorum ama bulamıyorum. Akşam oluyor ve pazar sakin kalıyor. Satıcılar tezgahı topluyorlar. Sena çiçek seçiyor. Çiçek mavi ve küçük. Satıcı çiçeği sarıyor.",
]

INTRO = [
    "El día 3 sale con 47 de 52, un 9,0, y el cierre es «estoy a gusto». Cuenta como pasado. La armonía sube de medio a fácil. El foco sigue en <em>-iyor</em>, el siguiente de la secuencia. El día 3.2 se queda: ya era práctica extra.",
    "Delante de <em>-yor</em> va la vocal alta de la última vocal. Si es a o ı, va ı: <em>tartıyor</em>, <em>alıyor</em>, <em>arıyor</em>. Si es e o i, va i: <em>seçiyor</em>, <em>geziyor</em>, <em>istiyor</em>. Si es o o u, va u: <em>soruyor</em>, <em>tutuyor</em>, <em>duruyor</em>. Si es ö o ü, va ü: <em>gülüyor</em>.",
    "Si la raíz acaba en vocal, esa vocal se hace la alta: <em>ara-</em> da <em>arıyor</em>, <em>topla-</em> da <em>topluyor</em>. Si delante de la e final hay ö, la vocal se redondea: <em>öde-</em> da <em>ödüyor</em>, <em>söyle-</em> da <em>söylüyor</em>. En la negación la vocal de la raíz se queda: <em>ödemiyor</em>, <em>söylemiyor</em>.",
    "<em>git-</em> ablanda la t ante vocal: <em>gidiyor</em>. Ante la m de la negación la t se queda: <em>gitmiyor</em>. <em>-yor</em> tiene o, así que la persona lleva u y la pregunta es <em>mu</em>: <em>ödüyorum</em>, <em>ödüyor musun?</em> Hoy es una descripción. Rubén y Sena están en el mercado y se cuenta lo que pasa ahora.",
]

TRAD = [
    "Estoy paseando por el mercado y miro los puestos. El vendedor pesa tomates. El tomate está rojo y fresco. Sena elige manzanas. La manzana está en una bolsa pequeña. La bolsa es verde y ligera. Un hombre pregunta el precio. El vendedor se ríe y dice el precio.",
    "Yo también compro cebolla. La cebolla está fresca y blanca. Sena pregunta: «¿Esta manzana está dulce?». El vendedor dice: «Sí, dulce». Sena quiere dos kilos. El vendedor pesa y llena la bolsa. La bolsa se pone pesada. Sena sujeta la bolsa.",
    "Yo elijo pimiento. El pimiento está rojo y brillante. En la caja hay una cola. La gente espera. Una mujer compra queso y tiende su dinero. El cajero coge el dinero y da el cambio. La mujer cierra la bolsa. Sena pregunta: «¿Tú también estás pagando?».",
    "«Sí, estoy pagando» digo. La tarjeta no funciona, porque la caja va lenta. Doy efectivo y el cajero mira. Delante hay gente. Un niño quiere un simit, pero ya no queda y no puede llevárselo. Sena dice: «Ya no queda simit». El vendedor dice: «No hay simit, hay pan». El niño mira el pan y se ríe. La madre compra pan.",
    "El pan está caliente y fresco. Yo busco un simit, pero no puedo encontrarlo. Se hace de tarde y el mercado se queda tranquilo. Los vendedores recogen el puesto. Sena elige flores. La flor es azul y pequeña. El vendedor envuelve la flor.",
]

GLOSARIO = [
    ("adam", "hombre"),
    ("ağır", "pesado"),
    ("almak", "comprar, coger"),
    ("anne", "madre"),
    ("aramak", "buscar"),
    ("beyaz", "blanco"),
    ("biber", "pimiento"),
    ("bozuk", "cambio, suelto"),
    ("bulmak", "encontrar"),
    ("çalışmak", "funcionar"),
    ("çocuk", "niño"),
    ("diye", "que"),
    ("doldurmak", "llenar"),
    ("domates", "tomate"),
    ("durmak", "estar, quedarse"),
    ("elma", "manzana"),
    ("fiyat", "precio"),
    ("gezmek", "pasear"),
    ("gülmek", "reír"),
    ("hafif", "ligero"),
    ("insan", "persona"),
    ("kalabalık", "gente, lleno"),
    ("kalmak", "quedar"),
    ("kart", "tarjeta"),
    ("kasa", "caja"),
    ("kasiyer", "cajero"),
    ("kırmızı", "rojo"),
    ("kilo", "kilo"),
    ("nakit", "efectivo"),
    ("ödemek", "pagar"),
    ("ön", "delante"),
    ("parlak", "brillante"),
    ("poşet", "bolsa"),
    ("sarmak", "envolver"),
    ("satıcı", "vendedor"),
    ("seçmek", "elegir"),
    ("sıra", "cola"),
    ("soğan", "cebolla"),
    ("sormak", "preguntar"),
    ("söylemek", "decir"),
    ("tartmak", "pesar"),
    ("tatlı", "dulce"),
    ("tezgah", "puesto"),
    ("toplamak", "recoger"),
    ("tutmak", "sujetar"),
    ("uzatmak", "tender, alargar"),
    ("yavaş", "lento, despacio"),
    ("yeşil", "verde"),
]

PARADIGMA = ["al", "seç", "sor", "git"]
NEGATIVOS = [
    ("öde", "ben"),
    ("tart", "o"),
    ("söyle", "siz"),
    ("al", "onlar"),
    ("seç", "sen"),
    ("git", "biz"),
    ("sor", "o"),
]
PERSONAS = ["ben", "sen", "o", "biz", "siz", "onlar"]
COLA = {"ben": "um", "sen": "sun", "o": "", "biz": "uz", "siz": "sunuz", "onlar": "lar"}
HIGH = {"a": "ı", "ı": "ı", "e": "i", "i": "i", "o": "u", "u": "u", "ö": "ü", "ü": "ü"}
VOCEA_T = {"git", "et"}

TRANS = [
    (
        "tr_01",
        "En «Satıcı domates tartıyor.», cambia tartmak por seçmek.",
        "Satıcı domates seçiyor.",
        "seç",
        "tart acaba en a, así que delante de -yor va ı: tartıyor. seç acaba en e: seçiyor.",
    ),
    (
        "tr_02",
        "En «Sena elma seçiyor.», cambia seçmek por almak.",
        "Sena elma alıyor.",
        "al",
        "seç acaba en e: seçiyor. al acaba en a: alıyor.",
    ),
    (
        "tr_03",
        "En «Sena poşeti tutuyor.», cambia tutmak por almak.",
        "Sena poşeti alıyor.",
        "al",
        "tut acaba en u: tutuyor. al acaba en a: alıyor. poşeti no cambia.",
    ),
    (
        "tr_04",
        "En «Satıcı gülüyor ve fiyatı söylüyor.», cambia gülmek por bakmak.",
        "Satıcı bakıyor ve fiyatı söylüyor.",
        "bak",
        "gül acaba en ü: gülüyor. bak acaba en a: bakıyor. söyle acaba en e, pero la ö redondea la vocal: söylüyor, y no cambia.",
    ),
    (
        "tr_05",
        "En «Ben biber seçiyorum.», cambia seçmek por aramak.",
        "Ben biber arıyorum.",
        "ara",
        "seç acaba en e: seçiyorum. ara acaba en vocal a, y esa a se hace ı: arıyorum.",
    ),
    (
        "tr_06",
        "En «Kart çalışmıyor, çünkü kasa yavaş.», cambia çalışmak por geçmek.",
        "Kart geçmiyor, çünkü kasa yavaş.",
        "geç",
        "çalış acaba en ı, así que la negación es çalışmıyor. geç acaba en e: geçmiyor. La negación se queda.",
    ),
    (
        "tr_07",
        "En «Ben bir simit arıyorum ama bulamıyorum.», cambia aramak por istemek.",
        "Ben bir simit istiyorum ama bulamıyorum.",
        "iste",
        "ara acaba en vocal a, y esa a se hace ı: arıyorum. iste acaba en vocal e, y esa e se hace i: istiyorum. bulamıyorum no cambia.",
    ),
    (
        "tr_08",
        "En «Çocuk ekmeğe bakıyor ve gülüyor.», cambia gülmek por sormak.",
        "Çocuk ekmeğe bakıyor ve soruyor.",
        "sor",
        "gül acaba en ü: gülüyor. sor acaba en o: soruyor. ekmeğe no cambia: ekmek acaba en k y el dativo ablanda la k en ğ.",
    ),
]

PREG = [
    ("preg_01", "Rubén nerede geziyor?", ["Evde", "Ofiste", "Pazarda", "Müzede"], "c", "Está paseando por el mercado."),
    ("preg_02", "Satıcı ne tartıyor?", ["Elma", "Domates", "Ekmek", "Çiçek"], "b", "El vendedor pesa tomates."),
    ("preg_03", "Elma nerede duruyor?", ["Kasada", "Çantada", "Küçük bir poşette", "Masada"], "c", "La manzana está en una bolsa pequeña."),
    ("preg_04", "Sena kaç kilo istiyor?", ["Bir", "İki", "Beş", "Yirmi"], "b", "Quiere dos kilos."),
    ("preg_05", "Neden kart çalışmıyor?", ["Çünkü pazar kapalı", "Çünkü kasa yavaş", "Çünkü Sena ödüyor", "Çünkü simit yok"], "b", "La tarjeta no funciona porque la caja va lenta."),
    ("preg_06", "Rubén simidi buluyor mu?", ["Evet, buluyor", "Hayır, bulmuyor", "Sena buluyor", "Satıcı veriyor"], "b", "Busca un simit y no lo encuentra."),
    ("preg_07", "Sena önce ne seçiyor?", ["Çiçek", "Biber", "Elma", "Soğan"], "c", "Primero elige manzanas. La flor viene al final."),
    ("preg_08", "Satıcılar akşam ne yapıyor?", ["Tezgahı topluyorlar", "Eve yürüyorlar", "Simit yiyorlar", "Gölde duruyorlar"], "a", "Los vendedores recogen el puesto."),
]


def last_vowel(word: str) -> str:
    for ch in reversed(word):
        low = ch.lower()
        if low in "aeıioöuü":
            return low
    raise ValueError(word)


def vocales(word: str) -> list[str]:
    return [ch for ch in word.lower() if ch in "aeıioöuü"]


def alta_positiva(stem: str) -> str:
    vowels = vocales(stem)
    last = vowels[-1]
    if stem[-1] in "aeıioöuü" and len(vowels) >= 2 and last in "ei":
        prev = vowels[-2]
        if prev in "ouöü":
            return "u" if prev in "ou" else "ü"
    return HIGH[last]


def forma_iyor(stem: str, persona: str, negativo: bool = False) -> str:
    if negativo:
        cuerpo = stem + "m" + HIGH[last_vowel(stem)] + "yor"
    elif stem[-1] in "aeıioöuü":
        alta = alta_positiva(stem)
        base = stem if stem[-1] == alta else stem[:-1] + alta
        cuerpo = base + "yor"
    else:
        alta = HIGH[last_vowel(stem)]
        base = stem[:-1] + "d" if stem in VOCEA_T else stem
        cuerpo = base + alta + "yor"
    return cuerpo + COLA[persona]


def explicar_forma(stem: str, persona: str, negativo: bool, respuesta: str) -> str:
    lv = last_vowel(stem)
    if negativo and stem in VOCEA_T:
        nucleo = f"{stem} acaba en {lv}. Ante la m la t no pasa a d."
    elif not negativo and stem in VOCEA_T:
        nucleo = f"{stem} acaba en {lv}, así que delante de -yor va {HIGH[lv]}, y la t pasa a d ante vocal."
    elif stem[-1] in "aeıioöuü" and not negativo:
        alta = alta_positiva(stem)
        extra = ""
        if alta != HIGH[lv]:
            extra = f" La vocal de antes redondea la alta: va {alta}, no {HIGH[lv]}."
        nucleo = f"{stem} acaba en vocal {lv}. Esa vocal se hace {alta} delante de -yor.{extra}"
    elif stem[-1] in "aeıioöuü" and negativo:
        nucleo = f"{stem} acaba en vocal {lv}. En la negación esa vocal se queda y entra m{HIGH[lv]}."
    else:
        nucleo = f"{stem} acaba en {lv}, así que delante de -yor va {HIGH[lv]}."
    persona_txt = {
        "ben": "ben lleva -um",
        "sen": "sen lleva -sun",
        "o": "la tercera no añade persona",
        "biz": "biz lleva -uz",
        "siz": "siz lleva -sunuz",
        "onlar": "onlar lleva -lar, porque -yor tiene o",
    }[persona]
    return f"{nucleo} -yor tiene o, así que {persona_txt}: {respuesta}."


def entrada(lema: str, es: str, gram: str = "") -> dict:
    item = {"lema": lema, "es": es}
    if gram:
        item["gram"] = gram
    return item


def lexico() -> dict:
    e = entrada
    return {
        "pazarda": e("pazar", "en el mercado", "locativo · a"),
        "geziyorum": e("gezmek", "estoy paseando", "-iyor · 1.ª sg. · e → i"),
        "ve": e("ve", "y"),
        "tezgahlara": e("tezgah", "a los puestos", "plural · dativo · a"),
        "bakıyorum": e("bakmak", "miro", "-iyor · 1.ª sg. · a → ı"),
        "satıcı": e("satıcı", "vendedor"),
        "domates": e("domates", "tomate"),
        "tartıyor": e("tartmak", "pesa", "-iyor · a → ı"),
        "kırmızı": e("kırmızı", "rojo"),
        "taze": e("taze", "fresco"),
        "sena": e("Sena", "Sena"),
        "elma": e("elma", "manzana"),
        "seçiyor": e("seçmek", "elige", "-iyor · e → i"),
        "küçük": e("küçük", "pequeño"),
        "bir": e("bir", "un, una"),
        "poşette": e("poşet", "en la bolsa", "locativo · t sorda, t"),
        "duruyor": e("durmak", "está", "-iyor · u"),
        "poşet": e("poşet", "bolsa"),
        "yeşil": e("yeşil", "verde"),
        "hafif": e("hafif", "ligero"),
        "adam": e("adam", "hombre"),
        "fiyatı": e("fiyat", "el precio", "acusativo · a → ı"),
        "soruyor": e("sormak", "pregunta", "-iyor · o → u"),
        "gülüyor": e("gülmek", "se ríe", "-iyor · ü"),
        "söylüyor": e("söylemek", "dice", "-iyor · ö redondea la e: ü"),
        "ben": e("ben", "yo"),
        "de": e("de", "también"),
        "soğan": e("soğan", "cebolla"),
        "alıyorum": e("almak", "compro", "-iyor · 1.ª sg. · a → ı"),
        "beyaz": e("beyaz", "blanco"),
        "bu": e("bu", "este, esta"),
        "tatlı": e("tatlı", "dulce"),
        "mı": e("mi", "¿…?", "pregunta · ı → ı"),
        "evet": e("evet", "sí"),
        "diyor": e("demek", "dice", "-iyor · e → i"),
        "iki": e("iki", "dos"),
        "kilo": e("kilo", "kilo"),
        "istiyor": e("istemek", "quiere", "-iyor · e → i"),
        "poşeti": e("poşet", "la bolsa", "acusativo · e → i"),
        "dolduruyor": e("doldurmak", "llena", "-iyor · u"),
        "ağır": e("ağır", "pesado"),
        "oluyor": e("olmak", "se pone", "-iyor · o → u"),
        "tutuyor": e("tutmak", "sujeta", "-iyor · u"),
        "biber": e("biber", "pimiento"),
        "seçiyorum": e("seçmek", "elijo", "-iyor · 1.ª sg. · e → i"),
        "parlak": e("parlak", "brillante"),
        "kasada": e("kasa", "en la caja", "locativo · a"),
        "sıra": e("sıra", "cola"),
        "var": e("var", "hay"),
        "insanlar": e("insan", "la gente", "plural · a"),
        "bekliyor": e("beklemek", "espera", "-iyor · e → i"),
        "kadın": e("kadın", "mujer"),
        "peynir": e("peynir", "queso"),
        "alıyor": e("almak", "compra", "-iyor · a → ı"),
        "parasını": e("para", "su dinero", "posesivo 3.ª · acusativo"),
        "uzatıyor": e("uzatmak", "tiende", "-iyor · a → ı"),
        "kasiyer": e("kasiyer", "cajero"),
        "parayı": e("para", "el dinero", "acusativo · y de unión · a → ı"),
        "bozuk": e("bozuk", "cambio"),
        "veriyor": e("vermek", "da", "-iyor · e → i"),
        "kapatıyor": e("kapatmak", "cierra", "-iyor · a → ı"),
        "sen": e("sen", "tú"),
        "ödüyor": e("ödemek", "está pagando", "-iyor · ö redondea la e: ü"),
        "diye": e("diye", "que"),
        "musun": e("mi", "¿…?", "pregunta · 2.ª sg. · o → u"),
        "ödüyorum": e("ödemek", "estoy pagando", "-iyor · 1.ª sg. · ü"),
        "diyorum": e("demek", "digo", "-iyor · 1.ª sg."),
        "kart": e("kart", "tarjeta"),
        "çalışmıyor": e("çalışmak", "no funciona", "negación · -iyor · ı"),
        "çünkü": e("çünkü", "porque"),
        "kasa": e("kasa", "caja"),
        "yavaş": e("yavaş", "lento"),
        "nakit": e("nakit", "efectivo"),
        "veriyorum": e("vermek", "doy", "-iyor · 1.ª sg. · e → i"),
        "bakıyor": e("bakmak", "mira", "-iyor · a → ı"),
        "önde": e("ön", "delante", "locativo · ö → e"),
        "kalabalık": e("kalabalık", "gente"),
        "çocuk": e("çocuk", "niño"),
        "simit": e("simit", "simit"),
        "ama": e("ama", "pero"),
        "kalmamış": e("kalmak", "ya no queda", "-miş negativo"),
        "simidi": e("simit", "el simit", "acusativo · i"),
        "alamıyor": e("almak", "no puede llevarse", "-ebil negativo · -iyor"),
        "yok": e("yok", "no hay"),
        "ekmek": e("ekmek", "pan"),
        "ekmeğe": e("ekmek", "al pan", "dativo · k → ğ · e"),
        "anne": e("anne", "madre"),
        "sıcak": e("sıcak", "caliente"),
        "arıyorum": e("aramak", "busco", "-iyor · 1.ª sg. · a → ı"),
        "bulamıyorum": e("bulmak", "no puedo encontrar", "-ebil negativo · -iyor · 1.ª sg."),
        "akşam": e("akşam", "por la tarde"),
        "pazar": e("pazar", "mercado"),
        "sakin": e("sakin", "tranquilo"),
        "kalıyor": e("kalmak", "se queda", "-iyor · a → ı"),
        "satıcılar": e("satıcı", "los vendedores", "plural · ı → a"),
        "tezgahı": e("tezgah", "el puesto", "acusativo · a → ı"),
        "topluyorlar": e("toplamak", "recogen", "-iyor · 3.ª pl. · a → ı · -lar"),
        "çiçek": e("çiçek", "flor"),
        "mavi": e("mavi", "azul"),
        "çiçeği": e("çiçek", "la flor", "acusativo · k → ğ · e → i"),
        "sarıyor": e("sarmak", "envuelve", "-iyor · a → ı"),
    }


def items() -> list[dict]:
    out = []
    for stem in PARADIGMA:
        for persona in PERSONAS:
            respuesta = forma_iyor(stem, persona)
            out.append(
                {
                    "id": f"par_{stem}_{persona}",
                    "enunciado": f"{gp.infinitivo(stem)} · {persona}",
                    "respuesta": respuesta,
                    "tipo": "paradigma de -yor",
                    "bloque": "paradigma",
                    "raiz": stem,
                    "vocal": HIGH[last_vowel(stem)],
                    "verbo": stem,
                    "persona": persona,
                    "explicacion": explicar_forma(stem, persona, False, respuesta),
                }
            )
    for stem, persona in NEGATIVOS:
        respuesta = forma_iyor(stem, persona, True)
        out.append(
            {
                "id": f"neg_{stem}_{persona}",
                "enunciado": f"{gp.infinitivo(stem)}, {persona}, negativo",
                "respuesta": respuesta,
                "tipo": "paradigma de -yor",
                "bloque": "sufijo",
                "raiz": stem,
                "vocal": HIGH[last_vowel(stem)],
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
                "vocal": HIGH[last_vowel(raiz)],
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
  <title>Día 4 · Pazarda · -iyor</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500;9..144,650&family=Nunito:wght@500;700&family=Source+Serif+4:opsz,wght@8..60,500;8..60,600&display=swap" rel="stylesheet" />
  <link rel="stylesheet" href="../programa/academy.css" />
</head>
<body>
  <header class="sheet-head">
    <p class="kicker">Turkish Academy · Día 4 · Descripción · Compras</p>
    <h1>Pazarda</h1>
    <p class="clock">0:00 a 0:15 esta página. 0:15 a 0:40 la historia. La traducción va al final: se mira después.</p>
  </header>

  <section class="intro">
    <h2>Antes de leer · -iyor</h2>
{intro}
  </section>

  <section class="lectura page-break">
  <div class="lectura-grid">
  <section class="story" lang="tr">
    <h2>Pazarda</h2>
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
    <p class="note">Léela cuando hayas entendido el turco, no antes. Rubén y Sena están en el mercado.</p>
{trad}
  </section>
</body>
</html>
"""


INSTR = {
    "paradigma": {
        "titulo": "1 · Paradigma de -yor",
        "instruccion": "Escribe las seis personas. La vocal delante de -yor es la vocal alta de la raíz: a e ı dan ı, e e i dan i, o y u dan u, ö y ü dan ü. git ablanda la t: gidiyorum. -yor tiene o, así que la persona lleva u.",
    },
    "sufijo": {
        "titulo": "2 · Negación",
        "instruccion": "Escribe la forma negativa. La negación va delante de -yor y su vocal sigue a la raíz: seçmiyorum, sormuyor, ödemiyorum. Ante esa m, la t de git no pasa a d: gitmiyoruz. Si la raíz acaba en vocal, esa vocal se queda: söylemiyorsunuz.",
    },
    "transformacion": {
        "titulo": "3 · Transformación",
        "instruccion": "Cambia solo el verbo indicado. El resto de la frase se queda. Mira la vocal alta y, si el verbo acaba en vocal, si esa vocal se hace la alta.",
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
        self.c.setTitle("Día 4 · Práctica · -iyor")
        self.c.setAuthor("Turkish Academy")

    def new_page(self, first=False):
        if not first:
            self.c.showPage()
        self.page += 1
        self.c.setFillColor(gp.PAPER)
        self.c.rect(0, 0, gp.PAGE_W, gp.PAGE_H, fill=1, stroke=0)
        self.c.setFillColor(gp.SAGE)
        self.c.setFont("Sans", 8)
        self.c.drawString(gp.ML, 22, "Turkish Academy · Día 4 · -iyor")
        self.c.drawRightString(gp.PAGE_W - gp.MR, 22, str(self.page))
        self.y = gp.PAGE_H - 36


def draw(filas: list[dict], path: Path) -> int:
    sheet = Hoja(path)
    sheet.heading("TURKISH ACADEMY  ·  DÍA 4  ·  PRÁCTICA", "-iyor")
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
        "al": ["alıyorum", "alıyorsun", "alıyor", "alıyoruz", "alıyorsunuz", "alıyorlar"],
        "seç": ["seçiyorum", "seçiyorsun", "seçiyor", "seçiyoruz", "seçiyorsunuz", "seçiyorlar"],
        "sor": ["soruyorum", "soruyorsun", "soruyor", "soruyoruz", "soruyorsunuz", "soruyorlar"],
        "git": ["gidiyorum", "gidiyorsun", "gidiyor", "gidiyoruz", "gidiyorsunuz", "gidiyorlar"],
        "öde": ["ödüyorum", "ödüyorsun", "ödüyor", "ödüyoruz", "ödüyorsunuz", "ödüyorlar"],
        "söyle": ["söylüyorum", "söylüyorsun", "söylüyor", "söylüyoruz", "söylüyorsunuz", "söylüyorlar"],
    }
    for stem, formas in esperadas.items():
        for persona, forma in zip(PERSONAS, formas):
            got = forma_iyor(stem, persona)
            if got != forma:
                raise SystemExit(f"{stem} {persona}: {got} != {forma}")
    negativas = {
        ("öde", "ben"): "ödemiyorum",
        ("tart", "o"): "tartmıyor",
        ("söyle", "siz"): "söylemiyorsunuz",
        ("al", "onlar"): "almıyorlar",
        ("seç", "sen"): "seçmiyorsun",
        ("git", "biz"): "gitmiyoruz",
        ("sor", "o"): "sormuyor",
    }
    for (stem, persona), forma in negativas.items():
        got = forma_iyor(stem, persona, True)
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
        raise SystemExit("el glosario no está en orden alfabético turco")
    # kalmamış lo pide la nativa: el simit ya no queda. El resto de -miş sigue fuera.
    prohibidas = re.findall(
        r"\b(için|ile|kadar|gibi|göre)\b|(miş|mış|muş|müş)|(meden|madan)\b|(erek|arak)\b",
        texto.replace("kalmamış", ""),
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
        if bajo.endswith(("ince", "ınca", "unce", "unca", "ip", "ıp", "up", "üp", "ken")):
            sospechosos.append(token)
    if sospechosos:
        raise SystemExit(f"revisar sufijos: {sospechosos}")


def actualizar_estado() -> None:
    path = ROOT / "programa" / "estado.json"
    estado = json.loads(path.read_text(encoding="utf-8"))
    if int(estado.get("dia_escrito") or 0) < 4:
        estado["frases_escritas"] = int(estado["frases_escritas"]) + FRASES
        estado["dia_escrito"] = 4
    estado["foco_drill"] = "-iyor"
    estado["tipo_dia_4"] = "descripción"
    estado["tematica_dia_4"] = "compras"
    estado["dia_siguiente"] = (
        "No escribir el día 5 hasta corregir la hoja del día 4. "
        "El foco es -iyor. El día 3 pasó con un 9,0 y la armonía quedó en fácil. "
        "El día 3.2 se queda."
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
                "fecha": "2026-12-07",
                "foco": "-iyor",
                "tipo": "descripción",
                "tematica": "compras",
                "guia": ["armonia-vocalica", "consonantes", "presente-iyor", "pregunta-mi"],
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
