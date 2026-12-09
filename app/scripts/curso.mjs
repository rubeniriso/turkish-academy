#!/usr/bin/env node
// Prepara y compila la app para un curso (docs/nuevo-idioma.md, paso 6).
//
//   npm run curso -- ../cursos/de-es            escribe src-tauri/tauri.curso.json y nada más
//   npm run curso -- ../cursos/de-es dev        abre la app de ese curso (como npm run tauri dev)
//   npm run curso -- ../cursos/de-es build      instaladores: .rpm/.deb/AppImage en Linux, .exe/.msi en Windows
//   npm run curso -- de-es build -- --bundles rpm   lo que va detrás de -- pasa a tauri
//
// La carpeta puede ser la ruta del curso o su id (de-es busca ../cursos/de-es; tr-es es la raíz).
// `npm run tauri dev` y `npm run tauri build` siguen siendo el curso de la raíz (turco).

import { spawn } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import process from "node:process";
import { fileURLToPath } from "node:url";

const APP = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const REPO = path.resolve(APP, "..");
const BASE = JSON.parse(fs.readFileSync(path.join(APP, "src-tauri/tauri.conf.json"), "utf8"));

function fallar(msg) {
  console.error(`curso: ${msg}`);
  process.exit(1);
}

function carpetaDelCurso(arg) {
  if (!arg) fallar("falta la carpeta del curso. Ejemplo: npm run curso -- ../cursos/de-es build");
  const candidatos = [path.resolve(process.cwd(), arg), path.join(REPO, "cursos", arg), REPO];
  for (const c of candidatos) {
    const f = path.join(c, "curso.json");
    if (!fs.existsSync(f)) continue;
    const curso = JSON.parse(fs.readFileSync(f, "utf8"));
    if (c !== REPO || curso.id === arg || path.resolve(process.cwd(), arg) === REPO) return { dir: c, curso };
  }
  fallar(`no encuentro curso.json para «${arg}». Crea el curso con programa/crear_curso.py (docs/nuevo-idioma.md).`);
}

const [arg, orden = "config", ...resto] = process.argv.slice(2).filter((a, i, v) => !(a === "--" && i === v.indexOf("--")));
const { dir, curso } = carpetaDelCurso(arg);
if (!fs.existsSync(path.join(dir, "dias"))) fallar(`${dir} no tiene dias/.`);
for (const k of ["id", "nombre", "app"]) if (!curso[k]) fallar(`a curso.json le falta «${k}» (docs/curso.schema.json).`);
const { identificador, binario } = curso.app;
if (!identificador || !binario) fallar("curso.json → app necesita identificador y binario.");

// Se fusiona con tauri.conf.json (JSON Merge Patch): las listas se sustituyen enteras.
const config = {
  productName: curso.nombre,
  mainBinaryName: binario,
  identifier: identificador,
  app: { windows: BASE.app.windows.map((w) => ({ ...w, title: curso.nombre })) },
  bundle: {
    targets: "all",
    shortDescription: curso.descripcion ?? `${curso.nombre}: ${curso.objetivo?.nombre} desde ${curso.origen?.nombre}`,
  },
};
const destino = path.join(APP, "src-tauri/tauri.curso.json");
fs.writeFileSync(destino, JSON.stringify(config, null, 2) + "\n");
console.log(`curso ${curso.id} (${curso.nombre}) en ${path.relative(REPO, dir) || "."} → ${path.relative(APP, destino)}`);

if (orden === "config") process.exit(0);
if (!["dev", "build"].includes(orden)) fallar(`orden desconocida «${orden}»: usa dev o build.`);

const tauri = path.join(APP, "node_modules/@tauri-apps/cli/tauri.js");
if (!fs.existsSync(tauri)) fallar("falta @tauri-apps/cli: ejecuta npm install en app/.");
const env = { ...process.env, LA_CURSO: curso.id, LANGUAGE_ACADEMY_CURSO: dir };
const hijo = spawn(process.execPath, [tauri, orden, "--config", destino, ...resto], { cwd: APP, env, stdio: "inherit" });
hijo.on("exit", (code) => process.exit(code ?? 1));
