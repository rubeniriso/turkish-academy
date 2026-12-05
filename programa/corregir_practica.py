#!/usr/bin/env python3
"""Lee un PDF relleno del día 1 y escribe dia-01/correccion.md.

Compara cada campo con dia-01/soluciones.json. Si la vocal del sufijo no
cuadra, añade una frase corta. Suma en analitica/fallos.json el tipo más
frecuente y ajusta analitica/progreso.json: sube un nivel del foco si hay
4 fallos o menos y el cierre es «estoy a gusto»; baja un nivel si ese punto
es el error más frecuente. dominado sale del drill. desconocido se explica
desde cero.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
SOLUCIONES = ROOT / "dia-01" / "soluciones.json"
ESTADO = ROOT / "programa" / "estado.json"
PROGRESO = ROOT / "analitica" / "progreso.json"
FALLOS_JSON = ROOT / "analitica" / "fallos.json"
DEFAULT_OUT = ROOT / "dia-01" / "correccion.md"

POCOS = 4
VOWELS = set("aeıioöuüâîû")
ATRAS = set("aıou")
DELANTE = set("eiöü")
CIERRE_QUE_CAMBIA = "estoy a gusto"
ESCALA = ["desconocido", "difícil", "medio", "fácil", "dominado"]
TIPOS_ERROR = [
    "vocal de atrás",
    "vocal de delante",
    "consonante sorda",
    "buffer y",
    "persona del verbo",
]
PUNTO_DEL_TIPO = {
    "vocal de atrás": "armonía vocálica",
    "vocal de delante": "armonía vocálica",
    "consonante sorda": "armonía vocálica",
    "buffer y": "armonía vocálica",
    "persona del verbo": "-iyor",
}
REPITE = {
    "vocal de atrás": "la vocal de atrás",
    "vocal de delante": "la vocal de delante",
    "consonante sorda": "la consonante sorda",
    "buffer y": "el buffer y",
    "persona del verbo": "la persona del verbo",
}

BLOQUES = [
    ("sufijo", "1. Sufijo suelto"),
    ("paradigma", "2. Paradigma de -yor"),
    ("transformacion", "3. Transformación"),
    ("comprension", "4. Comprensión"),
    ("cierre", "5. Cierre"),
]

def tr_fold(text: str) -> str:
    return (
        text.replace("İ", "i")
        .replace("I", "ı")
        .replace("Ş", "ş")
        .replace("Ğ", "ğ")
        .replace("Ü", "ü")
        .replace("Ö", "ö")
        .replace("Ç", "ç")
        .replace("Â", "â")
        .replace("Î", "î")
        .replace("Û", "û")
        .lower()
    )


def normalizar(text: str, tipo: str) -> str:
    text = tr_fold(text or "")
    text = text.replace("’", "'").replace("‘", "'").replace("`", "'")
    text = re.sub(r"\s+", " ", text).strip()
    if tipo == "comprensión":
        text = text.strip("().")
        return text
    if tipo == "cierre":
        return text.rstrip(".").strip()
    text = text.replace(",", "")
    text = text.rstrip(".").strip()
    text = re.sub(r"\s+", " ", text).strip()
    return text


def esqueleto(text: str) -> str:
    folded = tr_fold(text)
    return "".join(
        ch for ch in folded if ch not in VOWELS and (ch.isalnum() or ch == "'")
    )


def vocales(text: str) -> str:
    return "".join(ch for ch in tr_fold(text) if ch in VOWELS)


def vocal_no_cuadra(esperado: str, escrito: str, raiz: str = "") -> bool:
    if not (escrito or "").strip():
        return False
    exp = normalizar(str(esperado), "sufijo")
    got = normalizar(escrito, "sufijo")
    if not got or exp == got:
        return False
    raiz_n = normalizar(raiz, "sufijo") if raiz else ""
    if raiz_n and exp.startswith(raiz_n) and got.startswith(raiz_n):
        return vocales(exp[len(raiz_n) :]) != vocales(got[len(raiz_n) :])
    return esqueleto(exp) == esqueleto(got) and vocales(exp) != vocales(got)


def clase_vocal(vocal: str) -> str | None:
    if vocal in ATRAS:
        return "vocal de atrás"
    if vocal in DELANTE:
        return "vocal de delante"
    return None


def vocal_antes_de_yor(word: str) -> str:
    i = word.find("yor")
    if i <= 0:
        return ""
    prev = word[i - 1]
    return prev if prev in VOWELS else ""


def cortar_raiz(word: str, raiz: str) -> str | None:
    if raiz and word.startswith(raiz):
        return word[len(raiz) :]
    cambios = {"k": "ğ", "p": "b", "ç": "c", "t": "d"}
    if raiz and raiz[-1] in cambios:
        alt = raiz[:-1] + cambios[raiz[-1]]
        if word.startswith(alt):
            return word[len(alt) :]
    return None


def es_consonante_sorda(esperado: str, escrito: str) -> bool:
    if esperado == escrito:
        return False
    def plana(text: str) -> str:
        return text.replace("ğ", "k").replace("d", "t")
    return plana(esperado) == plana(escrito)


def tipo_de_error(spec: dict, escrito: str) -> str | None:
    esperado = spec.get("respuesta")
    bloque = spec.get("bloque") or ""
    if esperado is None or bloque in {"comprension", "cierre"}:
        return None
    if not (escrito or "").strip():
        return None
    exp = normalizar(str(esperado), "sufijo")
    got = normalizar(escrito, "sufijo")
    if exp == got:
        return None
    vocal_esp = spec.get("vocal") or ""
    if bloque == "paradigma":
        ev = vocal_antes_de_yor(exp)
        gv = vocal_antes_de_yor(got)
        if ev and gv and ev != gv:
            return clase_vocal(ev) or clase_vocal(vocal_esp)
        if ev and not gv:
            return clase_vocal(ev) or "persona del verbo"
        if vocales(exp) == vocales(got) and es_consonante_sorda(exp, got):
            return "consonante sorda"
        return "persona del verbo"
    raiz = normalizar(spec.get("raiz") or "", "sufijo")
    resto_esp = cortar_raiz(exp, raiz)
    resto_got = cortar_raiz(got, raiz)
    if resto_esp is not None and resto_got is not None:
        if vocales(resto_esp) != vocales(resto_got):
            return clase_vocal(vocal_esp) or clase_vocal(vocales(resto_esp)[-1:] or "")
        if ("y" in resto_esp) != ("y" in resto_got):
            return "buffer y"
        if es_consonante_sorda(resto_esp, resto_got) or es_consonante_sorda(exp, got):
            return "consonante sorda"
        if resto_esp.replace("'", "") == resto_got.replace("'", ""):
            return None
        return clase_vocal(vocal_esp)
    if vocales(exp) != vocales(got):
        return clase_vocal(vocal_esp)
    if ("y" in exp) != ("y" in got):
        return "buffer y"
    if es_consonante_sorda(exp, got):
        return "consonante sorda"
    return clase_vocal(vocal_esp)


def valor_campo(fields, name: str) -> str:
    if not fields or name not in fields:
        return ""
    raw = fields[name].get("/V")
    if raw is None:
        return ""
    return str(raw).strip()


def foco_actual() -> str:
    estado = json.loads(ESTADO.read_text(encoding="utf-8"))
    return estado.get("foco_drill") or "armonía vocálica"


def foco_que_sigue(actual: str, niveles: dict, exito: bool) -> str:
    if not exito:
        return actual
    estado = json.loads(ESTADO.read_text(encoding="utf-8"))
    focos = estado.get("focos_restantes") or []
    if actual not in focos:
        return actual
    for nombre in focos[focos.index(actual) + 1 :]:
        if niveles.get(nombre) != "dominado":
            return nombre
    return actual


def mover_nivel(nivel: str, delta: int) -> str:
    if nivel not in ESCALA:
        return nivel
    i = ESCALA.index(nivel)
    return ESCALA[min(max(i + delta, 0), len(ESCALA) - 1)]


def ganador(conteo: Counter, orden: list[str]) -> str | None:
    if not conteo:
        return None
    tope = max(conteo.values())
    for nombre in orden:
        if conteo.get(nombre) == tope:
            return nombre
    return None


def aplicar_analitica(datos: dict, progreso_path: Path, fallos_path: Path) -> str:
    progreso = json.loads(progreso_path.read_text(encoding="utf-8"))
    fallos_acum = json.loads(fallos_path.read_text(encoding="utf-8"))
    for tipo in TIPOS_ERROR:
        fallos_acum.setdefault(tipo, 0)
    puntos = progreso.setdefault("puntos", {})
    foco = foco_actual()
    por_error: Counter = datos["por_error"]
    por_punto: Counter = datos["por_punto"]
    tipo = ganador(por_error, TIPOS_ERROR)
    punto = ganador(por_punto, list(puntos))
    exito = datos["fallos"] <= POCOS and normalizar(datos["cierre"], "cierre") == CIERRE_QUE_CAMBIA
    lineas = [f"Fallos: {datos['fallos']}. Pocos fallos son {POCOS} o menos."]
    if tipo:
        fallos_acum[tipo] = int(fallos_acum.get(tipo) or 0) + int(por_error[tipo])
        lineas.append(
            f"Tipo más frecuente: {tipo} ({por_error[tipo]}). "
            f"En fallos.json queda en {fallos_acum[tipo]}."
        )
    else:
        lineas.append("No hay un tipo de error que sumar.")
    subio = False
    if exito and foco in puntos:
        antes = puntos[foco]
        puntos[foco] = mover_nivel(antes, 1)
        subio = puntos[foco] != antes
        lineas.append(f"{foco}: {antes} → {puntos[foco]}.")
        if puntos[foco] == "dominado":
            lineas.append(f"{foco} sale del drill.")
    if punto and punto in puntos and not (exito and punto == foco):
        antes = puntos[punto]
        puntos[punto] = mover_nivel(antes, -1)
        lineas.append(f"{punto}: {antes} → {puntos[punto]}.")
    elif not subio:
        lineas.append(f"{foco} se queda en {puntos.get(foco, 'sin nivel')}.")
    nuevo = foco_que_sigue(foco, puntos, exito)
    if exito:
        lineas.append(
            f"El cierre es «{CIERRE_QUE_CAMBIA}». El foco del día siguiente es {nuevo}."
        )
    else:
        lineas.append(f"El foco del día siguiente sigue siendo {foco}.")
        if tipo:
            lineas.append(f"El drill del día siguiente repite {REPITE.get(tipo, tipo)}.")
    if puntos.get(nuevo) == "desconocido":
        lineas.append(f"{nuevo} se explica desde cero.")
    progreso_path.write_text(
        json.dumps(progreso, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    ordenado = {tipo: int(fallos_acum.get(tipo) or 0) for tipo in TIPOS_ERROR}
    for clave, valor in fallos_acum.items():
        if clave not in ordenado:
            ordenado[clave] = valor
    fallos_path.write_text(
        json.dumps(ordenado, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return " ".join(lineas)


def corregir(pdf_path: Path, soluciones: dict) -> dict:
    fields = PdfReader(str(pdf_path)).get_fields() or {}
    fallos = 0
    por_tipo: Counter = Counter()
    por_error: Counter = Counter()
    por_punto: Counter = Counter()
    secciones = {clave: [] for clave, _ in BLOQUES}
    cierre_escrito = ""

    for fid, spec in soluciones.items():
        escrito = valor_campo(fields, fid)
        tipo = spec.get("tipo") or ""
        esperado = spec.get("respuesta")
        bloque = spec.get("bloque") or "sufijo"
        enunciado = spec.get("enunciado") or fid
        lineas = [f"### {fid} · {enunciado}", f"- Escrito: {escrito if escrito else '(vacío)'}"]
        if esperado is None:
            lineas.append("- Esperado: (se anota, no se puntúa)")
            if fid == "cierre":
                cierre_escrito = escrito
        else:
            lineas.append(f"- Esperado: {esperado}")
            ok = normalizar(escrito, tipo) == normalizar(str(esperado), tipo)
            if not ok:
                fallos += 1
                por_tipo[tipo] += 1
                clase = tipo_de_error(spec, escrito)
                if clase:
                    por_error[clase] += 1
                    por_punto[PUNTO_DEL_TIPO[clase]] += 1
                if tipo not in {"comprensión", "nota", "cierre"} and vocal_no_cuadra(
                    str(esperado), escrito, spec.get("raiz") or ""
                ):
                    frase = (spec.get("explicacion") or "").strip()
                    if frase:
                        lineas.append(f"- {frase}")
        secciones.setdefault(bloque, []).append("\n".join(lineas))

    partes = ["# Corrección · Día 1 · Armonía vocálica", ""]
    for clave, titulo in BLOQUES:
        partes.append(f"## {titulo}")
        partes.append("")
        partes.extend(secciones.get(clave) or ["(sin campos)"])
        partes.append("")
    return {
        "texto": "\n".join(partes),
        "fallos": fallos,
        "cierre": cierre_escrito,
        "por_tipo": por_tipo,
        "por_error": por_error,
        "por_punto": por_punto,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description="Corrige la práctica rellenable del día 1.")
    parser.add_argument("pdf", type=Path, help="PDF relleno")
    parser.add_argument("-o", type=Path, default=DEFAULT_OUT, help="Markdown de salida")
    args = parser.parse_args(argv)
    if not args.pdf.is_file():
        print(f"no está el PDF: {args.pdf}", file=sys.stderr)
        return 1
    soluciones = json.loads(SOLUCIONES.read_text(encoding="utf-8"))
    datos = corregir(args.pdf, soluciones)
    cierre = aplicar_analitica(datos, PROGRESO, FALLOS_JSON)
    texto = datos["texto"] + "## Día siguiente\n\n" + cierre + "\n"
    args.o.parent.mkdir(parents=True, exist_ok=True)
    args.o.write_text(texto, encoding="utf-8")
    print(args.o)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
