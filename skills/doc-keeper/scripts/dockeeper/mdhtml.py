"""작은 Markdown -> HTML 변환기. 표준 라이브러리만 쓴다.

지원: 제목, 문단, 목록(중첩·체크박스), 표, 코드 블록, 인용, 가로줄, 인라인 코드·굵게·기울임(`*`)·링크·이미지.
모든 글자는 먼저 이스케이프한다. 밑줄(`_`)은 강조로 쓰지 않는다(제목에 `_`가 들어가므로).
링크는 http·https·mailto·상대 경로만 허용하고, 상대 `.md` 링크는 `.html`로 바꾼다.
"""
from __future__ import annotations

import html
import re
from typing import Callable, List, Optional, Tuple

from . import schema, testtable

_HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
_HR = re.compile(r"^\s*(-{3,}|\*{3,})\s*$")
_LIST = re.compile(r"^(\s*)([-*+]|\d+[.)])\s+(.*)$")
_SCHEME = re.compile(r"^([a-zA-Z][a-zA-Z0-9+.\-]*):")
_ALLOWED_SCHEMES = ("http", "https", "mailto")
Block = Tuple[str, int]


def _safe_href(url: str) -> Optional[str]:
    plain = html.unescape(url).strip()
    match = _SCHEME.match(plain)
    if match and match.group(1).lower() not in _ALLOWED_SCHEMES:
        return None
    if not match and not plain.startswith("#"):
        path, sep, fragment = plain.partition("#")
        if path.endswith(".md"):
            plain = path[:-3] + ".html" + sep + fragment
    return html.escape(plain, quote=True)


def _link(match: "re.Match[str]") -> str:
    label, url = match.group(1), match.group(2)
    href = _safe_href(url)
    return f'<a href="{href}">{label}</a>' if href is not None else label


def _image(match: "re.Match[str]") -> str:
    alt, url = match.group(1), html.unescape(match.group(2)).strip()
    if _SCHEME.match(url) or url.startswith("//"):
        return alt
    return f'<img src="{html.escape(url, quote=True)}" alt="{alt}">'


def _inline_plain(text: str) -> str:
    text = re.sub(r"!\[([^\]]*)\]\(([^)\s]+)\)", _image, text)
    text = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", _link, text)
    text = re.sub(r"\*\*(\S(?:.*?\S)?)\*\*", r"<strong>\1</strong>", text)
    return re.sub(r"(?<![\w*])\*(\S(?:[^*]*?\S)?)\*(?![\w*])", r"<em>\1</em>", text)


def inline(text: str) -> str:
    escaped = html.escape(text, quote=True)
    parts = re.split(r"(`[^`]+`)", escaped)
    return "".join(
        f"<code>{part[1:-1]}</code>" if part.startswith("`") and part.endswith("`") and len(part) > 2
        else _inline_plain(part)
        for part in parts)


def _fence(lines: List[str], i: int) -> Optional[Block]:
    if not lines[i].lstrip().startswith("```"):
        return None
    j = i + 1
    while j < len(lines) and not lines[j].lstrip().startswith("```"):
        j += 1
    code = html.escape("\n".join(lines[i + 1:j]))
    return f"<pre><code>{code}</code></pre>", min(j + 1, len(lines))


def _heading(lines: List[str], i: int) -> Optional[Block]:
    match = _HEADING.match(lines[i])
    if not match:
        return None
    level = max(len(match.group(1)), 2)
    return f"<h{level}>{inline(match.group(2))}</h{level}>", i + 1


def _hr(lines: List[str], i: int) -> Optional[Block]:
    return ("<hr>", i + 1) if _HR.match(lines[i]) else None


def _is_table_start(lines: List[str], i: int) -> bool:
    return "|" in lines[i] and i + 1 < len(lines) and testtable.is_separator(lines[i + 1])


def _cell_html(header: str, cell: str) -> str:
    if header == schema.TEST_HEADER[2] and cell in schema.RESULT_BADGE:
        return f'<span class="badge {schema.RESULT_BADGE[cell]}">{html.escape(cell)}</span>'
    return inline(cell)


def _table(lines: List[str], i: int) -> Optional[Block]:
    if not _is_table_start(lines, i):
        return None
    header = testtable.split_row(lines[i])
    j = i + 2
    rows = []
    while j < len(lines) and lines[j].strip() and "|" in lines[j]:
        cells = testtable.split_row(lines[j])
        cells = (cells + [""] * len(header))[:len(header)]
        rows.append("<tr>" + "".join(f"<td>{_cell_html(h, c)}</td>" for h, c in zip(header, cells)) + "</tr>")
        j += 1
    head = "<tr>" + "".join(f"<th>{inline(h)}</th>" for h in header) + "</tr>"
    table = f"<table><thead>{head}</thead><tbody>{''.join(rows)}</tbody></table>"
    return f'<div class="tbl-wrap">{table}</div>', j


def _quote(lines: List[str], i: int) -> Optional[Block]:
    if not lines[i].lstrip().startswith(">"):
        return None
    j = i
    inner = []
    while j < len(lines) and lines[j].lstrip().startswith(">"):
        inner.append(re.sub(r"^\s*>\s?", "", lines[j]))
        j += 1
    body = render("\n".join(inner))
    return f'<div class="callout">{body}</div>', j


def _parse_items(lines: List[str], i: int) -> Tuple[List[Tuple[int, bool, str]], int]:
    items: List[Tuple[int, bool, str]] = []
    j = i
    while j < len(lines):
        match = _LIST.match(lines[j])
        if match:
            items.append((len(match.group(1).expandtabs(4)), match.group(2)[0].isdigit(), match.group(3)))
        elif items and lines[j].strip() and lines[j].startswith((" ", "\t")) and not _is_block_start(lines, j):
            indent, ordered, text = items[-1]
            items[-1] = (indent, ordered, text + " " + lines[j].strip())
        elif not lines[j].strip() and j + 1 < len(lines) and _LIST.match(lines[j + 1]):
            pass
        else:
            break
        j += 1
    return items, j


def _item_text(text: str) -> str:
    text = re.sub(r"^\[ \]\s*", "☐ ", text)
    return inline(re.sub(r"^\[[xX]\]\s*", "☑ ", text))


def _build_list(items: List[Tuple[int, bool, str]], start: int = 0) -> Tuple[str, int]:
    base, ordered = items[start][0], items[start][1]
    tag, k, parts = ("ol" if ordered else "ul"), start, []
    while k < len(items) and items[k][0] >= base:
        if items[k][0] > base:
            nested, k = _build_list(items, k)
            parts[-1] = parts[-1][:-5] + nested + "</li>" if parts else nested
            continue
        parts.append(f"<li>{_item_text(items[k][2])}</li>")
        k += 1
    return f"<{tag}>{''.join(parts)}</{tag}>", k


def _list(lines: List[str], i: int) -> Optional[Block]:
    if not _LIST.match(lines[i]):
        return None
    items, j = _parse_items(lines, i)
    markup, _ = _build_list(items)
    return markup, j


def _is_block_start(lines: List[str], i: int) -> bool:
    line = lines[i]
    return bool(
        line.lstrip().startswith(("```", ">")) or _HEADING.match(line) or _HR.match(line)
        or _LIST.match(line) or _is_table_start(lines, i))


def _paragraph(lines: List[str], i: int) -> Block:
    j = i
    while j < len(lines) and lines[j].strip() and (j == i or not _is_block_start(lines, j)):
        j += 1
    text = " ".join(line.strip() for line in lines[i:j])
    return f"<p>{inline(text)}</p>", j


_BLOCKS: Tuple[Callable[[List[str], int], Optional[Block]], ...] = (
    _fence, _heading, _hr, _table, _quote, _list)


def render(text: str) -> str:
    lines = text.replace("\r\n", "\n").split("\n")
    out: List[str] = []
    i = 0
    while i < len(lines):
        if not lines[i].strip():
            i += 1
            continue
        block = next((r for r in (handler(lines, i) for handler in _BLOCKS) if r), None)
        markup, i = block if block else _paragraph(lines, i)
        out.append(markup)
    return "\n".join(out)
