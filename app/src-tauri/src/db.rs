//! Datos del alumno en SQLite: palabras dominadas, respuestas, ajustes y eventos.

use rusqlite::{params, Connection, OptionalExtension};
use std::collections::BTreeMap;
use std::path::Path;

pub struct Db(Connection);

const ESQUEMA: &str = "
CREATE TABLE IF NOT EXISTS ajustes (clave TEXT PRIMARY KEY, valor TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS dominadas (lema TEXT PRIMARY KEY, desde TEXT NOT NULL DEFAULT (datetime('now','localtime')));
CREATE TABLE IF NOT EXISTS respuestas (
  dia INTEGER NOT NULL, item TEXT NOT NULL, valor TEXT NOT NULL,
  actualizado TEXT NOT NULL DEFAULT (datetime('now','localtime')),
  PRIMARY KEY (dia, item)
);
CREATE TABLE IF NOT EXISTS correcciones (
  dia INTEGER PRIMARY KEY, json TEXT NOT NULL,
  importada TEXT NOT NULL DEFAULT (datetime('now','localtime'))
);
CREATE TABLE IF NOT EXISTS eventos (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  ts TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f','now','localtime')),
  tipo TEXT NOT NULL, dia INTEGER, datos TEXT
);
";

impl Db {
    pub fn abrir(ruta: &Path) -> rusqlite::Result<Self> {
        let c = Connection::open(ruta)?;
        c.execute_batch("PRAGMA journal_mode=WAL; PRAGMA foreign_keys=ON;")?;
        c.execute_batch(ESQUEMA)?;
        Ok(Db(c))
    }

    #[cfg(test)]
    pub fn memoria() -> Self {
        let c = Connection::open_in_memory().unwrap();
        c.execute_batch(ESQUEMA).unwrap();
        Db(c)
    }

    pub fn ajuste(&self, clave: &str) -> rusqlite::Result<Option<String>> {
        self.0
            .query_row("SELECT valor FROM ajustes WHERE clave = ?1", [clave], |r| r.get(0))
            .optional()
    }

    pub fn fijar_ajuste(&self, clave: &str, valor: &str) -> rusqlite::Result<()> {
        self.0.execute(
            "INSERT INTO ajustes (clave, valor) VALUES (?1, ?2)
             ON CONFLICT(clave) DO UPDATE SET valor = excluded.valor",
            params![clave, valor],
        )?;
        Ok(())
    }

    pub fn dominadas(&self) -> rusqlite::Result<Vec<String>> {
        let mut st = self.0.prepare("SELECT lema FROM dominadas")?;
        let v = st.query_map([], |r| r.get(0))?.collect::<Result<Vec<String>, _>>()?;
        Ok(v)
    }

    pub fn fijar_dominada(&self, lema: &str, si: bool) -> rusqlite::Result<()> {
        if si {
            self.0.execute("INSERT OR IGNORE INTO dominadas (lema) VALUES (?1)", [lema])?;
        } else {
            self.0.execute("DELETE FROM dominadas WHERE lema = ?1", [lema])?;
        }
        self.evento("dominada_toggle", None, &format!(r#"{{"lema":{:?},"estado":{}}}"#, lema, si))
    }

    /// Une las dominadas de un archivo (p. ej. analitica/dominadas.json) con las de la base.
    pub fn importar_dominadas(&self, lemas: &[String]) -> rusqlite::Result<()> {
        for l in lemas {
            self.0.execute("INSERT OR IGNORE INTO dominadas (lema) VALUES (?1)", [l])?;
        }
        Ok(())
    }

    pub fn respuestas(&self, dia: i64) -> rusqlite::Result<BTreeMap<String, String>> {
        let mut st = self.0.prepare("SELECT item, valor FROM respuestas WHERE dia = ?1")?;
        let m = st
            .query_map([dia], |r| Ok((r.get(0)?, r.get(1)?)))?
            .collect::<Result<BTreeMap<String, String>, _>>()?;
        Ok(m)
    }

    pub fn guardar_respuesta(&self, dia: i64, item: &str, valor: &str) -> rusqlite::Result<()> {
        self.0.execute(
            "INSERT INTO respuestas (dia, item, valor) VALUES (?1, ?2, ?3)
             ON CONFLICT(dia, item) DO UPDATE SET valor = excluded.valor, actualizado = datetime('now','localtime')",
            params![dia, item, valor],
        )?;
        Ok(())
    }

    /// Correcciones importadas a mano (pegadas o desde un archivo), por día.
    pub fn correccion(&self, dia: i64) -> rusqlite::Result<Option<String>> {
        self.0
            .query_row("SELECT json FROM correcciones WHERE dia = ?1", [dia], |r| r.get(0))
            .optional()
    }

    pub fn guardar_correccion(&self, dia: i64, json: &str) -> rusqlite::Result<()> {
        self.0.execute(
            "INSERT INTO correcciones (dia, json) VALUES (?1, ?2)
             ON CONFLICT(dia) DO UPDATE SET json = excluded.json, importada = datetime('now','localtime')",
            params![dia, json],
        )?;
        Ok(())
    }

    pub fn borrar_correccion(&self, dia: i64) -> rusqlite::Result<()> {
        self.0.execute("DELETE FROM correcciones WHERE dia = ?1", [dia])?;
        Ok(())
    }

    pub fn evento(&self, tipo: &str, dia: Option<i64>, datos: &str) -> rusqlite::Result<()> {
        self.0.execute(
            "INSERT INTO eventos (tipo, dia, datos) VALUES (?1, ?2, ?3)",
            params![tipo, dia, datos],
        )?;
        Ok(())
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn dominadas_toggle() {
        let db = Db::memoria();
        db.fijar_dominada("ekmek", true).unwrap();
        db.fijar_dominada("çay", true).unwrap();
        db.fijar_dominada("ekmek", false).unwrap();
        assert_eq!(db.dominadas().unwrap(), vec!["çay".to_string()]);
    }

    #[test]
    fn correccion_importada() {
        let db = Db::memoria();
        assert!(db.correccion(1).unwrap().is_none());
        db.guardar_correccion(1, "{\"nota\":7}").unwrap();
        db.guardar_correccion(1, "{\"nota\":8}").unwrap();
        assert_eq!(db.correccion(1).unwrap().unwrap(), "{\"nota\":8}");
        db.borrar_correccion(1).unwrap();
        assert!(db.correccion(1).unwrap().is_none());
    }

    #[test]
    fn respuestas_se_sobrescriben() {
        let db = Db::memoria();
        db.guardar_respuesta(1, "loc_ev", "evda").unwrap();
        db.guardar_respuesta(1, "loc_ev", "evde").unwrap();
        assert_eq!(db.respuestas(1).unwrap().get("loc_ev").unwrap(), "evde");
        assert!(db.respuestas(2).unwrap().is_empty());
    }
}
