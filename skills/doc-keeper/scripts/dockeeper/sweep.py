"""sweep: 기간 지난 raw와 archived 문서를 찾아 목록으로 보이고, apply일 때만 처리한다."""
from __future__ import annotations

import datetime
import os
import shutil
from dataclasses import dataclass
from pathlib import Path
from typing import List, Tuple

from . import loader, pages, paths, schema


@dataclass(frozen=True)
class Plan:
    raw_old: Tuple[Tuple[str, int], ...]      # (docs 기준 경로, 경과 일수)
    moves: Tuple[Tuple[str, str], ...]        # (원래 경로, archive 경로)
    conflicts: Tuple[Tuple[str, str], ...]    # (원래 경로, 이미 있는 대상 경로)

    @property
    def empty(self) -> bool:
        return not (self.raw_old or self.moves)


def _entries(raw: Path) -> List[Path]:
    """raw/ 안의 파일·심볼릭 링크(링크는 따라가지 않는다). raw/.gitignore는 뺀다."""
    found = []
    for base, dirs, files in os.walk(raw, followlinks=False):
        links = [d for d in dirs if os.path.islink(os.path.join(base, d))]
        dirs[:] = [d for d in dirs if d not in links]
        found += [Path(base, name) for name in files + links]
    return [p for p in found if p != raw / ".gitignore"]


def old_raw(root: Path, retention_days: int, today: datetime.date) -> List[Tuple[str, int]]:
    raw = root / schema.RAW_DIR
    paths.check_path(root, raw)
    if not raw.is_dir():
        return []
    result = []
    for path in _entries(raw):
        modified = datetime.date.fromtimestamp(path.lstat().st_mtime)
        age = (today - modified).days
        if age > retention_days:
            result.append((path.relative_to(root).as_posix(), age))
    return sorted(result)


def archive_moves(root: Path) -> Tuple[List[Tuple[str, str]], List[Tuple[str, str]]]:
    docs, _ = loader.scan(root)
    moves, conflicts, taken = [], [], set()
    for doc in sorted((d for d in docs if d.status == "archived"), key=lambda d: d.rel):
        dest = f"{schema.ARCHIVE_DIR}/{doc.updated[:7]}/{doc.rel.rsplit('/', 1)[-1]}"
        if (root / dest).exists() or dest in taken:
            conflicts.append((doc.rel, dest))
        else:
            moves.append((doc.rel, dest))
            taken.add(dest)
    return moves, conflicts


def plan_sweep(root: Path, retention_days: int, today: datetime.date) -> Plan:
    moves, conflicts = archive_moves(root)
    return Plan(tuple(old_raw(root, retention_days, today)), tuple(moves), tuple(conflicts))


def _prune_empty_dirs(raw: Path) -> None:
    for base, _, _ in os.walk(raw, topdown=False):
        path = Path(base)
        if path != raw and not any(path.iterdir()):
            path.rmdir()


def apply_plan(root: Path, plan: Plan) -> List[str]:
    # 계획을 세운 뒤 폴더가 링크로 바뀌었을 수도 있다. 삭제 전 전체 경로를 재검사한다.
    paths.check_path(root, root / schema.RAW_DIR)
    for src, dest in plan.moves:
        paths.check_path(root, root / src)
        paths.check_path(root, root / dest)
    for rel, _ in plan.raw_old:
        # raw 안의 링크 자체는 지워도 되지만 부모 링크를 따라가지는 않는다.
        paths.check_path(root, (root / rel).parent)
    done = []
    for rel, _ in plan.raw_old:
        target = root / rel
        if root / schema.RAW_DIR not in target.parents:
            continue  # raw/ 밖은 절대 지우지 않는다
        target.unlink()
        done.append(f"지움: {rel}")
    _prune_empty_dirs(root / schema.RAW_DIR)
    for src, dest in plan.moves:
        (root / dest).parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(root / src), str(root / dest))
        done.append(f"옮김: {src} -> {dest}")
        html_src = (root / src).with_suffix(".html")
        if pages.is_generated_doc(root, html_src):
            html_src.unlink()
            done.append(f"지움: {html_src.relative_to(root).as_posix()} (생성물)")
    return done


def due_message(last_sweep: str, interval_days: int, today: datetime.date) -> str:
    if not last_sweep:
        return "마지막 정리: 없음 -> 정리 제안이 필요하다"
    days = (today - datetime.date.fromisoformat(last_sweep)).days
    verdict = "정리 제안이 필요하다" if days > interval_days else "아직 정리할 때가 아니다"
    return f"마지막 정리: {last_sweep} ({days}일 전) -> {verdict}"
