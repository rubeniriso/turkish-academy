#!/usr/bin/env python3
"""Crea y comprueba cursos de Language Academy (docs/nuevo-idioma.md).

  programa/crear_curso.py nuevo --objetivo de --origen es --nivel B1 [--meta C1] [--nombre "German Academy"]
      Crea cursos/de-es/ con curso.json y las carpetas vacías, listo para el análisis del idioma.

  programa/crear_curso.py progreso cursos/de-es [--nivel B2] [--forzar]
      Con curriculo.json hecho, escribe analitica/progreso.json, analitica/fallos.json y
      programa/estado.json según el nivel de partida. No pisa un progreso que ya exista sin --forzar.

  programa/crear_curso.py comprobar [cursos/de-es]
      Valida curso.json y curriculo.json, y que cada punto tenga su tema en gramatica/.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from curso import ESCALA, NIVELES, REPO, escribir, leer  # noqa: E402

# Nombres de idioma para los casos más comunes; si falta, se pide con --nombre-objetivo / --nombre-origen.
NOMBRES_ES = {
    "ar": "árabe", "ca": "catalán", "de": "alemán", "el": "griego", "en": "inglés", "es": "español",
    "eu": "euskera", "fr": "francés", "gl": "gallego", "it": "italiano", "ja": "japonés", "ko": "coreano",
    "nl": "neerlandés", "pl": "polaco", "pt": "portugués", "ru": "ruso", "sv": "sueco", "tr": "turco",
    "uk": "ucraniano", "zh": "chino",
}
NOMBRES_EN = {
    "ar": "Arabic", "ca": "Catalan", "de": "German", "el": "Greek", "en": "English", "es": "Spanish",
    "eu": "Basque", "fr": "French", "gl": "Galician", "it": "Italian", "ja": "Japanese", "ko": "Korean",
    "nl": "Dutch", "pl": "Polish", "pt": "Portuguese", "ru": "Russian", "sv": "Swedish", "tr": "Turkish",
    "uk": "Ukrainian", "zh": "Chinese",
}


def validar(v, esquema: str, donde: Path) -> list[str]:
    try:
        import jsonschema
    except ImportError:
        print("aviso: sin jsonschema (pip install jsonschema), no se valida el esquema", file=sys.stderr)
        return []
    s = leer(REPO / "docs" / esquema)
    return [f"{donde}: {'/'.join(map(str, e.path)) or '(raíz)'}: {e.message}"
            for e in jsonschema.Draft202012Validator(s).iter_errors(v)]


def nuevo(a) -> int:
    cid = f"{a.objetivo}-{a.origen}"
    dst = REPO / "cursos" / cid
    if (dst / "curso.json").exists():
        print(f"{dst} ya existe.", file=sys.stderr)
        return 1
    nombre_obj = a.nombre_objetivo or NOMBRES_ES.get(a.objetivo)
    nombre_ori = a.nombre_origen or NOMBRES_ES.get(a.origen)
    if not nombre_obj or not nombre_ori:
        print("No conozco el nombre de algún idioma: pásalo con --nombre-objetivo / --nombre-origen.", file=sys.stderr)
        return 1
    nombre = a.nombre or f"{NOMBRES_EN.get(a.objetivo, a.objetivo.upper())} Academy"
    curso = {
        "formato": "language-academy/curso@1",
        "id": cid,
        "nombre": nombre,
        "siglas": "".join(w[0] for w in nombre.split()[:2]).upper(),
        "descripcion": f"Historias y ejercicios de {nombre_obj} {a.nivel} → {a.meta}",
        "objetivo": {"codigo": a.objetivo, "nombre": nombre_obj},
        "origen": {"codigo": a.origen, "nombre": nombre_ori},
        "nivel": {"inicio": a.nivel, "meta": a.meta},
        "app": {"identificador": f"{a.prefijo}.{a.objetivo}{a.origen}academy", "binario": f"{nombre.lower().replace(' ', '-')}"},
    }
    errores = validar(curso, "curso.schema.json", dst / "curso.json")
    if errores:
        print("\n".join(errores), file=sys.stderr)
        return 1
    escribir(dst / "curso.json", curso)
    for d in ("dias", "gramatica", "analitica", "programa/lexico"):
        (dst / d).mkdir(parents=True, exist_ok=True)
        if not any((dst / d).iterdir()):
            (dst / d / ".gitkeep").touch()
    escribir(dst / "gramatica" / "categorias.json", [])
    plantilla = (REPO / "docs" / "plantilla-idioma.md").read_text(encoding="utf-8")
    (dst / "idioma.md").write_text(
        plantilla.replace("{objetivo}", nombre_obj).replace("{origen}", nombre_ori)
        .replace("{codigo}", a.objetivo).replace("{nivel}", a.nivel).replace("{meta}", a.meta),
        encoding="utf-8")
    print(f"Creado {dst.relative_to(REPO)}. Siguiente paso: el análisis del idioma (docs/nuevo-idioma.md, o /nuevo-idioma en Claude Code o Cursor).")
    return 0


def progreso(a) -> int:
    dst = Path(a.carpeta).resolve()
    curso = leer(dst / "curso.json")
    cur = leer(dst / "curriculo.json")
    nivel = a.nivel or curso["nivel"]["inicio"]
    meta = curso["nivel"]["meta"]
    if a.nivel and a.nivel != curso["nivel"]["inicio"]:
        curso["nivel"]["inicio"] = a.nivel
        escribir(dst / "curso.json", curso)
    destino = dst / "analitica" / "progreso.json"
    if destino.exists() and not a.forzar:
        print(f"{destino} ya existe: no lo piso sin --forzar (es el nivel vivo del alumno).", file=sys.stderr)
        return 1
    i0, i1 = NIVELES.index(nivel), NIVELES.index(meta)
    puntos: dict[str, str] = {}
    focos: list[str] = []
    for p in cur["puntos"]:
        f = p.get("foco")
        if not f or f in puntos:
            continue
        n = NIVELES.index(p["nivel"])
        # Lo de niveles por debajo lo reconoce: nace en medio (AGENTS.md, «Niveles»).
        puntos[f] = "medio" if n < i0 else "desconocido"
        if i0 <= n <= i1:
            focos.append(f)
    if not focos:
        print(f"El currículo no tiene puntos entre {nivel} y {meta}.", file=sys.stderr)
        return 1
    escribir(destino, {"escala": ESCALA, "puntos": puntos})
    escribir(dst / "analitica" / "fallos.json", {t: 0 for t in cur["tipos_error"]})
    escribir(dst / "programa" / "estado.json", {
        "proyecto": curso["id"],
        "frases_escritas": 0,
        "frases_meta": 1000,
        "dia_escrito": 0,
        "nivel_inicio": nivel,
        "nivel_meta": meta,
        "foco_drill": focos[0],
        "dia_siguiente": f"Escribir el día 1. El foco es {focos[0]}.",
        "focos_restantes": focos,
    })
    print(f"{dst.name}: {len(puntos)} puntos, {len(focos)} focos de {nivel} a {meta}. Primer foco: {focos[0]}.")
    return 0


def comprobar(a) -> int:
    dst = Path(a.carpeta or REPO).resolve()
    errores: list[str] = []
    curso = leer(dst / "curso.json")
    errores += validar(curso, "curso.schema.json", dst / "curso.json")
    if (dst / "curriculo.json").is_file():
        cur = leer(dst / "curriculo.json")
        errores += validar(cur, "curriculo.schema.json", dst / "curriculo.json")
        cats = {c["id"] for c in leer(dst / "gramatica" / "categorias.json")}
        for p in cur.get("puntos", []):
            if not (dst / "gramatica" / f"{p['id']}.md").is_file():
                errores.append(f"falta gramatica/{p['id']}.md")
            if p.get("categoria") not in cats:
                errores.append(f"{p['id']}: la categoría {p.get('categoria')} no está en gramatica/categorias.json")
        if cur.get("idioma") != curso["objetivo"]["codigo"]:
            errores.append("curriculo.json es de otro idioma que curso.json")
    else:
        errores.append("falta curriculo.json (paso 2 de docs/nuevo-idioma.md)")
    for e in errores:
        print(e, file=sys.stderr)
    if not errores:
        print(f"{curso['id']}: bien.")
    return 1 if errores else 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="orden", required=True)
    n = sub.add_parser("nuevo")
    n.add_argument("--objetivo", required=True, help="Código del idioma que se aprende: de, fr, ja…")
    n.add_argument("--origen", required=True, help="Código del idioma del alumno: es, en…")
    n.add_argument("--nivel", required=True, choices=NIVELES, help="Nivel en que está el alumno")
    n.add_argument("--meta", choices=NIVELES, default=None, help="Nivel al que llegar (por defecto, dos por encima)")
    n.add_argument("--nombre", help="Nombre de la app (por defecto, «German Academy»…)")
    n.add_argument("--nombre-objetivo")
    n.add_argument("--nombre-origen")
    n.add_argument("--prefijo", default="com.languageacademy", help="Prefijo del identificador de la app")
    p = sub.add_parser("progreso")
    p.add_argument("carpeta")
    p.add_argument("--nivel", choices=NIVELES)
    p.add_argument("--forzar", action="store_true")
    c = sub.add_parser("comprobar")
    c.add_argument("carpeta", nargs="?")
    a = ap.parse_args(argv)
    if a.orden == "nuevo":
        a.meta = a.meta or NIVELES[min(NIVELES.index(a.nivel) + 2, len(NIVELES) - 1)]
        if NIVELES.index(a.meta) < NIVELES.index(a.nivel):
            ap.error("la meta está por debajo del nivel")
    return {"nuevo": nuevo, "progreso": progreso, "comprobar": comprobar}[a.orden](a)


if __name__ == "__main__":
    sys.exit(main())
