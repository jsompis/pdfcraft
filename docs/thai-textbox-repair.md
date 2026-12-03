# Thai text-box integration regression

## Cause and corrected default behavior

The working fork's default branch and `feat/thai-font-support` both resolved to
`7197aa49e0147836744433d1f7d55e2ce000bb3e` when checked. It appends the optional
`CRAFT_FONTS_DIR` build hint to runtime font candidates and continues searching
app-relative and installed fonts. The previous integration changed this to an
early return, and also suppressed the final host-font fallback whenever that
build hint existed. This was an integration regression, not evidence that the
user omitted font setup.

Cargo sets the hint through `.cargo/config.toml`, including when `../craft-fonts`
does not exist. Thus identical ordinary commands could work in the fork and
fail in the integration. The fix restores build-hint fallback. Explicit runtime
`PDFCRAFT_FONTS_DIR` / `PDFCRAFT_THAI_FONTS_DIR` overrides remain authoritative;
the compile-time hint alone no longer restricts runtime discovery.

`cargo xtask models` is unchanged and downloads only OCR models. It does not
fetch or install Thai fonts. No OCR model download was needed to diagnose this.

## User recipe (unchanged font environment)

On a clean checkout of this integration branch:

```sh
git switch integrate/v0.23.2-full-thai-branch
git pull --ff-only origin integrate/v0.23.2-full-thai-branch
cargo xtask models
cargo run --release --locked -p pdfcraft
```

No extra font environment is needed to repair this regression on a machine
where the original fork's automatic font discovery works. Already verified OCR
models can be reused. An older compiled/installed app does not acquire source
fixes until rebuilt; this work does not overwrite or launch an installed app.

If a machine genuinely has no usable Thai face, native discovery cannot invent
one. A source build can embed openly licensed faces from the existing
craft-fonts build input. For distributors who promise embedded Thai support,
the optional `CRAFT_THAI_REQUIRED=1` contract now rejects missing, mislabeled,
missing-file or invalid Thai input at the actual fonts build script. It checks
real font bytes and representative Thai glyphs; it does not require Hans.

POSIX (set FONT_INPUT to the absolute craft-fonts checkout path):

```sh
CRAFT_FONTS_DIR="$FONT_INPUT" CRAFT_THAI_REQUIRED=1 cargo build --release --locked -p pdfcraft
```

PowerShell:

```powershell
$env:CRAFT_FONTS_DIR = (Resolve-Path $FontInput).Path
$env:CRAFT_THAI_REQUIRED = '1'
cargo build --release --locked -p pdfcraft
```

Keep the craft-fonts notices when packaging. Do not substitute
`CRAFT_FONTS_REQUIRED=1` for this Thai-only contract with a partial input: the
existing broader native contract additionally requires the Hans manifest and
remains unchanged. The new flag is not required for the user's ordinary recipe.
An explicit licensed font can also be loaded through the existing
`PDFCRAFT_THAI_FONT` runtime option; the error now mentions that route rather
than implying that rebuilding is the only recovery. That is an alternative,
not a workaround required by this regression fix.

## Acceptance boundary

The actual `annot::add_annotation(Shape::TextBox)` path was exercised using the
same small public-API startup probe, ordinary Cargo defaults and no supplied
font environment, in three shared-object worktrees on the test host:

- Working source `7197aa49...`: zero embedded faces; discovered a host Thai face;
  Thai text-box creation succeeds.
- Broken integration `dd86305c...`: zero embedded faces; no discovered face;
  reproduces the exact reported `Undrawable` / CRAFT_FONTS_DIR error.
- Corrected integration: zero embedded faces; discovers a host Thai face;
  Thai text-box creation succeeds.

The same source/fault/fix matrix was independently checked on the exact
`font_directories` function with identical licensed app-relative font input and
an absent build-hint directory. This is not a claim that three complete desktop
applications were rebuilt or launched.

The existing FreeText/Fill & Sign annotation regression now has an opt-in
fixture expectation (`PDFCRAFT_TEST_THAI_EXPECT=present|absent`), preventing
positive qualification from passing through its no-font branch. With actual
Noto Sans Thai input it checks appearance Type3 glyph programs, ToUnicode,
stacked-mark/descender bounds, saved/reopened contents and warning-free raster
output. The saved text-box raster was visually inspected. Missing and invalid
font cases must qualify the absent branch and refuse additions/edits without
partial document mutation. A focused Greek/Cyrillic Add Text save/reopen case
is retained as a proportional shared-font nonregression check; this does not
claim new Greek/Cyrillic FreeText functionality.

A real user's running GUI/binary, physical printing, all operating systems,
full application/release packaging and the full workspace suite are not
certified by these scoped checks. No private PDF or installed app was opened,
no system fonts were installed, and no CI workflow was requested.

Local logs and generated PDF/PNG proof stay under `.git/textbox-repair/`.
The source patch series and its current repair receipt are under
`patches/thai-font-support/`; apply the entire series, not just its original
first patch. Original source history and the full 16-commit merge are retained.
