"""check: 메타데이터·3줄 요약·제목·파일 이름·테스트 표·설정을 검사한다. 파일은 바꾸지 않는다."""
from __future__ import annotations

from pathlib import Path
from typing import List

from . import config, loader


def run_check(root: Path) -> List[str]:
    """오류 메시지 목록. 비어 있으면 통과."""
    _, issues = loader.scan(root)
    messages = [f"{rel}: {message}" for rel, message in issues]
    _, config_issues = config.load(root)
    return messages + config_issues
