# Stack de la app de escritorio

Propuesta para pasar de «HTML + PDF rellenable + scripts de Python» a una app nativa en Fedora que luego se pueda llevar a Windows y macOS.

## Qué hay hoy

- `dia-NN/historia.html`: la historia, con su CSS (`programa/academy.css`) y fuentes de Google.
- `dia-NN/practica.pdf`: hoja rellenable (AcroForm) generada con ReportLab (`programa/generar_practica.py`).
- `dia-NN/soluciones.json`: soluciones por id de campo.
- `programa/corregir_practica.py`: lee el PDF relleno con pypdf, compara y actualiza `analitica/`.
- `programa/imprimir.sh`: PDF de la historia con Chrome headless.

Funciona, pero tiene límites: la historia es HTML suelto sin datos de cada palabra (no hay forma de hacer hover ni de marcar vocabulario), el PDF rellenable depende del lector de PDF, las rutas están fijadas a `dia-01`, y el progreso solo vive en dos JSON sin historial.

## Propuesta: Tauri 2 + Svelte 5 + TypeScript + SQLite

| Capa | Elección | Por qué |
| --- | --- | --- |
| Contenedor nativo | **Tauri 2** (Rust) | En Fedora usa WebKitGTK del sistema; en Windows, WebView2; en macOS, WKWebView. Mismo código para los tres. Binarios de pocos MB, frente a ~100 MB de Electron. Empaqueta `.rpm`, `.deb`, AppImage, `.msi` y `.dmg`. |
| Interfaz | **SvelteKit (Svelte 5, modo SPA) + TypeScript + Vite** | Lo que ya existe es HTML y CSS: se reutiliza casi tal cual. Svelte compila a JS sin runtime pesado y su reactividad encaja con hover, toggles y formularios. |
| Estilos | CSS propio con variables (tema claro y oscuro) | Ya hay `academy.css` con variables. Se amplía con un segundo juego de variables para dark mode. Sin framework CSS. |
| Datos de contenido | **Archivos JSON en el repo** (`dias/NN/dia.json`) | Cursor y Claude escriben JSON fácil de revisar en un diff. El repo sigue siendo la fuente de verdad del contenido. |
| Datos del alumno | **SQLite** local (`tauri-plugin-sql` o `rusqlite`) | Progreso, respuestas, palabras dominadas y eventos de analítica. Consultas para el dashboard. Un solo archivo en `~/.local/share/com.rubeniriso.turkishacademy/academy.db`. |
| Gráficas | **Observable Plot** (o Chart.js) | Ligero, SVG, se adapta al tema. |
| Fuentes | **Literata** (lectura) + **Inter** (interfaz), empaquetadas | Literata está diseñada para leer pantallas largas; Inter es neutra y muy legible en tamaños pequeños. Se incluyen en el binario: la app funciona sin internet. |
| Tests | Vitest (UI) + `cargo test` (Rust) | |
| CI | GitHub Actions con `tauri-action` | Compila Linux primero; Windows y macOS se activan cuando toque. |

### Prerrequisitos en Fedora

```sh
sudo dnf group install "c-development"
sudo dnf install webkit2gtk4.1-devel openssl-devel curl wget file \
  libappindicator-gtk3-devel librsvg2-devel libxdo-devel
curl https://sh.rustup.rs -sSf | sh
npm create tauri-app@latest
```

(Lista sacada de la guía oficial: https://v2.tauri.app/start/prerequisites/)

## Alternativas que descarto

| Opción | Por qué no |
| --- | --- |
| Electron | Funciona igual de bien, pero cada instalación lleva su propio Chromium: más peso y más RAM para una app de lectura. |
| GTK4 + libadwaita (Python o Rust) | La más «nativa» en GNOME, pero llevarla a Windows y macOS es incómodo, y habría que rehacer toda la maqueta HTML. |
| Flutter | Multiplataforma real, pero reescribe la UI en Dart y la tipografía de texto largo con hover por palabra es más trabajosa que en HTML. |
| Qt / PySide6 | Sólido, pero mezcla de licencias y UI menos cómoda para texto enriquecido. |
| Web pura (PWA) | Sin acceso cómodo a ficheros del repo ni a exportar/importar JSON en carpetas del disco. |

Riesgo conocido de Tauri: WebKitGTK en Linux va algo por detrás de Chromium en algunas APIs. Para esta app (texto, formularios, SVG) no afecta.

## Cómo encaja con lo que ya hay

```
turkish-academy/
├── app/                  # Tauri + Svelte (nuevo)
│   ├── src/              # UI
│   └── src-tauri/        # Rust: lectura de dias/, SQLite, import/export
├── dias/
│   └── 01/
│       ├── dia.json      # historia tokenizada + vocabulario + ejercicios
│       └── images/
├── docs/                 # este documento, niveles, analíticas, formato JSON
├── mockups/
├── analitica/            # se mantiene como exportación legible del SQLite
└── programa/             # scripts actuales, mientras se migra
```

Pasos de migración:

1. Definir `dia.json` (ver [formato-json.md](formato-json.md)) y convertir el día 1 con un script.
2. Esqueleto Tauri con las cuatro vistas: dashboard, grid de días, día, vocabulario.
3. Ejercicios en la app (sustituyen al PDF rellenable). El PDF queda como opción de imprimir.
4. Exportar respuestas a JSON e importar la corrección.
5. Analíticas en SQLite y dashboard.
6. Empaquetado `.rpm` y AppImage. Después, Windows y macOS en CI.
