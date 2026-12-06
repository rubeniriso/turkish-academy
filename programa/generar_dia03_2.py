#!/usr/bin/env python3
"""Día 3.2: práctica extra. El foco pasa a -iyor. El día 3 no se toca."""

from __future__ import annotations

import json
import re
import shutil
import sys
from pathlib import Path

import generar_practica as gp
from generar_dia02 import tr_key

ROOT = Path(__file__).resolve().parents[1]
DIA = ROOT / "dia-03-2"
OUT = ROOT / "output" / "dia-03-2"
LEX = ROOT / "programa" / "lexico" / "dia-03-2.json"
FRASES = 40

PARRAFOS = [
    "Durakta duruyorum ve otobüse bakıyorum. Otobüs gelmiyor. Sena «Nereye gidiyorsun?» yazıyor. «İstasyona gidiyorum, ama yavaş yürüyorum» yazıyorum. Kalabalık artıyor. Bir taksi geçiyor ama binmiyorum, çünkü param az. Şoför bakıyor ve bekliyor. «Binmiyorum» diyorum.",
    "Metro geliyor ve biniyorum. Metroda yer yok. Ayakta duruyorum ve haritaya bakıyorum. İstasyon yakında. Sena «İniyor musun?» yazıyor. «Evet, iniyorum» yazıyorum. Kalabalık duruyor ama ben iniyorum. Sonra durağa yürüyorum.",
    "Tramvay köprüden geçiyor. Tramvaya biniyorum ve camdan bakıyorum. Trafik akıyor. Sena «Köprüde misin?» yazıyor. «Evet, köprüden geçiyorum» yazıyorum. Rüzgâr giriyor. Bir adam yer arıyor ama oturmuyor. Ben de oturmuyorum, çünkü iniyorum.",
    "İstasyonda iniyorum. Sena kapıda bekliyor ve el sallıyor. «Seni görüyorum» yazıyorum. Sena gülüyor. «Yavaş yürüyorsun» yazıyor. «Evet, yavaş yürüyorum» yazıyorum. Bir vapur kalkıyor. Vapur iskelede duruyor.",
    "Sena «Vapura mı biniyoruz?» yazıyor. «Hayır, binmiyoruz» yazıyorum. Taksiye bakıyorum ama taksi durmuyor. Taksi caddeyi geçiyor. Biz kaldırımda bekliyoruz. Sena haritayı açıyor. «Yol kısa ve biz yürüyoruz» yazıyor. Akşam oluyor ve eve dönüyoruz.",
]

INTRO = [
    "El día 2 sale con 9,1 y el cierre es «estoy a gusto». Cuenta como pasado. La armonía sube de difícil a medio. Hoy el foco pasa a <em>-iyor</em>.",
    "Delante de <em>-yor</em> va la vocal alta de la última vocal. Si es a o ı, va ı: <em>yazıyor</em>, <em>bakıyor</em>, <em>artıyor</em>. Si es e o i, va i: <em>geliyor</em>, <em>geçiyor</em>, <em>iniyor</em>. Si es o o u, va u: <em>oluyor</em>, <em>duruyor</em>. Si es ö o ü, va ü: <em>görüyor</em>, <em>dönüyor</em>, <em>gülüyor</em>.",
    "Si la raíz acaba en vocal, esa vocal se hace la vocal alta: <em>bekle-</em> da <em>bekliyor</em>, <em>yürü-</em> da <em>yürüyor</em>. <em>git-</em> ablanda la t ante vocal: <em>gidiyor</em>. Ante la m de la negación la t se queda: <em>gitmiyor</em>, no <em>gidmiyor</em>. La negación va delante de <em>-yor</em> y su vocal sigue a la raíz: <em>gelmiyor</em>, <em>bakmıyor</em>, <em>oturmuyor</em>.",
    "<em>-yor</em> tiene o, así que la persona lleva u: <em>yazıyorum</em>, <em>yazıyorsun</em>, <em>yazıyoruz</em>. La pregunta también: <em>İniyor musun?</em> <em>Vapura mı biniyoruz?</em> <em>Köprüde misin?</em> Los mensajes van por la ciudad. Rubén escribe a Sena mientras cruza.",
]

TRAD = [
    "Estoy parado en la parada y miro el autobús. El autobús no viene. Sena escribe: «¿Adónde vas?». «Voy a la estación, pero camino despacio» escribo. La gente aumenta. Pasa un taxi, pero no subo, porque tengo poco dinero. El conductor mira y espera. «No subo» digo.",
    "Viene el metro y subo. En el metro no hay sitio. Voy de pie y miro el mapa. La estación está cerca. Sena escribe: «¿Bajas?». «Sí, bajo» escribo. La gente se queda parada, pero yo bajo. Luego camino hasta la parada.",
    "El tranvía pasa por el puente. Subo al tranvía y miro por la ventanilla. El tráfico fluye. Sena escribe: «¿Estás en el puente?». «Sí, estoy pasando por el puente» escribo. Entra el viento. Un hombre busca sitio, pero no se sienta. Yo tampoco me siento, porque bajo.",
    "Bajo en la estación. Sena espera en la puerta y saluda con la mano. «Te veo» escribo. Sena se ríe. «Caminas despacio» escribe. «Sí, camino despacio» escribo. Sale un barco. El barco está parado en el muelle.",
    "Sena escribe: «¿Subimos al barco?». «No, no subimos» escribo. Miro el taxi, pero el taxi no para. El taxi cruza la calle. Esperamos en la acera. Sena abre el mapa. «El camino es corto y caminamos» escribe. Se hace de tarde y volvemos a casa.",
]

GLOSARIO = [
    ("açmak", "abrir"),
    ("adam", "hombre"),
    ("akmak", "fluir"),
    ("artmak", "aumentar"),
    ("ayak", "pie"),
    ("az", "poco"),
    ("binmek", "subir"),
    ("cadde", "calle"),
    ("cam", "cristal, ventanilla"),
    ("durak", "parada"),
    ("durmak", "parar, quedarse"),
    ("el", "mano"),
    ("geçmek", "pasar"),
    ("girmek", "entrar"),
    ("gülmek", "reír"),
    ("harita", "mapa"),
    ("hayır", "no"),
    ("inmek", "bajar"),
    ("iskele", "muelle"),
    ("istasyon", "estación"),
    ("kalabalık", "gente, lleno"),
    ("kaldırım", "acera"),
    ("kalkmak", "salir, zarpar"),
    ("kısa", "corto"),
    ("köprü", "puente"),
    ("metro", "metro"),
    ("nere", "dónde"),
    ("sallamak", "agitar, saludar"),
    ("şoför", "conductor"),
    ("taksi", "taxi"),
    ("trafik", "tráfico"),
    ("tramvay", "tranvía"),
    ("vapur", "barco, vapor"),
    ("yavaş", "despacio"),
    ("yazmak", "escribir"),
    ("yer", "sitio"),
    ("yol", "camino"),
    ("yakın", "cerca"),
    ("yürümek", "caminar"),
]

# a→ı, t→d, ö→ü, vocal final.
PARADIGMA = ["yaz", "git", "gör", "yürü"]
NEGATIVOS = [
    ("gel", "o"),
    ("bin", "ben"),
    ("otur", "o"),
    ("git", "biz"),
    ("bak", "sen"),
    ("gör", "onlar"),
    ("yürü", "onlar"),
]
PERSONAS = ["ben", "sen", "o", "biz", "siz", "onlar"]
COLA = {"ben": "um", "sen": "sun", "o": "", "biz": "uz", "siz": "sunuz", "onlar": "lar"}
HIGH = {"a": "ı", "ı": "ı", "e": "i", "i": "i", "o": "u", "u": "u", "ö": "ü", "ü": "ü"}
VOCEA_T = {"git", "et"}

TRANS = [
    (
        "tr_01",
        "En «Otobüs gelmiyor.», cambia gelmek por gitmek.",
        "Otobüs gitmiyor.",
        "git",
        "gel acaba en e: gelmiyor. git acaba en i y ante la m la t no pasa a d: gitmiyor.",
    ),
    (
        "tr_02",
        "En «Kalabalık artıyor.», cambia artmak por inmek.",
        "Kalabalık iniyor.",
        "in",
        "art acaba en a, así que delante de -yor va ı: artıyor. in acaba en i: iniyor.",
    ),
    (
        "tr_03",
        "En «Bir taksi geçiyor ama binmiyorum, çünkü param az.», cambia geçmek por durmak.",
        "Bir taksi duruyor ama binmiyorum, çünkü param az.",
        "dur",
        "geç acaba en e: geçiyor. dur acaba en u: duruyor. binmiyorum no cambia.",
    ),
    (
        "tr_04",
        "En «Sena gülüyor.», cambia gülmek por bakmak.",
        "Sena bakıyor.",
        "bak",
        "gül acaba en ü: gülüyor. bak acaba en a: bakıyor.",
    ),
    (
        "tr_05",
        "En «Bir vapur kalkıyor.», cambia kalkmak por gelmek.",
        "Bir vapur geliyor.",
        "gel",
        "kalk acaba en a: kalkıyor. gel acaba en e: geliyor.",
    ),
    (
        "tr_06",
        "En «Vapur iskelede duruyor.», cambia durmak por beklemek.",
        "Vapur iskelede bekliyor.",
        "bekle",
        "dur acaba en u: duruyor. bekle acaba en vocal e, y esa e se hace i: bekliyor.",
    ),
    (
        "tr_07",
        "En «Biz kaldırımda bekliyoruz.», cambia beklemek por yürümek.",
        "Biz kaldırımda yürüyoruz.",
        "yürü",
        "bekle acaba en e: bekliyoruz. yürü acaba en ü, que ya es la vocal alta: yürüyoruz.",
    ),
    (
        "tr_08",
        "En «Akşam oluyor ve eve dönüyoruz.», cambia dönmek por gitmek.",
        "Akşam oluyor ve eve gidiyoruz.",
        "git",
        "dön acaba en ö: dönüyoruz. git acaba en i y la t pasa a d ante vocal: gidiyoruz.",
    ),
]

PREG = [
    ("preg_01", "Rubén nerede duruyor?", ["Evde", "Durakta", "İskelede", "Parkta"], "b", "Está en la parada."),
    ("preg_02", "Nereye gidiyor?", ["Eve", "İstasyona", "Köye", "Ofise"], "b", "Va a la estación."),
    ("preg_03", "Taksiye biniyor mu?", ["Evet", "Hayır", "Sena biniyor", "Şoför iniyor"], "b", "Pasa un taxi y no sube."),
    ("preg_04", "Metroda yer var mı?", ["Var", "Yok", "Az", "Bir"], "b", "En el metro no hay sitio."),
    ("preg_05", "Köprüden ne geçiyor?", ["Metro", "Tramvay", "Vapur", "Taksi"], "b", "El tranvía pasa por el puente."),
    ("preg_06", "Sena nerede bekliyor?", ["Durakta", "Kapıda", "Metroda", "Caddede"], "b", "Espera en la puerta."),
    ("preg_07", "Vapur nerede duruyor?", ["Köprüde", "Durakta", "İskelede", "Evde"], "c", "El barco está en el muelle."),
    ("preg_08", "Akşam ne yapıyorlar?", ["Vapura biniyorlar", "Eve dönüyorlar", "Ofiste oturuyorlar", "Parkta yürüyorlar"], "b", "Se hace de tarde y vuelven a casa."),
]


def last_vowel(word: str) -> str:
    for ch in reversed(word):
        low = ch.lower()
        if low in "aeıioöuü":
            return low
    raise ValueError(word)


def forma_iyor(stem: str, persona: str, negativo: bool = False) -> str:
    alta = HIGH[last_vowel(stem)]
    if negativo:
        cuerpo = stem + "m" + alta + "yor"
    elif stem[-1] in "aeıioöuü":
        base = stem if stem[-1] == alta else stem[:-1] + alta
        cuerpo = base + "yor"
    else:
        base = stem[:-1] + "d" if stem in VOCEA_T else stem
        cuerpo = base + alta + "yor"
    return cuerpo + COLA[persona]


def explicar_forma(stem: str, persona: str, negativo: bool, respuesta: str) -> str:
    lv = last_vowel(stem)
    alta = HIGH[lv]
    if negativo and stem in VOCEA_T:
        nucleo = f"{stem} acaba en {lv}. Ante la m la t no pasa a d."
    elif not negativo and stem in VOCEA_T:
        nucleo = f"{stem} acaba en {lv}, así que delante de -yor va {alta}, y la t pasa a d ante vocal."
    elif stem[-1] in "aeıioöuü" and not negativo:
        nucleo = f"{stem} acaba en vocal {lv}. Esa vocal se hace {alta} delante de -yor."
    elif stem[-1] in "aeıioöuü" and negativo:
        nucleo = f"{stem} acaba en vocal {lv}. En la negación esa vocal se queda y entra m{alta}."
    else:
        nucleo = f"{stem} acaba en {lv}, así que delante de -yor va {alta}."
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
        "durakta": e("durak", "en la parada", "locativo · k sorda, t"),
        "duruyorum": e("durmak", "estoy parado", "-iyor · 1.ª sg. · u"),
        "ve": e("ve", "y"),
        "otobüse": e("otobüs", "al autobús", "dativo · ü → e"),
        "bakıyorum": e("bakmak", "miro", "-iyor · 1.ª sg. · a → ı"),
        "otobüs": e("otobüs", "autobús"),
        "gelmiyor": e("gelmek", "no viene", "negación · -iyor · e → i"),
        "sena": e("Sena", "Sena"),
        "nereye": e("nere", "adónde", "dativo"),
        "gidiyorsun": e("gitmek", "vas", "-iyor · 2.ª sg. · t → d"),
        "yazıyor": e("yazmak", "escribe", "-iyor · 3.ª sg. · a → ı"),
        "istasyona": e("istasyon", "a la estación", "dativo · o → a"),
        "gidiyorum": e("gitmek", "voy", "-iyor · 1.ª sg. · t → d"),
        "ama": e("ama", "pero"),
        "yavaş": e("yavaş", "despacio"),
        "yürüyorum": e("yürümek", "camino", "-iyor · 1.ª sg. · ü"),
        "yazıyorum": e("yazmak", "escribo", "-iyor · 1.ª sg. · a → ı"),
        "kalabalık": e("kalabalık", "gente, lleno"),
        "artıyor": e("artmak", "aumenta", "-iyor · a → ı"),
        "bir": e("bir", "un, una"),
        "taksi": e("taksi", "taxi"),
        "geçiyor": e("geçmek", "pasa", "-iyor · e → i"),
        "binmiyorum": e("binmek", "no subo", "negación · -iyor · 1.ª sg."),
        "çünkü": e("çünkü", "porque"),
        "param": e("para", "mi dinero", "posesivo 1.ª sg."),
        "az": e("az", "poco"),
        "şoför": e("şoför", "conductor"),
        "bakıyor": e("bakmak", "mira", "-iyor · 3.ª sg. · a → ı"),
        "bekliyor": e("beklemek", "espera", "-iyor · e → i"),
        "diyorum": e("demek", "digo", "-iyor · 1.ª sg."),
        "metro": e("metro", "metro"),
        "geliyor": e("gelmek", "viene", "-iyor · e → i"),
        "biniyorum": e("binmek", "subo", "-iyor · 1.ª sg."),
        "metroda": e("metro", "en el metro", "locativo · o → a"),
        "yer": e("yer", "sitio"),
        "yok": e("yok", "no hay"),
        "ayakta": e("ayak", "de pie", "locativo · k sorda, t"),
        "haritaya": e("harita", "al mapa", "dativo · y de unión"),
        "istasyon": e("istasyon", "estación"),
        "yakında": e("yakın", "cerca", "locativo · ı → a"),
        "iniyor": e("inmek", "baja", "-iyor · i"),
        "musun": e("mi", "¿…?", "pregunta · 2.ª sg. · o → u"),
        "evet": e("evet", "sí"),
        "iniyorum": e("inmek", "bajo", "-iyor · 1.ª sg."),
        "duruyor": e("durmak", "está parado", "-iyor · u"),
        "ben": e("ben", "yo"),
        "biz": e("biz", "nosotros"),
        "sonra": e("sonra", "luego"),
        "durağa": e("durak", "a la parada", "dativo · k → ğ"),
        "yürüyorum": e("yürümek", "camino", "-iyor · 1.ª sg."),
        "tramvay": e("tramvay", "tranvía"),
        "köprüden": e("köprü", "por el puente", "ablativo · ü → e"),
        "tramvaya": e("tramvay", "al tranvía", "dativo · a"),
        "camdan": e("cam", "por la ventanilla", "ablativo · a"),
        "trafik": e("trafik", "tráfico"),
        "akıyor": e("akmak", "fluye", "-iyor · a → ı"),
        "köprüde": e("köprü", "en el puente", "locativo · ü → e"),
        "misin": e("mi", "¿…?", "pregunta · 2.ª sg. · e → i"),
        "geçiyorum": e("geçmek", "paso", "-iyor · 1.ª sg. · e → i"),
        "rüzgâr": e("rüzgâr", "viento"),
        "giriyor": e("girmek", "entra", "-iyor · i"),
        "adam": e("adam", "hombre"),
        "arıyor": e("aramak", "busca", "-iyor · a → ı"),
        "oturmuyor": e("oturmak", "no se sienta", "negación · -iyor · u"),
        "de": e("de", "también"),
        "oturmuyorum": e("oturmak", "no me siento", "negación · -iyor · 1.ª sg."),
        "istasyonda": e("istasyon", "en la estación", "locativo · o → a"),
        "kapıda": e("kapı", "en la puerta", "locativo · ı → a"),
        "el": e("el", "mano"),
        "sallıyor": e("sallamak", "saluda", "-iyor · a → ı"),
        "seni": e("sen", "te", "acusativo"),
        "görüyorum": e("görmek", "veo", "-iyor · 1.ª sg. · ö → ü"),
        "gülüyor": e("gülmek", "se ríe", "-iyor · ü"),
        "yürüyorsun": e("yürümek", "caminas", "-iyor · 2.ª sg. · ü"),
        "vapur": e("vapur", "barco"),
        "kalkıyor": e("kalkmak", "sale", "-iyor · a → ı"),
        "iskelede": e("iskele", "en el muelle", "locativo · e"),
        "vapura": e("vapur", "al barco", "dativo · u → a"),
        "mı": e("mi", "¿…?", "pregunta · a → ı"),
        "biniyoruz": e("binmek", "subimos", "-iyor · 1.ª pl."),
        "hayır": e("hayır", "no"),
        "binmiyoruz": e("binmek", "no subimos", "negación · -iyor · 1.ª pl."),
        "taksiye": e("taksi", "al taxi", "dativo · i → e"),
        "durmuyor": e("durmak", "no para", "negación · -iyor · u"),
        "caddeyi": e("cadde", "la calle", "acusativo · y de unión · e → i"),
        "kaldırımda": e("kaldırım", "en la acera", "locativo · ı → a"),
        "bekliyoruz": e("beklemek", "esperamos", "-iyor · 1.ª pl. · e → i"),
        "haritayı": e("harita", "el mapa", "acusativo · y de unión · a → ı"),
        "açıyor": e("açmak", "abre", "-iyor · a → ı"),
        "yol": e("yol", "camino"),
        "kısa": e("kısa", "corto"),
        "yürüyoruz": e("yürümek", "caminamos", "-iyor · 1.ª pl. · ü"),
        "akşam": e("akşam", "por la tarde"),
        "oluyor": e("olmak", "se hace", "-iyor · o → u"),
        "eve": e("ev", "a casa", "dativo · e"),
        "dönüyoruz": e("dönmek", "volvemos", "-iyor · 1.ª pl. · ö → ü"),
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
  <title>Día 3.2 · Durakta · -iyor</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500;9..144,650&family=Nunito:wght@500;700&family=Source+Serif+4:opsz,wght@8..60,500;8..60,600&display=swap" rel="stylesheet" />
  <link rel="stylesheet" href="../programa/academy.css" />
</head>
<body>
  <header class="sheet-head">
    <p class="kicker">Turkish Academy · Día 3.2 · Mensajes · Ciudad y transporte</p>
    <h1>Durakta</h1>
    <p class="clock">0:00 a 0:15 esta página. 0:15 a 0:40 la historia. La traducción va al final: se mira después.</p>
  </header>

  <section class="intro">
    <h2>Antes de leer · -iyor</h2>
{intro}
  </section>

  <section class="lectura page-break">
  <div class="lectura-grid">
  <section class="story" lang="tr">
    <h2>Durakta</h2>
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
    <p class="note">Léela cuando hayas entendido el turco, no antes. Rubén escribe a Sena por el camino.</p>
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
        "instruccion": "Escribe la forma negativa. La negación va delante de -yor y su vocal sigue a la raíz: gelmiyor, bakmıyor, oturmuyor. Ante esa m, la t de git no pasa a d: gitmiyoruz.",
    },
    "transformacion": {
        "titulo": "3 · Transformación",
        "instruccion": "Cambia solo el verbo indicado. El resto de la frase se queda. Mira la vocal alta y, si el verbo es gitmek, si la t pasa a d.",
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
        self.c.setTitle("Día 3.2 · Práctica · -iyor")
        self.c.setAuthor("Turkish Academy")

    def new_page(self, first=False):
        if not first:
            self.c.showPage()
        self.page += 1
        self.c.setFillColor(gp.PAPER)
        self.c.rect(0, 0, gp.PAGE_W, gp.PAGE_H, fill=1, stroke=0)
        self.c.setFillColor(gp.SAGE)
        self.c.setFont("Sans", 8)
        self.c.drawString(gp.ML, 22, "Turkish Academy · Día 3.2 · -iyor")
        self.c.drawRightString(gp.PAGE_W - gp.MR, 22, str(self.page))
        self.y = gp.PAGE_H - 36


def draw(filas: list[dict], path: Path) -> int:
    sheet = Hoja(path)
    sheet.heading("TURKISH ACADEMY  ·  DÍA 3.2  ·  PRÁCTICA", "-iyor")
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
        "yaz": ["yazıyorum", "yazıyorsun", "yazıyor", "yazıyoruz", "yazıyorsunuz", "yazıyorlar"],
        "git": ["gidiyorum", "gidiyorsun", "gidiyor", "gidiyoruz", "gidiyorsunuz", "gidiyorlar"],
        "gör": ["görüyorum", "görüyorsun", "görüyor", "görüyoruz", "görüyorsunuz", "görüyorlar"],
        "yürü": ["yürüyorum", "yürüyorsun", "yürüyor", "yürüyoruz", "yürüyorsunuz", "yürüyorlar"],
    }
    for stem, formas in esperadas.items():
        for persona, forma in zip(PERSONAS, formas):
            if forma_iyor(stem, persona) != forma:
                raise SystemExit(f"{stem} {persona}: {forma_iyor(stem, persona)} != {forma}")
    negativas = {
        ("gel", "o"): "gelmiyor",
        ("bin", "ben"): "binmiyorum",
        ("otur", "o"): "oturmuyor",
        ("git", "biz"): "gitmiyoruz",
        ("bak", "sen"): "bakmıyorsun",
        ("gör", "onlar"): "görmüyorlar",
        ("yürü", "onlar"): "yürümüyorlar",
    }
    for (stem, persona), forma in negativas.items():
        if forma_iyor(stem, persona, True) != forma:
            raise SystemExit(f"neg {stem}: {forma_iyor(stem, persona, True)} != {forma}")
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
    prohibidas = re.findall(
        r"\b(için|ile|kadar|gibi|göre)\b|(miş|mış|muş|müş)|(meden|madan)\b|(erek|arak)\b",
        texto,
    )
    if prohibidas:
        raise SystemExit(f"gramática no estudiada: {prohibidas}")
    sospechosos = []
    for token in re.findall(r"[A-Za-zÇĞİÖŞÜçğıöşüâîû']+", texto):
        bajo = token.lower()
        if bajo.endswith(("ince", "ınca", "unce", "unca", "ip", "ıp", "up", "üp", "ken")):
            sospechosos.append(token)
    if sospechosos:
        raise SystemExit(f"revisar sufijos: {sospechosos}")


def actualizar_estado() -> None:
    path = ROOT / "programa" / "estado.json"
    estado = json.loads(path.read_text(encoding="utf-8"))
    if not estado.get("dia_3_2_escrito"):
        estado["frases_escritas"] = int(estado["frases_escritas"]) + FRASES
        estado["dia_3_2_escrito"] = True
    estado["foco_drill"] = "-iyor"
    estado["tipo_dia_3_2"] = "mensajes cortos"
    estado["tematica_dia_3_2"] = "ciudad y transporte"
    estado["dia_siguiente"] = (
        "No escribir el día 4 hasta corregir la hoja del día 3.2. "
        "El foco es -iyor. El día 3 se queda como está, con la vocal de delante. "
        "La armonía del día 2 quedó en medio."
    )
    path.write_text(json.dumps(estado, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    filas = items()
    comprobar(filas)
    DIA.mkdir(parents=True, exist_ok=True)
    LEX.parent.mkdir(parents=True, exist_ok=True)
    (DIA / "historia.html").write_text(html_historia(), encoding="utf-8")
    (DIA / "soluciones.json").write_text(json.dumps(soluciones(filas), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (DIA / "meta.json").write_text(
        json.dumps(
            {
                "fecha": "2026-12-06",
                "tipo": "mensajes cortos",
                "tematica": "ciudad y transporte",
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
