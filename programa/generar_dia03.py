#!/usr/bin/env python3
"""Día 3: relato de un fin de semana. El drill repite la vocal de delante."""

from __future__ import annotations

import json
import re
import shutil
import sys
from pathlib import Path

import generar_practica as gp
from generar_dia02 import explicar_sufijo, forma_caso, tr_key, vocal_de

ROOT = Path(__file__).resolve().parents[1]
DIA = ROOT / "dia-03"
OUT = ROOT / "output" / "dia-03"
LEX = ROOT / "programa" / "lexico" / "dia-03.json"
FRASES = 40

PARRAFOS = [
    "Cumartesi denize gittim, çünkü havayı sevdim ve Sena da geldi. Sabah sekizde evden çıktım. Durağa yürüdüm ve otobüse bindim. Otobüste yer vardı ama otobüs kalabalıktı. Sena kapıda durdu ve bana baktı. «Denize mi gidiyoruz?» dedi. «Evet, köprüden geçiyoruz ve sahile iniyoruz» dedim.",
    "Köprü uzundu ve rüzgâr vardı. Köprüden şehri gördüm. Şehir güzeldi ama deniz daha güzeldi. Sahile indik. Kum sıcaktı ve su soğuktu. Sena kumda oturdu. «Gözlerin yorgun mu?» dedi. «Biraz, ama denize girmek istiyorum» dedim.",
    "Suya girdim ve biraz yüzdüm. Su soğuktu ama temizdi. Sena beni kumda bekledi. Sonra çıktım, çünkü üşüdüm. Havluyu aldım ve yüzümü kuruladım. Kuma oturdum. Bir simit aldım, çünkü acıktım. Güneş sıcak oldu ve gözlerimi kapattım.",
    "Sonra müzeye gittik, çünkü yağmur başladı. Müze sahile yakındı. Bilet aldım. Bilet çantadaydı. İçeride sessizdi ve bir film vardı. Filmi sevdik ama uzun değildi. Sena bir çiçek gördü. Çiçek maviydi ve küçüktü.",
    "Akşam köye döndük. Köy küçüktü ve göl yakındı. Gölde bir kayık vardı. Kayık suda durdu. Kayığa bindik ve biraz gittik. Su sakindi. Sena «Yarın yine gelir misin?» dedi. «Evet, pazar yine denize gelirim» dedim. Eve geç döndüm ve hemen yattım.",
]

INTRO = [
    "Ayer <em>et</em> salió <em>etti</em>. <em>et</em> acaba en e, vocal de delante, y el locativo pide esa e: <em>ette</em>. La t sorda se dobla. <em>etti</em> usa la vocal alta i.",
    "La última vocal manda. e, i, ö, ü piden e: <em>denizde</em>, <em>köprüde</em>, <em>gölde</em>, <em>evden</em>, <em>denize</em>, <em>köprüye</em>, <em>şehire</em>. a, ı, o, u piden a: <em>kumda</em>, <em>suda</em>, <em>kayıkta</em>. Ayer <em>balık</em> salió <em>balığı</em>; eso es el acusativo. El dativo es <em>balığa</em>.",
    "La consonante sorda sigue. Si la palabra acaba en p, ç, t, k, f, s, ş o h, la d se escribe t: <em>güneşte</em>, <em>bilette</em>, <em>cepte</em>. <em>beş</em> acaba en ş, así que <em>beşte</em>, no <em>beşde</em>. El dativo no lleva t.",
    "El relato es de algo ya pasado. <em>gittim</em>, <em>çıktım</em> y <em>gördüm</em> ya los conoces. No son el foco. El foco sigue siendo la vocal de delante. Hay cinco fallos y el cierre es «estoy a gusto», así que la armonía no sube.",
]

TRAD = [
    "El sábado fui al mar, porque me gustó el tiempo y Sena también vino. Salí de casa a las ocho de la mañana. Caminé hasta la parada y subí al autobús. En el autobús había sitio, pero el autobús estaba lleno. Sena se quedó en la puerta y me miró. «¿Vamos al mar?» dijo. «Sí, pasamos por el puente y bajamos a la orilla» dije.",
    "El puente era largo y había viento. Desde el puente vi la ciudad. La ciudad era bonita, pero el mar era más bonito. Bajamos a la orilla. La arena estaba caliente y el agua estaba fría. Sena se sentó en la arena. «¿Tienes los ojos cansados?» dijo. «Un poco, pero quiero meterme en el mar» dije.",
    "Me metí en el agua y nadé un poco. El agua estaba fría, pero estaba limpia. Sena me esperó en la arena. Luego salí, porque tenía frío. Cogí la toalla y me sequé la cara. Me senté en la arena. Compré un simit, porque tenía hambre. El sol se puso caliente y cerré los ojos.",
    "Luego fuimos al museo, porque empezó a llover. El museo estaba cerca de la orilla. Compré la entrada. La entrada estaba en el bolso. Dentro estaba en silencio y había una película. Nos gustó la película, pero no era larga. Sena vio una flor. La flor era azul y era pequeña.",
    "Por la tarde volvimos al pueblo. El pueblo era pequeño y el lago estaba cerca. En el lago había una barca. La barca estaba en el agua. Subimos a la barca y avanzamos un poco. El agua estaba en calma. Sena dijo «¿Vienes otra vez mañana?». «Sí, el domingo vuelvo otra vez al mar» dije. Volví a casa tarde y me acosté enseguida.",
]

GLOSARIO = [
    ("acıkmak", "tener hambre"),
    ("almak", "coger, comprar"),
    ("başlamak", "empezar"),
    ("bilet", "entrada"),
    ("binmek", "subir"),
    ("biraz", "un poco"),
    ("çiçek", "flor"),
    ("çünkü", "porque"),
    ("daha", "más"),
    ("deniz", "mar"),
    ("dönmek", "volver"),
    ("durak", "parada"),
    ("durmak", "estar, quedarse"),
    ("evet", "sí"),
    ("film", "película"),
    ("geç", "tarde"),
    ("geçmek", "pasar"),
    ("girmek", "entrar"),
    ("göl", "lago"),
    ("görmek", "ver"),
    ("göz", "ojo"),
    ("güneş", "sol"),
    ("havlu", "toalla"),
    ("hemen", "enseguida"),
    ("inmek", "bajar"),
    ("içeri", "dentro"),
    ("kalabalık", "lleno"),
    ("kayık", "barca"),
    ("köprü", "puente"),
    ("köy", "pueblo"),
    ("kum", "arena"),
    ("kurulamak", "secar"),
    ("küçük", "pequeño"),
    ("mavi", "azul"),
    ("müze", "museo"),
    ("pazar", "domingo"),
    ("sahil", "orilla"),
    ("sekiz", "ocho"),
    ("sessiz", "en silencio"),
    ("sevmek", "gustar, querer"),
    ("simit", "simit, rosca de pan"),
    ("sonra", "luego"),
    ("su", "agua"),
    ("şehir", "ciudad"),
    ("temiz", "limpio"),
    ("uzun", "largo"),
    ("üşümek", "tener frío"),
    ("yağmur", "lluvia"),
    ("yakın", "cerca"),
    ("yatmak", "acostarse"),
    ("yer", "sitio"),
    ("yine", "otra vez"),
    ("yürümek", "caminar"),
    ("yüz", "cara"),
    ("yüzmek", "nadar"),
    ("cumartesi", "sábado"),
]

# locativo, ablativo, dativo. La mayoría acaba en vocal de delante.
SUFIJOS = [
    ("loc_deniz", "deniz", "locativo", False),
    ("loc_kopru", "köprü", "locativo", False),
    ("loc_gol", "göl", "locativo", False),
    ("loc_muze", "müze", "locativo", False),
    ("loc_sahil", "sahil", "locativo", False),
    ("loc_film", "film", "locativo", False),
    ("loc_sehir", "şehir", "locativo", False),
    ("loc_cicek", "çiçek", "locativo", False),
    ("loc_bilet", "bilet", "locativo", False),
    ("loc_goz", "göz", "locativo", False),
    ("loc_gunes", "güneş", "locativo", False),
    ("loc_cep", "cep", "locativo", False),
    ("loc_kum", "kum", "locativo", False),
    ("loc_su", "su", "locativo", False),
    ("loc_kayik", "kayık", "locativo", False),
    ("loc_pazar", "pazar", "locativo", False),
    ("abl_deniz", "deniz", "ablativo", False),
    ("abl_kopru", "köprü", "ablativo", False),
    ("abl_gol", "göl", "ablativo", False),
    ("abl_muze", "müze", "ablativo", False),
    ("abl_sahil", "sahil", "ablativo", False),
    ("abl_sehir", "şehir", "ablativo", False),
    ("abl_gunes", "güneş", "ablativo", False),
    ("abl_ev", "ev", "ablativo", False),
    ("abl_kum", "kum", "ablativo", False),
    ("abl_su", "su", "ablativo", False),
    ("abl_kayik", "kayık", "ablativo", False),
    ("dat_deniz", "deniz", "dativo", False),
    ("dat_kopru", "köprü", "dativo", False),
    ("dat_gol", "göl", "dativo", False),
    ("dat_muze", "müze", "dativo", False),
    ("dat_sahil", "sahil", "dativo", False),
    ("dat_sehir", "şehir", "dativo", False),
    ("dat_su", "su", "dativo", False),
    ("dat_kum", "kum", "dativo", False),
    ("dat_kayik", "kayık", "dativo", False),
]

TRANS = [
    (
        "tr_01",
        "En «Sena kumda oturdu.», cambia kum por sahil.",
        "Sena sahilde oturdu.",
        "transformación",
        "sahil",
        "sahil acaba en i, vocal de delante, y la l no es sorda: sahilde. kum acaba en u y pide a: kumda.",
    ),
    (
        "tr_02",
        "En «Kayık suda durdu.», cambia su por göl.",
        "Kayık gölde durdu.",
        "transformación",
        "göl",
        "göl acaba en ö, vocal de delante: gölde. su acaba en u y pide a: suda.",
    ),
    (
        "tr_03",
        "En «Bilet çantadaydı.», cambia çanta por cep.",
        "Bilet cepteydi.",
        "transformación",
        "cep",
        "cep acaba en e y en p sorda: cepte. Luego entra la y de unión del pasado: cepteydi. çanta acaba en a y pide a: çantada.",
    ),
    (
        "tr_04",
        "En «Gölde bir kayık vardı.», cambia göl por deniz.",
        "Denizde bir kayık vardı.",
        "transformación",
        "deniz",
        "deniz acaba en i, vocal de delante, y la z no es sorda: denizde. Las dos son de delante, así que la vocal no cambia.",
    ),
    (
        "tr_05",
        "En «Akşam köye döndük.», cambia köy por şehir.",
        "Akşam şehire döndük.",
        "transformación",
        "şehir",
        "şehir acaba en i, vocal de delante: şehire. köy acaba en ö y también pide e: köye.",
    ),
    (
        "tr_06",
        "En «Sahile indik.», cambia sahil por köprü.",
        "Köprüye indik.",
        "transformación",
        "köprü",
        "köprü acaba en ü, vocal de delante, y acaba en vocal: entra la y, köprüye. sahil acaba en consonante: sahile, sin y.",
    ),
    (
        "tr_07",
        "En «Otobüste yer vardı ama otobüs kalabalıktı.», cambia otobüs por tren.",
        "Trende yer vardı ama tren kalabalıktı.",
        "transformación",
        "tren",
        "Si la palabra sale dos veces, cambian las dos. tren acaba en e y en n sonora: trende. otobüs acaba en s sorda: otobüste.",
    ),
    (
        "tr_08",
        "En «Denize mi gidiyoruz?», cambia deniz por göl.",
        "Göle mi gidiyoruz?",
        "transformación",
        "göl",
        "göl acaba en ö, vocal de delante: göle. mi no cambia, porque la e de göle también pide mi.",
    ),
]

PREG = [
    ("preg_01", "Cumartesi nereye gitti?", ["Köye", "Denize", "Müzeye", "İşe"], "b"),
    ("preg_02", "Sabah kaçta evden çıktı?", ["Dokuzda", "Sekizde", "Birde", "Beşte"], "b"),
    ("preg_03", "Köprüden ne gördü?", ["Denizi", "Şehri", "Gölü", "Müzeyi"], "b"),
    ("preg_04", "Su nasıldı?", ["Sıcaktı", "Soğuktu ama temizdi", "Yoktu", "Tuzluydu"], "b"),
    ("preg_05", "Ne aldı?", ["Simit", "Balık", "Çay", "Ekmek"], "a"),
    (
        "preg_06",
        "Neden müzeye gittiler?",
        ["Çünkü acıktı", "Çünkü yağmur başladı", "Çünkü otobüs kalabalıktı", "Çünkü Sena geldi"],
        "b",
    ),
    ("preg_07", "Gölde ne vardı?", ["Otobüs", "Kayık", "Film", "Simit"], "b"),
    ("preg_08", "Pazar nereye gelir?", ["Köye", "Denize", "Ofise", "Markete"], "b"),
]

PREG_PORQUE = {
    "preg_01": "Fue al mar. El pueblo y el museo vienen después.",
    "preg_02": "Salió de casa a las ocho: Sekizde.",
    "preg_03": "Desde el puente vio la ciudad: Şehri.",
    "preg_04": "El agua estaba fría, pero limpia.",
    "preg_05": "Compró un simit.",
    "preg_06": "Fueron al museo porque empezó a llover.",
    "preg_07": "En el lago había una barca.",
    "preg_08": "El domingo vuelve al mar.",
}


def entrada(lema: str, es: str, gram: str = "") -> dict:
    item = {"lema": lema, "es": es}
    if gram:
        item["gram"] = gram
    return item


def lexico() -> dict:
    e = entrada
    return {
        "cumartesi": e("cumartesi", "sábado"),
        "denize": e("deniz", "al mar", "dativo · i → e"),
        "gittim": e("gitmek", "fui", "-di · 1.ª sg. · t sorda"),
        "çünkü": e("çünkü", "porque"),
        "havayı": e("hava", "el tiempo", "acusativo · y de unión · a → ı"),
        "sevdim": e("sevmek", "me gustó", "-di · 1.ª sg. · e → i"),
        "ve": e("ve", "y"),
        "sena": e("Sena", "Sena"),
        "da": e("da", "también"),
        "geldi": e("gelmek", "vino", "-di · 3.ª sg. · e → i"),
        "sabah": e("sabah", "por la mañana"),
        "sekizde": e("sekiz", "a las ocho", "locativo · z sonora, d · i → e"),
        "evden": e("ev", "de casa", "ablativo · v sonora, d · e"),
        "çıktım": e("çıkmak", "salí", "-di · 1.ª sg. · k sorda, t · a → ı"),
        "durağa": e("durak", "a la parada", "dativo · k → ğ · a"),
        "yürüdüm": e("yürümek", "caminé", "-di · 1.ª sg. · ü → ü"),
        "otobüse": e("otobüs", "al autobús", "dativo · ü → e"),
        "bindim": e("binmek", "subí", "-di · 1.ª sg. · i → i"),
        "otobüste": e("otobüs", "en el autobús", "locativo · s sorda, t · ü → e"),
        "yer": e("yer", "sitio"),
        "vardı": e("var", "había", "-di · a → ı"),
        "ama": e("ama", "pero"),
        "otobüs": e("otobüs", "autobús"),
        "kalabalıktı": e("kalabalık", "estaba lleno", "-di · k sorda, t · ı"),
        "kapıda": e("kapı", "en la puerta", "locativo · vocal, d · ı → a"),
        "durdu": e("durmak", "se quedó", "-di · 3.ª sg. · u → u"),
        "bana": e("ben", "a mí", "dativo · e → a"),
        "baktı": e("bakmak", "miró", "-di · 3.ª sg. · a → ı"),
        "mi": e("mi", "¿…?", "pregunta · e → i"),
        "gidiyoruz": e("gitmek", "vamos", "-iyor · 1.ª pl. · t → d"),
        "dedi": e("demek", "dijo", "-di · 3.ª sg. · e → i"),
        "evet": e("evet", "sí"),
        "dedim": e("demek", "dije", "-di · 1.ª sg. · e → i"),
        "köprüden": e("köprü", "desde el puente", "ablativo · vocal, d · ü → e"),
        "geçiyoruz": e("geçmek", "pasamos", "-iyor · 1.ª pl. · ç → c"),
        "sahile": e("sahil", "a la orilla", "dativo · i → e"),
        "iniyoruz": e("inmek", "bajamos", "-iyor · 1.ª pl."),
        "köprü": e("köprü", "puente"),
        "uzundu": e("uzun", "era largo", "-di · u → u"),
        "rüzgâr": e("rüzgâr", "viento"),
        "şehri": e("şehir", "la ciudad", "acusativo · i → i"),
        "gördüm": e("görmek", "vi", "-di · 1.ª sg. · ö → ü"),
        "şehir": e("şehir", "ciudad"),
        "güzeldi": e("güzel", "era bonito", "-di · e → i"),
        "deniz": e("deniz", "mar"),
        "daha": e("daha", "más"),
        "indik": e("inmek", "bajamos", "-di · 1.ª pl. · i → i"),
        "kum": e("kum", "arena"),
        "sıcaktı": e("sıcak", "estaba caliente", "-di · k sorda, t · a → ı"),
        "su": e("su", "agua"),
        "soğuktu": e("soğuk", "estaba frío", "-di · k sorda, t · u → u"),
        "kumda": e("kum", "en la arena", "locativo · m sonora, d · u → a"),
        "oturdu": e("oturmak", "se sentó", "-di · 3.ª sg. · u → u"),
        "gözlerin": e("göz", "tus ojos", "plural · posesivo 2.ª sg. · ö → e"),
        "yorgun": e("yorgun", "cansado"),
        "mu": e("mi", "¿…?", "pregunta · u → u"),
        "biraz": e("biraz", "un poco"),
        "girmek": e("girmek", "entrar"),
        "istiyorum": e("istemek", "quiero", "-iyor · 1.ª sg."),
        "suya": e("su", "al agua", "dativo · y de unión · u → a"),
        "girdim": e("girmek", "entré", "-di · 1.ª sg. · i → i"),
        "yüzdüm": e("yüzmek", "nadé", "-di · 1.ª sg. · ü → ü"),
        "temizdi": e("temiz", "estaba limpio", "-di · i → i"),
        "beni": e("ben", "me", "acusativo"),
        "bekledi": e("beklemek", "esperó", "-di · 3.ª sg. · e → i"),
        "sonra": e("sonra", "luego"),
        "çıktım": e("çıkmak", "salí", "-di · 1.ª sg. · k sorda, t · a → ı"),
        "üşüdüm": e("üşümek", "tuve frío", "-di · 1.ª sg. · ü → ü"),
        "havluyu": e("havlu", "la toalla", "acusativo · y de unión · u → u"),
        "aldım": e("almak", "cogí", "-di · 1.ª sg. · a → ı"),
        "yüzümü": e("yüz", "mi cara", "posesivo · acusativo · ü → ü"),
        "kuruladım": e("kurulamak", "me sequé", "-di · 1.ª sg. · a → ı"),
        "kuma": e("kum", "en la arena", "dativo · u → a"),
        "oturdum": e("oturmak", "me senté", "-di · 1.ª sg. · u → u"),
        "bir": e("bir", "un, una"),
        "simit": e("simit", "simit, rosca de pan"),
        "acıktım": e("acıkmak", "tuve hambre", "-di · 1.ª sg. · k sorda, t · a → ı"),
        "güneş": e("güneş", "sol"),
        "sıcak": e("sıcak", "caliente"),
        "oldu": e("olmak", "se puso", "-di · 3.ª sg. · o → u"),
        "gözlerimi": e("göz", "mis ojos", "plural · posesivo · acusativo"),
        "kapattım": e("kapatmak", "cerré", "-di · 1.ª sg. · t sorda · a → ı"),
        "müzeye": e("müze", "al museo", "dativo · y de unión · e"),
        "gittik": e("gitmek", "fuimos", "-di · 1.ª pl. · t sorda"),
        "yağmur": e("yağmur", "lluvia"),
        "başladı": e("başlamak", "empezó", "-di · 3.ª sg. · a → ı"),
        "müze": e("müze", "museo"),
        "yakındı": e("yakın", "estaba cerca", "-di · ı → ı"),
        "bilet": e("bilet", "entrada"),
        "çantadaydı": e("çanta", "estaba en el bolso", "locativo · pasado · y de unión · a → ı"),
        "içeride": e("içeri", "dentro", "locativo · vocal, d · i → e"),
        "sessizdi": e("sessiz", "estaba en silencio", "-di · i → i"),
        "film": e("film", "película"),
        "filmi": e("film", "la película", "acusativo · i → i"),
        "sevdik": e("sevmek", "nos gustó", "-di · 1.ª pl. · e → i"),
        "uzun": e("uzun", "largo"),
        "değildi": e("değil", "no era", "-di · e → i"),
        "çiçek": e("çiçek", "flor"),
        "gördü": e("görmek", "vio", "-di · 3.ª sg. · ö → ü"),
        "maviydi": e("mavi", "era azul", "-di · y de unión · i → i"),
        "küçüktü": e("küçük", "era pequeño", "-di · k sorda, t · ü → ü"),
        "akşam": e("akşam", "por la tarde"),
        "köye": e("köy", "al pueblo", "dativo · ö → e"),
        "döndük": e("dönmek", "volvimos", "-di · 1.ª pl. · ö → ü"),
        "köy": e("köy", "pueblo"),
        "küçüktü": e("küçük", "era pequeño", "-di · k sorda, t · ü → ü"),
        "göl": e("göl", "lago"),
        "gölde": e("göl", "en el lago", "locativo · l sonora, d · ö → e"),
        "kayık": e("kayık", "barca"),
        "suda": e("su", "en el agua", "locativo · vocal, d · u → a"),
        "kayığa": e("kayık", "a la barca", "dativo · k → ğ · ı → a"),
        "bindik": e("binmek", "subimos", "-di · 1.ª pl. · i → i"),
        "gittik": e("gitmek", "fuimos", "-di · 1.ª pl. · t sorda"),
        "sakindi": e("sakin", "estaba en calma", "-di · i → i"),
        "yarın": e("yarın", "mañana"),
        "yine": e("yine", "otra vez"),
        "gelir": e("gelmek", "viene", "aoristo · e → i"),
        "misin": e("mi", "¿…?", "pregunta · 2.ª sg. · i"),
        "pazar": e("pazar", "domingo"),
        "gelirim": e("gelmek", "vengo, vendré", "aoristo · 1.ª sg."),
        "eve": e("ev", "a casa", "dativo · e"),
        "geç": e("geç", "tarde"),
        "döndüm": e("dönmek", "volví", "-di · 1.ª sg. · ö → ü"),
        "hemen": e("hemen", "enseguida"),
        "yattım": e("yatmak", "me acosté", "-di · 1.ª sg. · t sorda · a → ı"),
    }


def items() -> list[dict]:
    out = []
    for fid, stem, caso, propio in SUFIJOS:
        respuesta = forma_caso(stem, caso, propio)
        out.append(
            {
                "id": fid,
                "enunciado": f"{stem} + {caso}",
                "respuesta": respuesta,
                "tipo": caso,
                "bloque": "sufijo",
                "raiz": stem,
                "vocal": vocal_de(stem),
                "explicacion": explicar_sufijo(stem, caso, respuesta),
            }
        )
    for fid, enunciado, respuesta, tipo, raiz, expl in TRANS:
        out.append(
            {
                "id": fid,
                "enunciado": enunciado,
                "respuesta": respuesta,
                "tipo": tipo,
                "bloque": "transformacion",
                "raiz": raiz,
                "vocal": vocal_de(raiz),
                "explicacion": expl,
            }
        )
    for fid, enunciado, opciones, letra in PREG:
        out.append(
            {
                "id": fid,
                "enunciado": enunciado,
                "opciones": opciones,
                "respuesta": letra,
                "tipo": "comprensión",
                "bloque": "comprension",
                "explicacion": PREG_PORQUE[fid],
            }
        )
    out.append(
        {
            "id": "nota",
            "enunciado": "Nota de comprensión",
            "respuesta": None,
            "tipo": "nota",
            "bloque": "cierre",
            "explicacion": "",
        }
    )
    out.append(
        {
            "id": "cierre",
            "enunciado": "Cómo me veo",
            "respuesta": None,
            "tipo": "cierre",
            "bloque": "cierre",
            "explicacion": "",
        }
    )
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
    filas = "\n".join(
        f"      <div><strong>{lema}</strong><span>{es}</span></div>" for lema, es in glos
    )
    intro = "\n".join(f"    <p>{p}</p>" for p in INTRO)
    cuento = "\n".join(f"    <p>{p}</p>" for p in PARRAFOS)
    trad = "\n".join(f"    <p>{p}</p>" for p in TRAD)
    return f"""<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8" />
  <title>Día 3 · Denizde · Armonía</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500;9..144,650&family=Nunito:wght@500;700&family=Source+Serif+4:opsz,wght@8..60,500;8..60,600&display=swap" rel="stylesheet" />
  <link rel="stylesheet" href="../programa/academy.css" />
</head>
<body>
  <header class="sheet-head">
    <p class="kicker">Turkish Academy · Día 3 · Relato · Fin de semana</p>
    <h1>Denizde</h1>
    <p class="clock">0:00 a 0:15 esta página. 0:15 a 0:40 la historia. La traducción va al final: se mira después.</p>
  </header>

  <section class="intro">
    <h2>Antes de leer · la vocal de delante</h2>
{intro}
  </section>

  <section class="lectura page-break">
  <div class="lectura-grid">
  <section class="story" lang="tr">
    <h2>Denizde</h2>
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
    <p class="note">Léela cuando hayas entendido el turco, no antes. Rubén habla en primera persona, con Sena.</p>
{trad}
  </section>
</body>
</html>
"""


INSTR = {
    "sufijo": {
        "titulo": "1 · Sufijo suelto",
        "instruccion": "Escribe la palabra entera. La vocal sigue a la última vocal: e, i, ö, ü piden e; a, ı, o, u piden a. Si el sufijo es locativo o ablativo y la palabra acaba en p, ç, t, k, f, s, ş o h, la d se escribe t. El dativo no lleva t. Si acaba en vocal, el dativo mete una y.",
    },
    "transformacion": {
        "titulo": "2 · Transformación",
        "instruccion": "Cambia solo la palabra indicada. El resto de la frase se queda. Mira si la palabra nueva pide e o a, y si pide t o d. Si sale dos veces, cambian las dos.",
    },
    "comprension": {
        "titulo": "3 · Comprensión",
        "instruccion": "Escribe la letra de la respuesta.",
    },
    "cierre": {
        "titulo": "4 · Cierre",
        "instruccion": "Escribe la nota sobre 8 y una de estas frases: perdido, lo reconozco, lo uso con pausas, estoy a gusto.",
    },
}


class Hoja(gp.Sheet):
    def __init__(self, path: Path):
        super().__init__(path)
        self.c.setTitle("Día 3 · Práctica · Vocal de delante")
        self.c.setAuthor("Turkish Academy")

    def new_page(self, first=False):
        if not first:
            self.c.showPage()
        self.page += 1
        self.c.setFillColor(gp.PAPER)
        self.c.rect(0, 0, gp.PAGE_W, gp.PAGE_H, fill=1, stroke=0)
        self.c.setFillColor(gp.SAGE)
        self.c.setFont("Sans", 8)
        self.c.drawString(gp.ML, 22, "Turkish Academy · Día 3 · Armonía · vocal de delante")
        self.c.drawRightString(gp.PAGE_W - gp.MR, 22, str(self.page))
        self.y = gp.PAGE_H - 36


def draw(filas: list[dict], path: Path) -> int:
    sheet = Hoja(path)
    sheet.heading("TURKISH ACADEMY  ·  DÍA 3  ·  PRÁCTICA", "La vocal de delante")
    sheet.c.setFillColor(gp.SAGE)
    sheet.c.setFont("Sans", 9.5)
    sheet.c.drawString(gp.ML, sheet.y, "0:40 a 0:55 preguntas.  0:55 a 1:25 drill.  1:25 a 1:30 cierre.")
    sheet.y -= 18
    for clave in ("sufijo", "transformacion", "comprension", "cierre"):
        sheet.block_title(INSTR[clave]["titulo"], INSTR[clave]["instruccion"])
        if clave == "cierre":
            sheet.closing()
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
    for fid, stem, caso, propio in SUFIJOS:
        got = next(i for i in filas if i["id"] == fid)
        if got["respuesta"] != forma_caso(stem, caso, propio):
            raise SystemExit(f"armonía mal calculada en {fid}")
    delante = [fid for fid, stem, _, _ in SUFIJOS if vocal_de(stem) == "e"]
    if len(delante) <= len(SUFIJOS) / 2:
        raise SystemExit("el drill no tiene mayoría de vocal de delante")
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
        if bajo in {"erken"}:
            continue
        if bajo.endswith(("ince", "ınca", "unce", "unca", "ip", "ıp", "up", "üp", "ken")):
            sospechosos.append(token)
    if sospechosos:
        raise SystemExit(f"revisar sufijos: {sospechosos}")


def actualizar_estado() -> None:
    path = ROOT / "programa" / "estado.json"
    estado = json.loads(path.read_text(encoding="utf-8"))
    if estado.get("dia_escrito") == 2:
        estado["frases_escritas"] = int(estado["frases_escritas"]) + FRASES
        estado["dia_escrito"] = 3
    estado["tipo_dia_3"] = "relato de algo ya pasado"
    estado["tematica_dia_3"] = "fin de semana"
    estado["foco_drill"] = "armonía vocálica"
    estado["dia_siguiente"] = (
        "No escribir el día 4 hasta corregir la hoja del día 3. "
        "El foco sigue siendo la armonía vocálica. El drill repite la vocal de delante. "
        "Solo «estoy a gusto» con 4 fallos o menos sube la armonía y pasa el foco a -iyor."
    )
    path.write_text(json.dumps(estado, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    filas = items()
    comprobar(filas)
    DIA.mkdir(parents=True, exist_ok=True)
    LEX.parent.mkdir(parents=True, exist_ok=True)
    (DIA / "historia.html").write_text(html_historia(), encoding="utf-8")
    payload = soluciones(filas)
    (DIA / "soluciones.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (DIA / "meta.json").write_text(
        json.dumps(
            {
                "fecha": "2026-12-06",
                "tipo": "relato de algo ya pasado",
                "tematica": "fin de semana",
                "guia": [
                    "armonia-vocalica",
                    "consonantes",
                    "caso-locativo",
                    "caso-ablativo",
                    "caso-dativo",
                ],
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
    html = (DIA / "historia.html").read_text(encoding="utf-8")
    html = html.replace('href="../programa/academy.css"', 'href="../../programa/academy.css"', 1)
    (OUT / "historia.html").write_text(html, encoding="utf-8")
    shutil.copy(pdf, OUT / "practica.pdf")
    shutil.copy(DIA / "soluciones.json", OUT / "soluciones.json")
    shutil.copy(DIA / "meta.json", OUT / "meta.json")
    actualizar_estado()
    print(f"frases {FRASES}")
    print(f"campos {len(fields)}")
    print(f"paginas {pages}")
    print(f"glosario {len(GLOSARIO)}")
    print(f"delante {sum(1 for _, stem, _, _ in SUFIJOS if vocal_de(stem) == 'e')}/{len(SUFIJOS)}")


if __name__ == "__main__":
    sys.exit(main())
