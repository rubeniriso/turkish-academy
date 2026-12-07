//! Repaso espaciado: SM-2 con las opciones por defecto de Anki (planificador v3).
//!
//! Solo hay tres botones: Again (1), Hard (2) y Good (3). No hay Easy.
//! El módulo no toca la base ni la interfaz: recibe una tarjeta y devuelve la siguiente.
//! `app/src/lib/srs.ts` es la copia en TypeScript para el modo navegador: si cambia algo aquí, cambia allí.

use serde::{Deserialize, Serialize};

/// Opciones de Anki por defecto. Pasos en segundos, intervalos en días, facilidad en milésimas.
#[derive(Clone, Debug, Serialize, Deserialize, PartialEq)]
#[serde(default)]
pub struct Opciones {
    pub pasos: Vec<u32>,
    pub graduar: u32,
    pub facilidad_inicial: u32,
    pub pasos_re: Vec<u32>,
    pub min_intervalo: u32,
    pub nuevo_intervalo: f64,
    pub hard: f64,
    pub max_intervalo: u32,
    pub sanguijuela: u32,
    pub nuevas_dia: u32,
    pub repasos_dia: u32,
    /// Segundos que se adelanta una tarjeta en aprendizaje cuando no queda nada más.
    pub adelanto: u32,
    /// Hora a la que empieza el día de repaso.
    pub hora_corte: u32,
}

impl Default for Opciones {
    fn default() -> Self {
        Opciones {
            pasos: vec![60, 600],
            graduar: 1,
            facilidad_inicial: 2500,
            pasos_re: vec![600],
            min_intervalo: 1,
            nuevo_intervalo: 0.0,
            hard: 1.2,
            max_intervalo: 36500,
            sanguijuela: 8,
            nuevas_dia: 20,
            repasos_dia: 200,
            adelanto: 1200,
            hora_corte: 4,
        }
    }
}

pub const FACILIDAD_MIN: u32 = 1300;
/// Intervalo a partir del cual Anki llama «madura» a una tarjeta.
pub const MADURA: u32 = 21;

#[derive(Clone, Copy, Debug, Serialize, Deserialize, PartialEq, Eq)]
#[serde(rename_all = "lowercase")]
pub enum Estado {
    Nueva,
    Aprendiendo,
    Repaso,
    Reaprendiendo,
}

impl Estado {
    pub fn como_str(self) -> &'static str {
        match self {
            Estado::Nueva => "nueva",
            Estado::Aprendiendo => "aprendiendo",
            Estado::Repaso => "repaso",
            Estado::Reaprendiendo => "reaprendiendo",
        }
    }
    pub fn desde_str(s: &str) -> Estado {
        match s {
            "aprendiendo" => Estado::Aprendiendo,
            "repaso" => Estado::Repaso,
            "reaprendiendo" => Estado::Reaprendiendo,
            _ => Estado::Nueva,
        }
    }
}

/// Lo que el planificador necesita de una tarjeta.
/// `vence` (segundos Unix) vale en aprendizaje; `vence_dia` (día de repaso) vale en repaso.
#[derive(Clone, Debug, Serialize, Deserialize, PartialEq)]
pub struct Plan {
    pub estado: Estado,
    pub paso: u32,
    pub intervalo: u32,
    pub facilidad: u32,
    pub vence: i64,
    pub vence_dia: i64,
    pub fallos: u32,
    pub repasos: u32,
    pub sanguijuela: bool,
}

impl Plan {
    #[cfg(test)]
    pub fn nueva() -> Plan {
        Plan { estado: Estado::Nueva, paso: 0, intervalo: 0, facilidad: 0, vence: 0, vence_dia: 0, fallos: 0, repasos: 0, sanguijuela: false }
    }
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Boton {
    Again = 1,
    Hard = 2,
    Good = 3,
}

impl Boton {
    pub fn desde(n: u8) -> Option<Boton> {
        match n {
            1 => Some(Boton::Again),
            2 => Some(Boton::Hard),
            3 => Some(Boton::Good),
            _ => None,
        }
    }
}

/// Número en [0, 1) que sale siempre igual para la misma tarjeta y el mismo repaso,
/// para que el intervalo que se enseña encima del botón sea el que luego se aplica.
pub fn semilla(id: i64, repasos: u32) -> f64 {
    let mut x = (id as u64).wrapping_mul(0x9E37_79B9_7F4A_7C15) ^ (repasos as u64).wrapping_mul(0xBF58_476D_1CE4_E5B9);
    x ^= x >> 31;
    x = x.wrapping_mul(0x94D0_49BB_1331_11EB);
    x ^= x >> 29;
    (x % 1_000_000) as f64 / 1_000_000.0
}

/// Espera del botón Hard en un paso: en el primero, la media con el segundo (1 y 10 min → 5,5 min);
/// si solo hay un paso, 1,5 veces el paso (máximo un día más); en los demás, el mismo paso.
fn espera_hard(pasos: &[u32], paso: usize) -> u32 {
    let actual = pasos[paso.min(pasos.len() - 1)];
    if paso == 0 {
        match pasos.get(1) {
            Some(sig) => (actual + sig) / 2,
            None => (actual.saturating_mul(3) / 2).min(actual + 86_400),
        }
    } else {
        actual
    }
}

fn delta_fuzz(intervalo: f64) -> f64 {
    if intervalo < 2.5 {
        return 0.0;
    }
    [(2.5, 7.0, 0.15), (7.0, 20.0, 0.1), (20.0, f64::MAX, 0.05)]
        .iter()
        .fold(1.0, |d, (ini, fin, f)| d + f * (intervalo.min(*fin) - ini).max(0.0))
}

/// Intervalo de repaso con el desvío aleatorio de Anki, entre `minimo` y el máximo.
fn acotar(o: &Opciones, intervalo: f64, minimo: u32, azar: f64) -> u32 {
    let max = o.max_intervalo.max(1);
    let minimo = minimo.max(o.min_intervalo).max(1).min(max);
    let ivl = intervalo.clamp(minimo as f64, max as f64);
    let d = delta_fuzz(ivl);
    let mut bajo = ((ivl - d).round() as u32).clamp(minimo, max);
    let mut alto = ((ivl + d).round() as u32).clamp(minimo, max);
    if bajo > alto {
        std::mem::swap(&mut bajo, &mut alto);
    }
    if alto == bajo && alto > 2 && alto < max {
        alto = bajo + 1;
    }
    if d == 0.0 {
        return (ivl.round() as u32).clamp(minimo, max);
    }
    (bajo as f64 + azar * (1 + alto - bajo) as f64).floor() as u32
}

fn graduar(mut p: Plan, intervalo: u32, hoy: i64) -> Plan {
    p.estado = Estado::Repaso;
    p.paso = 0;
    p.intervalo = intervalo;
    p.vence_dia = hoy + intervalo as i64;
    p
}

/// Aplica una respuesta. `ahora` en segundos Unix, `hoy` es el día de repaso (empieza a la hora de corte).
pub fn responder(p: &Plan, b: Boton, ahora: i64, hoy: i64, o: &Opciones, azar: f64) -> Plan {
    let mut n = p.clone();
    n.repasos += 1;
    match p.estado {
        Estado::Nueva | Estado::Aprendiendo | Estado::Reaprendiendo => {
            let re = p.estado == Estado::Reaprendiendo;
            let pasos = if re { &o.pasos_re } else { &o.pasos };
            if p.estado == Estado::Nueva {
                n.estado = Estado::Aprendiendo;
                n.paso = 0;
                n.facilidad = o.facilidad_inicial;
            }
            let fin = |n: Plan| if re { let i = n.intervalo; graduar(n, i, hoy) } else { graduar(n, o.graduar.max(1), hoy) };
            if pasos.is_empty() {
                return fin(n);
            }
            let paso = (n.paso as usize).min(pasos.len() - 1);
            match b {
                Boton::Again => {
                    n.paso = 0;
                    n.vence = ahora + pasos[0] as i64;
                }
                Boton::Hard => {
                    n.paso = paso as u32;
                    n.vence = ahora + espera_hard(pasos, paso) as i64;
                }
                Boton::Good => {
                    if paso + 1 < pasos.len() {
                        n.paso = paso as u32 + 1;
                        n.vence = ahora + pasos[paso + 1] as i64;
                    } else {
                        return fin(n);
                    }
                }
            }
            n
        }
        Estado::Repaso => {
            let actual = p.intervalo.max(1);
            let tarde = (hoy - p.vence_dia).max(0) as f64;
            let f = p.facilidad.max(FACILIDAD_MIN);
            match b {
                Boton::Again => {
                    n.facilidad = f.saturating_sub(200).max(FACILIDAD_MIN);
                    n.fallos += 1;
                    let ivl = ((actual as f64 * o.nuevo_intervalo).round() as u32).max(o.min_intervalo).clamp(1, o.max_intervalo.max(1));
                    n.intervalo = ivl;
                    let umbral = o.sanguijuela;
                    if umbral > 0 && n.fallos >= umbral && (n.fallos - umbral) % (umbral / 2).max(1) == 0 {
                        n.sanguijuela = true;
                    }
                    if o.pasos_re.is_empty() {
                        return graduar(n, ivl, hoy);
                    }
                    n.estado = Estado::Reaprendiendo;
                    n.paso = 0;
                    n.vence = ahora + o.pasos_re[0] as i64;
                    n
                }
                Boton::Hard => {
                    n.facilidad = f.saturating_sub(150).max(FACILIDAD_MIN);
                    let min = if o.hard <= 1.0 { 0 } else { actual + 1 };
                    let ivl = acotar(o, actual as f64 * o.hard, min, azar);
                    graduar(n, ivl, hoy)
                }
                Boton::Good => {
                    let min = if o.hard <= 1.0 { actual + 1 } else { acotar(o, actual as f64 * o.hard, actual + 1, azar) + 1 };
                    let ivl = acotar(o, (actual as f64 + tarde / 2.0) * f as f64 / 1000.0, min, azar);
                    graduar(n, ivl, hoy)
                }
            }
        }
    }
}

/// Segundos hasta que vuelve la tarjeta con cada botón (Again, Hard, Good), para enseñarlos encima.
/// En repaso cuenta días enteros (× 86 400).
pub fn previsto(p: &Plan, ahora: i64, hoy: i64, o: &Opciones, azar: f64) -> [i64; 3] {
    [Boton::Again, Boton::Hard, Boton::Good].map(|b| {
        let n = responder(p, b, ahora, hoy, o, azar);
        match n.estado {
            Estado::Repaso => (n.vence_dia - hoy) * 86_400,
            _ => n.vence - ahora,
        }
    })
}

#[cfg(test)]
mod tests {
    use super::*;

    const AHORA: i64 = 1_800_000_000;
    const HOY: i64 = 20_000;

    fn o() -> Opciones {
        Opciones::default()
    }

    #[test]
    fn nueva_con_tres_good_se_gradua_a_un_dia() {
        let p = Plan::nueva();
        let a = responder(&p, Boton::Good, AHORA, HOY, &o(), 0.5);
        assert_eq!((a.estado, a.paso, a.vence - AHORA, a.facilidad), (Estado::Aprendiendo, 1, 600, 2500));
        let b = responder(&a, Boton::Good, AHORA + 600, HOY, &o(), 0.5);
        assert_eq!((b.estado, b.intervalo, b.vence_dia), (Estado::Repaso, 1, HOY + 1));
        assert_eq!(b.repasos, 2);
    }

    #[test]
    fn botones_de_una_nueva() {
        // Lo que enseña Anki: 1 min, 6 min (5,5), 10 min.
        assert_eq!(previsto(&Plan::nueva(), AHORA, HOY, &o(), 0.5), [60, 330, 600]);
    }

    #[test]
    fn hard_en_el_segundo_paso_repite_el_paso() {
        let a = responder(&Plan::nueva(), Boton::Good, AHORA, HOY, &o(), 0.5);
        let b = responder(&a, Boton::Hard, AHORA, HOY, &o(), 0.5);
        assert_eq!((b.paso, b.vence - AHORA), (1, 600));
        let c = responder(&b, Boton::Again, AHORA, HOY, &o(), 0.5);
        assert_eq!((c.paso, c.vence - AHORA), (0, 60));
    }

    fn en_repaso(intervalo: u32, facilidad: u32) -> Plan {
        Plan { estado: Estado::Repaso, intervalo, facilidad, vence_dia: HOY, ..Plan::nueva() }
    }

    #[test]
    fn primer_repaso_tras_graduar() {
        // Intervalo 1, facilidad 250 %: Hard 2 días, Good 3 días (sin desvío por debajo de 2,5).
        let p = en_repaso(1, 2500);
        let v = previsto(&p, AHORA, HOY, &o(), 0.0);
        assert_eq!(v[1] / 86_400, 2);
        assert_eq!(v[2] / 86_400, 3);
    }

    #[test]
    fn good_multiplica_por_la_facilidad_con_desvio() {
        let p = en_repaso(10, 2500);
        // 25 días ± (1 + 0,15·4,5 + 0,1·13 + 0,05·5) ≈ 3,2 → entre 22 y 28.
        for azar in [0.0, 0.3, 0.99] {
            let n = responder(&p, Boton::Good, AHORA, HOY, &o(), azar);
            assert!((22..=28).contains(&n.intervalo), "{}", n.intervalo);
            assert_eq!(n.facilidad, 2500);
        }
        let h = responder(&p, Boton::Hard, AHORA, HOY, &o(), 0.5);
        assert!((11..=13).contains(&h.intervalo), "{}", h.intervalo);
        assert_eq!(h.facilidad, 2350);
    }

    #[test]
    fn good_cuenta_la_mitad_del_retraso() {
        let mut p = en_repaso(10, 2500);
        p.vence_dia = HOY - 10;
        let n = responder(&p, Boton::Good, AHORA, HOY, &o(), 0.5);
        // (10 + 5) × 2,5 = 37,5 ± 2,9
        assert!((35..=40).contains(&n.intervalo), "{}", n.intervalo);
    }

    #[test]
    fn fallo_en_repaso() {
        let p = en_repaso(30, 2500);
        let n = responder(&p, Boton::Again, AHORA, HOY, &o(), 0.5);
        assert_eq!((n.estado, n.facilidad, n.fallos, n.intervalo, n.vence - AHORA), (Estado::Reaprendiendo, 2300, 1, 1, 600));
        // Hard en el único paso de reaprendizaje: 1,5 × 10 min.
        assert_eq!(previsto(&n, AHORA, HOY, &o(), 0.5), [600, 900, 86_400]);
        let g = responder(&n, Boton::Good, AHORA + 600, HOY, &o(), 0.5);
        assert_eq!((g.estado, g.intervalo, g.vence_dia), (Estado::Repaso, 1, HOY + 1));
    }

    #[test]
    fn la_facilidad_no_baja_de_130() {
        let mut p = en_repaso(5, 1400);
        p = responder(&p, Boton::Again, AHORA, HOY, &o(), 0.5);
        assert_eq!(p.facilidad, 1300);
        let h = responder(&en_repaso(5, 1350), Boton::Hard, AHORA, HOY, &o(), 0.5);
        assert_eq!(h.facilidad, 1300);
    }

    #[test]
    fn sanguijuela_a_los_ocho_fallos() {
        let mut p = en_repaso(5, 2500);
        p.fallos = 6;
        let a = responder(&p, Boton::Again, AHORA, HOY, &o(), 0.5);
        assert!(!a.sanguijuela);
        let mut b = en_repaso(5, 2500);
        b.fallos = 7;
        assert!(responder(&b, Boton::Again, AHORA, HOY, &o(), 0.5).sanguijuela);
    }

    #[test]
    fn hard_nunca_baja_del_intervalo_mas_uno_y_good_supera_a_hard() {
        for ivl in [1, 2, 3, 5, 8, 40, 300] {
            for azar in [0.0, 0.5, 0.999] {
                let p = en_repaso(ivl, 1300);
                let h = responder(&p, Boton::Hard, AHORA, HOY, &o(), azar).intervalo;
                let g = responder(&p, Boton::Good, AHORA, HOY, &o(), azar).intervalo;
                assert!(h > ivl, "hard {h} ivl {ivl}");
                assert!(g > h, "good {g} hard {h}");
            }
        }
    }

    #[test]
    fn semilla_estable() {
        assert_eq!(semilla(7, 3), semilla(7, 3));
        assert!((0.0..1.0).contains(&semilla(123, 9)));
    }
}
