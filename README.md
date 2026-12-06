# Turkish Academy

Repaso de turco B1. Cada día dura una hora y media y tiene un solo foco.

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
| `analitica/progreso.json` | Nivel de cada punto de lengua |
| `analitica/fallos.json` | Tipos de error de las correcciones |
| `AGENTS.md` | Cómo se escribe el día siguiente (Cursor y Claude) |
| `CLAUDE.md`, `.claude/commands/` | Perfil de Claude: importa `AGENTS.md` y añade `/corregir` y `/nuevo-dia` |
| `gramatica/` | Guía de gramática por categorías (un `.md` por tema). La app la enseña en Gramática y antes de los ejercicios |
| `docs/` | Stack de la app, niveles B1→C1, analíticas y formatos JSON |
| `mockups/` | Mockup navegable de la app de escritorio |

El día siguiente se escribe al devolver la hoja rellena.
