#!/usr/bin/env python3
"""Explicit-tag Thai backports. No scheduler, implicit upgrades, or GitHub settings."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = Path("patches/thai-font-support")
BASE = "1955e5635f37405e001a086eb00f06762d3296a7"
SOURCE = "7197aa49e0147836744433d1f7d55e2ce000bb3e"
FIX = "88867975f3ed1215aad5324580c6fac60a0ab546"
PATCHES = {
    "0001-thai-font-support-v0.23.2.patch": "17198d726ce517e2df0c72302a59048ba2416c56ff6f655e90267864527c93fb",
    "0002-restore-default-thai-textbox-discovery.patch": "6e3b6fda72c67f1b8449d9449de2183da2f196bd92adbe0912981e1182336ffe",
    "0003-th-sarabun-new-and-local-font-selection.patch": "ad3a2f90e6f57bcf1c200627bae8eba469464cd44b857413cfd8792ca81274ec",
    "0004-default-new-text-to-16pt.patch": "732c2cc045945e99744c71cfb6c4bbf5d940fa56daa4a95dba05df47656e2120",
    "0005-scale-thai-interface-text.patch": "17efd9bd17701a0c77ba2b3ba41a3d7122121e4ca6e05b20730febb96c668374"
}
MAINTAINED = [str(PACKAGE), "tools/thai_maintenance.py", "docs/thai-maintenance.md",
              "docs/thai-font-support.md", "thai-maintenance.json"]
UPSTREAM = "https://github.com/storytold/pdfcraft.git"
ORIGIN = "https://github.com/jsompis/pdfcraft.git"


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def run(args, cwd=ROOT, **kwargs):
    print("+ " + " ".join(map(str, args)), flush=True)
    return subprocess.run(list(map(str, args)), cwd=cwd, check=True,
                          text=True, **kwargs)


def git(*args, cwd=ROOT):
    return run(["git", *args], cwd, stdout=subprocess.PIPE).stdout.strip()


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def common(cwd):
    return Path(git("rev-parse", "--path-format=absolute", "--git-common-dir", cwd=cwd))


def clean(cwd):
    require(not git("status", "--porcelain=v1", "--untracked-files=all", cwd=cwd),
            f"Dirty checkout: {cwd}; preserve changes, do not reset/clean/stash")
    for name in ["index.lock", "MERGE_HEAD", "rebase-apply", "rebase-merge"]:
        require(not Path(git("rev-parse", "--path-format=absolute", "--git-path", name,
                             cwd=cwd)).exists(), f"Active Git state/lock: {name}")
    require(not (common(cwd) / "index.lock").exists(), "Common index is locked")


def remotes():
    require(git("remote", "get-url", "--all", "upstream") == UPSTREAM,
            "upstream must fetch only the official repository")
    require(git("remote", "get-url", "--push", "--all", "upstream") == "disabled://read-only",
            "Set the local upstream push URL to disabled://read-only first")
    for flags in [[], ["--push"]]:
        require(git("remote", "get-url", *flags, "--all", "origin") == ORIGIN,
                "origin must identify only jsompis/pdfcraft")


def package_check(cwd):
    package = cwd / PACKAGE
    require((package / "series").read_text().splitlines() == list(PATCHES),
            "Unexpected patch series/order; review a source-backed series update")
    for name, expected in PATCHES.items():
        require(digest(package / name) == expected, f"Patch hash mismatch: {name}")
    for line in (package / "SHA256SUMS").read_text().splitlines():
        expected, name = line.split(maxsplit=1)
        name = name.lstrip("*")
        require(Path(name).name == name and name != "SHA256SUMS", "Unsafe checksum path")
        require(digest(package / name) == expected, f"Package checksum mismatch: {name}")
    manifest = json.loads((cwd / "thai-maintenance.json").read_text())
    require(manifest["source"] == SOURCE and manifest["fix"] == FIX
            and manifest["original_patch_base"] == BASE
            and manifest["patches"] == PATCHES, "Provenance pins changed")
    return manifest


def scope(cwd, base):
    git("merge-base", "--is-ancestor", base, "HEAD", cwd=cwd)
    changed = git("diff", "--name-only", base, "HEAD", cwd=cwd).splitlines()
    forbidden = [p for p in changed if p.startswith((".agent/", ".cargo/", ".github/",
                  "crates/ui-egui/src/workflows/print", "crates/ui-egui/tests/it/print"))]
    require(not forbidden, "Non-Thai changes: " + ", ".join(forbidden))


def prepare(args):
    clean(ROOT)
    remotes()
    manifest = package_check(ROOT)
    require(re.fullmatch(r"[0-9a-f]{40}", args.expected_base), "Use a full expected commit SHA")
    git("check-ref-format", "refs/tags/" + args.tag)
    git("check-ref-format", "--branch", args.branch)
    require(args.branch.startswith("thai-candidate/"), "Use a new thai-candidate/... branch")
    require(not git("branch", "--list", args.branch), "Candidate branch already exists")
    path = Path(args.worktree).absolute()
    require(not path.exists() and not path.is_symlink(), "Worktree destination already exists")
    require(path.parent.is_dir(), "Create/inspect the destination parent first")
    remote = git("ls-remote", "upstream", "refs/tags/" + args.tag,
                 "refs/tags/" + args.tag + "^{}")
    refs = dict(line.split()[::-1] for line in remote.splitlines())
    resolved = refs.get("refs/tags/" + args.tag + "^{}", refs.get("refs/tags/" + args.tag))
    require(resolved == args.expected_base, "Upstream tag differs from the reviewed expected SHA")
    if args.tag == "v0.23.2":
        require(args.expected_base == BASE, "Frozen v0.23.2 identity changed")
    git("fetch", "--no-tags", "upstream", "refs/tags/" + args.tag)
    require(git("rev-parse", "FETCH_HEAD^{commit}") == args.expected_base, "Fetched tag moved")
    git("worktree", "add", "-b", args.branch, path, args.expected_base)
    for name in PATCHES:
        patch = ROOT / PACKAGE / name
        git("apply", "--check", patch, cwd=path)
        git("am", "--3way", patch, cwd=path)
    feature_tree = git("rev-parse", "HEAD^{tree}", cwd=path)
    if args.expected_base == BASE:
        require(feature_tree == "755b223b8e6ff696df80abff8948546e36ba1b2e",
                "Exact-base feature tree changed")
    # Carry maintenance metadata separately, never recursively inside feature patches.
    for name in MAINTAINED:
        target = path / name
        target.parent.mkdir(parents=True, exist_ok=True)
        if (ROOT / name).is_dir():
            require(not target.exists(), f"Unexpected metadata collision: {name}")
            shutil.copytree(ROOT / name, target)
        else:
            shutil.copy2(ROOT / name, target)
    manifest.update(base_tag=args.tag, base=args.expected_base, feature_tree=feature_tree)
    (path / "thai-maintenance.json").write_text(json.dumps(manifest, indent=2) + "\n")
    git("add", "--", *MAINTAINED, cwd=path)
    git("commit", "-m", "docs: carry Thai maintenance provenance onto reviewed upstream base", cwd=path)
    scope(path, args.expected_base)
    clean(path)
    print(f"PREPARED {path} {git('rev-parse', 'HEAD', cwd=path)}; run verify before promotion")


CHECKS = [
    ("default-discovery", "pdfcraft-fonts",
     "craft::tests::build_font_hint_does_not_hide_default_runtime_directories"),
    ("thai-textbox-render", "pdfcraft-annot",
     "tests::thai_in_fill_sign_text_and_text_boxes_is_drawn_from_the_thai_face"),
    ("greek-cyrillic", "pdfcraft-edit",
     "tests::added_greek_and_cyrillic_use_vector_fallback_and_survive_reopen"),
    ("edit-thai", "pdfcraft-edit", "tests::added_thai_text_wraps_clusters_and_survives_reopen"),
    ("edit-matching", "pdfcraft-edit", "tests::existing_thai_subset_uses_shaped_matching_face_without_embedding_variable_font"),
    ("font-suite", "pdfcraft-fonts", None),
    ("font-selection", "pdfcraft-annot", "tests::font_selection_survives_save_and_is_local_to_free_text"),
    ("form-font", "pdfcraft-forms", "tests::thai_face_is_saved_per_field_and_can_be_reset"),
    ("font-undo", "pdfcraft-engine", "tests::free_text_font_has_its_own_undo_step"),
    ("missing-font", "pdfcraft-annot", "tests::thai_in_fill_sign_text_and_text_boxes_is_drawn_from_the_thai_face"),
]


def verify(args):
    cwd = Path(args.worktree).resolve()
    clean(ROOT)
    clean(cwd)
    remotes()
    manifest = package_check(cwd)
    scope(cwd, manifest["base"])
    head = git("rev-parse", "HEAD", cwd=cwd)
    tree = git("rev-parse", "HEAD^{tree}", cwd=cwd)
    proof = common(cwd) / "thai-maintenance" / (head + "-" + str(time.time_ns()))
    proof.mkdir(parents=True)
    (proof / "tmp").mkdir()
    target = Path(args.target_dir).resolve()
    require(not target.is_symlink(), "Target cache cannot be a symlink")
    fonts = Path(args.font_input).resolve()
    require(fonts.is_dir(), "Supply a reviewed licensed craft-fonts manifest input")
    env = os.environ.copy()
    for key in ["CRAFT_FONTS_DIR", "CRAFT_FONTS_REQUIRED", "CRAFT_THAI_REQUIRED",
                "PDFCRAFT_FONTS_DIR", "PDFCRAFT_THAI_FONTS_DIR", "PDFCRAFT_THAI_FONT",
                "PDFCRAFT_CUSTOM_FONT", "PDFCRAFT_TEST_THAI_EXPECT",
                "PDFCRAFT_TEST_EXPECT_FAMILY", "PDFCRAFT_DISCOVERY_TEST_CHILD"]:
        env.pop(key, None)
    env.update(TMPDIR=str(proof / "tmp"), CRAFT_FONTS_DIR=str(fonts),
               PDFCRAFT_TEST_THAI_EXPECT="present", PDFCRAFT_TEST_ARTIFACT_DIR=str(proof / "pdf"))
    receipt = dict(head=head, tree=tree, base=manifest["base"], base_tag=manifest["base_tag"],
                   patches=PATCHES, font_files={}, checks=[], status="failed")
    for p in sorted(fonts.rglob("*")):
        if p.is_file():
            receipt["font_files"][str(p.relative_to(fonts))] = digest(p)
    for label, crate, test in CHECKS:
        command = ["cargo", "test", "--locked", "--profile", "low-disk", "--target-dir",
                   str(target), "-p", crate, "--lib"]
        command += ([test, "--", "--exact"] if test else ["--"])
        command += ["--nocapture", "--test-threads=1"]
        check_env = env.copy()
        if label == "font-suite":
            # Minimal Thai inputs do not include the Japanese manifest of a full build.
            # Exercise their fonts through the ordinary native discovery path.
            check_env.update(CRAFT_FONTS_DIR=str(proof / "no-embedded"), PDFCRAFT_FONTS_DIR=str(fonts))
        if label == "missing-font":
            empty = proof / "empty"
            empty.mkdir()
            check_env.update(PDFCRAFT_FONTS_DIR=str(empty), PDFCRAFT_TEST_THAI_EXPECT="absent")
        if label in ("font-selection", "form-font"):
            check_env["PDFCRAFT_FONTS_DIR"] = str(fonts)
        log = proof / (label + ".log")
        print("+ " + " ".join(command), flush=True)
        with log.open("w") as out:
            out.write(json.dumps(dict(cwd=str(cwd), command=command)) + "\n")
            out.flush()
            result = subprocess.run(command, cwd=cwd, env=check_env, text=True,
                                    stdout=out, stderr=subprocess.STDOUT)
        output = log.read_text()
        passed = result.returncode == 0 and "test result: ok. 1 passed; 0 failed; 0 ignored;" in output
        if not test:
            passed = result.returncode == 0 and bool(re.search(
                r"test result: ok[.] [1-9][0-9]* passed; 0 failed; 0 ignored; 0 measured; 0 filtered out;", output))
            passed = passed and "default_thai_face_shapes_mixed_numbers_and_restores_scopes" in output
        if label in ("thai-textbox-render", "missing-font"):
            passed = passed and "qualified Thai fixture: " + check_env["PDFCRAFT_TEST_THAI_EXPECT"] in output
        if label in ("font-selection", "form-font"):
            passed = passed and "qualified font selection" in output
        receipt["checks"].append(dict(name=label, command=command, exit=result.returncode,
                                     passed=passed, log_sha256=digest(log)))
        (proof / "receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
        require(passed, f"Failed or unqualified check: {label}; log {log}")
    clean(cwd)
    require(git("rev-parse", "HEAD", cwd=cwd) == head
            and git("rev-parse", "HEAD^{tree}", cwd=cwd) == tree, "Candidate moved during checks")
    receipt["status"] = "passed"
    (proof / "receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(f"VERIFIED {len(CHECKS)}/{len(CHECKS)}; receipt {proof / 'receipt.json'}")


def promote(args):
    clean(ROOT)
    remotes()
    require(git("branch", "--show-current") == "thai-support", "Run on stable thai-support")
    receipt_path = Path(args.receipt).resolve()
    receipt = json.loads(receipt_path.read_text())
    require(receipt["status"] == "passed" and receipt["patches"] == PATCHES,
            "Need a qualified receipt from verify")
    require(receipt_path.parent.parent == common(ROOT) / "thai-maintenance",
            "Use the source-bound local verification receipt")
    git("check-ref-format", "--branch", args.candidate)
    require(args.candidate.startswith("thai-candidate/"), "Use a local candidate branch")
    head = git("rev-parse", "refs/heads/" + args.candidate)
    require(head == receipt["head"] and git("rev-parse", head + "^{tree}") == receipt["tree"],
            "Candidate moved since verification")
    for check in receipt["checks"]:
        log = receipt_path.parent / (check["name"] + ".log")
        require(check["passed"] and check["exit"] == 0 and digest(log) == check["log_sha256"],
                "Verification evidence changed")
    require([c["name"] for c in receipt["checks"]] == [c[0] for c in CHECKS], "Incomplete verification")
    # Preview before touching stable. Conflicts or stale retained hunks require review,
    # never an ours merge, tree overwrite, reset, or force push.
    predicted = git("merge-tree", "--write-tree", "HEAD", head).splitlines()[0]
    require(predicted == receipt["tree"],
            "Merge would retain stale changes; reconcile in an isolated candidate and requalify")
    git("merge", "--no-ff", "-m", "merge: promote qualified Thai candidate without rewriting history", head)
    require(git("rev-parse", "HEAD^{tree}") == receipt["tree"], "Merged tree differs from qualified tree")
    clean(ROOT)
    print("PROMOTED; publish the reviewed base + thai-support pair atomically; see docs/thai-maintenance.md")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    p = commands.add_parser("prepare", help="apply frozen series on a NEW explicit-tag candidate")
    for flag in ["tag", "expected-base", "branch", "worktree"]:
        p.add_argument("--" + flag, required=True)
    p.set_defaults(func=prepare)
    p = commands.add_parser("verify", help="run source-bound checks; never count a skipped positive")
    for flag in ["worktree", "font-input", "target-dir"]:
        p.add_argument("--" + flag, required=True)
    p.set_defaults(func=verify)
    p = commands.add_parser("promote", help="preview exact tree then history-preserving local merge")
    p.add_argument("--candidate", required=True)
    p.add_argument("--receipt", required=True)
    p.set_defaults(func=promote)
    args = parser.parse_args()
    try:
        args.func(args)
    except (RuntimeError, subprocess.CalledProcessError, OSError, ValueError) as error:
        print(f"STOP: {error}; preserve the worktree and logs; no automatic cleanup performed",
              file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
