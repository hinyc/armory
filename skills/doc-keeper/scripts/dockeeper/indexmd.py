"""AI용 목록 INDEX.md를 만든다. 사람이 손으로 고치지 않는다."""
from __future__ import annotations

from typing import List, Sequence

from . import schema
from .hub import STATUS_ORDER, attention_items
from .loader import Doc
from .pages import status_label


def _one_line(text: str) -> str:
    return " ".join(text.split())


def _doc_lines(doc: Doc) -> List[str]:
    lines = [f"- [{status_label(doc.status)}] {doc.title} · {doc.type} · 갱신 {doc.updated} · `{doc.rel}`"]
    lines += [f"  - {key}: {_one_line(doc.tldr[key])}" for key in schema.TLDR_KEYS]
    if doc.status in schema.CONFIRM_STATUSES and doc.unconfirmed:
        lines.append(f"  - 확인 필요(unconfirmed): {_one_line(doc.unconfirmed)}")
    if doc.is_test:
        c = doc.test_counts
        lines.append("  - 테스트: " + " · ".join(f"{k} {c[k]}" for k in schema.TEST_RESULTS))
    return lines


def _section(title: str, docs: Sequence[Doc]) -> List[str]:
    if not docs:
        return []
    out = ["", f"## {title} ({len(docs)})"]
    for doc in docs:
        out += _doc_lines(doc)
    return out


def render_index(docs: Sequence[Doc], config: dict, raw_count: int, today: str) -> str:
    memo = [d for d in docs if d.type in schema.NO_HTML_TYPES and d.status != "archived"]
    body = [d for d in docs if d.type not in schema.NO_HTML_TYPES]
    lines = [
        "# INDEX",
        "",
        f"> 생성 {today}. `docs.py build`가 만든 파일이다. 손으로 고치지 않는다.",
        "> 기준은 final만이다. draft·reviewed는 참고만, raw는 읽지 않는다. 확인 필요 항목이 있는 reviewed·final은 AI가 고친 곳을 사람이 아직 확인하지 않았다.",
    ]
    for status in STATUS_ORDER:
        lines += _section(status, [d for d in body if d.status == status])
    lines += _section("memo (AI 작업 메모)", memo)
    lines += _section("archived (보관 대기)", [d for d in docs if d.status == "archived"])
    lines += ["", f"## 사람이 확인할 것 ({len(attention_items(docs))})"]
    lines += [f"- {kind}: {d.title} (`{d.rel}`) {_one_line(reason)}" for d, kind, reason in attention_items(docs)]
    lines += ["", f"## raw: 파일 {raw_count}개 (읽지 않는다)"]
    if config["links"]:
        lines += ["", "## 연결 문서"] + [f"- {l['title']}: `{l['path']}`" for l in config["links"]]
    return "\n".join(lines) + "\n"
