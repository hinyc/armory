"""docs/.doc-keeper.json 읽기·검사·쓰기. 없으면 기본값을 쓴다."""
from __future__ import annotations

import datetime
import json
import re
from pathlib import Path
from typing import Dict, List, Tuple

from . import paths, schema

_WHITESPACE = re.compile(r"\s", re.UNICODE)


def load(root: Path) -> Tuple[dict, List[str]]:
    """(설정, 오류 목록). 기본값 위에 파일 값을 덮어 새 사전을 만든다."""
    path = root / schema.CONFIG_NAME
    if not path.exists():
        return dict(schema.DEFAULT_CONFIG), []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError) as error:
        return dict(schema.DEFAULT_CONFIG), [f"{schema.CONFIG_NAME}을 읽을 수 없다: {error}"]
    if not isinstance(data, dict):
        return dict(schema.DEFAULT_CONFIG), [f"{schema.CONFIG_NAME}는 JSON 객체여야 한다"]
    merged = {**schema.DEFAULT_CONFIG, **data}
    return merged, validate(merged)


def _positive_int(config: dict, key: str) -> List[str]:
    value = config[key]
    if isinstance(value, bool) or not isinstance(value, int) or value < 1:
        return [f"{schema.CONFIG_NAME}: `{key}`는 1 이상의 정수여야 한다: {value!r}"]
    return []


def _date_text(value: object) -> bool:
    if value == "":
        return True
    if not isinstance(value, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        return False
    try:
        datetime.date.fromisoformat(value)
    except ValueError:
        return False
    return True


def _link_issues(links: object) -> List[str]:
    if not isinstance(links, list):
        return [f"{schema.CONFIG_NAME}: `links`는 목록이어야 한다"]
    issues = []
    for index, link in enumerate(links, start=1):
        ok = isinstance(link, dict) and all(
            isinstance(link.get(key), str) and link.get(key) for key in ("title", "path"))
        if not ok:
            issues.append(f"{schema.CONFIG_NAME}: links {index}번째는 title·path 문자열이 필요하다")
        elif _WHITESPACE.search(link["title"]):
            issues.append(f"{schema.CONFIG_NAME}: links {index}번째 title에 공백이 있다: {link['title']}")
    return issues


def validate(config: Dict[str, object]) -> List[str]:
    issues = _positive_int(config, "raw_retention_days") + _positive_int(config, "sweep_interval_days")
    if not _date_text(config["last_sweep"]):
        issues.append(f"{schema.CONFIG_NAME}: `last_sweep`는 YYYY-MM-DD 또는 빈 문자열이다")
    if not isinstance(config["artifact_url"], str):
        issues.append(f"{schema.CONFIG_NAME}: `artifact_url`은 문자열이어야 한다")
    return issues + _link_issues(config["links"])


def save(root: Path, config: dict) -> None:
    text = json.dumps(config, ensure_ascii=False, indent=2) + "\n"
    paths.write_output(root, root / schema.CONFIG_NAME, text)
