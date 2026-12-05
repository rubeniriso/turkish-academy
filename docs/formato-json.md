# Formatos JSON

Tres archivos. El primero lo escriben Claude o Cursor (el día). El segundo lo exporta la app cuando terminas los ejercicios. El tercero lo devuelve Claude o Cursor ya corregido, y la app lo importa.

## 1. `dias/NN/dia.json`: el día

```json
{
  "dia": 1,
  "fecha": "2026-12-05",
  "titulo": "Sabah",
  "foco": "armonía vocálica",
  "tipo": "rutina de un personaje",
  "tematica": "casa y mañana",
  "nivel_cefr": "B1",
  "intro_es": ["Un turco no elige la vocal del sufijo en una tabla..."],
  "historia": [
    {
      "tipo": "parrafo",
      "frases": [
        {
          "tokens": [
            { "t": "Her", "lema": "her", "es": "cada" },
            { "t": "sabah", "lema": "sabah", "es": "mañana" },
            { "t": "erken", "lema": "erken", "es": "temprano", "vocab": true },
            { "t": "kalkarım", "lema": "kalkmak", "es": "me levanto", "gram": "aoristo, 1.ª sg.", "vocab": true },
            { "t": "," }
          ],
          "es": "Cada mañana me levanto temprano, ..."
        }
      ]
    },
    { "tipo": "imagen", "src": "images/kalkiyor.jpg", "pie": "Saat sekiz buçukta kalkıyorum." }
  ],
  "vocabulario": [
    { "lema": "alarm", "es": "alarma" },
    { "lema": "kalkmak", "es": "levantarse" }
  ],
  "ejercicios": [
    {
      "bloque": "sufijo",
      "titulo": "1. Sufijo suelto",
      "instruccion": "Añade el locativo.",
      "items": [
        { "id": "loc_ev", "enunciado": "ev + locativo", "tipo": "locativo", "respuesta": "evde",
          "explicacion": "ev acaba en e, así que el locativo lleva e." }
      ]
    },
    {
      "bloque": "comprension",
      "titulo": "Comprensión",
      "items": [
        { "id": "preg_01", "enunciado": "Rubén bugün saat kaçta kalkıyor?",
          "opciones": ["Yedide", "Sekiz buçukta", "Dokuzda", "On birde"], "respuesta": "b" }
      ]
    }
  ]
}
```

Reglas:

- Cada token de palabra lleva `t` (forma en el texto), `lema` y `es` (traducción en contexto). La puntuación va como token sin `lema`.
- `vocab: true` marca las palabras del listado de vocabulario. La app las subraya con puntos, salvo que el lema esté en el diccionario de dominadas.
- `vocabulario` va en orden alfabético turco (a, b, c, ç, d, e, f, g, ğ, h, ı, i, j, k, l, m, n, o, ö, p, r, s, ş, t, u, ü, v, y, z). Al escribir un día nuevo, Claude o Cursor leen `analitica/dominadas.json` y no meten esos lemas en el listado.
- `respuesta` solo está en `dia.json`. Nunca se exporta.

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
  "dominadas_nuevas": ["ekmek", "çay"]
}
```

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
- La app importa este archivo, pinta la hoja corregida y guarda todo en SQLite.
