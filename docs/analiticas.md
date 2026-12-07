# Plan de analíticas

Objetivo: saber qué está funcionando, qué no, y decidir el foco y el vocabulario del día siguiente con datos. Todo queda en local, en tu máquina. Nada sale a internet.

## Preguntas que deben responder

1. ¿Estudio cada día y cuánto tiempo? (constancia)
2. ¿Qué puntos de gramática están flojos y cuáles mejoran? (progreso por foco)
3. ¿Qué tipo de error repito? (fallos)
4. ¿Cuánto vocabulario controlo y cuánto entiendo sin ayuda al leer? (vocabulario)
5. ¿Cuánto me falta para B2 y para C1? (nivel)

## Qué se registra

### Eventos (tabla `eventos` en SQLite)

| Evento | Cuándo | Datos |
| --- | --- | --- |
| `dia_abierto` | Abres un día | `dia` |
| `seccion_inicio` / `seccion_fin` | Entras y sales de intro, historia, comprensión, drill | `dia`, `seccion` |
| `hover_palabra` | Hover de más de 400 ms sobre una palabra | `dia`, `lema`, `forma`, `es_vocab` |
| `dominada_toggle` | Marcas o desmarcas una palabra | `lema`, `estado`, `origen` (texto / lista) |
| `respuesta` | Sales de un campo de ejercicio | `dia`, `item_id`, `intentos` |
| `export_respuestas` | Exportas el JSON | `dia` |
| `import_correccion` | Importas la corrección | `dia`, `nota`, `aciertos`, `total` |
| `repaso_anadir` | Mandas palabras al repaso | `lemas`, `nuevas` (cuántas entraron) |
| `repaso` | Respondes una tarjeta del repaso | `lema`, `boton` (1 Again, 2 Hard, 3 Good), `estado` antes, `intervalo` nuevo, `ms` en la carta (máximo 60 s, como Anki) |

Cada evento lleva `ts` (fecha y hora local) y `sesion` (id de la sesión de estudio). Los tiempos se cortan si no hay actividad en 5 minutos, para no contar la app abierta sin usar.

### Tablas derivadas

| Tabla | Contenido |
| --- | --- |
| `dias` | Día, fecha, foco, tipo, temática, frases, nota, cierre, minutos totales |
| `items` | Una fila por pregunta corregida: día, id, bloque, tipo, ok, tipo de error |
| `progreso` | Historial de nivel de cada punto (fecha, antes, después). Sustituye a `analitica/progreso.json`, que se sigue exportando para Claude y Cursor. |
| `tarjetas` / `revisiones` | Mazo de repaso tipo Anki: estado SM-2 de cada palabra y cada respuesta con el estado de antes (para deshacer) |
| `palabras` | Lema, primera vez visto, veces visto, hovers, dominada (sí/no, fecha) |

## Métricas del dashboard

| Métrica | Cálculo | Gráfica |
| --- | --- | --- |
| Racha | Días seguidos con al menos un ejercicio entregado | Número grande |
| Calendario | Minutos por día del último año | Mapa de calor tipo GitHub |
| Meta de frases | `frases_escritas` / 1000 | Barra de progreso |
| Nota media | Media móvil de 7 días de `nota` | Línea |
| Nivel por foco | Último nivel de cada punto, en la escala desconocido → dominado | Barras horizontales agrupadas por nivel MCER |
| Errores | Recuento por tipo, últimas 4 semanas | Barras |
| Vocabulario | Lemas vistos, en lista, dominados | Línea acumulada |
| Comprensión lectora | 1 − (hovers / palabras de la historia) | Línea: debe subir |
| Tiempo por sección | Media de minutos por sección frente al plan de 1 h 30 | Barras apiladas |
| Camino a C1 | % de casillas «puedo…» cumplidas en B1, B2 y C1 (ver `niveles-b1-c1.md`) | Tres anillos |

## Cómo alimenta el día siguiente

Antes de escribir el día N+1, Claude o Cursor leen un resumen que la app exporta a `analitica/resumen.json`:

```json
{
  "foco_actual": "armonía vocálica",
  "nivel_foco": "medio",
  "ultimas_notas": [8.5, 7.0, 9.0],
  "error_mas_frecuente_4_semanas": "consonante sorda",
  "palabras_con_mas_hover": ["yorgun", "dağınık", "toplamak"],
  "dominadas": 142,
  "minutos_media_7d": 84
}
```

- Las palabras con muchos hovers y no dominadas vuelven a aparecer en la historia siguiente.
- Las dominadas (`analitica/dominadas.json`) no entran en el listado de vocabulario ni se subrayan.
- El drill repite el tipo de error más frecuente, como ya dice `AGENTS.md`.

## Fases

1. **Ya**: importar la corrección y guardar `dias`, `items`, `progreso`. Dashboard con racha, nota, nivel por foco y errores.
2. **Después**: eventos de lectura (hover, tiempos) y vocabulario.
3. **Más adelante**: camino a C1 con casillas «puedo…» y exportación de `resumen.json`.

## Privacidad

Todo en `~/.local/share/com.rubeniriso.turkishacademy/academy.db`. Copia de seguridad: exportar a JSON desde ajustes. Sin telemetría.
