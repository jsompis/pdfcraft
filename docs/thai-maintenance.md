# Maintaining Thai support on upstream PdfCraft

## Branches and custody

GitHub stores exactly two maintained branches:

- `base` is the pristine official release used by the qualified Thai branch:
  currently v0.23.2, `1955e5635f37405e001a086eb00f06762d3296a7`.
  Its tree contains no Thai or maintenance changes. It is not latest upstream main.
- `thai-support` is the stable working branch, independent of version naming.
  Its currently qualified base is **v0.23.2**, commit
  `1955e5635f37405e001a086eb00f06762d3296a7`. The base and source pins are in
  `thai-maintenance.json`; the branch name does not claim all-version compatibility.
- `thai-candidate/...` branches are LOCAL fresh applications of the ordered Thai
  series to an explicitly reviewed upstream tag. Validate before promotion;
  do not publish extra candidate branches.

`thai-support` is the GitHub default. The existing local `upstream-main` snapshot
and historical `integrate/v0.23.2-full-thai-branch` at
`a6cd6750e853fd6918fdaa15b86ac3d6b2817388` are retained locally, not extra
GitHub branches. The full 16-commit integration is not the future maintenance
path. Its printing and source agent/build configuration changes are absent from
Thai support. Removed remote branch tips are additionally retained under local
`refs/archive/` with inventory receipts in the common Git directory; do not
publish these archives or delete local branches/worktrees as part of cleanup.

The existing repository follows upstream Git history without recreating it with
GitHub's Fork button. Repository Actions/settings, releases, tags and upstream
publication are outside this maintenance procedure. The separately authorized
GitHub default change does not grant the entrypoint settings authority.

## Historical qualification of patches 0001 and 0002

The entrypoint was exercised on a fresh v0.23.2 candidate: both mailbox patches
applied and its feature tree matched the previously qualified exact-base tree.
All three focused Rust cases passed, an existing-name collision refused mutation,
and promotion produced the same entire tree through a normal two-parent merge.
A separate actual TextBox probe on stable succeeded under ordinary Cargo defaults
with zero embedded faces and runtime host discovery. See
`patches/thai-font-support/maintenance-validation.json` for frozen source/tree,
commands, log hashes and limits. The later receipt/docs commit changes no product
source; full desktop GUI and future-version compatibility remain unverified.

## Remotes

Inspect before configuring an existing checkout; never overwrite a foreign remote.

```sh
git remote -v
# Required fetch identities:
# upstream https://github.com/storytold/pdfcraft.git
# origin   https://github.com/jsompis/pdfcraft.git
# Prevent accidental upstream pushes using a local, non-network push URL:
git remote set-url --push upstream disabled://read-only
```

The maintenance entrypoint checks both identities and requires that upstream push
sentinel. It never pushes anything. Publish only to `origin`, explicitly.

Keep official tracking local; no GitHub upstream mirror branch is required.
Read-only upstream main inspection, if needed, is separate from release selection:

```sh
git ls-remote upstream refs/heads/main
git fetch --no-tags upstream main
git rev-parse upstream/main
```

Fetching main never advances `base` or `thai-support`. Do not merge it into the
stable branch as a substitute for a fresh release-based Thai candidate. Update
the two published branches together only after the candidate qualifies below.
Never publish `upstream-main`, candidate or archive refs to origin.

## Upgrade using the maintained Thai delta

Use Python 3 and Git supporting `merge-tree --write-tree` (locally tested Git 2.54).
Read the new tag's AGENTS/build requirements, changes to font APIs, and any already
implemented Thai support before applying anything. Use the existing clone/object
store, not another independent clone.

The example **v0.24.0 is illustrative only**: it was not fetched, applied or tested.
Resolve whatever tag you actually choose from upstream to a reviewed full commit.
Use an unused sibling worktree path and an unused candidate name.

```sh
# Run on clean thai-support, in the existing checkout.
git status --porcelain=v1
git ls-remote upstream refs/tags/v0.24.0 'refs/tags/v0.24.0^{}'
python3 tools/thai_maintenance.py prepare \
  --tag v0.24.0 --expected-base <reviewed-40-character-commit> \
  --branch thai-candidate/v0.24.0-review1 \
  --worktree /absolute/projects/pdfcraft-thai-candidate
```

`prepare` verifies remotes, locks, clean state, tag identity, source/fix pins and
all raw patch checksums. It fetches only the explicit tag, creates a NEW
worktree/branch, runs `git apply --check` followed by `git am --3way` in order, then
commits maintenance metadata separately. It checks the exact feature tree on
v0.23.2 and refuses printing, source agent/config and workflow changes.

A rejected context or conflict stops the command and leaves all work and logs.
Inspect `git status` in that candidate. Review only owned Thai hunks, stage files
explicitly and use `git am --continue`, or save resolution work and use
`git am --abort` to undo that active mailbox application. Never reset/clean/stash,
remove locks, force-push, or silently discard overlapping upstream behavior.
A changed patch series needs reviewed source-backed patches, updated checksum
pins in the entrypoint/manifest, and a fresh qualification; it is not automatically
rebased. If upstream already implements a Thai behavior, review retiring its patch.

## Qualify the candidate

Supply an existing, licensed craft-fonts manifest input. Reuse the same Cargo
target directory across owned worktrees to avoid redundant storage. These are
test inputs, not a new environment-variable workaround for ordinary app startup.

```sh
python3 tools/thai_maintenance.py verify \
  --worktree /absolute/projects/pdfcraft-thai-candidate \
  --font-input /absolute/projects/craft-fonts \
  --target-dir /absolute/projects/pdfcraft-build-cache
```

The first three focused cases run locally with `--locked --profile low-disk`:
default build-hint versus runtime-directory discovery; actual Thai Fill & Sign /
FreeText TextBox appearance, save/reopen and raster rendering with a required
nonempty face; and Greek/Cyrillic Add Text save/reopen fallback. Zero selected tests,
ignored tests or a missing positive Thai fixture cannot pass qualification.
Patch 0003 adds the full font library suite, per-object FreeText and field
font round trips, font undo/redo, and a forced empty runtime directory for
the missing-font path. The two selection checks require an actual discovered
font under the supplied input. Add Text wrapping and matching-subset edits bring the total to ten required logs.
The full font suite uses the supplied fonts at runtime with no embedded faces.
Use a manifest with Noto Sans Thai for the OpenType and tall-ink checks.
Earlier receipts document the two-patch revision only.

Source-bound receipts and hashed command logs are retained under the common Git
directory's `thai-maintenance/`, with the licensed input file hashes and rendered
PDF artifacts. The ordinary Cargo cache is used; no installer/global package or
OCR model fetch is performed.

For changed behavior beyond these checks, review and add the smallest necessary
risk checks. This is not full GUI/accessibility, release packaging, physical
printing or all-platform certification. See `docs/thai-textbox-repair.md` and the
historical source/broken/fixed default-startup probe in the patch package's repair
receipt. A machine without any usable Thai face still cannot draw Thai; no font
binary is silently bundled.

## Promote without rewriting history

Return to the clean `thai-support` checkout. Use the receipt printed by verify:

```sh
python3 tools/thai_maintenance.py promote \
  --candidate thai-candidate/v0.24.0-review1 \
  --receipt /absolute/common-git-dir/thai-maintenance/<run>/receipt.json
git status --porcelain=v1
git show --no-patch --format=fuller HEAD
git remote get-url --push origin
# Publish the coherent base + Thai pair as described below, not just one branch.
```

Promotion pins the verified candidate HEAD/tree and log hashes, previews the merge
without altering stable, and **requires the entire predicted merged tree to equal
the qualified candidate tree**. Only then does it create a normal two-parent
merge commit. Thus existing stable history survives and stale old Thai hunks
cannot be silently retained. If the preview conflicts or differs, STOP: reconcile
the candidate against stable in a separate reviewed checkout, preserve upstream
behavior, rerun the checks, and retry only once the exact-tree gate is satisfied.
The tool does not manufacture a candidate tree with an ours merge or forced tree
overwrite. If that cannot be achieved, report the concrete conflict for a
maintainer decision rather than rewriting history.

## Publish exactly base + thai-support

After qualification/promotion, read the reviewed base SHA from
`thai-maintenance.json` and the local stable HEAD. Inspect the current remote
pair and pin both full SHAs. Check both changes are fast-forwards before the
atomic push; stop for a maintainer decision if either lineage rewrote history.
Do not silently substitute latest main for the chosen release base.

```sh
git ls-remote --symref origin HEAD refs/heads/base refs/heads/thai-support
# Fill these from reviewed metadata and the fresh remote observation:
NEW_BASE=<reviewed-release-commit>
OLD_BASE=<observed-remote-base-commit>
OLD_THAI=<observed-remote-thai-support-commit>
NEW_THAI=$(git rev-parse thai-support)
git merge-base --is-ancestor "$OLD_BASE" "$NEW_BASE"
git merge-base --is-ancestor "$OLD_THAI" "$NEW_THAI"
git merge-base --is-ancestor "$NEW_BASE" "$NEW_THAI"
# Run only after ALL checks succeed. Exact leases are CAS guards, not permission
# to rewrite history; the explicit ancestor checks above remain mandatory.
git push --atomic \
  --force-with-lease=refs/heads/base:"$OLD_BASE" \
  --force-with-lease=refs/heads/thai-support:"$OLD_THAI" \
  origin "$NEW_BASE":refs/heads/base "$NEW_THAI":refs/heads/thai-support
git ls-remote --symref origin HEAD 'refs/heads/*'
```

Require exactly those two branch names, default HEAD pointing to `thai-support`,
`base` equal to the reviewed release commit/tree, and the published stable SHA
equal to the local qualified merge plus any separately checked metadata-only
commits. Do not include extra refspecs or use broad force/mirror pushes. A race
rejects the paired push; observe fresh state before deciding what to do next.

The documented v0.24.0 example remains untested. Publication is explicit and
separate from testing; no bot, scheduler or CI dispatch is installed.
