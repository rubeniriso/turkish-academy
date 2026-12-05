# Turkish Academy · app de escritorio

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

La app busca el repositorio subiendo desde la carpeta actual (tiene que haber `AGENTS.md` y `dias/`). También se puede fijar con `TURKISH_ACADEMY_REPO=/ruta/al/repo` o en **Ajustes**.

Tu progreso (palabras dominadas, respuestas, eventos) va en SQLite, en `~/.local/share/com.rubeniriso.turkishacademy/academy.db`. Las dominadas se copian además a `analitica/dominadas.json` (local, ignorado por git) y viajan en el JSON exportado, campo `dominadas`, para que Claude y Cursor las tengan en cuenta.

## Empaquetar

```sh
npm run tauri build   # .rpm, .deb y AppImage en src-tauri/target/release/bundle/
```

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
