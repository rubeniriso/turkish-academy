---
description: Prepara un curso de un idioma nuevo (análisis, currículo A1–C2, gramática y niveles)
argument-hint: <objetivo> <origen> <nivel> (p. ej. de es B1)
---

Prepara el curso `$ARGUMENTS` siguiendo [docs/nuevo-idioma.md](docs/nuevo-idioma.md), paso a paso:

1. `python3 programa/crear_curso.py nuevo --objetivo … --origen … --nivel …` (añade `--meta` si se pidió).
2. Investiga el idioma con fuentes (busca en la web el programa oficial alineado con el MCER y una gramática de referencia) y rellena `cursos/<id>/idioma.md`. Completa `objetivo` en `curso.json` (alfabeto, minúsculas, equivalentes, escritura, dirección).
3. Escribe `cursos/<id>/curriculo.json` con el esquema de `docs/curriculo.schema.json`: todos los puntos de A1 a C2, en orden de enseñanza, con sus `tipos_error`, `tipos_dia` y `tematicas`.
4. Escribe `gramatica/categorias.json` y un `gramatica/<id>.md` por punto: los del nivel de partida y el siguiente en `completo`, el resto en `resumen`. Explicación en el idioma de origen y ejemplos en el objetivo.
5. `python3 programa/crear_curso.py progreso cursos/<id>` y `python3 programa/crear_curso.py comprobar cursos/<id>`.
6. Resume en español: qué rasgos mandan en el idioma, cuántos puntos tiene el currículo por nivel, cuál es el primer foco y qué fuentes usaste. No escribas el día 1 hasta que Rubén lo pida.

Antes de publicar una forma del idioma en la gramática, compruébala en una fuente fiable, como pide AGENTS.md para el turco.
