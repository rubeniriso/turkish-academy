#!/usr/bin/env python3
"""Genera el día 2: historia, léxico, soluciones, PDF y la copia de output/.

El foco sigue siendo la armonía. El drill repite la consonante sorda.
"""

from __future__ import annotations

import json
import re
import shutil
import sys
from pathlib import Path

import generar_practica as gp

ROOT = Path(__file__).resolve().parents[1]
DIA = ROOT / "dia-02"
LEX = ROOT / "programa" / "lexico" / "dia-02.json"
OUT = ROOT / "output" / "dia-02"
ALFABETO = "abcçdefgğhıijklmnoöprsştuüvyz"
FRONT = set("eiöü")
VOICELESS = set("pçtkfsşh")
SOFTEN = {"k": "ğ", "p": "b", "ç": "c"}
FRASES = 40

PARRAFOS = [
    "Sabah dokuzda ofiste çay içiyorum, ama öğlen o çay yetmiyor. Saat birde karnım aç ve Sena da aç. Sena bana bakıyor ve «Bugün lokantaya gidiyor muyuz?» diyor. «Evet, lokantaya gidiyoruz» diyorum, ama otobüse binmiyoruz, çünkü lokanta parka yakın ve hava sıcak. Ceketim sandalyede duruyor. Ceketimi alıyorum, çünkü akşam soğuk olacak, ve saat birde ofisten çıkıyoruz. Otobüs durakta bekliyor ve otobüste yer var, ama biz binmiyoruz, çünkü yol kısa. Parkta yürüyoruz. Sokak sakin ama lokanta kalabalık.",
    "Lokantada yer var, çünkü saat bir, saat bir buçuk değil. Pencere açık ve masaya oturuyoruz. Menüde balık var, tavuk var, et de var, çorba da var. «Ben bir balık, bir çorba ve bir çay istiyorum» diyorum, çünkü eti her gün yemiyorum. Sena «Ben bir tavuk, bir ekmek ve bir çay istiyorum» diyor. Garson tabağı masaya koyuyor, balığı bana veriyor ve tavuğu Sena'ya veriyor. Kaşığımı alıyorum ve çorbayı yiyorum. Çorba sıcak ve güzel, ama biraz tuzlu. Tuz da masada var ama istemiyorum, çünkü balığım zaten tuzlu. Ekmek taze ve Sena ekmeğini kesiyor, sonra bana bir parça veriyor, çünkü ben de istiyorum.",
    "Balığım bitiyor, çorbam da bitiyor ve karnım tok. Hesabı istiyorum. Hesap yirmi beş lira ve param yetiyor. Fişi masaya koyuyorum, ceketimi giyiyorum ve lokantadan çıkıyoruz.",
    "Sena «Ofise dönüyor muyuz?» diyor. «Evet» diyorum, ama önce markete giriyoruz, çünkü evde süt yok ve peynir de yok. Markette süt var. Süt dolapta duruyor ve soğuk. Bir süt, bir peynir ve bir ekmek alıyorum. Kasada parayı veriyorum, fişi alıyorum ve marketten çıkıyorum. Sena parkta bekliyor, çünkü market kalabalık ve çantası da orada. «Çantan ağır mı?» diyor. «Biraz ağır» diyorum, ama taşıyabiliyorum, çünkü süt az.",
    "Saat ikide ofise varıyoruz ve kapıdan giriyoruz. Ofiste bir çay daha içebiliyorum, çünkü lokantada bir bardak yetmedi. Sena masama oturuyor ve gülümsüyor. «Yarın da lokantaya geliyor musun?» diyor. «Evet» diyorum. Yarın saat birde ofisten çıkıyorum, sonra parktan lokantaya yürüyorum. Masamda bir kitap var ama onu şimdi okumuyorum, çünkü karnım tok. İş az ve gün sakin geçecek.",
]

TRAD = [
    "Por la mañana a las nueve tomo un té en la oficina, pero a mediodía ese té no basta. A la una tengo hambre y Sena también. Sena me mira y dice: «¿Vamos hoy al restaurante?» «Sí, vamos al restaurante», digo, pero no subimos al autobús, porque el restaurante está cerca del parque y hace calor. Mi chaqueta está en la silla. Cojo la chaqueta, porque por la tarde hará frío, y a la una salimos de la oficina. El autobús espera en la parada y en el autobús hay sitio, pero nosotros no subimos, porque el camino es corto. Caminamos por el parque. La calle está tranquila, pero el restaurante está lleno.",
    "En el restaurante hay sitio, porque es la una, no la una y media. La ventana está abierta y nos sentamos a la mesa. En la carta hay pescado, hay pollo, también hay carne y también hay sopa. «Yo quiero un pescado, una sopa y un té», digo, porque no como carne todos los días. Sena dice: «Yo quiero un pollo, un pan y un té.» El camarero pone el plato en la mesa, me da el pescado y le da el pollo a Sena. Cojo mi cuchara y como la sopa. La sopa está caliente y rica, pero un poco salada. La sal también está en la mesa, pero no la quiero, porque mi pescado ya está salado. El pan está fresco y Sena corta su pan, luego me da un trozo, porque yo también quiero.",
    "Mi pescado se acaba, mi sopa también, y estoy lleno. Pido la cuenta. La cuenta son veinticinco liras y el dinero me llega. Pongo el ticket en la mesa, me pongo la chaqueta y salimos del restaurante.",
    "Sena dice: «¿Volvemos a la oficina?» «Sí», digo, pero primero entramos en el supermercado, porque en casa no hay leche y tampoco hay queso. En el supermercado hay leche. La leche está en la nevera y está fría. Compro una leche, un queso y un pan. En la caja pago, cojo el ticket y salgo del supermercado. Sena espera en el parque, porque el supermercado está lleno y su bolso también está allí. «¿Pesa tu bolso?» dice. «Pesa un poco», digo, pero puedo llevarlo, porque hay poca leche.",
    "A las dos llegamos a la oficina y entramos por la puerta. En la oficina puedo tomar otro té, porque en el restaurante un vaso no me bastó. Sena se sienta en mi mesa y sonríe. «¿Mañana también vienes al restaurante?» dice. «Sí», digo. Mañana a la una salgo otra vez de la oficina y luego camino desde el parque hasta el restaurante. En mi mesa hay un libro, pero ahora no lo leo, porque estoy lleno. Hay poco trabajo y el día va a pasar tranquilo.",
]

INTRO = [
    "Ayer <em>dokuz</em> salió con e (<em>dokuzde</em>, <em>dokuzden</em>) y <em>otobüs</em> y <em>ofis</em> se quedaron con d (<em>otobüsde</em>, <em>otobüsden</em>, <em>ofisden</em>). El cierre fue «lo uso con pausas», así que la armonía sigue. Hoy el drill repite esa consonante.",
    "Un sufijo que empieza por d mira dos cosas, en este orden. Primero la última vocal: a, ı, o, u piden a; e, i, ö, ü piden e. Después, si la palabra acaba en consonante sorda, esa d se escribe t. Las sordas se recuerdan con <em>fıstıkçı şahap</em>: f, s, t, k, ç, ş, h, p. Si acaba en vocal o en consonante sonora, la d se queda.",
    "En este texto: <em>dokuzda</em> (la z suena, y la u pide a); <em>ofiste</em> y <em>ofisten</em>; <em>otobüste</em>, pero <em>otobüse</em>, porque el dativo no lleva t; <em>durakta</em> y <em>parkta</em>; <em>parktan</em>; <em>dolapta</em> frente a <em>sandalyede</em> y <em>masada</em>; <em>lokantada</em>, <em>lokantadan</em> y <em>lokantaya</em>; <em>markete</em> y <em>marketten</em>; <em>kapıdan</em>. Ante una vocal, la k y la p se ablandan: <em>ekmeğini</em>, <em>kaşığımı</em>, <em>hesabı</em>, <em>tabağı</em>. Ante <em>-te</em> esa k no se toca.",
    "El dativo de <em>ofis</em> es <em>ofise</em>. Ayer se quedó sin la e. Lee hasta el verbo. Rubén habla con Sena y cuentan la comida. La traducción va al final.",
]

GLOSARIO = [
    ("aç", "hambriento"),
    ("ağır", "pesado"),
    ("akşam", "tarde"),
    ("almak", "coger"),
    ("az", "poco"),
    ("bakmak", "mirar"),
    ("balık", "pescado"),
    ("bardak", "vaso"),
    ("beklemek", "esperar"),
    ("beş", "cinco"),
    ("bitmek", "terminarse"),
    ("buçuk", "y media"),
    ("ceket", "chaqueta"),
    ("çay", "té"),
    ("çıkmak", "salir"),
    ("çorba", "sopa"),
    ("dokuz", "nueve"),
    ("dolap", "nevera"),
    ("durak", "parada"),
    ("durmak", "quedarse, estar"),
    ("et", "carne"),
    ("ev", "casa"),
    ("fiş", "ticket"),
    ("garson", "camarero"),
    ("gelmek", "venir"),
    ("girmek", "entrar"),
    ("gitmek", "ir"),
    ("giymek", "ponerse"),
    ("güzel", "rico, bonito"),
    ("gülümsemek", "sonreír"),
    ("gün", "día"),
    ("hava", "tiempo"),
    ("hesap", "cuenta"),
    ("içmek", "beber"),
    ("iki", "dos"),
    ("iş", "trabajo"),
    ("istemek", "querer"),
    ("kaşık", "cuchara"),
    ("kalabalık", "lleno"),
    ("kapı", "puerta"),
    ("karın", "barriga"),
    ("kesmek", "cortar"),
    ("kitap", "libro"),
    ("koymak", "poner"),
    ("kısa", "corto"),
    ("lokanta", "restaurante"),
    ("lira", "lira"),
    ("market", "supermercado"),
    ("menü", "carta"),
    ("okumak", "leer"),
    ("olmak", "ser, estar"),
    ("otobüs", "autobús"),
    ("öğlen", "mediodía"),
    ("para", "dinero"),
    ("park", "parque"),
    ("parça", "trozo"),
    ("sabah", "mañana (temprano)"),
    ("saat", "hora"),
    ("sıcak", "caliente"),
    ("sokak", "calle"),
    ("soğuk", "frío"),
    ("süt", "leche"),
    ("taşımak", "llevar"),
    ("taze", "fresco"),
    ("tabak", "plato"),
    ("tavuk", "pollo"),
    ("tok", "saciado"),
    ("tuz", "sal"),
    ("tuzlu", "salado"),
    ("varmak", "llegar"),
    ("vermek", "dar"),
    ("yakın", "cerca"),
    ("yarın", "mañana (el día siguiente)"),
    ("yer", "sitio"),
    ("yetmek", "bastar"),
    ("yemek", "comer"),
    ("yol", "camino"),
    ("yürümek", "caminar"),
    ("yirmi", "veinte"),
]


def tr_key(word: str):
    folded = word.replace("â", "a").replace("î", "i").replace("û", "u")
    return tuple(ALFABETO.index(ch) if ch in ALFABETO else 100 + ord(ch) for ch in folded)


def last_vowel(word: str) -> str:
    for ch in reversed(word):
        if ch in "aeıioöuü":
            return ch
    raise ValueError(word)


def vocal_de(stem: str) -> str:
    return "e" if last_vowel(stem) in FRONT else "a"


def forma_caso(stem: str, caso: str, propio: bool = False) -> str:
    vocal = vocal_de(stem)
    if caso == "dativo":
        # TDK: şehir, -hri. La i cae ante un sufijo que empieza por vocal.
        if stem == "şehir":
            return "şehre"
        if stem[-1] in "aeıioöuü":
            cuerpo = "y" + vocal
            return f"{stem}'{cuerpo}" if propio else stem + cuerpo
        vocales = [ch for ch in stem.lower() if ch in "aeıioöuüâîû"]
        if stem[-1] in SOFTEN and len(vocales) > 1:
            return stem[:-1] + SOFTEN[stem[-1]] + vocal
        return stem + vocal
    cons = "t" if stem[-1] in VOICELESS else "d"
    cola = cons + vocal + ("n" if caso == "ablativo" else "")
    return stem + cola


def explicar_sufijo(stem: str, caso: str, respuesta: str) -> str:
    lv = last_vowel(stem)
    lado = "adelante" if lv in FRONT else "atrás"
    vocal = vocal_de(stem)
    if caso == "dativo":
        if stem == "şehir":
            return (
                "şehir pierde la i cuando el sufijo empieza por vocal: şehr-. "
                "La última vocal sigue siendo i (adelante), así que el dativo lleva e: şehre. "
                "Igual que ağız → ağzı, burun → burnu."
            )
        extra = ""
        if stem[-1] in "aeıioöuü":
            extra = " Acaba en vocal, así que entra la y de unión."
        elif stem[-1] == "k" and sum(ch in "aeıioöuüâîû" for ch in stem.lower()) > 1:
            extra = " Ante vocal la k se ablanda en ğ."
        elif stem[-1] == "p" and sum(ch in "aeıioöuüâîû" for ch in stem.lower()) > 1:
            extra = " Ante vocal la p se ablanda en b."
        elif stem[-1] in "kpç" and sum(ch in "aeıioöuüâîû" for ch in stem.lower()) == 1:
            extra = " Es monosílabo: la consonante final no se ablanda."
        return (
            f"{stem} acaba en {lv} ({lado}), así que el dativo lleva {vocal}.{extra} "
            f"El dativo no empieza por d y no lleva t: {respuesta}."
        )
    if stem[-1] in VOICELESS:
        cons = f"Acaba en {stem[-1]}, consonante sorda, así que la d pasa a t."
    else:
        cons = "No acaba en consonante sorda, así que la d se queda."
    return (
        f"{stem} acaba en {lv} ({lado}), así que el {caso} lleva {vocal}. "
        f"{cons} {respuesta}."
    )


SUFIJOS = [
    ("loc_ofis", "ofis", "locativo", False),
    ("loc_park", "park", "locativo", False),
    ("loc_ekmek", "ekmek", "locativo", False),
    ("loc_sut", "süt", "locativo", False),
    ("loc_et", "et", "locativo", False),
    ("loc_balik", "balık", "locativo", False),
    ("loc_dolap", "dolap", "locativo", False),
    ("loc_market", "market", "locativo", False),
    ("loc_hesap", "hesap", "locativo", False),
    ("loc_kasik", "kaşık", "locativo", False),
    ("loc_ceket", "ceket", "locativo", False),
    ("loc_fis", "fiş", "locativo", False),
    ("loc_otobus", "otobüs", "locativo", False),
    ("loc_durak", "durak", "locativo", False),
    ("loc_lokanta", "lokanta", "locativo", False),
    ("loc_dokuz", "dokuz", "locativo", False),
    ("loc_ev", "ev", "locativo", False),
    ("loc_masa", "masa", "locativo", False),
    ("abl_ofis", "ofis", "ablativo", False),
    ("abl_otobus", "otobüs", "ablativo", False),
    ("abl_market", "market", "ablativo", False),
    ("abl_ekmek", "ekmek", "ablativo", False),
    ("abl_dolap", "dolap", "ablativo", False),
    ("abl_hesap", "hesap", "ablativo", False),
    ("abl_park", "park", "ablativo", False),
    ("abl_sut", "süt", "ablativo", False),
    ("abl_lokanta", "lokanta", "ablativo", False),
    ("abl_ev", "ev", "ablativo", False),
    ("abl_dokuz", "dokuz", "ablativo", False),
    ("abl_sandalye", "sandalye", "ablativo", False),
    ("dat_ofis", "ofis", "dativo", False),
    ("dat_park", "park", "dativo", False),
    ("dat_market", "market", "dativo", False),
    ("dat_lokanta", "lokanta", "dativo", False),
    ("dat_masa", "masa", "dativo", False),
    ("dat_sena", "Sena", "dativo", True),
    ("dat_ekmek", "ekmek", "dativo", False),
    ("dat_balik", "balık", "dativo", False),
]

TRANS = [
    (
        "tr_01",
        "«Süt dolapta duruyor ve soğuk.» Cambia dolap por masa.",
        "Süt masada duruyor ve soğuk.",
        "locativo",
        "masa",
        "masa acaba en vocal a, así que el locativo lleva da, no ta: masada. dolap acaba en p sorda: dolapta.",
    ),
    (
        "tr_02",
        "«Ceketim sandalyede duruyor.» Cambia sandalye por dolap.",
        "Ceketim dolapta duruyor.",
        "locativo",
        "dolap",
        "dolap acaba en a y en p sorda, así que el locativo es dolapta. sandalye acaba en vocal: sandalyede.",
    ),
    (
        "tr_03",
        "«Yarın saat birde ofisten çıkıyorum, sonra parktan lokantaya yürüyorum.» Cambia ofis por ev.",
        "Yarın saat birde evden çıkıyorum, sonra parktan lokantaya yürüyorum.",
        "ablativo",
        "ev",
        "ev acaba en vocal e, así que el ablativo lleva d: evden. ofis acaba en s sorda: ofisten.",
    ),
    (
        "tr_04",
        "«Markette süt var.» Cambia market por dolap.",
        "Dolapta süt var.",
        "locativo",
        "dolap",
        "dolap acaba en a y en p sorda: dolapta. market acaba en e y en t sorda: markette.",
    ),
    (
        "tr_05",
        "«Parkta yürüyoruz.» Cambia park por ofis.",
        "Ofiste yürüyoruz.",
        "locativo",
        "ofis",
        "ofis acaba en i y en s sorda: ofiste. park acaba en a y en k sorda: parkta. Las dos llevan t.",
    ),
    (
        "tr_06",
        "«Sabah dokuzda ofiste çay içiyorum, ama öğlen o çay yetmiyor.» Cambia dokuz por beş.",
        "Sabah beşte ofiste çay içiyorum, ama öğlen o çay yetmiyor.",
        "locativo",
        "beş",
        "beş acaba en e y en ş sorda: beşte. dokuz acaba en u y en z sonora: dokuzda, no dokuzde ni dokuzta.",
    ),
    (
        "tr_07",
        "«Sabah dokuzda ofiste çay içiyorum, ama öğlen o çay yetmiyor.» Cambia dokuz por sekiz.",
        "Sabah sekizde ofiste çay içiyorum, ama öğlen o çay yetmiyor.",
        "locativo",
        "sekiz",
        "sekiz acaba en i y en z sonora: sekizde. La z no pide t. dokuz pide a, sekiz pide e.",
    ),
    (
        "tr_08",
        "«Evet, lokantaya gidiyoruz» Cambia lokanta por market.",
        "Evet, markete gidiyoruz.",
        "dativo",
        "market",
        "market acaba en e, así que el dativo es markete. El dativo no lleva t. lokanta acaba en vocal: lokantaya.",
    ),
]

PREG = [
    (
        "preg_01",
        "Saat kaçta ofisten çıkıyorlar?",
        ["Dokuzda", "Birde", "İkide", "Beşte"],
        "b",
    ),
    (
        "preg_02",
        "Otobüse biniyorlar mı?",
        ["Evet, biniyorlar", "Hayır, yürüyorlar", "Taksiye biniyorlar", "Evde kalıyorlar"],
        "b",
    ),
    (
        "preg_03",
        "Rubén ne istiyor?",
        ["Tavuk, ekmek ve çay", "Balık, çorba ve çay", "Peynir ve süt", "Et ve ekmek"],
        "b",
    ),
    (
        "preg_04",
        "Sena ne istiyor?",
        ["Balık ve çorba", "Tavuk, ekmek ve çay", "Sadece süt", "Hesap"],
        "b",
    ),
    (
        "preg_05",
        "Süt nerede duruyor?",
        ["Masada", "Dolapta", "Parkta", "Ofiste"],
        "b",
    ),
    (
        "preg_06",
        "Hesap kaç lira?",
        ["On", "Yirmi beş", "Kırk", "Beş"],
        "b",
    ),
    (
        "preg_07",
        "Marketten sonra nereye gidiyorlar?",
        ["Eve", "Lokantaya", "Ofise", "Durağa"],
        "c",
    ),
    (
        "preg_08",
        "Yarın saat birde nereden çıkıyor?",
        ["Evden", "Ofisten", "Marketten", "Parktan"],
        "b",
    ),
]


def entrada(lema: str, es: str, gram: str = "") -> dict:
    item = {"lema": lema, "es": es}
    if gram:
        item["gram"] = gram
    return item


def lexico() -> dict:
    e = entrada
    return {
        "sabah": e("sabah", "por la mañana"),
        "dokuzda": e("dokuz", "a las nueve", "locativo · z sonora, d · u → a"),
        "ofiste": e("ofis", "en la oficina", "locativo · s sorda, t · i → e"),
        "çay": e("çay", "té"),
        "içiyorum": e("içmek", "tomo", "-iyor · 1.ª sg."),
        "ama": e("ama", "pero"),
        "öğlen": e("öğlen", "a mediodía"),
        "o": e("o", "ese"),
        "yetmiyor": e("yetmek", "no basta", "negación · -iyor"),
        "saat": e("saat", "hora"),
        "birde": e("bir", "a la una", "locativo · vocal, d · i → e"),
        "karnım": e("karın", "mi barriga", "posesivo 1.ª sg."),
        "aç": e("aç", "hambriento"),
        "ve": e("ve", "y"),
        "sena": e("Sena", "Sena"),
        "da": e("da", "también"),
        "bana": e("ben", "a mí", "dativo"),
        "bakıyor": e("bakmak", "mira", "-iyor · 3.ª sg."),
        "bugün": e("bugün", "hoy"),
        "lokantaya": e("lokanta", "al restaurante", "dativo · y de unión"),
        "gidiyor": e("gitmek", "va", "-iyor · t → d"),
        "muyuz": e("mi", "¿…?", "pregunta · 1.ª pl. · o → u"),
        "diyor": e("demek", "dice", "-iyor · 3.ª sg."),
        "evet": e("evet", "sí"),
        "gidiyoruz": e("gitmek", "vamos", "-iyor · 1.ª pl. · t → d"),
        "diyorum": e("demek", "digo", "-iyor · 1.ª sg."),
        "otobüse": e("otobüs", "al autobús", "dativo · ü → e"),
        "binmiyoruz": e("binmek", "no subimos", "negación · -iyor · 1.ª pl."),
        "çünkü": e("çünkü", "porque"),
        "lokanta": e("lokanta", "restaurante"),
        "parka": e("park", "al parque", "dativo · a"),
        "yakın": e("yakın", "cerca"),
        "hava": e("hava", "tiempo"),
        "sıcak": e("sıcak", "caliente"),
        "ceketim": e("ceket", "mi chaqueta", "posesivo 1.ª sg. · e → i"),
        "sandalyede": e("sandalye", "en la silla", "locativo · vocal, d"),
        "duruyor": e("durmak", "está", "-iyor · 3.ª sg."),
        "ceketimi": e("ceket", "mi chaqueta", "posesivo · acusativo"),
        "alıyorum": e("almak", "cojo", "-iyor · 1.ª sg. · a → ı"),
        "akşam": e("akşam", "por la tarde"),
        "soğuk": e("soğuk", "frío"),
        "olacak": e("olmak", "será, hará", "-ecek · o → a"),
        "çıkıyoruz": e("çıkmak", "salimos", "-iyor · 1.ª pl. · a → ı"),
        "çıkıyorum": e("çıkmak", "salgo", "-iyor · 1.ª sg. · a → ı"),
        "otobüs": e("otobüs", "autobús"),
        "durakta": e("durak", "en la parada", "locativo · k sorda, t"),
        "bekliyor": e("beklemek", "espera", "-iyor · 3.ª sg."),
        "otobüste": e("otobüs", "en el autobús", "locativo · s sorda, t"),
        "yer": e("yer", "sitio"),
        "var": e("var", "hay"),
        "biz": e("biz", "nosotros"),
        "yol": e("yol", "camino"),
        "kısa": e("kısa", "corto"),
        "parkta": e("park", "en el parque", "locativo · k sorda, t"),
        "yürüyoruz": e("yürümek", "caminamos", "-iyor · 1.ª pl. · ü → ü"),
        "sokak": e("sokak", "calle"),
        "sakin": e("sakin", "tranquilo"),
        "kalabalık": e("kalabalık", "lleno"),
        "lokantada": e("lokanta", "en el restaurante", "locativo · vocal, d"),
        "bir": e("bir", "un, una"),
        "buçuk": e("buçuk", "y media"),
        "değil": e("değil", "no"),
        "pencere": e("pencere", "ventana"),
        "açık": e("açık", "abierta"),
        "masaya": e("masa", "a la mesa", "dativo · y de unión"),
        "oturuyoruz": e("oturmak", "nos sentamos", "-iyor · 1.ª pl."),
        "menüde": e("menü", "en la carta", "locativo · ü → e"),
        "balık": e("balık", "pescado"),
        "tavuk": e("tavuk", "pollo"),
        "et": e("et", "carne"),
        "de": e("de", "también"),
        "çorba": e("çorba", "sopa"),
        "ben": e("ben", "yo"),
        "istiyorum": e("istemek", "quiero", "-iyor · 1.ª sg."),
        "eti": e("et", "la carne", "acusativo · la t no se ablanda"),
        "her": e("her", "cada"),
        "gün": e("gün", "día"),
        "yemiyorum": e("yemek", "no como", "negación · -iyor"),
        "ekmek": e("ekmek", "pan"),
        "garson": e("garson", "camarero"),
        "tabağı": e("tabak", "el plato", "acusativo · k → ğ"),
        "koyuyor": e("koymak", "pone", "-iyor · o → u"),
        "koyuyorum": e("koymak", "pongo", "-iyor · 1.ª sg. · o → u"),
        "balığı": e("balık", "el pescado", "acusativo · k → ğ"),
        "veriyor": e("vermek", "da", "-iyor · 3.ª sg."),
        "veriyorum": e("vermek", "doy", "-iyor · 1.ª sg."),
        "tavuğu": e("tavuk", "el pollo", "acusativo · k → ğ"),
        "sena'ya": e("Sena", "a Sena", "dativo · y de unión"),
        "kaşığımı": e("kaşık", "mi cuchara", "posesivo · acusativo · k → ğ"),
        "çorbayı": e("çorba", "la sopa", "acusativo · y de unión"),
        "yiyorum": e("yemek", "como", "-iyor · 1.ª sg."),
        "güzel": e("güzel", "rico, bonito"),
        "biraz": e("biraz", "un poco"),
        "tuzlu": e("tuzlu", "salado"),
        "tuz": e("tuz", "sal"),
        "masada": e("masa", "en la mesa", "locativo · vocal, d"),
        "istemiyorum": e("istemek", "no quiero", "negación · -iyor"),
        "balığım": e("balık", "mi pescado", "posesivo 1.ª sg. · k → ğ"),
        "zaten": e("zaten", "ya"),
        "taze": e("taze", "fresco"),
        "ekmeğini": e("ekmek", "su pan", "posesivo 3.ª · acusativo · k → ğ"),
        "kesiyor": e("kesmek", "corta", "-iyor · 3.ª sg."),
        "sonra": e("sonra", "luego"),
        "parça": e("parça", "trozo"),
        "bitiyor": e("bitmek", "se acaba", "-iyor"),
        "çorbam": e("çorba", "mi sopa", "posesivo 1.ª sg."),
        "tok": e("tok", "saciado"),
        "hesabı": e("hesap", "la cuenta", "acusativo · p → b"),
        "hesap": e("hesap", "cuenta"),
        "yirmi": e("yirmi", "veinte"),
        "beş": e("beş", "cinco"),
        "lira": e("lira", "lira"),
        "param": e("para", "mi dinero", "posesivo 1.ª sg."),
        "yetiyor": e("yetmek", "alcanza", "-iyor"),
        "fişi": e("fiş", "el ticket", "acusativo"),
        "giyiyorum": e("giymek", "me pongo", "-iyor · 1.ª sg."),
        "lokantadan": e("lokanta", "del restaurante", "ablativo · vocal, d"),
        "ofise": e("ofis", "a la oficina", "dativo · i → e"),
        "dönüyor": e("dönmek", "vuelve", "-iyor · ö → ü"),
        "önce": e("önce", "primero"),
        "market": e("market", "supermercado"),
        "markete": e("market", "al supermercado", "dativo · e"),
        "giriyoruz": e("girmek", "entramos", "-iyor · 1.ª pl."),
        "evde": e("ev", "en casa", "locativo · vocal, d"),
        "süt": e("süt", "leche"),
        "yok": e("yok", "no hay"),
        "peynir": e("peynir", "queso"),
        "markette": e("market", "en el supermercado", "locativo · t sorda"),
        "dolapta": e("dolap", "en la nevera", "locativo · p sorda, t"),
        "kasada": e("kasa", "en la caja", "locativo · vocal, d"),
        "parayı": e("para", "el dinero", "acusativo · y de unión"),
        "marketten": e("market", "del supermercado", "ablativo · t sorda"),
        "çantası": e("çanta", "su bolso", "posesivo 3.ª sg. · s de unión"),
        "orada": e("orada", "allí"),
        "çantan": e("çanta", "tu bolso", "posesivo 2.ª sg."),
        "ağır": e("ağır", "pesado"),
        "mı": e("mi", "¿…?", "pregunta · ı"),
        "taşıyabiliyorum": e("taşımak", "puedo llevar", "-ebil · -iyor"),
        "az": e("az", "poco"),
        "ikide": e("iki", "a las dos", "locativo · vocal, d · i → e"),
        "varıyoruz": e("varmak", "llegamos", "-iyor · 1.ª pl. · a → ı"),
        "kapıdan": e("kapı", "por la puerta", "ablativo · ı → a · d"),
        "daha": e("daha", "más"),
        "içebiliyorum": e("içmek", "puedo tomar", "-ebil · -iyor"),
        "bardak": e("bardak", "vaso"),
        "yetmedi": e("yetmek", "no bastó", "negación · -di"),
        "masama": e("masa", "a mi mesa", "posesivo · dativo"),
        "oturuyor": e("oturmak", "se sienta", "-iyor · 3.ª sg."),
        "gülümsüyor": e("gülümsemek", "sonríe", "-iyor · 3.ª sg."),
        "yarın": e("yarın", "mañana"),
        "geliyor": e("gelmek", "viene", "-iyor"),
        "musun": e("mi", "¿…?", "pregunta · 2.ª sg. · o → u"),
        "ofisten": e("ofis", "de la oficina", "ablativo · s sorda, t"),
        "parktan": e("park", "desde el parque", "ablativo · k sorda, t"),
        "yürüyorum": e("yürümek", "camino", "-iyor · 1.ª sg."),
        "masamda": e("masa", "en mi mesa", "posesivo · locativo · d"),
        "kitap": e("kitap", "libro"),
        "onu": e("o", "lo", "acusativo"),
        "şimdi": e("şimdi", "ahora"),
        "okumuyorum": e("okumak", "no leo", "negación · -iyor"),
        "iş": e("iş", "trabajo"),
        "geçecek": e("geçmek", "va a pasar", "-ecek · e → e"),
    }


def items() -> list[dict]:
    out = []
    for fid, stem, caso, propio in SUFIJOS:
        respuesta = forma_caso(stem, caso, propio)
        visible = "Sena" if propio else stem
        out.append(
            {
                "id": fid,
                "enunciado": f"{visible} + {caso}",
                "respuesta": respuesta,
                "tipo": caso,
                "bloque": "sufijo",
                "raiz": visible,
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
                "explicacion": "",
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
  <title>Día 2 · Lokantada · Armonía</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500;9..144,650&family=Nunito:wght@500;700&family=Source+Serif+4:opsz,wght@8..60,500;8..60,600&display=swap" rel="stylesheet" />
  <link rel="stylesheet" href="../programa/academy.css" />
</head>
<body>
  <header class="sheet-head">
    <p class="kicker">Turkish Academy · Día 2 · Diálogo · Comer y quedar</p>
    <h1>Lokantada</h1>
    <p class="clock">0:00 a 0:15 esta página. 0:15 a 0:40 la historia. La traducción va al final: se mira después.</p>
  </header>

  <section class="intro">
    <h2>Antes de leer · la consonante sorda</h2>
{intro}
  </section>

  <section class="lectura page-break">
  <div class="lectura-grid">
  <section class="story" lang="tr">
    <h2>Lokantada</h2>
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
        "instruccion": "Escribe la palabra entera. Si el sufijo es locativo o ablativo y la palabra acaba en p, ç, t, k, f, s, ş o h, la d se escribe t. Si acaba en vocal o en consonante sonora, se queda la d. La vocal sigue a la última vocal: a, ı, o, u piden a; e, i, ö, ü piden e. El dativo no lleva t.",
    },
    "transformacion": {
        "titulo": "2 · Transformación",
        "instruccion": "Cambia solo la palabra indicada. El resto de la frase se queda. Mira si la palabra nueva pide t o d, y si pide a o e. El dativo no lleva t.",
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
        self.c.setTitle("Día 2 · Práctica · Consonante sorda")
        self.c.setAuthor("Turkish Academy")

    def new_page(self, first=False):
        if not first:
            self.c.showPage()
        self.page += 1
        self.c.setFillColor(gp.PAPER)
        self.c.rect(0, 0, gp.PAGE_W, gp.PAGE_H, fill=1, stroke=0)
        self.c.setFillColor(gp.SAGE)
        self.c.setFont("Sans", 8)
        self.c.drawString(gp.ML, 22, "Turkish Academy · Día 2 · Armonía · consonante sorda")
        self.c.drawRightString(gp.PAGE_W - gp.MR, 22, str(self.page))
        self.y = gp.PAGE_H - 36


def draw(filas: list[dict], path: Path) -> int:
    sheet = Hoja(path)
    sheet.heading("TURKISH ACADEMY  ·  DÍA 2  ·  PRÁCTICA", "La consonante sorda")
    sheet.c.setFillColor(gp.SAGE)
    sheet.c.setFont("Sans", 9.5)
    sheet.c.drawString(gp.ML, sheet.y, "0:40 a 0:55 preguntas.  0:55 a 1:25 drill.  1:25 a 1:30 cierre.")
    sheet.y -= 18
    for clave, titulo in (
        ("sufijo", None),
        ("transformacion", None),
        ("comprension", None),
        ("cierre", None),
    ):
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
    if estado.get("dia_escrito") == 1:
        estado["frases_escritas"] = int(estado["frases_escritas"]) + FRASES
        estado["dia_escrito"] = 2
    estado["tipo_dia_2"] = "diálogo entre dos"
    estado["tematica_dia_2"] = "comer y quedar"
    estado["foco_drill"] = "armonía vocálica"
    estado["dia_siguiente"] = (
        "No escribir el día 3 hasta corregir la hoja del día 2. "
        "El foco sigue siendo la armonía vocálica. El drill repite la consonante sorda. "
        "Solo «estoy a gusto» con 4 fallos o menos cambia el foco."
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
                "fecha": "2026-12-05",
                "tipo": "diálogo entre dos",
                "tematica": "comer y quedar",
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
    actualizar_estado()
    print(f"frases {FRASES}")
    print(f"campos {len(fields)}")
    print(f"paginas {pages}")
    print(f"glosario {len(GLOSARIO)}")


if __name__ == "__main__":
    sys.exit(main())
