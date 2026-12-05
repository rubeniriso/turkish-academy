//! Lectura del contenido del repositorio: dias/NN/dia.json, analitica/ y programa/.

use base64::Engine;
use serde::Serialize;
use serde_json::{Map, Value};
use std::fs;
use std::path::{Component, Path, PathBuf};

const ALFABETO: &str = "abcçdefgğhıijklmnoöprsştuüvyz";

/// Un repositorio válido tiene AGENTS.md y la carpeta dias/.
pub fn es_repo(p: &Path) -> bool {
    p.join("AGENTS.md").is_file() && p.join("dias").is_dir()
}

/// Busca el repositorio subiendo desde `desde`.
pub fn buscar_repo(desde: &Path) -> Option<PathBuf> {
    desde.ancestors().find(|p| es_repo(p)).map(Path::to_path_buf)
}

fn leer_json(p: &Path) -> Result<Value, String> {
    let s = fs::read_to_string(p).map_err(|e| format!("{}: {e}", p.display()))?;
    serde_json::from_str(&s).map_err(|e| format!("{}: {e}", p.display()))
}

fn ruta_dia(repo: &Path, dia: i64) -> PathBuf {
    repo.join("dias").join(format!("{dia:02}"))
}

#[derive(Serialize)]
pub struct DiaResumen {
    pub dia: i64,
    pub titulo: String,
    pub fecha: Option<String>,
    pub foco: Option<String>,
    pub tipo: Option<String>,
    pub tematica: Option<String>,
    pub frases: Option<i64>,
    pub portada: Option<String>,
}

/// Todos los días, del más reciente al más antiguo.
pub fn listar_dias(repo: &Path) -> Result<Vec<DiaResumen>, String> {
    let mut v = Vec::new();
    let dir = repo.join("dias");
    for e in fs::read_dir(&dir).map_err(|e| format!("{}: {e}", dir.display()))? {
        let e = e.map_err(|e| e.to_string())?;
        let f = e.path().join("dia.json");
        if !f.is_file() {
            continue;
        }
        let j = leer_json(&f)?;
        let s = |k: &str| j.get(k).and_then(Value::as_str).map(str::to_string);
        let portada = j["historia"]
            .as_array()
            .and_then(|h| h.iter().find(|b| b["tipo"] == "imagen"))
            .and_then(|b| b["src"].as_str())
            .map(str::to_string);
        v.push(DiaResumen {
            dia: j["dia"].as_i64().ok_or_else(|| format!("{}: falta dia", f.display()))?,
            titulo: s("titulo").unwrap_or_default(),
            fecha: s("fecha"),
            foco: s("foco"),
            tipo: s("tipo"),
            tematica: s("tematica"),
            frases: j["frases"].as_i64(),
            portada,
        });
    }
    v.sort_by(|a, b| b.dia.cmp(&a.dia));
    Ok(v)
}

/// El día sin soluciones: la app no enseña `respuesta` ni `explicacion` antes de la corrección.
pub fn leer_dia(repo: &Path, dia: i64) -> Result<Value, String> {
    let mut j = leer_json(&ruta_dia(repo, dia).join("dia.json"))?;
    if let Some(bloques) = j["ejercicios"].as_array_mut() {
        for b in bloques {
            if let Some(items) = b["items"].as_array_mut() {
                for it in items {
                    if let Some(o) = it.as_object_mut() {
                        o.remove("respuesta");
                        o.remove("explicacion");
                    }
                }
            }
        }
    }
    Ok(j)
}

/// Imagen de un día como data URL. Solo rutas relativas dentro de la carpeta del día.
pub fn leer_imagen(repo: &Path, dia: i64, src: &str) -> Result<String, String> {
    let rel = Path::new(src);
    if rel.components().any(|c| !matches!(c, Component::Normal(_))) {
        return Err(format!("ruta no permitida: {src}"));
    }
    let p = ruta_dia(repo, dia).join(rel);
    let bytes = fs::read(&p).map_err(|e| format!("{}: {e}", p.display()))?;
    let mime = match p.extension().and_then(|e| e.to_str()).map(str::to_ascii_lowercase).as_deref() {
        Some("png") => "image/png",
        Some("webp") => "image/webp",
        Some("svg") => "image/svg+xml",
        _ => "image/jpeg",
    };
    Ok(format!("data:{mime};base64,{}", base64::engine::general_purpose::STANDARD.encode(bytes)))
}

/// progreso.json, fallos.json y estado.json en un solo objeto.
pub fn leer_progreso(repo: &Path) -> Result<Value, String> {
    let mut m = Map::new();
    for (k, rel) in [
        ("progreso", "analitica/progreso.json"),
        ("fallos", "analitica/fallos.json"),
        ("estado", "programa/estado.json"),
    ] {
        let p = repo.join(rel);
        m.insert(k.into(), if p.is_file() { leer_json(&p)? } else { Value::Null });
    }
    Ok(Value::Object(m))
}

pub fn leer_dominadas_archivo(repo: &Path) -> Vec<String> {
    leer_json(&repo.join("analitica/dominadas.json"))
        .ok()
        .and_then(|v| serde_json::from_value(v).ok())
        .unwrap_or_default()
}

fn clave_tr(s: &str) -> Vec<usize> {
    s.chars()
        .map(|c| ALFABETO.chars().position(|a| a == c).unwrap_or(100 + c as usize))
        .collect()
}

/// Escribe analitica/dominadas.json en orden alfabético turco, para Claude y Cursor.
pub fn escribir_dominadas(repo: &Path, lemas: &[String]) -> Result<(), String> {
    let mut v = lemas.to_vec();
    v.sort_by_key(|s| clave_tr(s));
    v.dedup();
    let p = repo.join("analitica/dominadas.json");
    let s = serde_json::to_string_pretty(&v).map_err(|e| e.to_string())? + "\n";
    fs::write(&p, s).map_err(|e| format!("{}: {e}", p.display()))
}

#[derive(Serialize, Clone)]
pub struct Tema {
    pub id: String,
    pub titulo: String,
    pub categoria: String,
    pub orden: i64,
    pub nivel: Option<String>,
    pub estado: Option<String>,
    pub foco: Option<String>,
}

/// Separa el frontmatter (`clave: valor` entre `---`) del cuerpo en Markdown.
fn partir_frontmatter(s: &str) -> (Map<String, Value>, &str) {
    let mut m = Map::new();
    let Some(resto) = s.strip_prefix("---\n") else { return (m, s) };
    let Some(fin) = resto.find("\n---\n") else { return (m, s) };
    for linea in resto[..fin].lines() {
        if let Some((k, v)) = linea.split_once(':') {
            m.insert(k.trim().into(), Value::String(v.trim().into()));
        }
    }
    (m, resto[fin + 5..].trim_start())
}

fn id_valido(id: &str) -> bool {
    !id.is_empty() && id.chars().all(|c| c.is_ascii_lowercase() || c.is_ascii_digit() || c == '-')
}

fn leer_tema(p: &Path, id: &str) -> Result<(Tema, String), String> {
    let s = fs::read_to_string(p).map_err(|e| format!("{}: {e}", p.display()))?;
    let (m, cuerpo) = partir_frontmatter(&s);
    let g = |k: &str| m.get(k).and_then(Value::as_str).map(str::to_string);
    Ok((
        Tema {
            id: id.into(),
            titulo: g("titulo").unwrap_or_else(|| id.into()),
            categoria: g("categoria").unwrap_or_default(),
            orden: g("orden").and_then(|o| o.parse().ok()).unwrap_or(99),
            nivel: g("nivel"),
            estado: g("estado"),
            foco: g("foco"),
        },
        cuerpo.to_string(),
    ))
}

/// Categorías (gramatica/categorias.json) y todos los temas, ordenados.
pub fn listar_gramatica(repo: &Path) -> Result<Value, String> {
    let dir = repo.join("gramatica");
    let categorias = leer_json(&dir.join("categorias.json"))?;
    let mut temas = Vec::new();
    for e in fs::read_dir(&dir).map_err(|e| format!("{}: {e}", dir.display()))? {
        let p = e.map_err(|e| e.to_string())?.path();
        let Some(id) = p.file_name().and_then(|n| n.to_str()).and_then(|n| n.strip_suffix(".md")) else { continue };
        if id_valido(id) {
            temas.push(leer_tema(&p, id)?.0);
        }
    }
    temas.sort_by(|a, b| (a.categoria.as_str(), a.orden, a.id.as_str()).cmp(&(b.categoria.as_str(), b.orden, b.id.as_str())));
    Ok(serde_json::json!({ "categorias": categorias, "temas": temas }))
}

pub fn leer_gramatica(repo: &Path, id: &str) -> Result<Value, String> {
    if !id_valido(id) {
        return Err(format!("tema no válido: {id}"));
    }
    let (t, cuerpo) = leer_tema(&repo.join("gramatica").join(format!("{id}.md")), id)?;
    Ok(serde_json::json!({ "tema": t, "cuerpo": cuerpo }))
}

#[cfg(test)]
mod tests {
    use super::*;

    fn repo() -> PathBuf {
        Path::new(env!("CARGO_MANIFEST_DIR")).join("../..").canonicalize().unwrap()
    }

    #[test]
    fn encuentra_el_repo() {
        assert_eq!(buscar_repo(Path::new(env!("CARGO_MANIFEST_DIR"))), Some(repo()));
    }

    #[test]
    fn dia_1_sin_soluciones() {
        let d = leer_dia(&repo(), 1).unwrap();
        assert_eq!(d["titulo"], "Sabah");
        let s = d["ejercicios"].to_string();
        assert!(!s.contains("\"respuesta\"") && !s.contains("\"explicacion\""));
    }

    #[test]
    fn lista_del_mas_reciente_al_mas_antiguo() {
        let v = listar_dias(&repo()).unwrap();
        assert!(v.windows(2).all(|w| w[0].dia > w[1].dia));
        assert_eq!(v.last().unwrap().dia, 1);
    }

    #[test]
    fn imagen_no_sale_de_la_carpeta() {
        assert!(leer_imagen(&repo(), 1, "../../AGENTS.md").is_err());
        assert!(leer_imagen(&repo(), 1, "images/kalkiyor.jpg").unwrap().starts_with("data:image/jpeg;base64,"));
    }

    #[test]
    fn gramatica_por_categorias() {
        let g = listar_gramatica(&repo()).unwrap();
        let cats: Vec<&str> = g["categorias"].as_array().unwrap().iter().map(|c| c["id"].as_str().unwrap()).collect();
        let temas = g["temas"].as_array().unwrap();
        assert!(temas.len() > 10);
        assert!(temas.iter().all(|t| cats.contains(&t["categoria"].as_str().unwrap())), "tema con categoría desconocida");
        let t = leer_gramatica(&repo(), "caso-locativo").unwrap();
        assert_eq!(t["tema"]["categoria"], "casos");
        assert!(t["cuerpo"].as_str().unwrap().starts_with("Significa"));
        assert!(leer_gramatica(&repo(), "../AGENTS").is_err());
    }

    #[test]
    fn la_guia_del_dia_1_existe() {
        let d = leer_dia(&repo(), 1).unwrap();
        for id in d["guia"].as_array().unwrap() {
            leer_gramatica(&repo(), id.as_str().unwrap()).unwrap();
        }
    }

    #[test]
    fn orden_turco() {
        let mut v = vec!["zeytin", "çay", "ışık", "cam", "iyi", "şeker"];
        v.sort_by_key(|s| clave_tr(s));
        assert_eq!(v, vec!["cam", "çay", "ışık", "iyi", "şeker", "zeytin"]);
    }
}
