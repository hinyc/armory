"""doc-keeper 테스트가 같이 쓰는 도우미. 테스트 파일이 아니다."""
from __future__ import annotations

import datetime
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
SCRIPT = HERE / "docs.py"
TEMPLATE = HERE.parent / "template"
SYNC_BASE = HERE.parent.parent / "artifact-frames" / "references" / "sync-base.py"
TODAY = "2026-12-09"


TLDR_REAL = {"결론": "결론을 적었다", "변경": "바뀐 점을 적었다", "리스크": "없음"}


def _fill_template(name: str, title: str, fill_tldr: bool, replace: dict) -> str:
    text = (TEMPLATE / name).read_text(encoding="utf-8")
    text = text.replace("YYYY-MM-DD", replace.pop("updated", TODAY)).replace("제목_예시", title)
    if fill_tldr:
        for key, value in TLDR_REAL.items():
            text = re.sub(rf"(?m)^  {key}: .*$", f"  {key}: {value}", text)
    for old, new in replace.items():
        text = text.replace(old.replace("__", " "), new)
    return text


def template_doc(name: str, title: str, **replace: str) -> str:
    """template/<name>의 자리표시자와 tldr 안내 문구를 실제 값으로 채운 문서 본문."""
    return _fill_template(name, title, True, replace)


def template_guide_doc(name: str, title: str, **replace: str) -> str:
    """tldr 안내 문구는 그대로 두고 자리표시자만 채운 문서 본문. check가 거부해야 한다."""
    return _fill_template(name, title, False, replace)


def write(root: Path, rel: str, text: str) -> Path:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def make_three_kinds(root: Path) -> None:
    """종류가 다른 샘플 문서 3개를 template에서 만든다."""
    write(root, "design/주문_취소_설계.md", template_doc("design.md", "주문_취소_설계"))
    write(root, "decisions/핵심_결정.md", template_doc("decision.md", "핵심_결정", **{"status: draft ": "status: final "}))
    write(root, "tests/결제_테스트.md", template_doc("test-items.md", "결제_테스트"))


def set_age(path: Path, days: int, today: str = TODAY) -> None:
    day = datetime.date.fromisoformat(today) - datetime.timedelta(days=days)
    stamp = datetime.datetime.combine(day, datetime.time(12, 0)).timestamp()
    os.utime(path, (stamp, stamp), follow_symlinks=False)


def run_cli(*args: str, cwd: Path = None) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(SCRIPT), *args, "--today", TODAY],
                          capture_output=True, text=True, cwd=str(cwd) if cwd else None)


class TempDocsCase(unittest.TestCase):
    """테스트마다 새 임시 docs 폴더(self.docs)를 준다."""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.docs = Path(self._tmp.name) / "docs"
        self.docs.mkdir()

    def cli(self, command: str, *flags: str) -> subprocess.CompletedProcess:
        return run_cli(command, str(self.docs), *flags)

    def read(self, rel: str) -> str:
        return (self.docs / rel).read_text(encoding="utf-8")
