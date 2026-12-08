# Formatos JSON

Tres archivos. El primero lo escriben Claude o Cursor (el día). El segundo lo exporta la app cuando terminas los ejercicios. El tercero lo devuelve Claude o Cursor ya corregido, y la app lo importa.

## 1. `dias/NN/dia.json`: el día

Esquema completo: [dia.schema.json](dia.schema.json). El día 1 se generó con `programa/convertir_dia.py 1`, que parte de `dia-01/historia.html`, `dia-01/soluciones.json` y el léxico `programa/lexico/dia-01.json` (cada forma del texto con su lema, traducción y gramática).

```json
{
  "formato": "turkish-academy/dia@1",
  "dia": 1,
  "fecha": "2026-12-05",
  "titulo": "Sabah",
  "foco": "armonía vocálica",
  "tipo": "rutina de un personaje",
  "tematica": "casa y mañana",
  "nivel_cefr": "B1",
  "frases": 40,
  "intro_es": ["Un turco no elige la vocal del sufijo en una tabla...", "*Evde* es «en casa»..."],
  "guia": ["armonia-vocalica", "consonantes", "caso-locativo", "caso-ablativo"],
  "historia": [
    {
      "tipo": "parrafo",
      "tokens": [
        { "t": "Her", "lema": "her", "es": "cada" },
        { "t": " " },
        { "t": "erken", "lema": "erken", "es": "temprano", "vocab": true },
        { "t": " " },
        { "t": "kalkarım", "lema": "kalkmak", "es": "me levanto", "gram": "aoristo · 1.ª sg.", "vocab": true },
        { "t": ", " }
      ],
      "es": "Cada mañana me levanto temprano, ..."
    },
    { "tipo": "imagen", "src": "images/kalkiyor.jpg", "alt": "...", "pie": "Saat sekiz buçukta kalkıyorum.", "pie_tokens": [] }
  ],
  "vocabulario": [
    { "lema": "alarm", "es": "alarma" },
    { "lema": "kalkmak", "es": "levantarse" }
  ],
  "ejercicios": [
    {
      "bloque": "sufijo",
      "titulo": "1 · Sufijo suelto",
      "instruccion": "Escribe la palabra entera...",
      "items": [
        { "id": "loc_ev", "enunciado": "ev + locativo", "tipo": "locativo", "respuesta": "evde", "raiz": "ev",
          "explicacion": "La vocal no cuadra: ev acaba en e, así que el locativo lleva e." }
      ]
    },
    {
      "bloque": "comprension",
      "titulo": "4 · Comprensión",
      "items": [
        { "id": "preg_01", "enunciado": "Rubén bugün saat kaçta kalkıyor?", "tipo": "comprensión",
          "opciones": ["Yedide", "Sekiz buçukta", "Dokuzda", "On birde"], "respuesta": "b" }
      ]
    }
  ]
}
```

Reglas:

- Los tokens, unidos en orden, reproducen el texto exacto. Cada palabra lleva `t` (forma), `lema` y `es` (traducción en contexto), y si hace falta `gram`. Espacios y puntuación van como tokens solo con `t`.
- `vocab: true` marca las palabras cuyo lema está en `vocabulario`. La app las subraya con puntos, salvo que el lema esté en el diccionario de dominadas.
- `es` de cada párrafo es su traducción; la app la enseña plegada al final.
- En `intro_es`, `*palabra*` marca un ejemplo en turco.
- `guia` lista temas de `gramatica/` (sin `.md`). La app los enseña en el paso «Guía», entre la historia y los ejercicios. Sale de `dia-NN/meta.json`.
- `vocabulario` va en orden alfabético turco (a, b, c, ç, d, e, f, g, ğ, h, ı, i, j, k, l, m, n, o, ö, p, r, s, ş, t, u, ü, v, y, z). Al escribir un día nuevo, Claude o Cursor leen `analitica/dominadas.json` y no meten esos lemas en el listado.
- Bloques de ejercicios que entiende la app: `sufijo` y `transformacion` (hueco de texto), `paradigma` (tabla verbo × persona, enunciado «verbo · persona»), `comprension` (opciones a, b, c, d) y `cierre` (`nota` con `max`, `cierre` con opciones).
- En `transformacion`, cada ítem lleva `frase`: la frase de la respuesta con las palabras que cambian entre corchetes y la forma de partida dentro (`"Çantam [kapıda] duruyor."`, o `"[Montumu] giyiyorum, çünkü [montum] kalın."` si cambian dos). La app enseña la frase fija con un hueco por corchete y la palabra de partida de pista, así que solo se escribe la palabra que cambia. `convertir_dia.py` la calcula sola comparando la frase del enunciado («…») con `respuesta`; en `soluciones.json` se puede dar a mano con `frase`. Lo exportado sigue siendo la frase entera.
- `respuesta` y `explicacion` solo están en `dia.json`. La app no las enseña ni las exporta.

## 2. `respuestas-dia-NN.json`: lo que exporta la app

```json
{
  "formato": "turkish-academy/respuestas@1",
  "dia": 1,
  "exportado": "2026-12-05T21:40:00+01:00",
  "tiempos_min": { "intro": 14, "historia": 27, "comprension": 12, "drill": 31 },
  "cierre": "lo uso con pausas",
  "respuestas": {
    "loc_ev": "evde",
    "loc_banyo": "banyoda",
    "preg_01": "b"
  },
  "dominadas_nuevas": ["ekmek", "çay"],
  "dominadas": ["çay", "ekmek", "günaydın"],
  "sanguijuelas": ["uyanmak"]
}
```

`dominadas` es la lista completa del diccionario. `analitica/dominadas.json` no se sube al repositorio (está en `.gitignore`, como todos los archivos de guardado), así que es por aquí por donde Claude y Cursor la reciben.

`sanguijuelas` son las palabras del repaso que se han fallado 8 veces o más (como las marca Anki). El mazo de repaso vive en SQLite y no se sube; por aquí llegan las que cuestan, para meterlas en la historia siguiente. Puede faltar en archivos antiguos.

Este es el archivo que pegas en el chat. Basta con decir «corrige esto».

## 3. `correccion-dia-NN.json`: lo que devuelve Claude o Cursor

```json
{
  "formato": "turkish-academy/correccion@1",
  "dia": 1,
  "corregido_por": "claude",
  "nota": 8.5,
  "aciertos": 74,
  "total": 80,
  "items": {
    "loc_ev":    { "ok": true },
    "loc_mutfak": { "ok": false, "dada": "mutfakda", "correcta": "mutfakta",
                    "tipo_error": "consonante sorda",
                    "comentario": "Tras k sorda, el locativo lleva t: mutfakta." }
  },
  "error_mas_frecuente": "consonante sorda",
  "progreso": { "armonía vocálica": { "antes": "medio", "despues": "medio" } },
  "siguiente_foco": "armonía vocálica",
  "comentario_general": "La vocal sale sola; falla la t tras consonante sorda."
}
```

- `nota` de 0 a 10, con un decimal.
- `tipo_error` usa los tipos de `AGENTS.md`: vocal de atrás, vocal de delante, consonante sorda, buffer y, persona del verbo. Se pueden añadir tipos nuevos cuando entren otros focos.
- `progreso` aplica la regla de `AGENTS.md`: sube un nivel con 4 fallos o menos y cierre «estoy a gusto»; baja si ese punto es el error más frecuente.
- `items` lleva una entrada por cada id de `dias/NN/dia.json`, menos el bloque de cierre (`nota`, `cierre`). En los aciertos basta `{ "ok": true }`; la app enseña la respuesta de Rubén o, si no la tiene, la correcta.

### Dónde la busca la app

1. Una corrección importada en la app (paso «Corrección»: elegir archivo o pegar el JSON). Se guarda en SQLite y manda sobre las del repositorio. «Quitar la importada» vuelve a la del repositorio.
2. `dia-NN/correccion-dia-NN.json`: **la ruta oficial**, donde la escriben Claude y Cursor.
3. `dias/NN/correccion.json` y `output/dia-NN/correccion-dia-NN.json`, por compatibilidad.

La app solo acepta el archivo si `formato` empieza por `turkish-academy/correccion@`, `dia` coincide con el día, `nota` está entre 0 y 10 y `items` es un objeto. Con la corrección, la app enseña por fin las soluciones (`respuesta` y `explicacion` de `dia.json`), que antes oculta.
