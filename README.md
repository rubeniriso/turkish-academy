# Language Academy

Historias y ejercicios para aprender un idioma desde otro, de A1 a C2. Cada día dura una hora y media y tiene un solo foco. El primer curso es **Turkish Academy**: turco desde español, B1 → C1, en la raíz de este repositorio.

## Cursos

Cada curso es una carpeta con `curso.json` (idioma que se aprende, idioma del alumno, nivel de partida y meta, nombre de la app) y la misma estructura que el turco: `dias/`, `gramatica/`, `analitica/`, `programa/`. El turco vive en la raíz; los demás, en `cursos/<objetivo>-<origen>/`.

- **Crear un curso**: `/nuevo-idioma de es B1` en Claude Code o en Cursor (con cualquier modelo, también Grok), o a mano con [docs/nuevo-idioma.md](docs/nuevo-idioma.md). Analiza el idioma con fuentes, escribe su currículo A1–C2 (`curriculo.json`), su gramática y el progreso de partida según tu nivel.
- **Estudiar**: cada alumno clona el repositorio y usa Claude Code o Cursor para corregir sus hojas y escribir el día siguiente (`/corregir`, `/nuevo-dia`). La app solo lee la carpeta del curso.
- **Ejecutable de un curso**: `cd app && npm run curso -- ../cursos/de-es build` (Linux: .deb, .rpm, AppImage; Windows: .exe y .msi). También desde GitHub Actions → «Ejecutable de un curso». Detalles en [app/README.md](app/README.md#un-curso-de-otro-idioma).

## El curso de turco

El día abre con una introducción en español. Después va la historia en dos columnas: el turco a la izquierda y el glosario a la derecha, en orden alfabético turco. La traducción de las frases queda al final. El drill va en un PDF rellenable.

| Dónde | Qué |
| --- | --- |
| `app/` | App de escritorio (Tauri + Svelte). Cómo arrancarla: [app/README.md](app/README.md) |
| `dias/01/dia.json`, `dias/02/dia.json`, `dias/03/dia.json`, `dias/03-2/dia.json` | El día en el formato de la app (lo genera `programa/convertir_dia.py`) |
| `dia-01/` | Historia, práctica y soluciones del día 1 |
| `output/dia-01/` | Copia de lo que se entrega el día 1 |
| `dia-02/` | Historia, práctica y soluciones del día 2 |
| `output/dia-02/` | Copia de lo que se entrega el día 2 |
| `dia-03/` | Historia, práctica y soluciones del día 3 |
| `output/dia-03/` | Copia de lo que se entrega el día 3 |
| `dia-03-2/` | Historia, práctica y soluciones del día 3.2, foco -iyor |
| `output/dia-03-2/` | Copia de lo que se entrega el día 3.2 |
| `dia-05-2/` | Historia, práctica y soluciones del día 5.2, foco aoristo |
| `output/dia-05-2/` | Copia de lo que se entrega el día 5.2 |
| `dias/05-2/dia.json` | El día 5.2 en el formato de la app |
| `analitica/progreso.json` | Nivel de cada punto de lengua |
| `analitica/fallos.json` | Tipos de error de las correcciones |
| `AGENTS.md` | Cómo se escribe el día siguiente (Cursor y Claude) |
| `CLAUDE.md`, `.claude/commands/`, `.cursor/commands/` | Perfil de Claude y comandos `/corregir`, `/nuevo-dia` y `/nuevo-idioma` para Claude Code y Cursor. Los pasos de cada uno están en `docs/comandos/` |
| `gramatica/` | Guía de gramática por categorías (un `.md` por tema). La app la enseña en Gramática y antes de los ejercicios |
| `curso.json`, `curriculo.json` | El curso de turco: idiomas, niveles y los puntos de gramática de A1 a B1 en orden |
| `cursos/` | Los cursos de otros idiomas, con la misma estructura |
| `docs/` | Stack de la app, niveles B1→C1, analíticas, formatos JSON y cómo preparar un idioma nuevo |
| `mockups/` | Mockup navegable de la app de escritorio |

El día siguiente se escribe al devolver la hoja rellena.
