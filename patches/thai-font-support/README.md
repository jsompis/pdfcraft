# Reusable Thai-only patch series

The maintained branch is **thai-support**; see
[the maintenance entrypoint and upgrade procedure](../../docs/thai-maintenance.md).
The branch name is reusable; the currently qualified base remains **v0.23.2**.
Future versions, including the documentation's v0.24.0 example, are untested.

Apply **all five** patches in `series` order. Patch 0001 alone contains the known
default text-box discovery regression; patch 0002 restores the working source
fork's optional-build-hint behavior. A build-time CRAFT_FONTS_DIR hint no longer
suppresses app/system runtime directories. Explicit PDFCRAFT runtime directory
overrides remain authoritative. The ordinary models/run recipe is unchanged.

## Frozen provenance

- Upstream base: storytold/pdfcraft v0.23.2,
  `1955e5635f37405e001a086eb00f06762d3296a7`.
- Thai source: wongzaputt/pdfcraft feat/thai-font-support,
  `7197aa49e0147836744433d1f7d55e2ce000bb3e`.
- Merge base: `81a475e55f0db5efaccc211833c9879fab3a0bdb`.
- Feature squash: `7b6b5b4cf538754ecf15f2bd5004b37f0736df65`.
- Supplemental default text-box fix:
  `88867975f3ed1215aad5324580c6fac60a0ab546`.
- Historical two-patch feature tree:
  `ea7d5f7255c33c4a749dc63f42c8f89f22af9067`.
- Fresh exact-base two-patch application:
  `b59ed560d3cbc1684ffea5a5367afed7c82e9741`.
- Original author: wongzaputt. Repository MIT OR Apache-2.0 licensing, attribution
  and notices are retained. No additional font binary is shipped.

The nine selected Thai source commits are listed in
`docs/thai-font-support.md`. `source-commits.txt` records all sixteen source-only
commits for comparison, not the selected patch scope. Printing, .agent/,
.cargo/config.toml changes, workflows and standalone style commits are excluded.
The full integration is a different historical result, preserved locally rather
than as an additional GitHub branch. In the original maintained clone, inspect
its documentation with `git show integrate/v0.23.2-full-thai-branch:docs/full-branch-integration.md`;
that historical report is not part of this Thai-only feature.

Artifact/provenance/maintenance commits follow the feature commits separately:
these mailbox patches do not recursively contain this directory or the
maintenance entrypoint. Original patch-embedded documentation is a historical
snapshot; current repair receipts and maintained docs supersede stale claims.

## Direct exact-base application

Prefer the guarded maintenance entrypoint for new candidates. Equivalent Git
steps below require an already inspected clean existing repository, no index
lock, and new unused names. Keep PATCH_DIR outside APPLY_WORKTREE.

```sh
PATCH_DIR=/absolute/projects/pdfcraft/patches/thai-font-support
APPLY_WORKTREE=/absolute/projects/pdfcraft-thai-apply
(cd "$PATCH_DIR" && shasum -a 256 -c SHA256SUMS)
git worktree add -b thai-candidate/exact-base "$APPLY_WORKTREE" 1955e5635f37405e001a086eb00f06762d3296a7
cd "$APPLY_WORKTREE"
git apply --check "$PATCH_DIR/0001-thai-font-support-v0.23.2.patch"
git am --3way "$PATCH_DIR/0001-thai-font-support-v0.23.2.patch"
git apply --check "$PATCH_DIR/0002-restore-default-thai-textbox-discovery.patch"
git am --3way "$PATCH_DIR/0002-restore-default-thai-textbox-discovery.patch"
git apply --check "$PATCH_DIR/0003-th-sarabun-new-and-local-font-selection.patch"
git am --3way "$PATCH_DIR/0003-th-sarabun-new-and-local-font-selection.patch"
git apply --check "$PATCH_DIR/0004-default-new-text-to-16pt.patch"
git am --3way "$PATCH_DIR/0004-default-new-text-to-16pt.patch"
git apply --check "$PATCH_DIR/0005-scale-thai-interface-text.patch"
git am --3way "$PATCH_DIR/0005-scale-thai-interface-text.patch"
git rev-parse 'HEAD^{tree}'
# 755b223b8e6ff696df80abff8948546e36ba1b2e on the exact base, before metadata
```

Stop on rejected context. Preserve work; resolve owned conflicts explicitly and
`git am --continue`, or save resolutions and `git am --abort` the active mailbox
application. Never reset/clean/stash, remove locks or force-push to make it work.
A clean patch application is not evidence of future API or behavioral compatibility.

## Evidence and limits

`textbox-repair.json` records the later source/broken/fixed comparison using the
same public actual TextBox annotation call under ordinary Cargo defaults:
working fork succeeded, broken integration reproduced the reported error,
repaired source succeeded. No supplied font environment workaround was used.
That was a focused host probe, not three full release GUI builds.

The repair qualified nine scoped Rust cases on the historical integration and
one actual non-skipped Thai FreeText create/appearance/save/reopen/render case
on the freshly applied two-patch tree. Real build-gate valid/missing/invalid
cases passed with expected success/fail-closed outcomes. Default discovery
fixes and retained Greek/Cyrillic fallback are independently checked by the new
maintenance entrypoint. Current run receipts are in the common Git directory;
the committed manifest records only the branch's chosen source/base.

`local-validation.json` and `validation.json` retain earlier packaging history,
including initial policy/setup failures, and the old 161/22 test counts. Those
counts did not prove default FreeText startup usability and must not be
presented as that proof. The initial normal Cargo cache restriction was later
explicitly lifted; this was not bypassed.

Font test inputs were pinned craft-fonts
`16bbfc3d451fad51971ca3f2a28c1e69e279b67c`, Noto Sans Thai and Shippori Mincho,
OFL-1.1 with original license/manifest hashes retained privately. No host font
or new font binary is exported with this package.

No full workspace/clippy suite, interactive GUI/accessibility, desktop release
package or all-platform qualification is claimed. Font selection remains
process-global. No upgrade job, GitHub settings change or CI dispatch is
installed. GitHub keeps exactly `base` (the pristine chosen release) and
`thai-support` (the default); historical branch tips and the old full integration
are retained locally. Future upgrades qualify a new candidate and publish the
base/Thai pair together, without extra GitHub mirror or candidate branches.
