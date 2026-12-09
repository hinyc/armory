"""docs/ 아래 MD를 훑어 문서 목록과 오류 목록을 만든다. 파일은 바꾸지 않는다."""
from __future__ import annotations

import datetime
import re
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from . import meta, schema, testtable

Issue = Tuple[str, str]  # (docs 기준 상대 경로, 메시지)
_WHITESPACE = re.compile(r"\s", re.UNICODE)


@dataclass(frozen=True)
class Doc:
    rel: str
    type: str
    status: str
    title: str
    updated: str
    tldr: Dict[str, str]
    unconfirmed: str
    body: str
    test_counts: Dict[str, int] = field(default_factory=dict)

    @property
    def html_rel(self) -> str:
        return self.rel[:-3] + ".html"

    @property
    def is_test(self) -> bool:
        return self.type in schema.TEST_TYPES


def iter_doc_files(root: Path) -> List[Path]:
    """검사·생성 대상 MD. raw/·archive/·숨김 폴더·생성물 INDEX.md는 뺀다."""
    found = []
    for path in sorted(root.rglob("*.md")):
        rel = path.relative_to(root)
        top = rel.parts[0]
        if top in (schema.RAW_DIR, schema.ARCHIVE_DIR) or top.startswith("."):
            continue
        if rel.as_posix() == "INDEX.md" or not path.is_file():
            continue
        found.append(path)
    return found


def name_issues(rel: str) -> List[Issue]:
    bad = [part for part in rel.split("/") if _WHITESPACE.search(part)]
    if not bad:
        return []
    return [(rel, "파일·폴더 이름에 공백이 있다. 띄어쓰기 자리는 `_`를 쓴다: " + ", ".join(bad))]


def _is_date(value: str) -> bool:
    try:
        datetime.date.fromisoformat(value)
    except ValueError:
        return False
    return bool(re.fullmatch(r"\d{4}-\d{2}-\d{2}", value))


def _required_text(raw: dict, key: str) -> Optional[str]:
    value = raw.get(key)
    return value if isinstance(value, str) and value.strip() else None


def _tldr_issues(rel: str, raw: dict) -> List[Issue]:
    tldr = raw.get("tldr")
    if not isinstance(tldr, dict) or not tldr:
        return [(rel, "3줄 요약 `tldr`(결론·변경·리스크)이 없다")]
    missing = [key for key in schema.TLDR_KEYS if not str(tldr.get(key, "")).strip()]
    issues = [(rel, "3줄 요약에 빠진 항목: " + ", ".join(missing))] if missing else []
    left = [key for key in schema.TLDR_KEYS
            if str(tldr.get(key, "")).strip() == schema.TLDR_PLACEHOLDERS[key]]
    return issues + [(rel, f"tldr.{key}에 템플릿 안내 문구가 남아 있습니다") for key in left]


def _field_issues(rel: str, raw: dict) -> List[Issue]:
    issues: List[Issue] = []
    kind, status = _required_text(raw, "type"), _required_text(raw, "status")
    if kind is None:
        issues.append((rel, "메타데이터 `type`이 없다"))
    elif kind not in schema.TYPE_FOLDERS:
        issues.append((rel, f"`type` 값이 잘못됐다: {kind} (가능: {', '.join(schema.TYPE_FOLDERS)})"))
    elif rel.split("/")[0] != schema.TYPE_FOLDERS[kind]:
        issues.append((rel, f"`type: {kind}` 문서는 {schema.TYPE_FOLDERS[kind]}/ 폴더에 둔다"))
    if status is None:
        issues.append((rel, "메타데이터 `status`가 없다"))
    elif status not in schema.STATUSES:
        issues.append((rel, f"`status` 값이 잘못됐다: {status} (가능: {', '.join(schema.STATUSES)})"))
    elif status == "raw":
        issues.append((rel, "`status: raw`는 raw/ 폴더 파일에만 쓴다. draft로 바꾸거나 raw/로 옮긴다"))
    return issues


def _title_updated_issues(rel: str, raw: dict) -> List[Issue]:
    issues: List[Issue] = []
    title = _required_text(raw, "title")
    if title is None:
        issues.append((rel, "메타데이터 `title`이 없다"))
    elif _WHITESPACE.search(title):
        issues.append((rel, f"`title`에 공백이 있다. 띄어쓰기 자리는 `_`를 쓴다: {title}"))
    updated = _required_text(raw, "updated")
    if updated is None:
        issues.append((rel, "메타데이터 `updated`가 없다"))
    elif not _is_date(updated):
        issues.append((rel, f"`updated`는 YYYY-MM-DD 날짜여야 한다: {updated}"))
    return issues


def meta_issues(rel: str, raw: dict) -> List[Issue]:
    return _field_issues(rel, raw) + _title_updated_issues(rel, raw) + _tldr_issues(rel, raw)


def _build_doc(rel: str, raw: dict, body: str) -> Doc:
    tldr = {key: str(raw["tldr"][key]).strip() for key in schema.TLDR_KEYS}
    return Doc(
        rel=rel, type=raw["type"], status=raw["status"], title=raw["title"],
        updated=raw["updated"], tldr=tldr, unconfirmed=str(raw.get("unconfirmed", "")).strip(),
        body=body,
    )


def load_one(root: Path, path: Path) -> Tuple[Optional[Doc], List[Issue]]:
    rel = path.relative_to(root).as_posix()
    issues = name_issues(rel)
    if "/" not in rel:
        issues.append((rel, "문서는 종류 폴더(architecture, design, decisions, meetings, tests, memo) 안에 둔다"))
        return None, issues
    try:
        raw, body = meta.parse_document(path.read_text(encoding="utf-8"))
    except (meta.MetaError, UnicodeDecodeError) as error:
        return None, issues + [(rel, f"메타데이터를 읽을 수 없다: {error}")]
    issues += meta_issues(rel, raw)
    if issues:
        return None, issues
    doc = _build_doc(rel, raw, body)
    if doc.is_test:
        counts, test_issues = testtable.analyze(body)
        issues += [(rel, message) for message in test_issues]
        doc = replace(doc, test_counts=counts)
    return (None, issues) if issues else (doc, [])


def scan(root: Path) -> Tuple[List[Doc], List[Issue]]:
    docs: List[Doc] = []
    issues: List[Issue] = []
    for path in iter_doc_files(root):
        doc, found = load_one(root, path)
        issues += found
        if doc is not None:
            docs.append(doc)
    return docs, issues
