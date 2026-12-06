# Mockups

`index.html` es un mockup navegable: ábrelo en el navegador (`xdg-open mockups/index.html`). Usa la historia real del día 1; el resto de días y las cifras del panel son de ejemplo.

Qué se puede probar:

- **Panel**: racha, nota, frases hacia las 1000, nivel por punto de gramática, camino a C1, errores y calendario.
- **Días**: grid del más reciente al más antiguo, con estado (pendiente, por corregir, nota).
- **Día de hoy**: antes de leer → historia → ejercicios → corrección. Los ejercicios se desbloquean al terminar la historia.
- **Hover** sobre cualquier palabra de la historia: traducción al español, lema y gramática.
- **Subrayado de puntos**: solo las palabras del listado de vocabulario.
- **Clic en una palabra** o interruptor en la lista: «Ya la domino». Deja de subrayarse y pasa al diccionario.
- **Exportar respuestas (.json)** descarga `respuestas-dia-01.json`. **Importar corrección** simula la vuelta de Claude con nota y fallos.
- **Modo oscuro** abajo a la izquierda.

Tipografía: Literata para leer, Inter para la interfaz.

| Vista | Claro | Oscuro |
| --- | --- | --- |
| Panel | ![](dashboard-light.png) | ![](dashboard-dark.png) |
| Historia con hover y popover | ![](historia-light.png) | ![](historia-dark.png) |
| Días | ![](dias-light.png) | |
| Ejercicios | ![](ejercicios-light.png) | |
| Corrección importada | ![](correccion-light.png) | |
| Vocabulario | | ![](vocabulario-dark.png) |

## Diálogo

Mockups estáticos de la sección de diálogo. Usan la misma paleta, la misma tipografía y el mismo cromo que la app.

- [Lista de temas](dialogo/temas.html)
- [Tema abierto, con prompts](dialogo/tema.html)
- [Nivel de cada tema](dialogo/niveles.html)
