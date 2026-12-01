"""Split large GDSII files into git-friendly chunks and restore them in new workspaces.

Usage:
    # Split any .gds under outputs/ larger than 25 MB into <=10 MB gzipped chunks,
    # add the original large .gds paths to .gitignore, and keep originals on disk:
    python3 .agents/skills/capacitor/scripts/gds_chunks.py split

    # Restore original .gds files from checked-in chunks in a new workspace:
    python3 .agents/skills/capacitor/scripts/gds_chunks.py restore
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import subprocess
from pathlib import Path

DEFAULT_THRESHOLD_MB = 25.0
DEFAULT_CHUNK_SIZE_MB = 10.0
GITIGNORE_HEADER = "# Large GDSII files (reconstructed via gds_chunks.py restore)"


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for block in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def _repo_relative(path: Path, repo_root: Path) -> str:
    return path.resolve().relative_to(repo_root.resolve()).as_posix()


def _update_gitignore(gitignore_path: Path, rel_paths: list[str]) -> list[str]:
    """Ensure every path in `rel_paths` is listed in `.gitignore`. Returns newly added paths."""
    existing_lines = gitignore_path.read_text().splitlines() if gitignore_path.exists() else []
    existing_set = {line.strip() for line in existing_lines if line.strip() and not line.strip().startswith("#")}
    to_add = [p for p in sorted(set(rel_paths)) if p not in existing_set]
    if not to_add:
        return []

    lines = list(existing_lines)
    if GITIGNORE_HEADER not in lines:
        if lines and lines[-1].strip():
            lines.append("")
        lines.append(GITIGNORE_HEADER)
    lines.extend(to_add)
    gitignore_path.write_text("\n".join(lines) + "\n")
    return to_add


def split_gds_file(
    gds_path: Path,
    *,
    chunk_size_bytes: int,
    repo_root: Path,
    gitignore_path: Path | None = None,
    untrack: bool = False,
) -> Path:
    """Compress and split `gds_path` into small `.gds.gz.partNNN` chunks, keeping `gds_path` intact."""
    gds_path = gds_path.resolve()
    manifest_path = gds_path.with_name(f"{gds_path.name}.chunks.json")
    orig_size = gds_path.stat().st_size
    orig_sha256 = _sha256_file(gds_path)

    # Remove stale part files if re-splitting
    for old_part in sorted(gds_path.parent.glob(f"{gds_path.name}.gz.part*")):
        old_part.unlink()

    gz_tmp = gds_path.with_name(f"{gds_path.name}.gz.tmp")
    try:
        with gds_path.open("rb") as src, gzip.GzipFile(
            filename=str(gz_tmp), mode="wb", compresslevel=6, mtime=0
        ) as dst:
            for block in iter(lambda: src.read(1024 * 1024), b""):
                dst.write(block)

        parts: list[str] = []
        with gz_tmp.open("rb") as gz_in:
            idx = 0
            while True:
                buf = gz_in.read(chunk_size_bytes)
                if not buf:
                    break
                part_name = f"{gds_path.name}.gz.part{idx:03d}"
                (gds_path.parent / part_name).write_bytes(buf)
                parts.append(part_name)
                idx += 1
    finally:
        if gz_tmp.exists():
            gz_tmp.unlink()

    manifest = {
        "original_file": gds_path.name,
        "original_size": orig_size,
        "sha256": orig_sha256,
        "compression": "gzip",
        "parts": parts,
    }
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n")

    rel = _repo_relative(gds_path, repo_root)
    if gitignore_path is not None:
        _update_gitignore(gitignore_path, [rel])

    if untrack:
        subprocess.run(
            ["git", "-C", str(repo_root), "rm", "--cached", "--ignore-unmatch", "--quiet", rel],
            check=False,
        )

    return manifest_path


def split_large_gds(
    target: Path,
    *,
    threshold_mb: float = DEFAULT_THRESHOLD_MB,
    chunk_size_mb: float = DEFAULT_CHUNK_SIZE_MB,
    repo_root: Path | None = None,
    untrack: bool = False,
) -> list[Path]:
    """Split all `.gds` files >= `threshold_mb` under `target` (or `target` itself if a file)."""
    root = (repo_root or Path.cwd()).resolve()
    gitignore_path = root / ".gitignore"
    threshold_bytes = int(threshold_mb * 1024 * 1024)
    chunk_size_bytes = max(1024, int(chunk_size_mb * 1024 * 1024))

    candidates = [target] if target.is_file() else sorted(target.rglob("*.gds"))
    manifests: list[Path] = []
    for gds_path in candidates:
        if gds_path.stat().st_size < threshold_bytes:
            continue
        manifest = split_gds_file(
            gds_path,
            chunk_size_bytes=chunk_size_bytes,
            repo_root=root,
            gitignore_path=gitignore_path,
            untrack=untrack,
        )
        manifests.append(manifest)
    return manifests


def restore_gds_from_manifest(manifest_path: Path, *, force: bool = False) -> tuple[Path, bool]:
    """Reassemble and decompress a `.gds` file from its `.chunks.json` manifest.

    Returns `(gds_path, restored)` where `restored` is False if an identical file already existed.
    """
    manifest = json.loads(manifest_path.read_text())
    out_path = manifest_path.parent / manifest["original_file"]
    expected_sha = manifest["sha256"]

    if out_path.exists() and not force:
        if _sha256_file(out_path) == expected_sha:
            return out_path, False

    gz_tmp = manifest_path.parent / f".{out_path.name}.restore.gz.tmp"
    out_tmp = manifest_path.parent / f".{out_path.name}.restore.tmp"
    try:
        with gz_tmp.open("wb") as gz_out:
            for part_name in manifest["parts"]:
                part_path = manifest_path.parent / part_name
                if not part_path.exists():
                    raise FileNotFoundError(f"Missing GDS chunk: {part_path}")
                gz_out.write(part_path.read_bytes())

        with gzip.open(gz_tmp, "rb") as src, out_tmp.open("wb") as dst:
            for block in iter(lambda: src.read(1024 * 1024), b""):
                dst.write(block)

        actual_sha = _sha256_file(out_tmp)
        if actual_sha != expected_sha:
            raise ValueError(
                f"SHA-256 mismatch restoring {out_path}: expected {expected_sha}, got {actual_sha}"
            )
        out_tmp.replace(out_path)
    finally:
        for tmp in (gz_tmp, out_tmp):
            if tmp.exists():
                tmp.unlink()

    return out_path, True


def restore_all_gds(target: Path, *, force: bool = False) -> list[tuple[Path, bool]]:
    """Restore all `.gds.chunks.json` manifests under `target`."""
    manifests = [target] if target.is_file() else sorted(target.rglob("*.gds.chunks.json"))
    return [restore_gds_from_manifest(m, force=force) for m in manifests]


def main() -> None:
    parser = argparse.ArgumentParser(description="Split large GDS files for git or restore them.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_split = sub.add_parser("split", help="Compress and split large .gds files, keeping originals on disk.")
    p_split.add_argument("target", nargs="?", default="outputs", help="Directory or .gds file to process.")
    p_split.add_argument("--threshold-mb", type=float, default=DEFAULT_THRESHOLD_MB)
    p_split.add_argument("--chunk-size-mb", type=float, default=DEFAULT_CHUNK_SIZE_MB)
    p_split.add_argument("--repo-root", default=".")
    p_split.add_argument("--untrack", action="store_true", help="Run git rm --cached on split .gds files.")

    p_restore = sub.add_parser("restore", help="Reconstruct original .gds files from checked-in chunks.")
    p_restore.add_argument("target", nargs="?", default="outputs", help="Directory or manifest to restore.")
    p_restore.add_argument("--force", action="store_true", help="Overwrite existing .gds even if SHA-256 matches.")

    args = parser.parse_args()
    if args.command == "split":
        manifests = split_large_gds(
            Path(args.target),
            threshold_mb=args.threshold_mb,
            chunk_size_mb=args.chunk_size_mb,
            repo_root=Path(args.repo_root),
            untrack=args.untrack,
        )
        if not manifests:
            print(f"No .gds files >= {args.threshold_mb:.1f} MB found under {args.target}.")
        for m in manifests:
            data = json.loads(m.read_text())
            print(
                f"Split {data['original_file']} ({data['original_size'] / (1024 * 1024):.2f} MB) "
                f"-> {len(data['parts'])} chunk(s) | manifest: {m}"
            )
    else:
        results = restore_all_gds(Path(args.target), force=args.force)
        if not results:
            print(f"No *.gds.chunks.json manifests found under {args.target}.")
        for path, restored in results:
            status = "restored" if restored else "up-to-date"
            print(f"{status}: {path}")


if __name__ == "__main__":
    main()
