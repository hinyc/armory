"""생성·정리할 경로는 docs/ 안에서 심볼릭 링크를 거치지 않아야 한다."""
from pathlib import Path
from typing import List
from uuid import uuid4

from . import schema


def check_path(root: Path, path: Path) -> None:
    relative = path.relative_to(root)
    if ".." in relative.parts:
        raise OSError(f"상위 폴더를 가리키는 경로: {path}")
    current = root
    for part in (".", *relative.parts):
        current = current / part
        if current.is_symlink():
            raise OSError(f"심볼릭 링크를 사용할 수 없다: {current}")


def output_issues(root: Path) -> List[str]:
    try:
        for rel in ("index.html", "INDEX.md", schema.CONFIG_NAME, f"{schema.RAW_DIR}/.gitignore"):
            check_path(root, root / rel)
    except OSError as error:
        return [str(error)]
    return []


def write_output(root: Path, path: Path, text: str) -> None:
    """임시 파일로 교체해 기존 파일과 연결된 다른 하드 링크의 내용을 보존한다."""
    check_path(root, path)
    temp = path.with_name(f".doc-keeper-{uuid4().hex}.tmp")
    handle = temp.open("x", encoding="utf-8")
    try:
        with handle:
            handle.write(text)
        if path.exists():
            temp.chmod(path.stat().st_mode & 0o777)
        temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)
