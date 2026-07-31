"""Artifact path sandbox — ADR-SEC-02."""

from __future__ import annotations

from pathlib import Path


class ArtifactPathError(ValueError):
    """Illegal artifact name or escape attempt."""


def safe_artifact_path(artifacts_dir: Path, name: str) -> Path:
    """Return resolved path under artifacts_dir or raise ArtifactPathError."""
    if not name or not isinstance(name, str):
        raise ArtifactPathError("artifact name required")
    if name != Path(name).name:
        raise ArtifactPathError("artifact name must be a single path segment")
    if name in (".", "..") or "/" in name or "\\" in name:
        raise ArtifactPathError("artifact name contains illegal path characters")
    if ".." in name:
        raise ArtifactPathError("artifact name must not contain ..")

    artifacts_dir = artifacts_dir.resolve()
    target = (artifacts_dir / name).resolve()
    try:
        target.relative_to(artifacts_dir)
    except ValueError as exc:
        raise ArtifactPathError("artifact path escapes artifacts directory") from exc
    return target
