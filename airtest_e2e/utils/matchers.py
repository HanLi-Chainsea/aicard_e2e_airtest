"""Template matcher helpers — wrap Airtest Template with our baseline path resolution."""
from __future__ import annotations

from pathlib import Path
from airtest.core.cv import Template


_BASELINE_ROOT: Path | None = None


def set_baseline_root(p: Path) -> None:
    global _BASELINE_ROOT
    _BASELINE_ROOT = p


def tpl(name: str, threshold: float | None = None, rgb: bool = True) -> Template:
    """Resolve a baseline by short name (no extension) and return a Template.

    Example:
        tpl("btn_approve")  -> Template("<root>/btn_approve.png")
    """
    if _BASELINE_ROOT is None:
        raise RuntimeError("call set_baseline_root() first (usually in conftest fixture)")
    candidate = _BASELINE_ROOT / f"{name}.png"
    if not candidate.exists():
        raise FileNotFoundError(f"baseline not found: {candidate}")
    kwargs = {"rgb": rgb}
    if threshold is not None:
        kwargs["threshold"] = threshold
    return Template(str(candidate), **kwargs)
