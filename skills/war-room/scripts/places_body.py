"""프로젝트 PLACES.md에 복사돼 있던 옛 규칙 본문을 새 머리말로 바꾼다 (upgrade.py가 쓴다. 파일을 읽고 쓰지 않는다).

아는 옛 템플릿 줄만 지운다. 코드블록·주석·표는 덩어리째 보아 모르는 줄이 하나라도 있으면 덩어리를 남기고,
남는 줄의 절 제목과 상위 불릿도 함께 남긴다. `- ` 줄(장소 줄일 수 있음)은 지우지 않는다.
"""
import re

TITLES = ('# 장소 목록', '# 감독 장소 목록')


def split_units(lines):
    """[[줄 번호, ...]]: 코드블록, 여러 줄 주석, 이어진 표 줄은 한 덩어리, 나머지는 한 줄씩."""
    units, i = [], 0
    while i < len(lines):
        t, end = lines[i].strip(), i
        if t.startswith('```'):
            end = next((j for j in range(i + 1, len(lines)) if lines[j].strip().startswith('```')), len(lines) - 1)
        elif t.startswith('<!--') and '-->' not in t:
            end = next((j for j in range(i + 1, len(lines)) if '-->' in lines[j]), len(lines) - 1)
        elif t.startswith('|'):
            while end + 1 < len(lines) and lines[end + 1].strip().startswith('|'):
                end += 1
        units.append(list(range(i, end + 1)))
        i = end + 1
    return units


def is_row(line):
    """장소 줄(빈 절의 `- 없음` 포함)인가."""
    return line.startswith('- ') and (' · ' in line or line.strip() == '- 없음')


def boundary(lines, known):
    """(규칙 부분 끝, 데이터 시작). 덩어리 밖에서 첫 장소 줄보다 앞의 `---`, 없으면 처음 나오는 모르는 `## ` 절."""
    heads = [u[0] for u in split_units(lines) if len(u) == 1]
    first_row = next((i for i in heads if is_row(lines[i])), len(lines))
    dash = next((i for i in heads if i < first_row and lines[i].strip() == '---'), None)
    if dash is not None:
        return dash, dash + 1
    first = next((i for i in heads if lines[i].startswith('## ') and lines[i].strip() not in known), len(lines))
    return first, first


def level(line):
    match = re.match(r'(#{2,6}) ', line)
    return len(match.group(1)) if match else 0


def ancestors(lines, index):
    """남는 줄의 위쪽 절 제목과, 들여쓴 줄이면 상위 불릿."""
    out, depth, indent = [], 7, len(lines[index]) - len(lines[index].lstrip())
    depth = level(lines[index]) or depth
    for j in range(index - 1, -1, -1):
        line = lines[j]
        if level(line):
            if level(line) < depth:
                out.append(j)
                depth, indent = level(line), 0
        elif indent and line.lstrip().startswith(('*', '-')) and len(line) - len(line.lstrip()) < indent:
            out.append(j)
            indent = len(line) - len(line.lstrip())
    return out


def is_known(lines, unit, known):
    if len(unit) == 1 and lines[unit[0]].startswith('- '):
        return False
    return all(not lines[i].strip() or lines[i].strip() in known for i in unit)


def squeeze(lines):
    """앞뒤 빈 줄과 겹친 빈 줄을 뺀다."""
    out = []
    for line in lines:
        if line.strip() or (out and out[-1].strip()):
            out.append(line)
    return out[:-1] if out and not out[-1].strip() else out


def kept_rules(lines, known, header, title):
    """규칙 부분에서 남길 줄 번호와 지우는 옛 줄 수. 현재 머리말 줄은 새로 넣으므로 남기지도 세지도 않는다."""
    keep, removed = set(), 0
    for unit in split_units(lines):
        text = [lines[i].strip() for i in unit if lines[i].strip()]
        if not text or (len(unit) == 1 and (text[0] in header or text[0] in (title.strip(), *TITLES))):
            continue
        if is_known(lines, unit, known):
            removed += len(text)
        else:
            keep.update(unit)
    context = {j for i in keep for j in ancestors(lines, i)} - keep
    removed -= len(context)
    return sorted(keep | context), removed


def rewrite(text, template, known):
    """지울 옛 규칙 줄이 없으면 None. 있으면 {'text': 새 내용, 'count': 지우는 줄 수, 'custom': 남긴 규칙 줄}."""
    header = [l for l in template.split('\n') if l.startswith('>')]
    known = known | {l.strip() for l in header}
    lines = text.split('\n')
    end, start = boundary(lines, known)
    head = lines[:end]
    title = next((l for l in head if l.startswith('# ') and l.strip() not in TITLES[1:]), TITLES[0])
    keep, removed = kept_rules(head, known, {l.strip() for l in header}, title)
    if removed <= 0:
        return None
    gaps = {i + 1 for i in keep if i + 1 < len(head) and not head[i + 1].strip()}
    custom = squeeze([head[i] for i in sorted(set(keep) | gaps)])
    out = [title, ''] + header + ['']
    if custom:
        out += custom + ['', '---', '']
    rest = squeeze(lines[start:])
    return {'text': '\n'.join(out + rest) + '\n', 'count': removed, 'custom': [l for l in custom if l.strip()]}
