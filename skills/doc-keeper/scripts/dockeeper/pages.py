"""문서 한 장의 HTML을 만든다. 틀(template/doc.html)의 {{이름}} 자리를 채운다."""
from __future__ import annotations

import html
import re
from pathlib import Path

from . import mdhtml, schema
from .loader import Doc

_PLACEHOLDER = re.compile(r"\{\{(\w+)\}\}")


def fill(template: str, values: dict) -> str:
    """한 번에 치환한다. 값 안의 {{...}}는 다시 치환하지 않는다."""
    return _PLACEHOLDER.sub(lambda m: values.get(m.group(1), m.group(0)), template)


def read_template(template_dir: Path, name: str) -> str:
    path = template_dir / name
    if not path.is_file():
        raise FileNotFoundError(f"틀 파일이 없다: {path}")
    return path.read_text(encoding="utf-8")


def status_label(status: str) -> str:
    return schema.STATUS_LABELS[status]


def _tldr_html(doc: Doc) -> str:
    rows = [f"      <div><dt>{html.escape(key)}</dt><dd>{mdhtml.inline(doc.tldr[key])}</dd></div>"
            for key in schema.TLDR_KEYS]
    return "\n".join(rows)


def _unconfirmed_html(doc: Doc) -> str:
    if doc.status not in schema.CONFIRM_STATUSES or not doc.unconfirmed:
        return ""
    return ('<div class="callout warn"><strong>확인 필요</strong> 검토·확정된 문서를 AI가 고쳤다. '
            f"{mdhtml.inline(doc.unconfirmed)}</div>")


def render_doc(doc: Doc, template: str) -> str:
    depth = doc.rel.count("/")
    values = {
        "TITLE": html.escape(doc.title),
        "HUB_HREF": "../" * depth + "index.html",
        "STATUS_BADGE": schema.STATUS_BADGE[doc.status],
        "STATUS_LABEL": status_label(doc.status),
        "TYPE": html.escape(doc.type),
        "UPDATED": html.escape(doc.updated),
        "REL": html.escape(doc.rel),
        "UNCONFIRMED": _unconfirmed_html(doc),
        "TLDR": _tldr_html(doc),
        "BODY": mdhtml.render(doc.body),
    }
    return fill(template, values)
