// JARVIS masaüstü istemcisi: sistem tepsisi + global kısayol (Alt+Space) + WebSocket.
use tauri::{Manager, tray::{TrayIconBuilder, MouseButton, TrayIconEvent}, Emitter};
#[cfg_attr(not(any(target_os="android", target_os="ios")), windows)]
tauri::Builder::default()
  .plugin(tauri_plugin_global_shortcut::Builder::new().build())
  .setup(|app| {
      let _tray = TrayIconBuilder::with_id("jarvis")
          .tooltip("JARVIS")
          .on_tray_icon_event(|tray, event| {
              if let TrayIconEvent::Click{button: MouseButton::Left, ..} = event {
                  use tauri::tray::TrayIconExt;
                  tray.app_handle().show().unwrap();
                  tray.app_handle().set_focus().unwrap();
              }
          })
          .build(app)?;
      // Sunucu adresi + token eşleşme sonrası ~/.jarvis/client.json'a yazılır.
      let handle = app.handle().clone();
      std::thread::spawn(move || {
          let cfg = std::fs::read_to_string(
              dirs::home_dir().unwrap().join(".jarvis/client.json")).unwrap_or_default();
          // cfg içindeki url/token ile ws bağlanması frontend'e devredilir (app.js)
          let _ = handle.emit("jarvis-config", cfg);
      });
      Ok(())
  })
  .run(tauri::generate_context!())
  .expect("error while running tauri application");
