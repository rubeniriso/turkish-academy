mod db;
mod repo;
mod srs;

use serde_json::{json, Value};
use std::collections::BTreeMap;
use std::path::PathBuf;
use std::sync::Mutex;
use tauri::{Manager, State};

struct App {
    db: Mutex<db::Db>,
    repo: Mutex<Option<PathBuf>>,
}

type R<T> = Result<T, String>;

fn err<E: std::fmt::Display>(e: E) -> String {
    e.to_string()
}

impl App {
    fn repo(&self) -> R<PathBuf> {
        self.repo
            .lock()
            .unwrap()
            .clone()
            .ok_or_else(|| "No encuentro la carpeta del curso. Elígela en Ajustes.".into())
    }
}

/// El curso para el que se compiló este ejecutable (`npm run curso`). Sin él, el de la raíz (turco).
const CURSO: Option<&str> = option_env!("LA_CURSO");

/// La carpeta del curso de este ejecutable dentro de `p`: `p` mismo o `p/cursos/<id>`.
fn curso_en(p: PathBuf) -> Option<PathBuf> {
    let Some(id) = CURSO else { return repo::es_repo(&p).then_some(p) };
    let dentro = p.join("cursos").join(id);
    [p, dentro].into_iter().find(|c| repo::es_repo(c) && repo::id_curso(c) == id)
}

/// Orden: variable LANGUAGE_ACADEMY_CURSO (o TURKISH_ACADEMY_REPO), ajuste guardado,
/// carpeta actual o del ejecutable.
fn localizar_repo(db: &db::Db) -> Option<PathBuf> {
    let candidatos = [
        std::env::var_os("LANGUAGE_ACADEMY_CURSO").map(PathBuf::from),
        std::env::var_os("TURKISH_ACADEMY_REPO").map(PathBuf::from),
        db.ajuste("repo").ok().flatten().map(PathBuf::from),
    ];
    candidatos
        .into_iter()
        .flatten()
        .find_map(curso_en)
        .or_else(|| std::env::current_dir().ok().and_then(|d| repo::buscar_curso(&d, CURSO)))
        .or_else(|| {
            std::env::current_exe()
                .ok()
                .and_then(|e| e.parent().and_then(|d| repo::buscar_curso(d, CURSO)))
        })
}

#[tauri::command]
fn get_repo(app: State<App>) -> Option<String> {
    app.repo.lock().unwrap().as_ref().map(|p| p.display().to_string())
}

#[tauri::command]
fn set_repo(app: State<App>, ruta: String) -> R<()> {
    let Some(p) = curso_en(PathBuf::from(&ruta)) else {
        return Err(match CURSO {
            Some(id) => format!("{ruta} no tiene el curso {id}: falta cursos/{id}/ con curso.json y dias/"),
            None => format!("{ruta} no parece una carpeta de curso: faltan curso.json o dias/"),
        });
    };
    let db = app.db.lock().unwrap();
    db.fijar_ajuste("repo", &p.display().to_string()).map_err(err)?;
    db.importar_dominadas(&repo::leer_dominadas_archivo(&p)).map_err(err)?;
    *app.repo.lock().unwrap() = Some(p);
    Ok(())
}

/// curso.json del curso abierto: idioma objetivo y de origen, alfabeto, nombre de la app.
#[tauri::command]
fn get_curso(app: State<App>) -> R<serde_json::Value> {
    Ok(repo::leer_curso(&app.repo()?))
}

#[tauri::command]
fn list_dias(app: State<App>) -> R<Vec<repo::DiaResumen>> {
    let r = app.repo()?;
    let mut v = repo::listar_dias(&r)?;
    for d in &mut v {
        d.nota = correccion(&app, &r, d.dia, d.extra)?.and_then(|(c, _)| c["nota"].as_f64());
    }
    Ok(v)
}

/// La importada en la app manda sobre la del repositorio. Devuelve también de dónde viene.
fn correccion(app: &App, r: &std::path::Path, dia: i64, extra: Option<i64>) -> R<Option<(Value, &'static str)>> {
    let clave = repo::clave_dia(dia, extra);
    if let Some(s) = app.db.lock().unwrap().correccion(clave).map_err(err)? {
        if let Ok(v) = serde_json::from_str::<Value>(&s) {
            return Ok(Some((v, "importada")));
        }
    }
    Ok(repo::leer_correccion(r, dia, extra).map(|v| (v, "repositorio")))
}

/// Corrección del día con las soluciones, o null si aún no está corregido.
#[tauri::command]
fn get_correccion(app: State<App>, dia: i64, extra: Option<i64>) -> R<Value> {
    let r = app.repo()?;
    Ok(match correccion(&app, &r, dia, extra)? {
        Some((c, origen)) => json!({ "correccion": c, "soluciones": repo::leer_soluciones(&r, dia, extra)?, "origen": origen }),
        None => Value::Null,
    })
}

/// Importa un correccion-dia-NN.json pegado o leído de un archivo. Devuelve el día.
#[tauri::command]
fn import_correccion(app: State<App>, dia: Option<i64>, extra: Option<i64>, texto: String) -> R<i64> {
    let v: Value = serde_json::from_str(texto.trim()).map_err(|e| format!("No es un JSON válido: {e}"))?;
    let d = repo::validar_correccion(&v, dia)?;
    let clave = repo::clave_dia(d, extra);
    let db = app.db.lock().unwrap();
    db.guardar_correccion(clave, &v.to_string()).map_err(err)?;
    db.evento("correccion_importada", Some(clave), &json!({ "nota": v["nota"] }).to_string()).map_err(err)?;
    Ok(d)
}

/// Quita la corrección importada; vuelve a verse la del repositorio, si hay.
#[tauri::command]
fn delete_correccion(app: State<App>, dia: i64, extra: Option<i64>) -> R<()> {
    app.db.lock().unwrap().borrar_correccion(repo::clave_dia(dia, extra)).map_err(err)
}

#[tauri::command]
fn get_dia(app: State<App>, dia: i64, extra: Option<i64>) -> R<Value> {
    let d = repo::leer_dia(&app.repo()?, dia, extra)?;
    app.db.lock().unwrap().evento("dia_abierto", Some(repo::clave_dia(dia, extra)), "{}").map_err(err)?;
    Ok(d)
}

#[tauri::command]
fn get_imagen(app: State<App>, dia: i64, extra: Option<i64>, src: String) -> R<String> {
    repo::leer_imagen(&app.repo()?, dia, extra, &src)
}

#[tauri::command]
fn get_progreso(app: State<App>) -> R<Value> {
    repo::leer_progreso(&app.repo()?)
}

#[tauri::command]
fn get_dialogo(app: State<App>) -> R<Value> {
    repo::leer_dialogo(&app.repo()?)
}

#[tauri::command]
fn list_gramatica(app: State<App>) -> R<Value> {
    repo::listar_gramatica(&app.repo()?)
}

#[tauri::command]
fn get_gramatica(app: State<App>, id: String) -> R<Value> {
    repo::leer_gramatica(&app.repo()?, &id)
}

#[tauri::command]
fn get_dominadas(app: State<App>) -> R<Vec<String>> {
    app.db.lock().unwrap().dominadas().map_err(err)
}

/// Marca o desmarca una palabra y reescribe analitica/dominadas.json.
#[tauri::command]
fn set_dominada(app: State<App>, lema: String, dominada: bool) -> R<Vec<String>> {
    let db = app.db.lock().unwrap();
    db.fijar_dominada(&lema, dominada).map_err(err)?;
    let v = db.dominadas().map_err(err)?;
    if let Ok(r) = app.repo() {
        repo::escribir_dominadas(&r, &v)?;
    }
    Ok(v)
}

#[tauri::command]
fn get_respuestas(app: State<App>, dia: i64, extra: Option<i64>) -> R<BTreeMap<String, String>> {
    app.db.lock().unwrap().respuestas(repo::clave_dia(dia, extra)).map_err(err)
}

#[tauri::command]
fn save_respuesta(app: State<App>, dia: i64, extra: Option<i64>, item: String, valor: String) -> R<()> {
    app.db.lock().unwrap().guardar_respuesta(repo::clave_dia(dia, extra), &item, &valor).map_err(err)
}

#[tauri::command]
fn log_evento(app: State<App>, tipo: String, dia: Option<i64>, datos: Value) -> R<()> {
    app.db.lock().unwrap().evento(&tipo, dia, &datos.to_string()).map_err(err)
}

/// Construye respuestas-dia-NN.json (docs/formato-json.md). Si llega `ruta`, lo escribe ahí.
#[tauri::command]
fn export_respuestas(
    app: State<App>,
    dia: i64,
    extra: Option<i64>,
    exportado: String,
    tiempos_min: Value,
    dominadas_nuevas: Vec<String>,
    ruta: Option<String>,
) -> R<String> {
    let db = app.db.lock().unwrap();
    let mut resp = db.respuestas(repo::clave_dia(dia, extra)).map_err(err)?;
    let cierre = resp.remove("cierre");
    let mut dominadas = db.dominadas().map_err(err)?;
    dominadas.sort();
    let sanguijuelas = db.sanguijuelas().map_err(err)?;
    let out = json!({
        "formato": "turkish-academy/respuestas@1",
        "dia": dia,
        "exportado": exportado,
        "tiempos_min": tiempos_min,
        "cierre": cierre,
        "respuestas": resp,
        "dominadas_nuevas": dominadas_nuevas,
        // Lista completa: analitica/dominadas.json no se sube al repo, así llega a Claude y Cursor.
        "dominadas": dominadas,
        // Palabras del repaso que se fallan una y otra vez: Claude las mete en la historia siguiente.
        "sanguijuelas": sanguijuelas,
    });
    let s = serde_json::to_string_pretty(&out).map_err(err)? + "\n";
    if let Some(r) = ruta {
        std::fs::write(&r, &s).map_err(|e| format!("{r}: {e}"))?;
    }
    db.evento("export_respuestas", Some(repo::clave_dia(dia, extra)), "{}").map_err(err)?;
    Ok(s)
}

// ── Repaso espaciado (tipo Anki) ──

#[tauri::command]
fn srs_cola(app: State<App>, reloj: db::Reloj) -> R<db::Cola> {
    let db = app.db.lock().unwrap();
    let o = db.opciones_srs().map_err(err)?;
    db.cola(&reloj, &o).map_err(err)
}

/// Responde 1 (Again), 2 (Hard) o 3 (Good) y devuelve la cola siguiente.
#[tauri::command]
fn srs_responder(app: State<App>, id: i64, boton: u8, reloj: db::Reloj, ms: i64) -> R<db::Cola> {
    let db = app.db.lock().unwrap();
    let o = db.opciones_srs().map_err(err)?;
    db.responder(id, boton, &reloj, ms, &o)?;
    db.cola(&reloj, &o).map_err(err)
}

#[tauri::command]
fn srs_deshacer(app: State<App>, reloj: db::Reloj) -> R<db::Cola> {
    let db = app.db.lock().unwrap();
    let o = db.opciones_srs().map_err(err)?;
    match db.deshacer().map_err(err)? {
        Some(t) => db.cola_con(t, &reloj, &o).map_err(err),
        None => db.cola(&reloj, &o).map_err(err),
    }
}

/// Mete palabras en el mazo y devuelve todos los lemas que hay en él.
#[tauri::command]
fn srs_anadir(app: State<App>, tarjetas: Vec<db::NuevaTarjeta>) -> R<Vec<String>> {
    let db = app.db.lock().unwrap();
    db.anadir_tarjetas(&tarjetas).map_err(err)?;
    db.lemas_mazo().map_err(err)
}

#[tauri::command]
fn srs_lemas(app: State<App>) -> R<Vec<String>> {
    app.db.lock().unwrap().lemas_mazo().map_err(err)
}

#[tauri::command]
fn srs_resumen(app: State<App>, reloj: db::Reloj) -> R<db::Resumen> {
    let db = app.db.lock().unwrap();
    let o = db.opciones_srs().map_err(err)?;
    db.resumen_repaso(&reloj, &o).map_err(err)
}

#[tauri::command]
fn srs_opciones(app: State<App>) -> R<srs::Opciones> {
    app.db.lock().unwrap().opciones_srs().map_err(err)
}

#[tauri::command]
fn srs_fijar_opciones(app: State<App>, opciones: srs::Opciones) -> R<()> {
    app.db.lock().unwrap().fijar_opciones_srs(&opciones).map_err(err)
}

#[cfg_attr(mobile, tauri::mobile_entry_point)]
pub fn run() {
    tauri::Builder::default()
        .plugin(tauri_plugin_opener::init())
        .plugin(tauri_plugin_dialog::init())
        .setup(|app| {
            let dir = app.path().app_data_dir()?;
            std::fs::create_dir_all(&dir)?;
            let db = db::Db::abrir(&dir.join("academy.db"))?;
            let repo = localizar_repo(&db);
            if let Some(r) = &repo {
                db.importar_dominadas(&repo::leer_dominadas_archivo(r))?;
            }
            app.manage(App { db: Mutex::new(db), repo: Mutex::new(repo) });
            Ok(())
        })
        .invoke_handler(tauri::generate_handler![
            get_repo,
            set_repo,
            get_curso,
            list_dias,
            get_dia,
            get_imagen,
            get_progreso,
            get_dialogo,
            list_gramatica,
            get_gramatica,
            get_dominadas,
            set_dominada,
            get_respuestas,
            save_respuesta,
            log_evento,
            export_respuestas,
            get_correccion,
            import_correccion,
            delete_correccion,
            srs_cola,
            srs_responder,
            srs_deshacer,
            srs_anadir,
            srs_lemas,
            srs_resumen,
            srs_opciones,
            srs_fijar_opciones
        ])
        .run(tauri::generate_context!())
        .expect("error al arrancar Language Academy");
}
