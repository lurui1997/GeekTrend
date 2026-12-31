from __future__ import annotations

import argparse
import json
import os
import uuid
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def load_snapshots(data_root: Path) -> list[tuple[Path, dict[str, Any]]]:
    snapshots: list[tuple[Path, dict[str, Any]]] = []
    for path in sorted(data_root.rglob("*.json")):
        try:
            with path.open(encoding="utf-8") as source:
                payload = json.load(source)
        except json.JSONDecodeError as error:
            raise ValueError(
                f"snapshot {path} is not valid JSON: {error.msg} "
                f"(line {error.lineno}, column {error.colno})"
            ) from error
        except UnicodeDecodeError as error:
            raise ValueError(f"snapshot {path} is not valid UTF-8") from error
        if isinstance(payload, dict) and isinstance(payload.get("repositories"), list):
            snapshots.append((path, payload))
    return snapshots


def build_summary(data_root: Path) -> dict[str, Any]:
    snapshots = load_snapshots(data_root)
    if not snapshots:
        return {
            "generated_at": _now(),
            "snapshot_count": 0,
            "latest_snapshot_path": None,
            "latest": None,
            "history": [],
            "agent_leaderboard": [],
            "country_distribution": [],
            "latest_repositories": [],
        }

    history = [
        _snapshot_summary(_display_path(path, data_root), payload)
        for path, payload in snapshots
    ]
    latest_path, latest_payload = snapshots[-1]
    latest_repositories = [
        _repository_summary(repository)
        for repository in latest_payload.get("repositories", [])
        if isinstance(repository, dict)
    ]

    return {
        "generated_at": _now(),
        "snapshot_count": len(snapshots),
        "latest_snapshot_path": _display_path(latest_path, data_root).as_posix(),
        "latest": history[-1],
        "history": history,
        "agent_leaderboard": _agent_leaderboard(latest_repositories),
        "country_distribution": _country_distribution(latest_repositories),
        "latest_repositories": latest_repositories,
    }


def write_summary(summary: dict[str, Any], output: Path) -> None:
    content = json.dumps(summary, ensure_ascii=False, indent=2) + "\n"
    output.parent.mkdir(parents=True, exist_ok=True)
    temp_path = output.with_name(f".{output.name}.{uuid.uuid4().hex}.tmp")
    created = False
    try:
        with temp_path.open("x", encoding="utf-8") as target:
            created = True
            target.write(content)
        if output.is_file():
            os.chmod(temp_path, output.stat().st_mode & 0o777)
        os.replace(temp_path, output)
    finally:
        if created:
            temp_path.unlink(missing_ok=True)


def _snapshot_summary(path: Path, payload: dict[str, Any]) -> dict[str, Any]:
    repository_count = _int(payload.get("repository_count"))
    ai_count = _int(payload.get("ai_agent_project_count"))
    ratio = payload.get("ai_agent_project_ratio")
    if not isinstance(ratio, int | float) or isinstance(ratio, bool) or ratio != ratio or ratio in (float("inf"), float("-inf")) or not 0 <= ratio <= 1:
        ratio = None
    return {
        "path": path.as_posix(),
        "fetched_at": payload.get("fetched_at"),
        "repository_count": repository_count,
        "ai_agent_project_count": ai_count,
        "ai_agent_project_ratio": ratio,
    }


def _display_path(path: Path, data_root: Path) -> Path:
    try:
        return path.relative_to(data_root.parent)
    except ValueError:
        return path


def _repository_summary(repository: dict[str, Any]) -> dict[str, Any]:
    agents = repository.get("ai_agent_contributors")
    if not isinstance(agents, list):
        agents = []
    contributors = repository.get("contributors")
    if not isinstance(contributors, list):
        contributors = []
    else:
        contributors = [item for item in contributors if isinstance(item, dict)]
    return {
        "repository_name": repository.get("repository_name"),
        "url": repository.get("url"),
        "description": repository.get("description"),
        "primary_language": repository.get("primary_language"),
        "contributor_count": len(contributors),
        "ai_agent_contributors": [
            agent for agent in agents if isinstance(agent, str) and agent.strip()
        ],
        "uses_ai_agent": repository.get("uses_ai_agent") is True,
        "origin_country": _country(repository.get("origin_country")),
        "origin_confidence": _confidence(repository.get("origin_confidence")),
        "origin_evidence": _origin_evidence(repository.get("origin_evidence")),
    }


def _agent_leaderboard(repositories: list[dict[str, Any]]) -> list[dict[str, Any]]:
    counts: Counter[str] = Counter()
    display_names: dict[str, str] = {}
    for repository in repositories:
        seen: set[str] = set()
        for agent in repository["ai_agent_contributors"]:
            key = agent.lower()
            display_names.setdefault(key, agent)
            seen.add(key)
        counts.update(seen)
    return [
        {"agent": display_names[agent], "project_count": count}
        for agent, count in counts.most_common()
    ]


def _country_distribution(repositories: list[dict[str, Any]]) -> list[dict[str, Any]]:
    counts: Counter[str] = Counter(
        repository["origin_country"] or "unknown" for repository in repositories
    )
    return [
        {"country": country, "project_count": count}
        for country, count in counts.most_common()
    ]


def _origin_evidence(value: object) -> list[str]:
    if not isinstance(value, list):
        return []
    return [item for item in value if isinstance(item, str) and item.strip()]


def _country(value: object) -> str:
    if isinstance(value, str) and value.strip():
        return value.strip()
    return "unknown"


def _confidence(value: object) -> str:
    if isinstance(value, str) and value in {"high", "medium", "low", "unknown"}:
        return value
    return "unknown"


def _int(value: object) -> int | None:
    if isinstance(value, bool):
        return None
    if isinstance(value, int) and value >= 0:
        return value
    return None


def _now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-root", type=Path, default=Path("data"))
    parser.add_argument("--output", type=Path, default=Path("site/data/summary.json"))
    args = parser.parse_args()
    try:
        summary = build_summary(args.data_root)
        write_summary(summary, args.output)
    except (ValueError, OSError) as error:
        parser.exit(1, f"error: {error}\n")


if __name__ == "__main__":
    main()
