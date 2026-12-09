"""문서 종류·상태·표 값 같은 고정 규칙."""
from __future__ import annotations

# 문서 종류 -> 최상위 폴더. 승격해도 파일은 옮기지 않으므로 상태는 폴더에 쓰지 않는다
TYPE_FOLDERS = {
    "architecture": "architecture",
    "design": "design",
    "decision": "decisions",
    "meeting": "meetings",
    "test-items": "tests",
    "test-scenario": "tests",
    "memo": "memo",
}
TEST_TYPES = ("test-items", "test-scenario")
NO_HTML_TYPES = ("memo",)

STATUSES = ("raw", "draft", "reviewed", "final", "archived")
STATUS_LABELS = {
    "raw": "RAW",
    "draft": "AI-DRAFT",
    "reviewed": "REVIEWED",
    "final": "FINAL",
    "archived": "ARCHIVED",
}
STATUS_BADGE = {"raw": "wait", "draft": "warn", "reviewed": "info", "final": "ok", "archived": "wait"}

TLDR_KEYS = ("결론", "변경", "리스크")
# template/*.md의 tldr 안내 문구. 템플릿과 같아야 한다(test_docs_check가 맞춰 본다)
TLDR_PLACEHOLDERS = {
    "결론": "한 줄 결론",
    "변경": "이번에 바뀐 것 한 줄",
    "리스크": '사람이 확인할 것 한 줄. 없으면 "없음"',
}
# unconfirmed(AI가 바꾼 곳)를 사람이 확인해야 하는 상태
CONFIRM_STATUSES = ("reviewed", "final")
TEST_HEADER = ("ID", "항목", "결과", "비고")
TEST_RESULTS = ("통과", "실패", "보류", "미실행")
RESULT_BADGE = {"통과": "ok", "실패": "bad", "보류": "warn", "미실행": "wait"}

CONFIG_NAME = ".doc-keeper.json"
DEFAULT_CONFIG = {
    "raw_retention_days": 14,
    "sweep_interval_days": 7,
    "last_sweep": "",
    "artifact_url": "",
    "links": [],
}
RAW_DIR = "raw"
ARCHIVE_DIR = "archive"
GENERATED_ROOT_FILES = ("index.html", "INDEX.md")
