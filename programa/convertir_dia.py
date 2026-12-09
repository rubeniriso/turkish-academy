#!/usr/bin/env python3
"""Convierte un día del formato antiguo al formato de la app.

Lee dia-NN/historia.html, dia-NN/soluciones.json, dia-NN/meta.json (fecha,
foco y guía de gramática) y programa/lexico/dia-NN.json, y escribe dias/NN/dia.json
(más las imágenes). Falla si alguna palabra de la
historia no está en el léxico, para que ningún hover quede vacío.

Uso: programa/convertir_dia.py 1 [--tipo "..."] [--tematica "..."] [--fecha AAAA-MM-DD] [--curso cursos/de-es]

Sin --curso, el curso es el de la raíz (turco desde español).
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from html.parser import HTMLParser
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import curso as cursos  # noqa: E402

REPO = cursos.REPO
SCHEMA = REPO / "docs" / "dia.schema.json"
# Letras de cualquier alfabeto, con apóstrofo dentro (Sena'ya).
WORD = re.compile(r"(?:[^\W\d_]|['’])+")
ROOT = REPO
CURSO = cursos.cargar(REPO)

BLOQUES = {
    "sufijo": ("1 · Sufijo suelto", "Escribe la palabra entera. La vocal sale de la última vocal de la palabra, y el mismo sufijo se repite con otra vocal."),
    "paradigma": ("2 · Paradigma de -yor", "Escribe las seis personas. La vocal delante de -yor es ı, i, u o ü."),
    "transformacion": ("3 · Transformación", "Cambia solo la palabra indicada. El resto de la frase se queda. Solo cambia la vocal del sufijo."),
    "comprension": ("4 · Comprensión", "Elige la respuesta."),
    "cierre": ("5 · Cierre", "Tu nota de comprensión sobre 8 y cómo te ves: perdido, lo reconozco, lo uso con pausas, estoy a gusto."),
}


def tr_lower(s: str) -> str:
    """Minúsculas del idioma del curso (en turco, I → ı)."""
    return cursos.minusculas(s, CURSO).replace("’", "'")


def tr_key(s: str):
    """Orden alfabético del idioma del curso."""
    return cursos.clave(s, CURSO)


class Historia(HTMLParser):
    """Saca intro, historia (párrafos e imágenes), glosario y traducción."""

    def __init__(self):
        super().__init__()
        self.section = None
        self.stack: list[str] = []
        self.buf: list[str] | None = None
        self.intro: list[str] = []
        self.titulo = ""
        self.story: list[dict] = []
        self.gloss: list[list[str]] = []
        self.trad: list[str] = []
        self.fig: dict | None = None
        self.cls = ""

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        cls = a.get("class", "")
        if tag in ("section", "aside"):
            for name in ("intro", "story", "palabras", "translation"):
                if name in cls.split():
                    self.section = name
        self.stack.append(tag)
        if tag == "figure":
            self.fig = {"tipo": "imagen"}
        elif tag == "img" and self.fig is not None:
            self.fig["src"] = a["src"]
            self.fig["alt"] = a.get("alt", "")
        elif tag in ("p", "h2", "figcaption", "strong", "span"):
            self.buf, self.cls = [], cls
        elif tag == "em" and self.buf is not None:
            self.buf.append("*")

    def handle_endtag(self, tag):
        if self.stack:
            self.stack.pop()
        if tag == "em" and self.buf is not None:
            self.buf.append("*")
            return
        if tag in ("section", "aside"):
            self.section = None
            return
        if tag == "figure" and self.fig is not None:
            self.story.append(self.fig)
            self.fig = None
            return
        if self.buf is None:
            return
        text = re.sub(r"\s+", " ", "".join(self.buf)).strip()
        self.buf = None
        if tag == "figcaption" and self.fig is not None:
            self.fig["pie"] = text
        elif self.section == "intro" and tag == "p":
            self.intro.append(text)
        elif self.section == "story" and tag == "h2":
            self.titulo = text
        elif self.section == "story" and tag == "p":
            self.story.append({"tipo": "parrafo", "texto": text})
        elif self.section == "palabras" and tag == "strong":
            self.gloss.append([text])
        elif self.section == "palabras" and tag == "span" and self.gloss and len(self.gloss[-1]) == 1:
            self.gloss[-1].append(text)
        elif self.section == "translation" and tag == "p" and "note" not in self.cls:
            self.trad.append(text)

    def handle_data(self, data):
        if self.buf is not None:
            self.buf.append(data)


def tokenizar(texto: str, lexico: dict, vocab: set[str], faltan: set[str]) -> list[dict]:
    tokens, pos = [], 0
    for m in WORD.finditer(texto):
        if m.start() > pos:
            tokens.append({"t": texto[pos:m.start()]})
        forma = m.group(0)
        e = lexico.get(tr_lower(forma))
        if e is None:
            faltan.add(tr_lower(forma))
            tokens.append({"t": forma})
        else:
            tok = {"t": forma, "lema": e["lema"], "es": e["es"]}
            if e.get("gram"):
                tok["gram"] = e["gram"]
            if e["lema"] in vocab:
                tok["vocab"] = True
            tokens.append(tok)
        pos = m.end()
    if pos < len(texto):
        tokens.append({"t": texto[pos:]})
    return tokens


TOKEN = re.compile(r"[^\W\d_]+(?:['’][^\W\d_]+)?|[^\w]+|\d+", re.UNICODE)


def frase_con_huecos(enunciado: str, respuesta) -> str | None:
    """Frase de la respuesta con las palabras que cambian entre corchetes.

    Dentro del corchete va la forma de partida, que la app enseña de pista:
    «Çantam kapıda duruyor.» + «Çantam masada duruyor.» → «Çantam [kapıda] duruyor.».
    El resto de la frase es el de la respuesta, para que frase fija + huecos dé la respuesta exacta.
    """
    m = re.search(r"«([^»]+)»", enunciado)
    if not m or not isinstance(respuesta, str):
        return None
    a, b = TOKEN.findall(m.group(1).strip()), TOKEN.findall(respuesta.strip())
    es_palabra = lambda t: bool(re.match(r"[^\W_]", t))
    pa = [i for i, t in enumerate(a) if es_palabra(t)]
    pb = [i for i, t in enumerate(b) if es_palabra(t)]
    if not pa or not pb:
        return None
    huecos: dict[int, str] = {}  # índice de token en b → forma de partida
    if len(pa) == len(pb):
        for ia, ib in zip(pa, pb):
            if a[ia] != b[ib]:
                huecos[ib] = a[ia]
    else:
        # Cambia el número de palabras: un solo hueco del primer cambio al último.
        ini = 0
        while ini < min(len(pa), len(pb)) and a[pa[ini]] == b[pb[ini]]:
            ini += 1
        fin = 0
        while fin < min(len(pa), len(pb)) - ini and a[pa[-1 - fin]] == b[pb[-1 - fin]]:
            fin += 1
        a0, a1 = pa[ini], pa[len(pa) - 1 - fin]
        b0, b1 = pb[ini], pb[len(pb) - 1 - fin]
        b = b[:b0] + ["".join(b[b0:b1 + 1])] + b[b1 + 1:]
        huecos[b0] = "".join(a[a0:a1 + 1])
    if not huecos:
        return None
    return "".join(f"[{huecos[i]}]" if i in huecos else t for i, t in enumerate(b))


def ejercicios(soluciones: dict, instrucciones: dict | None = None) -> list[dict]:
    instrucciones = instrucciones or {}
    bloques: dict[str, dict] = {}
    for id_, v in soluciones.items():
        b = v["bloque"]
        if b not in bloques:
            titulo, instr = BLOQUES[b]
            propio = instrucciones.get(b) or {}
            titulo = propio.get("titulo", titulo)
            instr = propio.get("instruccion", instr)
            bloques[b] = {"bloque": b, "titulo": titulo, "instruccion": instr, "items": []}
        item = {"id": id_, "enunciado": v["enunciado"], "tipo": v["tipo"], "respuesta": v["respuesta"]}
        if v.get("explicacion"):
            item["explicacion"] = v["explicacion"]
        for k in ("raiz", "opciones"):
            if k in v:
                item[k] = v[k]
        if b == "transformacion":
            frase = v.get("frase") or frase_con_huecos(v["enunciado"], v["respuesta"])
            if frase:
                item["frase"] = frase
        if id_ == "nota":
            item["max"] = 8
        if id_ == "cierre":
            item["opciones"] = ["perdido", "lo reconozco", "lo uso con pausas", "estoy a gusto"]
        bloques[b]["items"].append(item)
    return [bloques[b] for b in BLOQUES if b in bloques]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("dia", help="Número, como 3, o una práctica extra, como 03-2")
    ap.add_argument("--fecha", default=None)
    ap.add_argument("--tipo", default=None)
    ap.add_argument("--tematica", default=None)
    ap.add_argument("--foco", default=None)
    ap.add_argument("--curso", default=None, help="Carpeta del curso (por defecto, la raíz: turco)")
    args = ap.parse_args(argv)
    global ROOT, CURSO
    if args.curso:
        ROOT = Path(args.curso).resolve()
        CURSO = cursos.cargar(ROOT)
    if re.fullmatch(r"\d+", args.dia):
        dia_num = int(args.dia)
        nn = f"{dia_num:02d}"
    elif re.fullmatch(r"\d{2}-\d+", args.dia):
        dia_num = int(args.dia.split("-", 1)[0])
        nn = args.dia
    else:
        print("Día no válido. Usa 3 o 03-2.", file=sys.stderr)
        return 1
    src = ROOT / f"dia-{nn}"
    dst = ROOT / "dias" / nn
    estado = json.loads((ROOT / "programa" / "estado.json").read_text(encoding="utf-8"))
    lexico = json.loads((ROOT / "programa" / "lexico" / f"dia-{nn}.json").read_text(encoding="utf-8"))
    soluciones = json.loads((src / "soluciones.json").read_text(encoding="utf-8"))
    meta_p = src / "meta.json"
    meta = json.loads(meta_p.read_text(encoding="utf-8")) if meta_p.is_file() else {}
    guia = meta.get("guia", [])
    faltan_guia = [g for g in guia if not (ROOT / "gramatica" / f"{g}.md").is_file()]
    if faltan_guia:
        print("La guía cita temas que no están en gramatica/:", " ".join(faltan_guia), file=sys.stderr)
        return 1

    h = Historia()
    h.feed((src / "historia.html").read_text(encoding="utf-8"))
    vocab = {g[0] for g in h.gloss}
    faltan: set[str] = set()
    parrafos = [b for b in h.story if b["tipo"] == "parrafo"]
    if len(parrafos) != len(h.trad):
        print(f"aviso: {len(parrafos)} párrafos y {len(h.trad)} traducciones", file=sys.stderr)

    historia, i, frases = [], 0, 0
    for b in h.story:
        if b["tipo"] == "parrafo":
            frases += len(re.findall(r"[.?!](\s|$)", b["texto"]))
            p = {"tipo": "parrafo", "tokens": tokenizar(b["texto"], lexico, vocab, faltan)}
            if i < len(h.trad):
                p["es"] = h.trad[i]
            historia.append(p)
            i += 1
        else:
            img = {"tipo": "imagen", "src": b["src"], "alt": b.get("alt", "")}
            if b.get("pie"):
                img["pie"] = b["pie"]
                img["pie_tokens"] = tokenizar(b["pie"], lexico, vocab, faltan)
            historia.append(img)

    if faltan:
        print("Faltan en el léxico:", " ".join(sorted(faltan, key=tr_key)), file=sys.stderr)
        return 1

    dia = {
        "formato": "turkish-academy/dia@1",
        "dia": dia_num,
        "fecha": args.fecha or meta.get("fecha"),
        "titulo": h.titulo,
        "foco": args.foco or meta.get("foco") or estado.get("foco_drill"),
        "tipo": args.tipo or meta.get("tipo") or estado.get(f"tipo_dia_{args.dia}"),
        "tematica": args.tematica or meta.get("tematica") or estado.get(f"tematica_dia_{args.dia}"),
        "nivel_cefr": meta.get("nivel_cefr") or CURSO["nivel"]["inicio"],
        "frases": frases,
        "intro_es": h.intro,
        "guia": guia or None,
        "historia": historia,
        "vocabulario": [{"lema": l, "es": es} for l, es in sorted(h.gloss, key=lambda g: tr_key(g[0]))],
        "ejercicios": ejercicios(soluciones, meta.get("instrucciones")),
    }
    dia = {k: v for k, v in dia.items() if v is not None}

    try:
        import jsonschema

        jsonschema.validate(dia, json.loads(SCHEMA.read_text(encoding="utf-8")))
    except ImportError:
        print("aviso: sin jsonschema, no se valida", file=sys.stderr)

    dst.mkdir(parents=True, exist_ok=True)
    if (src / "images").is_dir():
        shutil.copytree(src / "images", dst / "images", dirs_exist_ok=True)
    (dst / "dia.json").write_text(json.dumps(dia, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{dst / 'dia.json'}: {frases} frases, {len(dia['vocabulario'])} palabras, "
          f"{sum(len(b['items']) for b in dia['ejercicios'])} ejercicios")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
