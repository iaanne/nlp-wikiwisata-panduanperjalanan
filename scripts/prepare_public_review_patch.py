"""Build a source-only, unstaged patch against the public tip for review."""

from __future__ import annotations

import argparse
import difflib
import hashlib
import io
import json
import subprocess
import tarfile
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def safe_path(path: Path) -> bool:
    suffixes = {
        "src": {".py", ".md"},
        "tests": {".py"},
        "scripts": {".py", ".md"},
        "configs": {".yaml", ".json"},
        "prompts": {".txt", ".json", ".jsonl", ".md"},
        "docs": {".md"},
    }
    parts = path.parts
    return ((len(parts) > 1 and parts[0] in suffixes and path.suffix in suffixes[parts[0]])
            or str(path) in {".gitignore", "README.md", "PROGRESS.md", "checkpoint.md"})


def git(*args: str) -> bytes:
    return subprocess.check_output(["git", *args], cwd=ROOT)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    revision = git("rev-parse", "origin/main").decode().strip()
    tracked = git("ls-tree", "-r", "--name-only", revision).decode().splitlines()
    candidates = {Path(name) for name in tracked if safe_path(Path(name))}
    for parent in ("src", "tests", "scripts", "configs", "prompts", "docs"):
        candidates.update(p.relative_to(ROOT) for p in (ROOT / parent).rglob("*")
                          if p.is_file() and safe_path(p.relative_to(ROOT)))
    candidates.update(Path(p) for p in (".gitignore", "README.md", "PROGRESS.md", "checkpoint.md"))
    patch = []
    changed = []
    tracked_set = set(tracked)
    for relative in sorted(candidates):
        name = relative.as_posix()
        target = ROOT / relative
        before = git("show", f"{revision}:{name}") if name in tracked_set else b""
        after = target.read_bytes() if target.is_file() else b""
        if before == after:
            continue
        difference = difflib.unified_diff(
            before.decode().splitlines(keepends=True), after.decode().splitlines(keepends=True),
            fromfile=f"a/{name}" if name in tracked_set else "/dev/null",
            tofile=f"b/{name}" if target.is_file() else "/dev/null",
        )
        for line in difference:
            patch.append(line if line.endswith("\n")
                         else line + "\n" + chr(92) + " No newline at end of file\n")
        changed.append({"path": name, "sha256": hashlib.sha256(after).hexdigest(),
                        "bytes": len(after)})
    destination = args.output / "public_source_review.patch"
    destination.write_text("".join(patch))
    with tempfile.TemporaryDirectory(prefix="wikiwisata-public-review-") as directory:
        with tarfile.open(fileobj=io.BytesIO(git("archive", revision)), mode="r:") as archive:
            archive.extractall(directory, filter="data")
        checked = subprocess.run(
            ["git", "apply", "--check", str(destination.resolve())], cwd=directory,
            capture_output=True, text=True, check=False,
        )
        if checked.returncode:
            raise RuntimeError(checked.stderr)
    if git("diff", "--cached", "--name-only"):
        raise ValueError("Index harus tetap kosong")
    manifest = {
        "base_public_commit": revision,
        "patch_sha256": hashlib.sha256(destination.read_bytes()).hexdigest(),
        "apply_check_passed": True, "index_empty": True,
        "scope": "source, tests, config, prompts, Markdown documentation only",
        "excluded_roots": ["artifacts", "data", ".env", ".venv"],
        "no_weight_or_raw_test_files_in_patch": True,
        "publication": "requires owner review and approval, no commit or push performed",
        "portability": "review local model/reranker paths before applying on another machine",
        "files": changed,
    }
    (args.output / "public_patch_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print("Patch checked against public tip", revision, "files", len(changed))


if __name__ == "__main__":
    main()
