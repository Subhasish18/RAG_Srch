"""Download FastAPI English Markdown docs + docs_src, verify license, and save commit SHA manifest."""

from __future__ import annotations

import argparse
import logging
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from docsbot.core.config import get_settings
from docsbot.core.logging import configure_logging
from docsbot.schemas.common import SourceManifest

logger = logging.getLogger(__name__)


def _run_git(args: list[str], cwd: Path | None = None) -> str:
    """Run a git command and return stripped stdout."""
    result = subprocess.run(
        ["git", *args],
        cwd=str(cwd) if cwd else None,
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    return result.stdout.strip()


def _detect_license(license_path: Path) -> str:
    """Extract a human-readable license identifier from LICENSE."""
    if not license_path.exists():
        return "UNKNOWN"
    first_line = license_path.read_text(encoding="utf-8", errors="replace").splitlines()[0].strip()
    if "MIT" in first_line.upper():
        return "MIT License"
    return first_line[:120] or "UNKNOWN"


def _copy_dir(src: Path, dst: Path) -> int:
    """Replace destination directory with src contents and return file count."""
    if dst.exists():
        shutil.rmtree(dst)
    if not src.exists():
        raise FileNotFoundError(f"Expected directory missing in cloned repo: {src}")
    shutil.copytree(src, dst)
    return sum(1 for p in dst.rglob("*") if p.is_file())


def fetch_fastapi_docs(
    repo_url: str,
    ref: str,
    raw_dir: Path,
    manifest_path: Path,
) -> SourceManifest:
    """Sparse-clone FastAPI English docs, docs_src, and LICENSE into `raw_dir`."""
    raw_dir.mkdir(parents=True, exist_ok=True)
    manifest_path.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="fastapi_docs_") as tmp:
        clone_dir = Path(tmp) / "fastapi"
        clone_cmd = [
            "clone",
            "--depth",
            "1",
            "--filter=blob:none",
            "--sparse",
        ]
        if ref:
            clone_cmd.extend(["--branch", ref])
        clone_cmd.extend([repo_url, str(clone_dir)])

        logger.info("Sparse-cloning %s (ref=%s)...", repo_url, ref or "default")
        _run_git(clone_cmd)
        _run_git(
            ["sparse-checkout", "set", "--no-cone", "/LICENSE", "/docs/en/docs/", "/docs_src/"],
            cwd=clone_dir,
        )

        commit_sha = _run_git(["rev-parse", "HEAD"], cwd=clone_dir)
        active_ref = ref or _run_git(["rev-parse", "--abbrev-ref", "HEAD"], cwd=clone_dir)
        license_name = _detect_license(clone_dir / "LICENSE")

        docs_count = _copy_dir(clone_dir / "docs" / "en" / "docs", raw_dir / "docs" / "en" / "docs")
        docs_src_count = _copy_dir(clone_dir / "docs_src", raw_dir / "docs_src")
        shutil.copy2(clone_dir / "LICENSE", raw_dir / "LICENSE")

        md_count = sum(1 for p in (raw_dir / "docs" / "en" / "docs").rglob("*.md") if p.is_file())

    manifest = SourceManifest(
        repo_url=repo_url,
        ref=active_ref,
        commit_sha=commit_sha,
        license_name=license_name,
        markdown_file_count=md_count,
        docs_src_file_count=docs_src_count,
    )
    manifest_path.write_text(manifest.model_dump_json(indent=2), encoding="utf-8")
    logger.info(
        "Fetched FastAPI docs commit=%s license=%s md_files=%d docs_files=%d docs_src_files=%d",
        commit_sha[:12],
        license_name,
        md_count,
        docs_count,
        docs_src_count,
    )
    return manifest


def main() -> None:
    """CLI entrypoint for fetching FastAPI English documentation."""
    settings = get_settings()
    configure_logging(settings.log_level)

    parser = argparse.ArgumentParser(
        description="Fetch public FastAPI English docs and record commit + license."
    )
    parser.add_argument("--repo-url", default=settings.docs_source_repo_url)
    parser.add_argument("--ref", default=settings.docs_source_ref, help="Optional git tag/branch.")
    parser.add_argument("--output-dir", type=Path, default=settings.docs_raw_dir)
    parser.add_argument("--manifest", type=Path, default=settings.docs_manifest_path)
    args = parser.parse_args()

    try:
        manifest = fetch_fastapi_docs(args.repo_url, args.ref, args.output_dir, args.manifest)
    except Exception as exc:
        logger.error("Failed to fetch FastAPI docs: %s", exc)
        sys.exit(1)

    print(
        f"OK | commit={manifest.commit_sha} | license={manifest.license_name} | markdown_files={manifest.markdown_file_count} | docs_src_files={manifest.docs_src_file_count}"
    )


if __name__ == "__main__":
    main()
