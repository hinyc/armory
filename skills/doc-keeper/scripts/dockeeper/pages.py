"""문서 한 장의 HTML을 만든다. 틀(template/doc.html)의 {{이름}} 자리를 채운다."""
from __future__ import annotations

import html
import re
from pathlib import Path
from urllib.parse import quote, unquote

from . import mdhtml, schema
from .loader import Doc

_PLACEHOLDER = re.compile(r"\{\{(\w+)\}\}")
_LEGACY_HEADER = (
    '<!DOCTYPE html>\n<html lang="ko">\n<head>\n<meta charset="utf-8">\n'
    '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
    '<!-- doc-keeper 문서 틀. docs.py build가 이중 중괄호 자리표시자를 채운다. 외부 자원·fetch 없음, file://로 열린다 -->\n'
)


def _doc_marker(source: str) -> str:
    return f"<!-- doc-keeper generated from {quote(source)} -->"


def _matches_source(root: Path, path: Path, recorded: str) -> bool:
    source = path.relative_to(root).with_suffix(".md").as_posix()
    if recorded == source:
        return True
    # 대소문자만 바뀌어도 같은 출력 파일을 가리키는 파일시스템에서만 허용한다.
    if recorded.casefold() != source.casefold():
        return False
    previous = (root / recorded).with_suffix(".html")
    return not previous.is_symlink() and previous.samefile(path)


def is_generated_doc(root: Path, path: Path) -> bool:
    """현재 위치와 원본 경로가 일치하는 문서 HTML만 식별한다."""
    if path.is_symlink() or not path.is_file():
        return False
    try:
        with path.open(encoding="utf-8") as page:
            header = [page.readline() for _ in range(6)]
            for line in header[:2]:
                marker = re.fullmatch(r"<!-- doc-keeper generated from (.+) -->\n", line)
                if marker and _matches_source(root, path, unquote(marker.group(1))):
                    return True
            if "".join(header) != _LEGACY_HEADER:
                return False
            for line in page:
                if line.startswith('    <p class="meta">'):
                    tag = re.search(r"<span><code>([^<]+)</code></span></p>$", line)
                    if tag and _matches_source(root, path, html.unescape(tag.group(1))):
                        return True
            return False
    except (OSError, UnicodeDecodeError):
        return False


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
    rendered = fill(template, values)
    first, _, rest = rendered.partition("\n")
    marker = _doc_marker(doc.rel)
    if first.lower() == "<!doctype html>":
        return f"{first}\n{marker}\n{rest}"
    return f"{marker}\n{rendered}"
