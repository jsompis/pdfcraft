# Thai font backport

This feature-only backport adapts wongzaputt's `feat/thai-font-support` at
`7197aa49e0147836744433d1f7d55e2ce000bb3e` from
https://github.com/wongzaputt/pdfcraft onto storytold PdfCraft v0.23.2,
`1955e5635f37405e001a086eb00f06762d3296a7`.
The original contributor is wongzaputt; source and modifications retain the
repository's MIT OR Apache-2.0 licensing and existing notices. No new font
binary is distributed by the backport.

Selected source commits (oldest first):

```
c9e78f093dbeae13a0728cdbc95e8b8c789202ec
8d3c909a2eac0b2b6f0fcefdd35524a821a4286f
8332eca675c2322df7763435ea1001d1b39e338b
34f213f20ea6ae13c95dcd1d4587b70a2fc994ba
117948191c45a4c5bc12d1001a362a02aaaf2dae
a74927aed8824c8225d6cd273e45931ff38fc920
bf3774b4e6055543457ca3460f0b65523ddab3a8
9effdadd305c05a4d59be9a03c12ea0c9a409d24
cb104815dac94994e16fe8d220e1d346ec51be99
```

The net Thai hunks, not blind cherry-picks, are used. Printing, `.agent/`,
`.cargo/config.toml`, and standalone formatting commits are excluded here.
The separate full-branch integration deliberately has a different scope.

Compatibility changes retain v0.23.2's bundled Inter Greek/Cyrillic fallback,
wire only the Thai UI module, preserve the existing Thai reach assertion,
include active fonts in the UI list even with craft-fonts embedded, validate
static registrations instead of accepting fake bytes, and preserve the actual
Thai collection face index in loaded assets and previews.
Explicit PDFCRAFT_FONTS_DIR or PDFCRAFT_THAI_FONTS_DIR constrains runtime
discovery to that directory. CRAFT_FONTS_DIR is only an optional build hint;
it does not suppress ordinary app/system discovery. The supplemental default
TextBox fix and its evidence are documented in docs/thai-textbox-repair.md.

## Desktop defaults and saved selections

Patch 0003 prefers installed TH Sarabun New Regular for Thai text, including
builds with an optional craft-fonts checkout. Install the typeface locally.
No copy is distributed. Explicit runtime file and directory overrides take
precedence. Without TH Sarabun New, the optional embedded face or a discovered
face with coverage for marks and digits provides fallback. Standard PDF
fonts still draw Latin runs. Existing text keeps its source face.

FreeText and text/combo field choices store a display name in /PCThaiFont,
never an absolute path. Editing uses the selected local face with a scoped
shaping cache. A missing face can require reselection. Fill & Sign and page
marks keep separate defaults in each open document view. Dynamically loaded
font programs are interned for the static font API with a 128 MiB / 128-face
limit per process. The low-level registration API remains process-wide.

For a local default check with TH Sarabun New installed, run
`PDFCRAFT_TEST_EXPECT_FAMILY="TH Sarabun New" cargo test --locked -p pdfcraft-fonts --lib -- --test-threads=1`.
The legacy TH Sarabun New face has different vertical metrics and can lack
OpenType mark anchors. The tall-ink and GPOS regression cases need an
additional reference such as Noto Sans Thai in the build or font search path.

## Validation boundary

Both ordered patches reapplied on exact v0.23.2 with the same complete feature
tree. The normal Cargo cache was later explicitly authorized; the initial policy
refusal was not bypassed. Real Thai FreeText appearance/save/reopen/render,
default discovery and Greek/Cyrillic regression evidence is recorded in
patches/thai-font-support/textbox-repair.json and docs/thai-maintenance.md.
The earlier packaging checks alone did not establish default text-box usability.
No interactive GUI/accessibility or full release packaging pass is claimed.

Additional checks for a broader qualification, not all run by this maintenance gate:

```
cargo fmt --check
cargo test --profile low-disk -p pdfcraft-fonts --lib -- --test-threads=1
cargo test --profile low-disk -p pdfcraft-edit --lib added_thai_text_wraps_clusters_and_survives_reopen -- --exact tests::added_thai_text_wraps_clusters_and_survives_reopen
cargo test --profile low-disk -p pdfcraft-edit --lib added_greek_and_cyrillic_use_vector_fallback_and_survive_reopen
cargo clippy -p pdfcraft-fonts -p pdfcraft-edit -p pdfcraft-ui-egui -- -D warnings
```

Use real Thai font input, not a skipped positive check. A minimal test input
was downloaded only to the checkout's private `.git/integration-review/`:
craft-fonts `16bbfc3d451fad51971ca3f2a28c1e69e279b67c`,
`fonts/noto-sans-thai/NotoSansThai.ttf`, OFL-1.1, SHA-256
`5a1c559bb539583c8a1fd99d1c5b9491e5e14478c9cd2bd0970d5c3096cc9ef8`.
Its original OFL text is retained alongside it; its manifest entry is copied
unchanged from that pinned craft-fonts revision. It is not shipped in this patch.
