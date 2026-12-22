"""build: MD 원본에서 문서별 HTML, 허브 index.html, INDEX.md를 만든다."""
from __future__ import annotations

from pathlib import Path
from typing import List, Tuple

from . import check, config, hub, indexmd, loader, pages, paths, schema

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
        paths.write_output(root, gitignore, RAW_GITIGNORE)
        made.append("raw/.gitignore")
    if not (root / schema.CONFIG_NAME).exists():
        config.save(root, dict(schema.DEFAULT_CONFIG))
        made.append(schema.CONFIG_NAME)
    return made


def _write_docs(root: Path, docs: List[loader.Doc], template: str) -> List[str]:
    written = []
    existing = {}
    for doc in docs:
        target = root / doc.html_rel
        # macOS에서는 새 파일로 교체해도 기존 파일명의 대소문자가 남는다.
        if target.exists():
            if target.parent not in existing:
                existing[target.parent] = {p.name for p in target.parent.iterdir()}
            names = existing[target.parent]
            if target.name not in names:
                for name in names:
                    candidate = target.with_name(name)
                    if name.casefold() == target.name.casefold() and not candidate.is_symlink() and candidate.samefile(target):
                        candidate.rename(target)
                        break
        paths.write_output(root, target, pages.render_doc(doc, template))
        written.append(doc.html_rel)
    return written


def _remove_stale_docs(root: Path) -> List[str]:
    folders = {folder for kind, folder in schema.TYPE_FOLDERS.items() if kind not in schema.NO_HTML_TYPES}
    removed = []
    for folder in sorted(folders):
        directory = root / folder
        if directory.is_symlink():
            continue
        for path in sorted(directory.rglob("*.html")):
            if pages.is_generated_doc(root, path) and not path.with_suffix(".md").exists():
                path.unlink(missing_ok=True)
                removed.append(path.relative_to(root).as_posix())
    return removed


def build(root: Path, template_dir: Path, today: str) -> Tuple[int, List[str]]:
    """(종료 코드, 출력 줄). 검사 오류가 있으면 아무것도 쓰지 않고 1."""
    problems = paths.output_issues(root)
    if not problems and root.is_dir():
        problems = check.run_check(root)
    if problems:
        return 1, ["오류: 검사에 실패해 build하지 않았다. 아래를 고친다."] + [f"  {p}" for p in problems]
    docs, _ = loader.scan(root)
    html_docs = [doc for doc in docs if doc.type not in schema.NO_HTML_TYPES]
    conflicts = []
    for doc in html_docs:
        output = root / doc.html_rel
        if (output.is_symlink() or output.exists()) and not pages.is_generated_doc(root, output):
            conflicts.append(f"오류: {doc.html_rel}: 기존 파일을 doc-keeper 생성물로 확인할 수 없다")
    if conflicts:
        return 1, conflicts
    doc_tpl = pages.read_template(template_dir, "doc.html")
    hub_tpl = pages.read_template(template_dir, "hub.html")
    root.mkdir(parents=True, exist_ok=True)
    made = scaffold(root, template_dir)
    cfg, _ = config.load(root)
    written = _write_docs(root, html_docs, doc_tpl)
    raw_count = count_raw_files(root)
    paths.write_output(root, root / "index.html", hub.render_hub(docs, cfg, raw_count, today, hub_tpl))
    paths.write_output(root, root / "INDEX.md", indexmd.render_index(docs, cfg, raw_count, today))
    removed = _remove_stale_docs(root)
    lines = [f"만듦: {name}" for name in made]
    lines += [f"만듦: {rel}" for rel in written] + ["만듦: index.html", "만듦: INDEX.md"]
    lines += [f"지움: {rel} (원본이 없는 생성물)" for rel in removed]
    lines.append(f"문서 {len(docs)}개, 확인할 것 {len(hub.attention_items(docs))}건")
    return 0, lines
