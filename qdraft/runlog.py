"""A run record: enough to reproduce and review any run months later.

The acceptance standard asks that a reviewer with no connection to the work can
follow what the AI did and why. That needs more than the answers: which model and
prompt produced them, which evidence they were drawn from, which thresholds the
gate applied, and every routing decision with its reason.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import json
from pathlib import Path

from . import __version__
from .taxonomy import classes_for

SCHEMA = "qdraft.run-record/1"


def digest(data: str | bytes) -> str:
    """Short SHA-256 fingerprint, enough to tell two versions apart."""
    if isinstance(data, str):
        data = data.encode("utf-8")
    return hashlib.sha256(data).hexdigest()[:12]


def file_digest(path: str | Path) -> str:
    return digest(Path(path).read_bytes())


def drafter_info(drafter) -> dict:
    """Name, model and prompt fingerprint of whichever drafter ran."""
    inner = getattr(drafter, "inner", None)
    info = {"name": drafter.name, "model": getattr(drafter, "model", None)}
    if getattr(drafter, "max_tokens", None):
        info["max_tokens"] = drafter.max_tokens
    prompt = getattr(drafter, "system_prompt", None)
    info["prompt_sha"] = digest(prompt) if prompt else "none (deterministic drafter)"
    if inner is not None:
        info["wraps"] = drafter_info(inner)
    return info


def run_record(*, scenario: str, drafter, policy: dict, inputs: dict[str, str | Path],
               summary: dict, items: list[dict], generated_at: dt.datetime | None = None) -> dict:
    when = generated_at or dt.datetime.now(dt.timezone.utc)
    for item in items:
        item.setdefault("failure_class", classes_for(item.get("reasons", [])))
    return {
        "schema": SCHEMA,
        "generated_at": when.replace(microsecond=0).isoformat(),
        "qdraft_version": __version__,
        "scenario": scenario,
        "drafter": drafter_info(drafter),
        "policy": policy,
        "inputs": {name: {"path": Path(p).name, "sha": file_digest(p)} for name, p in inputs.items()},
        "summary": summary,
        "items": items,
    }


def read(path: str | Path) -> dict:
    record = json.loads(Path(path).read_text(encoding="utf-8"))
    if record.get("schema") != SCHEMA:
        raise SystemExit(f"{path} is not a qdraft run record ({SCHEMA})")
    return record


def write(record: dict, path: str | Path) -> Path:
    path = Path(path)
    path.write_text(json.dumps(record, indent=2, default=str) + "\n", encoding="utf-8")
    return path
