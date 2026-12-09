"""테스트 문서의 고정 표 `ID | 항목 | 결과 | 비고`를 읽고 결과 수를 센다."""
from __future__ import annotations

from typing import Dict, List, Tuple

from . import schema


def split_row(line: str) -> List[str]:
    text = line.strip()
    if text.startswith("|"):
        text = text[1:]
    if text.endswith("|") and not text.endswith("\\|"):
        text = text[:-1]
    cells, current, escaped = [], [], False
    for char in text:
        if escaped:
            current.append("|" if char == "|" else "\\" + char)
            escaped = False
        elif char == "\\":
            escaped = True
        elif char == "|":
            cells.append("".join(current).strip())
            current = []
        else:
            current.append(char)
    cells.append("".join(current).strip())
    return cells


def is_separator(line: str) -> bool:
    cells = split_row(line)
    return bool(cells) and "|" in line and all(
        cell and set(cell) <= set("-: ") and "-" in cell for cell in cells)


def _table_rows(lines: List[str], start: int) -> List[str]:
    rows = []
    for line in lines[start + 2:]:
        if "|" not in line or not line.strip():
            break
        rows.append(line)
    return rows


def find_test_table(body: str) -> Tuple[bool, List[List[str]]]:
    """헤더가 고정 표와 같은 첫 표를 찾는다. (찾았는지, 데이터 행 목록)"""
    lines = body.split("\n")
    for index in range(len(lines) - 1):
        if "|" in lines[index] and is_separator(lines[index + 1]):
            if tuple(split_row(lines[index])) == schema.TEST_HEADER:
                return True, [split_row(line) for line in _table_rows(lines, index)]
    return False, []


def analyze(body: str) -> Tuple[Dict[str, int], List[str]]:
    """결과별 개수와 오류 메시지를 낸다."""
    found, rows = find_test_table(body)
    header = " | ".join(schema.TEST_HEADER)
    if not found:
        return {}, [f"테스트 표가 없다. 헤더는 `{header}`로 고정이다"]
    counts = {result: 0 for result in schema.TEST_RESULTS}
    issues: List[str] = []
    for number, cells in enumerate(rows, start=1):
        if len(cells) != len(schema.TEST_HEADER):
            issues.append(f"테스트 표 {number}번째 행: 칸이 {len(schema.TEST_HEADER)}개여야 한다")
            continue
        result = cells[2]
        if result not in counts:
            issues.append(f"테스트 표 {number}번째 행({cells[0]}): 결과 `{result}`가 잘못됐다 "
                          f"(가능: {', '.join(schema.TEST_RESULTS)})")
        else:
            counts[result] += 1
    return counts, issues
