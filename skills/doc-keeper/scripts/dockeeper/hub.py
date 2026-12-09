"""허브 index.html과 INDEX.md를 만든다."""
from __future__ import annotations

import html
from typing import Dict, List, Sequence, Tuple

from . import mdhtml, schema
from .loader import Doc
from .pages import fill, status_label

STATUS_ORDER = ("final", "reviewed", "draft")


def is_no_risk(text: str) -> bool:
    return text.strip().rstrip(".。 ") in ("", "없음")


def href(rel: str) -> str:
    return html.escape(rel, quote=True)


def _badge(doc: Doc) -> str:
    return f'<span class="badge {schema.STATUS_BADGE[doc.status]}">[{status_label(doc.status)}]</span>'


def _link(doc: Doc) -> str:
    target = doc.rel if doc.type in schema.NO_HTML_TYPES else doc.html_rel
    return f'<a href="{href(target)}">{html.escape(doc.title)}</a>'


def attention_items(docs: Sequence[Doc]) -> List[Tuple[Doc, str, str]]:
    """(문서, 종류, 이유). 문서 변경(reviewed·final) -> 테스트 실패 -> 리스크 순."""
    live = [d for d in docs if d.status != "archived"]
    items: List[Tuple[Doc, str, str]] = []
    items += [(d, "문서 변경 확인", d.unconfirmed) for d in live
              if d.status in schema.CONFIRM_STATUSES and d.unconfirmed]
    items += [(d, "테스트 실패", f"실패 {d.test_counts['실패']}건") for d in live
              if d.is_test and d.test_counts.get("실패", 0) > 0]
    items += [(d, "리스크 확인", d.tldr["리스크"]) for d in live
              if d.status in ("draft", "reviewed") and not is_no_risk(d.tldr["리스크"])]
    return items


def _attention_html(items: List[Tuple[Doc, str, str]]) -> str:
    if not items:
        return '    <div class="callout ok empty">지금 사람이 확인할 것이 없다.</div>'
    rows = [f"<tr><td>{_badge(d)}</td><td>{_link(d)}</td><td>{html.escape(kind)}</td>"
            f'<td class="reason">{mdhtml.inline(reason)}</td></tr>' for d, kind, reason in items]
    return ('    <div class="tbl-wrap"><table><thead><tr><th>상태</th><th>문서</th><th>종류</th><th>이유</th></tr>'
            f"</thead><tbody>{''.join(rows)}</tbody></table></div>")


def _group_html(status: str, docs: List[Doc]) -> str:
    rows = [f'<tr data-type="{html.escape(d.type)}"><td>{_link(d)}</td><td>{html.escape(d.type)}</td>'
            f"<td>{html.escape(d.updated)}</td><td>{mdhtml.inline(d.tldr['결론'])}</td></tr>" for d in docs]
    return (f"    <h3>[{status_label(status)}] ({len(docs)})</h3>\n"
            '    <div class="tbl-wrap"><table><thead><tr><th>제목</th><th>종류</th><th>갱신</th><th>결론</th></tr>'
            f"</thead><tbody>{''.join(rows)}</tbody></table></div>")


def _split(docs: Sequence[Doc]) -> Dict[str, List[Doc]]:
    groups: Dict[str, List[Doc]] = {status: [] for status in STATUS_ORDER}
    for doc in docs:
        if doc.status in groups and doc.type not in schema.NO_HTML_TYPES:
            groups[doc.status].append(doc)
    return groups


def _lists_html(docs: Sequence[Doc]) -> str:
    groups = _split(docs)
    parts = [_group_html(s, groups[s]) for s in STATUS_ORDER if groups[s]]
    archived = [d for d in docs if d.status == "archived"]
    if archived:
        parts.append(_group_html("archived", sorted(archived, key=lambda d: d.rel)))
    return "\n".join(parts) if parts else '    <p class="muted empty">아직 문서가 없다.</p>'


def _filters_html(docs: Sequence[Doc]) -> str:
    types = sorted({d.type for d in docs if d.type not in schema.NO_HTML_TYPES})
    if not types:
        return ""
    buttons = ['<button type="button" data-filter="all" aria-pressed="true">전체</button>']
    buttons += [f'<button type="button" data-filter="{html.escape(t)}" aria-pressed="false">{html.escape(t)}</button>'
                for t in types]
    return '    <div class="filters">' + "".join(buttons) + "</div>"


def _tests_html(docs: Sequence[Doc]) -> str:
    tests = [d for d in docs if d.is_test and d.status != "archived"]
    if not tests:
        return '    <p class="muted empty">테스트 문서가 없다.</p>'
    rows = []
    for d in tests:
        c = d.test_counts
        rows.append(f"<tr><td>{_link(d)}</td><td class=\"num ok-t\">{c['통과']}</td>"
                    f"<td class=\"num bad-t\">{c['실패']}</td><td class=\"num\">{c['보류']}</td>"
                    f"<td class=\"num\">{c['미실행']}</td></tr>")
    total = {k: sum(d.test_counts[k] for d in tests) for k in schema.TEST_RESULTS}
    rows.append("<tr><th>합계</th>" + "".join(f'<th class="num">{total[k]}</th>' for k in schema.TEST_RESULTS) + "</tr>")
    return ('    <div class="tbl-wrap"><table><thead><tr><th>문서</th><th class="num">통과</th><th class="num">실패</th>'
            '<th class="num">보류</th><th class="num">미실행</th></tr></thead>'
            f"<tbody>{''.join(rows)}</tbody></table></div>")


def _memos_html(docs: Sequence[Doc]) -> str:
    memos = [d for d in docs if d.type in schema.NO_HTML_TYPES and d.status != "archived"]
    if not memos:
        return '    <p class="muted empty">작업 메모가 없다.</p>'
    items = [f"<li><strong>{html.escape(d.title)}</strong> {mdhtml.inline(d.tldr['결론'])} "
             f'<code>{html.escape(d.rel)}</code></li>' for d in memos]
    return "    <ul>" + "".join(items) + "</ul>"


def _links_html(links: Sequence[dict]) -> str:
    if not links:
        return '    <p class="muted empty">연결한 문서가 없다. .doc-keeper.json의 links에 title·path를 적는다.</p>'
    items = [f'<li><a href="{href(l["path"])}">{html.escape(l["title"])}</a> <code>{html.escape(l["path"])}</code></li>'
             for l in links]
    return "    <ul>" + "".join(items) + "</ul>"


def render_hub(docs: Sequence[Doc], config: dict, raw_count: int, today: str, template: str) -> str:
    items = attention_items(docs)
    counts = {s: sum(1 for d in docs if d.status == s) for s in schema.STATUSES}
    meta = "".join(f"<span>[{status_label(s)}] {counts[s]}</span>" for s in STATUS_ORDER + ("archived",))
    meta += f"<span>raw 파일 {raw_count}</span><span>생성 {html.escape(today)}</span>"
    values = {
        "LEDE": f"확인할 것 {len(items)}건, 문서 {len(docs)}개.",
        "META": meta,
        "ATTENTION_COUNT": str(len(items)),
        "ATTENTION": _attention_html(items),
        "FILTERS": _filters_html(docs),
        "LISTS": _lists_html(docs),
        "TESTS": _tests_html(docs),
        "MEMOS": _memos_html(docs),
        "LINKS": _links_html(config["links"]),
    }
    return fill(template, values)
