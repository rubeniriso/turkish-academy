#!/usr/bin/env python3
"""Lee un PDF relleno del día 1 y escribe dia-01/correccion.md.

Compara cada campo con dia-01/soluciones.json. Si la vocal del sufijo no
cuadra, añade una frase corta. Al final dice el foco del día siguiente:
cambia solo si hay pocos fallos (4 o menos) y el cierre es «estoy a gusto».
Si no, el foco sigue siendo la armonía y el drill del día 2 repite el tipo
de error más frecuente.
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
DEFAULT_OUT = ROOT / "dia-01" / "correccion.md"

POCOS = 4
VOWELS = set("aeıioöuüâîû")
CIERRE_QUE_CAMBIA = "estoy a gusto"

BLOQUES = [
    ("sufijo", "1. Sufijo suelto"),
    ("paradigma", "2. Paradigma de -yor"),
    ("transformacion", "3. Transformación"),
    ("comprension", "4. Comprensión"),
    ("cierre", "5. Cierre"),
]

TIPO_EN_FRASE = {
    "locativo": "el locativo",
    "ablativo": "el ablativo",
    "dativo": "el dativo",
    "acusativo": "el acusativo",
    "posesivo": "el posesivo",
    "paradigma de -yor": "el paradigma de -yor",
    "comprensión": "la comprensión",
}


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


def valor_campo(fields, name: str) -> str:
    if not fields or name not in fields:
        return ""
    raw = fields[name].get("/V")
    if raw is None:
        return ""
    return str(raw).strip()


def foco_siguiente(fallos: int, cierre: str, por_tipo: Counter) -> str:
    estado = json.loads(ESTADO.read_text(encoding="utf-8"))
    focos = estado["focos_restantes"]
    actual = "armonía vocálica"
    if actual in focos and focos.index(actual) + 1 < len(focos):
        nuevo = focos[focos.index(actual) + 1]
    else:
        nuevo = "-iyor"
    cierre_ok = normalizar(cierre, "cierre") == CIERRE_QUE_CAMBIA
    lineas = [
        f"Fallos: {fallos}. Pocos fallos son {POCOS} o menos.",
    ]
    if fallos <= POCOS and cierre_ok:
        lineas.append(
            f"El cierre es «{CIERRE_QUE_CAMBIA}». El foco del día siguiente es {nuevo}."
        )
        return " ".join(lineas)
    lineas.append(
        "El foco del día siguiente sigue siendo la armonía vocálica."
    )
    if por_tipo:
        tope = max(por_tipo.values())
        tipos = [tipo for tipo, n in por_tipo.items() if n == tope]
        frases = [TIPO_EN_FRASE.get(tipo, tipo) for tipo in tipos]
        if len(frases) == 1:
            lineas.append(f"El drill del día 2 repite {frases[0]}.")
        else:
            lineas.append(
                "El drill del día 2 repite estos tipos, empatados: "
                + ", ".join(frases)
                + "."
            )
    else:
        lineas.append(
            "No hay un tipo de error que destaque. El drill del día 2 sigue en la armonía vocálica."
        )
    return " ".join(lineas)


def corregir(pdf_path: Path, soluciones: dict) -> str:
    fields = PdfReader(str(pdf_path)).get_fields() or {}
    fallos = 0
    por_tipo: Counter = Counter()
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
    partes.append("## Día siguiente")
    partes.append("")
    partes.append(foco_siguiente(fallos, cierre_escrito, por_tipo))
    partes.append("")
    return "\n".join(partes)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Corrige la práctica rellenable del día 1.")
    parser.add_argument("pdf", type=Path, help="PDF relleno")
    parser.add_argument("-o", type=Path, default=DEFAULT_OUT, help="Markdown de salida")
    args = parser.parse_args(argv)
    if not args.pdf.is_file():
        print(f"no está el PDF: {args.pdf}", file=sys.stderr)
        return 1
    soluciones = json.loads(SOLUCIONES.read_text(encoding="utf-8"))
    texto = corregir(args.pdf, soluciones)
    args.o.parent.mkdir(parents=True, exist_ok=True)
    args.o.write_text(texto, encoding="utf-8")
    print(args.o)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
