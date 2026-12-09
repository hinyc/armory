"""build: MD 원본에서 문서별 HTML, 허브 index.html, INDEX.md를 만든다."""
from __future__ import annotations

from pathlib import Path
from typing import List, Tuple

from . import check, config, hub, indexmd, loader, pages, schema

RAW_GITIGNORE = "*\n!.gitignore\n"


def count_raw_files(root: Path) -> int:
    raw = root / schema.RAW_DIR
    if not raw.is_dir():
        return 0
    return sum(1 for p in raw.rglob("*") if (p.is_file() or p.is_symlink()) and p.name != ".gitignore")


def scaffold(root: Path, template_dir: Path) -> List[str]:
    """없는 것만 만든다: docs/, raw/.gitignore, .doc-keeper.json. 있는 파일은 건드리지 않는다."""
    made = []
    raw = root / schema.RAW_DIR
    raw.mkdir(parents=True, exist_ok=True)
    gitignore = raw / ".gitignore"
    if not gitignore.exists():
        gitignore.write_text(RAW_GITIGNORE, encoding="utf-8")
        made.append("raw/.gitignore")
    if not (root / schema.CONFIG_NAME).exists():
        config.save(root, dict(schema.DEFAULT_CONFIG))
        made.append(schema.CONFIG_NAME)
    return made


def _write_docs(root: Path, docs: List[loader.Doc], template: str) -> List[str]:
    written = []
    for doc in docs:
        if doc.type in schema.NO_HTML_TYPES:
            continue
        target = root / doc.html_rel
        target.write_text(pages.render_doc(doc, template), encoding="utf-8")
        written.append(doc.html_rel)
    return written


def build(root: Path, template_dir: Path, today: str) -> Tuple[int, List[str]]:
    """(종료 코드, 출력 줄). 검사 오류가 있으면 아무것도 쓰지 않고 1."""
    problems = check.run_check(root) if root.is_dir() else []
    if problems:
        return 1, ["오류: 검사에 실패해 build하지 않았다. 아래를 고친다."] + [f"  {p}" for p in problems]
    doc_tpl = pages.read_template(template_dir, "doc.html")
    hub_tpl = pages.read_template(template_dir, "hub.html")
    root.mkdir(parents=True, exist_ok=True)
    made = scaffold(root, template_dir)
    docs, _ = loader.scan(root)
    cfg, _ = config.load(root)
    written = _write_docs(root, docs, doc_tpl)
    raw_count = count_raw_files(root)
    (root / "index.html").write_text(hub.render_hub(docs, cfg, raw_count, today, hub_tpl), encoding="utf-8")
    (root / "INDEX.md").write_text(indexmd.render_index(docs, cfg, raw_count, today), encoding="utf-8")
    lines = [f"만듦: {name}" for name in made]
    lines += [f"만듦: {rel}" for rel in written] + ["만듦: index.html", "만듦: INDEX.md"]
    lines.append(f"문서 {len(docs)}개, 확인할 것 {len(hub.attention_items(docs))}건")
    return 0, lines
