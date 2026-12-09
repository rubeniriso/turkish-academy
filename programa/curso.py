"""Lo que comparten los scripts de un curso: leer curso.json y ordenar palabras en su alfabeto.

Un curso es una carpeta con curso.json y dias/. El turco está en la raíz del
repositorio; los demás, en cursos/<objetivo>-<origen>/ (docs/nuevo-idioma.md).
"""

from __future__ import annotations

import json
import unicodedata
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
NIVELES = ["A1", "A2", "B1", "B2", "C1", "C2"]
ESCALA = ["desconocido", "difícil", "medio", "fácil", "dominado"]


def leer(p: Path):
    return json.loads(p.read_text(encoding="utf-8"))


def escribir(p: Path, v) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(v, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def cargar(carpeta: Path | str | None = None) -> dict:
    """curso.json de la carpeta (la raíz si no se dice). Sin curso.json, el turco de siempre."""
    p = Path(carpeta or REPO) / "curso.json"
    if p.is_file():
        return leer(p)
    return leer(REPO / "curso.json")


def minusculas(s: str, curso: dict) -> str:
    o = curso.get("objetivo", {})
    for k, v in o.get("minusculas", {}).items():
        s = s.replace(k, v)
    return s.lower()


def clave(s: str, curso: dict):
    """Clave para ordenar en el alfabeto del idioma objetivo. Sin alfabeto, orden Unicode sin tildes."""
    o = curso.get("objetivo", {})
    s = minusculas(s, curso)
    for k, v in o.get("equivalentes", {}).items():
        s = s.replace(k, v)
    alfabeto = o.get("alfabeto")
    if not alfabeto:
        base = "".join(c for c in unicodedata.normalize("NFD", s) if not unicodedata.combining(c))
        return [ord(c) for c in base] + [0] + [ord(c) for c in s]
    return [alfabeto.index(c) if c in alfabeto else 100 + ord(c) for c in s]
