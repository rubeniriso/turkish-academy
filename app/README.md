# Turkish Academy · app de escritorio

Tauri 2 + SvelteKit (Svelte 5) + TypeScript + SQLite. Por qué este stack: [docs/stack.md](../docs/stack.md).

## Preparar Fedora (una vez)

```sh
sudo dnf group install "c-development"
sudo dnf install webkit2gtk4.1-devel openssl-devel curl wget file \
  libappindicator-gtk3-devel librsvg2-devel libxdo-devel nodejs
curl https://sh.rustup.rs -sSf | sh
```

## Arrancar

```sh
cd app
npm install
npm run tauri dev
```

La app busca el repositorio subiendo desde la carpeta actual (tiene que haber `AGENTS.md` y `dias/`). También se puede fijar con `TURKISH_ACADEMY_REPO=/ruta/al/repo` o en **Ajustes**.

Tu progreso (palabras dominadas, respuestas, eventos) va en SQLite, en `~/.local/share/com.rubeniriso.turkishacademy/academy.db`. Las dominadas se copian además a `analitica/dominadas.json` para que Claude y Cursor las tengan en cuenta.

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
