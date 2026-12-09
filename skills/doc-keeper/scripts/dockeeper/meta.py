"""문서 맨 위 머리말(YAML 일부 문법)을 읽는다. 표준 라이브러리만 쓴다.

지원 문법: `키: 값`, 한 단계 중첩(`tldr:` 아래 두 칸 들여쓴 `키: 값`), 따옴표 문자열, 줄 끝 `# 주석`.
"""
from __future__ import annotations

import re
from typing import Dict, Tuple, Union

MetaValue = Union[str, Dict[str, str]]
_KEY_LINE = re.compile(r"^(\s*)([^\s:#][^:]*?):(?:\s+(.*))?$")


class MetaError(ValueError):
    """머리말을 읽을 수 없을 때."""


def split_front_matter(text: str) -> Tuple[list, str]:
    """(머리말 줄 목록, 본문)으로 나눈다. 머리말이 없으면 MetaError."""
    lines = text.replace("\r\n", "\n").lstrip("﻿").split("\n")
    if not lines or lines[0].strip() != "---":
        raise MetaError("맨 위에 `---`로 시작하는 메타데이터가 없다")
    for end in range(1, len(lines)):
        if lines[end].strip() == "---":
            return lines[1:end], "\n".join(lines[end + 1:]).strip("\n")
    raise MetaError("메타데이터를 닫는 `---` 줄이 없다")


def _scalar(raw: str, line_no: int) -> str:
    value = raw.strip()
    if value[:1] in ('"', "'"):
        quote = value[0]
        close = value.find(quote, 1)
        if close < 0:
            raise MetaError(f"머리말 {line_no}번째 줄: 따옴표가 닫히지 않았다")
        rest = value[close + 1:].strip()
        if rest and not rest.startswith("#"):
            raise MetaError(f"머리말 {line_no}번째 줄: 따옴표 뒤에 다른 글자가 있다")
        return value[1:close]
    return re.split(r"\s#", value, maxsplit=1)[0].strip() if "#" in value else value


def _entry(line: str, line_no: int) -> Tuple[int, str, str]:
    match = _KEY_LINE.match(line)
    if not match:
        raise MetaError(f"머리말 {line_no}번째 줄을 읽을 수 없다: {line.strip()}")
    indent, key, value = match.groups()
    return len(indent), key.strip(), _scalar(value or "", line_no)


def parse_meta_lines(lines: list) -> Dict[str, MetaValue]:
    """머리말 줄 목록을 사전으로 만든다. 중첩 값은 사전, 나머지는 문자열."""
    result: Dict[str, MetaValue] = {}
    current_group = None
    for number, line in enumerate(lines, start=2):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        indent, key, value = _entry(line, number)
        if indent == 0:
            if key in result:
                raise MetaError(f"머리말 {number}번째 줄: `{key}`가 두 번 나온다")
            if value == "" and key == "tldr":
                result[key] = {}
                current_group = key
            else:
                result[key] = value
                current_group = None
        elif current_group is None:
            raise MetaError(f"머리말 {number}번째 줄: 들여쓴 줄은 `tldr:` 아래에만 쓴다")
        else:
            group = result[current_group]
            if key in group:
                raise MetaError(f"머리말 {number}번째 줄: `{key}`가 두 번 나온다")
            group[key] = value
    return result


def parse_document(text: str) -> Tuple[Dict[str, MetaValue], str]:
    lines, body = split_front_matter(text)
    return parse_meta_lines(lines), body
