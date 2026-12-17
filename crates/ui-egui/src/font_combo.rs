//! Reusable font selection combo box offering Standard PDF fonts,
//! Auto-discovered Thai / System fonts, and Windows Installed Fonts.

use egui::Ui;

/// The user's selection in the font combobox.
#[derive(Clone, Debug, PartialEq)]
pub(crate) enum FontSelection {
    /// Standard PDF font family: "Helvetica", "Times", "Courier"
    Standard(&'static str),
    /// A discovered Thai / system font entry
    Thai(pdfcraft_fonts::ThaiFontEntry),
    /// A font file installed on this computer
    Installed(std::path::PathBuf),
}

/// Render a font selection combo box.
///
/// Returns `Some(FontSelection)` when a new font is chosen by the user.
/// Validate before returning a selection. The caller decides its scope.
pub(crate) fn font_combo_box(
    ui: &mut Ui,
    id_salt: impl std::hash::Hash + std::fmt::Debug,
    current_label: &str,
    width: Option<f32>,
) -> Option<FontSelection> {
    let mut chosen = None;
    let error_id = ui.make_persistent_id(("font-error", &id_salt));

    let mut combo = egui::ComboBox::from_id_salt(id_salt).selected_text(current_label);
    if let Some(w) = width {
        combo = combo.width(w);
    }

    combo.show_ui(ui, |ui| {
        // 1. Standard fonts
        for std_name in ["Helvetica", "Times", "Courier"] {
            let selected = current_label.eq_ignore_ascii_case(std_name) || (std_name == "Times" && current_label.eq_ignore_ascii_case("Times Roman"));
            let display_name = if std_name == "Times" { "Times Roman" } else { std_name };
            if ui.selectable_label(selected, display_name).clicked() {
                chosen = Some(FontSelection::Standard(std_name));
            }
        }

        // 2. Discovered Thai / System Fonts
        #[cfg(not(target_arch = "wasm32"))]
        {
            let thai_fonts = pdfcraft_fonts::available_thai_fonts();
            if !thai_fonts.is_empty() {
                ui.separator();
                ui.label(egui::RichText::new(tl!("Thai / System fonts")).small());
                for entry in &thai_fonts {
                    let selected = current_label == entry.name || current_label == entry.family;
                    if ui.selectable_label(selected, &entry.name).clicked() {
                        chosen = Some(FontSelection::Thai(entry.clone()));
                    }
                }
            }
        }

        // 3. Installed fonts on computer
        #[cfg(not(target_arch = "wasm32"))]
        {
            ui.separator();
            ui.menu_button(tl!("Installed fonts…"), |ui| {
                ui.set_min_width(260.0);
                let reload = ui.button(tl!("Reload")).clicked();
                let list_id = ui.scope_id().with("font-combo-installed-fonts");
                let list: Vec<pdfcraft_engine::text_fonts::FontFile> = if reload {
                    let discovered = pdfcraft_engine::text_fonts::discover(&pdfcraft_engine::text_fonts::installed_directories());
                    ui.data_mut(|d| d.insert_temp(list_id, discovered.clone()));
                    discovered
                } else if let Some(cached) = ui.data(|d| d.get_temp::<Vec<pdfcraft_engine::text_fonts::FontFile>>(list_id)) {
                    cached
                } else {
                    let discovered = pdfcraft_engine::text_fonts::discover(&pdfcraft_engine::text_fonts::installed_directories());
                    ui.data_mut(|d| d.insert_temp(list_id, discovered.clone()));
                    discovered
                };
                if list.is_empty() {
                    ui.label(tl!("No openly licensed document fonts found. Load a font file."));
                } else {
                    let search_id = ui.scope_id().with("font-picker-search");
                    let mut query = ui.data(|d| d.get_temp::<String>(search_id)).unwrap_or_default();
                    let resp = ui.add(egui::TextEdit::singleline(&mut query).hint_text(tl!("Search…")).desired_width(ui.available_width() - 8.0));
                    if resp.changed() {
                        ui.data_mut(|d| d.insert_temp(search_id, query.clone()));
                    }
                    ui.separator();

                    let query_lower = query.trim().to_lowercase();
                    let mut families: std::collections::BTreeMap<&str, Vec<&pdfcraft_engine::text_fonts::FontFile>> =
                        std::collections::BTreeMap::new();
                    for font in &list {
                        if query_lower.is_empty()
                            || font.family.to_lowercase().contains(&query_lower)
                            || font.face.to_lowercase().contains(&query_lower)
                        {
                            families.entry(&font.family).or_default().push(font);
                        }
                    }

                    if families.is_empty() {
                        ui.label(tl!("No openly licensed document fonts found. Load a font file."));
                    } else {
                        egui::ScrollArea::vertical().max_height(350.0).show(ui, |ui| {
                            for (family, faces) in families {
                                if faces.len() == 1 {
                                    if let Some(&font) = faces.first() {
                                        let label = if font.face != font.family && !font.face.is_empty() { font.face.as_str() } else { family };
                                        if ui.button(label).clicked() {
                                            chosen = Some(FontSelection::Installed(font.path.clone()));
                                            ui.close();
                                        }
                                    }
                                } else {
                                    ui.menu_button(family, |ui| {
                                        ui.set_min_width(180.0);
                                        for font in faces {
                                            let label =
                                                font.face.strip_prefix(family).map(str::trim).filter(|s| !s.is_empty()).unwrap_or(font.face.as_str());
                                            if ui.button(label).clicked() {
                                                chosen = Some(FontSelection::Installed(font.path.clone()));
                                                ui.close();
                                            }
                                        }
                                    });
                                }
                            }
                        });
                    }
                }
            });
        }
    });

    if let Some(sel) = chosen.take() {
        chosen = match sel {
            FontSelection::Installed(path) => pdfcraft_fonts::available_thai_fonts().into_iter().find(|e| e.path == path).map(FontSelection::Thai),
            other => Some(other),
        };
        if let Some(FontSelection::Thai(entry)) = &chosen
            && pdfcraft_fonts::thai_font_named(&entry.name).is_none()
        {
            chosen = None
        }
        ui.data_mut(|d| d.insert_temp(error_id, chosen.is_none()));
    }
    if ui.data(|d| d.get_temp::<bool>(error_id).unwrap_or_default()) {
        ui.colored_label(ui.visuals().error_fg_color, tl!("Cannot load this font. Choose a font with Thai characters."));
    }
    chosen
}

/// FontId for dialog previews: uses the dedicated `"thai-preview"` family when registered so
/// changing the document Thai font updates the preview without changing the UI/Comments font.
pub(crate) fn preview_font_id(ctx: &egui::Context, size: f32, monospace: bool) -> egui::FontId {
    let preview_family = egui::FontFamily::Name("thai-preview".into());
    if !monospace && ctx.fonts(|f| f.definitions().families.contains_key(&preview_family)) {
        return egui::FontId::new(size, preview_family);
    }
    if monospace { egui::FontId::monospace(size) } else { egui::FontId::proportional(size) }
}

/// Register the currently active Thai font under `"thai-preview"` for dialog previews.
pub(crate) fn sync_preview_font(ctx: &egui::Context, name: Option<&str>) {
    #[cfg(not(target_arch = "wasm32"))]
    if let Some(active) = name.and_then(pdfcraft_fonts::thai_font_named).or_else(pdfcraft_fonts::active_thai_font) {
        let mut defs = ctx.fonts(|f| f.definitions().clone());
        let mut stack = defs.families.get(&egui::FontFamily::Proportional).cloned().unwrap_or_default();
        let preview_key = "thai-preview-active".to_owned();
        stack.retain(|n| n != &preview_key);
        let mut data = egui::FontData::from_static(active.bytes);
        data.index = active.index;
        defs.font_data.insert(preview_key.clone(), std::sync::Arc::new(data));
        stack.insert(0, preview_key);
        defs.families.insert(egui::FontFamily::Name("thai-preview".into()), stack);
        ctx.set_fonts(defs);
    }
    #[cfg(target_arch = "wasm32")]
    let _ = (ctx, name);
}
