#!/usr/bin/env python3
"""doc-keeper 문서 도구. python3 표준 라이브러리만 쓴다.

  python3 docs.py build [DOCS_DIR]            MD -> 문서별 HTML, 허브 index.html, INDEX.md
  python3 docs.py check [DOCS_DIR]            메타데이터·3줄 요약·제목·파일 이름·테스트 표 검사
  python3 docs.py sweep [DOCS_DIR] [--apply]  정리 대상 목록. --apply일 때만 지우고 옮긴다

DOCS_DIR 기본값은 현재 폴더의 docs. 종료 코드: 0 정상, 1 검사 오류, 2 사용법·폴더 오류.
"""
from __future__ import annotations

import argparse
import datetime
import sys
from pathlib import Path
from typing import List, Optional

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from dockeeper import build as build_mod  # noqa: E402
from dockeeper import check as check_mod  # noqa: E402
from dockeeper import config, paths, sweep  # noqa: E402

DEFAULT_TEMPLATE_DIR = HERE.parent / "template"


def make_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="docs.py", description="doc-keeper 문서 도구")
    parser.add_argument("command", choices=("build", "check", "sweep"))
    parser.add_argument("docs_dir", nargs="?", default="docs", help="문서 폴더 (기본 docs)")
    parser.add_argument("--apply", action="store_true", help="sweep: 목록을 실제로 처리한다")
    parser.add_argument("--today", help="YYYY-MM-DD. 기준 날짜를 바꾼다(시험용)")
    parser.add_argument("--template-dir", default=str(DEFAULT_TEMPLATE_DIR), help="틀 폴더")
    return parser


def _today(value: Optional[str]) -> datetime.date:
    return datetime.date.fromisoformat(value) if value else datetime.date.today()


def run_check(root: Path) -> int:
    problems = check_mod.run_check(root)
    for problem in problems:
        print(f"오류: {problem}")
    print(f"검사 실패: {len(problems)}건" if problems else "검사 통과")
    return 1 if problems else 0


def run_build(root: Path, template_dir: Path, today: datetime.date) -> int:
    code, lines = build_mod.build(root, template_dir, today.isoformat())
    print("\n".join(lines))
    return code


def _print_plan(plan: sweep.Plan, retention: int) -> None:
    print(f"raw {retention}일 넘은 파일 {len(plan.raw_old)}개")
    for rel, age in plan.raw_old:
        print(f"  {rel} ({age}일 전)")
    print(f"archived 문서 -> archive/ {len(plan.moves)}개")
    for src, dest in plan.moves:
        print(f"  {src} -> {dest}")
    for src, dest in plan.conflicts:
        print(f"  건너뜀(대상이 이미 있다): {src} -> {dest}")


def run_sweep(root: Path, template_dir: Path, today: datetime.date, apply: bool) -> int:
    problems = paths.output_issues(root) if apply else []
    if problems:
        print(f"오류: {problems[0]}")
        return 1
    cfg, problems = config.load(root)
    if problems:
        print("\n".join(f"오류: {p}" for p in problems))
        return 1
    plan = sweep.plan_sweep(root, cfg["raw_retention_days"], today)
    _print_plan(plan, cfg["raw_retention_days"])
    print(sweep.due_message(cfg["last_sweep"], cfg["sweep_interval_days"], today))
    if not apply:
        print("목록만 보였다. 파일은 바꾸지 않았다. 처리하려면 --apply를 붙인다.")
        return 0
    print("\n".join(sweep.apply_plan(root, plan)))
    config.save(root, {**cfg, "last_sweep": today.isoformat()})
    print("정리 끝: last_sweep 갱신")
    problems = check_mod.run_check(root)
    if problems:
        print("\n".join(f"오류: {p}" for p in problems))
        print(f"경고: 검사 오류 {len(problems)}건이 남아 HTML을 다시 만들지 않았습니다. check로 확인하세요.")
        return 1
    return run_build(root, template_dir, today)


def main(argv: Optional[List[str]] = None) -> int:
    args = make_parser().parse_args(argv)
    try:
        today = _today(args.today)
    except ValueError:
        print(f"오류: --today는 YYYY-MM-DD여야 한다: {args.today}", file=sys.stderr)
        return 2
    root, template_dir = Path(args.docs_dir), Path(args.template_dir)
    if args.command != "build" and not root.is_dir():
        print(f"오류: 문서 폴더가 없다: {root}", file=sys.stderr)
        return 2
    try:
        if args.command == "check":
            return run_check(root)
        if args.command == "build":
            return run_build(root, template_dir, today)
        return run_sweep(root, template_dir, today, args.apply)
    except (OSError, FileNotFoundError) as error:
        print(f"오류: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
