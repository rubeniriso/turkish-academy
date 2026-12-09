fn main() {
    // `npm run curso` compila con LA_CURSO=<id>: el ejecutable busca ese curso (src/lib.rs).
    println!("cargo:rerun-if-env-changed=LA_CURSO");
    tauri_build::build()
}
