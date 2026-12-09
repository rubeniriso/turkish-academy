# Language Academy · app de escritorio

Tauri 2 + SvelteKit (Svelte 5) + TypeScript + SQLite. Por qué este stack: [docs/stack.md](../docs/stack.md).

## Preparar Fedora (una vez)

Hacen falta tres cosas: Rust (compila la parte nativa), Node.js 22 o más (compila la interfaz) y las librerías de WebKitGTK.

1. **Rust**, con rustup. No uses el paquete `cargo` de dnf: suele ir por detrás de lo que pide Tauri.

   ```sh
   curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh -s -- -y
   source "$HOME/.cargo/env"     # o abre una terminal nueva
   cargo --version               # debe responder, p. ej. cargo 1.9x
   ```

2. **Librerías del sistema y Node.js**:

   ```sh
   sudo dnf group install "c-development"
   sudo dnf install webkit2gtk4.1-devel openssl-devel curl wget file \
     libappindicator-gtk3-devel librsvg2-devel libxdo-devel nodejs
   node --version                # debe ser v22 o más
   ```

Si `npm run tauri dev` dice `failed to run 'cargo metadata'`, es que la terminal no encuentra `cargo`: falta el paso 1 o el `source "$HOME/.cargo/env"`.

## Arrancar

```sh
cd app
npm install
npm run tauri dev
```

Así se abre el curso de la raíz (turco). La app busca la carpeta del curso subiendo desde la carpeta actual (tiene que haber `curso.json` y `dias/`). También se puede fijar con `LANGUAGE_ACADEMY_CURSO=/ruta/al/curso` (o la antigua `TURKISH_ACADEMY_REPO`) o en **Ajustes**.

Tu progreso (palabras dominadas, respuestas, eventos) va en SQLite, en `~/.local/share/<identificador del curso>/academy.db` (turco: `com.rubeniriso.turkishacademy`). Las dominadas se copian además a `analitica/dominadas.json` (local, ignorado por git) y viajan en el JSON exportado, campo `dominadas`, para que Claude y Cursor las tengan en cuenta.

## Empaquetar

```sh
npm run tauri build   # .rpm, .deb y AppImage en src-tauri/target/release/bundle/
```

## Un curso de otro idioma

Cada curso tiene su `curso.json` ([docs/curso.schema.json](../docs/curso.schema.json)). De ahí salen el nombre de la app, el identificador, el binario, el alfabeto y el `lang` del texto. Para crear uno: [docs/nuevo-idioma.md](../docs/nuevo-idioma.md).

```sh
cd app
npm run curso -- ../cursos/de-es dev      # abre la app de ese curso
npm run curso -- ../cursos/de-es build    # instaladores
npm run curso -- de-es build -- --bundles rpm   # lo que va detrás de -- pasa a tauri
```

En vez de la ruta vale el id (`de-es`, `tr-es`). El comando escribe `src-tauri/tauri.curso.json` (nombre, identificador, binario y título de la ventana) y compila con `LA_CURSO=<id>`: el ejecutable busca ese curso en el repositorio clonado (`cursos/<id>/`) subiendo desde la carpeta actual o la del ejecutable. Si no lo encuentra, se elige en **Ajustes** (vale la carpeta del curso o la raíz del repositorio).

- En Fedora salen `.rpm`, `.deb` y AppImage. El `.exe` (NSIS) y el `.msi` se compilan en Windows: desde Linux la compilación cruzada de Tauri es experimental. Para no necesitar un Windows, GitHub → Actions → **Ejecutable de un curso** → *Run workflow* con el id del curso: compila en Linux y Windows y deja los instaladores en los artefactos del run.
- Cada curso guarda su progreso aparte, porque el SQLite va en la carpeta de su identificador. El turco conserva `com.rubeniriso.turkishacademy`: no cambies el identificador de un curso ya empezado o la app empezará de cero.
- La interfaz sigue en español; la traducción al idioma de origen va en un issue aparte (#44).

## Probar

```sh
npm run check                       # tipos de Svelte y TypeScript
cd src-tauri && cargo test          # lectura del repo y SQLite
python3 ../programa/convertir_dia.py 1   # regenera dias/01/dia.json y lo valida
```

`npm run dev` sin Tauri también funciona en el navegador (http://localhost:1420): lee el repo a través de Vite y guarda lo tuyo en el navegador. Sirve para trabajar la interfaz sin compilar Rust.

## Estructura

| Ruta | Qué |
| --- | --- |
| `src/routes/+page.svelte` | Panel |
| `src/routes/dias/` | Grid de días, del más reciente al más antiguo |
| `src/routes/dia/[n]/` | Día: antes de leer → historia → ejercicios |
| `src/routes/vocabulario/` | Todas las palabras, con el toggle de dominada |
| `src/routes/ajustes/` | Carpeta del repositorio |
| `src/lib/components/Texto.svelte` | Hover con traducción, subrayado de puntos, clic para dominar |
| `src/lib/components/Ejercicios.svelte` | Bloques de ejercicios con guardado automático |
| `src/lib/api.ts` | Llamadas a Rust (o al repo vía Vite en el navegador) |
| `src-tauri/src/repo.rs` | Lee `dias/`, `analitica/` y `programa/` |
| `src-tauri/src/db.rs` | SQLite: dominadas, respuestas, ajustes y eventos |
