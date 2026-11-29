#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

fn main() {
    oqab_ai_desktop_lib::run();
}

mod oqab_ai_desktop_lib {
    pub fn run() {
        tauri::Builder::default()
            .run(tauri::generate_context!())
            .expect("error while running Oqab AI desktop application");
    }
}
