#!/usr/bin/env python3
"""war-room 상태 문서가 상한을 넘었는지 본다 (읽기 전용). 상한 표: references/state-docs.md `## 상한과 검사`.

사용: python3 check_docs.py <프로젝트 루트>
넘은 것마다 `<파일>:<줄> · <무엇이 얼마(상한 얼마)> · <할 일>` 한 줄, 없으면 `통과`.
장소 줄 상한은 위치 칸을 뺀 바이트다. 옛 형식 장소 줄이 있으면 끝에 `정보:` 한 줄로 수를 알린다.
종료 코드: 0 통과, 1 넘은 것 있음, 2 실행 오류. 없는 문서는 건너뛴다.
"""
import datetime
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # -I 로 돌려도 옆 모듈을 읽는다
import places_body

MAX_OUTPUT = 30
# (war-room 기준 경로, 파일 상한, 검사 종류, 한 줄·한 항목 상한)
DOCS = (
    ('STATUS.md', 8192, 'status', 400),
    ('DECISIONS.md', 8192, 'entry', 600),
    ('LESSONS.md', 4096, 'lesson', 200),
    ('PLACES.md', 12288, 'places', 200),
    ('COMMAND.md', 8192, 'line', 400),
    ('commander/DECISIONS.md', 8192, 'entry', 600),
    ('commander/LESSONS.md', 4096, 'lesson', 200),
)
COMMANDER_ALLOWED = ('commander.md', 'DECISIONS.md', 'LESSONS.md', 'TALLY.md', 'roles', 'archive')
NEXT_MAX = 10
CHECK_DAYS = 7
LESSON_DAYS = 30
DATE = re.compile(r'\d{4}-\d{2}-\d{2}')
# 인라인 코드 안의 `<!--`는 주석 시작이 아니다
COMMENT_OPEN = re.compile(r'(`[^`]*`)|<!--')
NONE_LINES = ('- 없음', '* 없음')
# 옛 형식 장소 줄 `이름 · 종류 · 위치 · 쓰는 때 · 확인한 날`의 종류 이름. 새 형식은 `이름 · 위치 · 용도 · 꼭 알 것`
PLACES_KINDS = ('파일', '폴더', '저장소', '이슈', 'PR', '지라', '지라티켓', '문서', '명령')
# 인라인 코드 안의 ` · `는 칸 구분이 아니다
CELL_BREAK = re.compile(r'(`[^`]*`)| · ')


def size(text):
    return len(text.encode('utf-8'))


def comment_start(line):
    return next((m.start() for m in COMMENT_OPEN.finditer(line) if not m.group(1)), None)


def strip_comments(line, inside):
    """(주석을 뺀 글, 줄 끝에서 주석 안인지)."""
    out = ''
    while True:
        if inside:
            end = line.find('-->')
            if end < 0:
                return out, True
            line, inside = line[end + 3:], False
        start = comment_start(line)
        if start is None:
            return out + line, False
        out, line, inside = out + line[:start], line[start + 4:], True


def visible_lines(text):
    """주석 밖의 줄: [(줄 번호, 줄, 코드블록 안인지)]. 줄 번호는 1부터."""
    out, fence, comment = [], False, False
    for number, raw in enumerate(text.split('\n'), 1):
        line = raw.rstrip()
        if not fence:
            line, comment = strip_comments(line, comment)
            line = line.rstrip()
        marker = line.lstrip().startswith('```')
        out.append((number, line, fence or marker))
        fence = fence != marker
    return out


def is_heading(line, fenced):
    return not fenced and re.match(r'#{1,6} ', line) is not None


def is_content(line, fenced):
    """항목 바이트에 넣는 줄: 빈 줄·머리말(`>`)·제목 줄이 아닌 것."""
    return bool(line.strip()) and not is_heading(line, fenced) and not line.startswith('>')


def over_lines(lines, limit, hint):
    return [(n, f'한 줄 {size(l)}바이트(상한 {limit})', hint)
            for n, l, fenced in lines if is_content(l, fenced) and size(l) > limit]


def age(line, today):
    match = DATE.search(line)
    if not match:
        return None
    try:
        return (today - datetime.date.fromisoformat(match.group())).days
    except ValueError:
        return None


def sections(lines):
    """[(`## ` 제목 글, [(줄 번호, 줄, 코드블록 안인지)])]. 첫 절 앞은 제목 ''."""
    out = [('', [])]
    for item in lines:
        if not item[2] and item[1].startswith('## '):
            out.append((item[1][3:].strip(), []))
        else:
            out[-1][1].append(item)
    return out


def bullets(lines):
    return [(n, l) for n, l, fenced in lines if not fenced and l.startswith('- ') and l not in NONE_LINES]


def check_status(lines, limit, today):
    found = over_lines(lines, limit, '끝난 일은 지우고 세부는 문서 경로·키만 남긴다')
    for title, body in sections(lines):
        rows = bullets(body)
        if title.startswith('다음 할 일') and len(rows) > NEXT_MAX:
            found.append((rows[NEXT_MAX][0], f'다음 할 일 {len(rows)}개(상한 {NEXT_MAX})',
                          '끝났거나 안 할 것은 지우고 이슈에 있는 것은 키만 남긴다'))
        if title.startswith('점검할 결정'):
            found += [(n, f'점검할 결정 {age(l, today)}일 지남(상한 {CHECK_DAYS})',
                       '지금 점검해 지우거나 `막힌 것`으로 옮긴다')
                      for n, l in rows if (age(l, today) or 0) > CHECK_DAYS]
    return found


def entries(lines):
    """[(시작 줄, 제목 또는 첫 줄, 본문 바이트)]. 날짜가 든 `## ` 절은 절 하나가 한 항목,
    그 밖에서는 맨 앞 `- ` 줄과 이어지는 들여쓴 줄이 한 항목."""
    out, current, dated = [], None, False
    for number, line, fenced in lines:
        if not fenced and re.match(r'#{1,2} ', line):
            dated = line.startswith('## ') and DATE.search(line) is not None
            current = [number, line, 0] if dated else None
            if dated:
                out.append(current)
            continue
        if not is_content(line, fenced):
            continue
        if not dated:
            if not fenced and line.startswith('- ') and line not in NONE_LINES:
                current = [number, line, 0]
                out.append(current)
            elif not line.startswith((' ', '\t')) and not fenced:
                current = None
        if current is not None:
            current[2] += size(line)
    return out


def check_entries(lines, limit, today, max_days=None):
    found = []
    for number, title, length in entries(lines):
        if length > limit:
            found.append((number, f'한 항목 {length}바이트(상한 {limit})', '지금 유효한 규칙만 짧게 남긴다'))
        days = age(title, today)
        if max_days is not None and days is not None and days > max_days:
            found.append((number, f'{days}일 지남(상한 {max_days})', '지운다 (이력은 git log)'))
    return found


def place_cells(line):
    cells, start = [], 0
    for m in CELL_BREAK.finditer(line):
        if not m.group(1):
            cells.append(line[start:m.start()])
            start = m.end()
    return cells + [line[start:]]


def is_old_place(line):
    cells = place_cells(line)
    return len(cells) == 5 and cells[1].strip() in PLACES_KINDS


def over_places(rows, limit):
    """위치 칸(새 형식 2번째, 옛 형식 3번째)을 뺀 바이트가 상한을 넘은 줄."""
    found = []
    for number, line in rows:
        cells = place_cells(line)
        at = 2 if is_old_place(line) else 1
        rest = size(line) - (size(cells[at]) if len(cells) > at else 0)
        if rest > limit:
            found.append((number, f'위치 칸 뺀 {rest}바이트(상한 {limit})', '용도와 꼭 알 것만 짧게 남긴다'))
    return found


def place_rows(lines):
    """PLACES.md의 장소 줄. 첫 장소 줄보다 앞의 `---`가 있으면 그 뒤(규칙 본문이 남은 옛 파일), 없으면 전부."""
    plain = [(i, l) for i, (_, l, fenced) in enumerate(lines) if not fenced]
    first = next((i for i, l in plain if places_body.is_row(l)), len(lines))
    start = next((i + 1 for i, l in plain if i < first and l == '---'), 0)
    return bullets(lines[start:])


def role_place_rows(lines):
    """롤 파일 `# 장소` 절의 장소 줄."""
    section, inside = [], False
    for item in lines:
        if not item[2] and item[1].startswith('# '):
            inside = item[1] == '# 장소'
        elif inside:
            section.append(item)
    return bullets(section)


def check_document(text, kind, limit, today):
    lines = visible_lines(text)
    if kind == 'status':
        return check_status(lines, limit, today)
    if kind == 'places':
        return over_places(place_rows(lines), limit)
    if kind == 'line':
        return over_lines(lines, limit, '통과·중단된 것은 지우고 세부는 경로만 남긴다')
    return check_entries(lines, limit, today, LESSON_DAYS if kind == 'lesson' else None)


def check_file(wr, spec, today):
    rel, file_limit, kind, limit = spec
    path = os.path.join(wr, *rel.split('/'))
    if not os.path.isfile(path):
        return []
    with open(path, 'rb') as f:
        data = f.read()
    found = []
    if len(data) > file_limit:
        hint = '끝난 내용을 지운다 (이전부터 쌓인 것은 state-docs.md "정리")'
        if kind == 'places':
            hint = '안 쓰는 줄을 지운다 (규칙 본문이 남았으면 war-room 업데이트)'
        found.append((1, f'파일 {len(data)}바이트(상한 {file_limit})', hint))
    found += check_document(data.decode('utf-8'), kind, limit, today)
    return [f'war-room/{rel}:{n} · {what} · {todo}' for n, what, todo in sorted(found, key=lambda x: x[0])]


def check_commander(wr):
    folder = os.path.join(wr, 'commander')
    if not os.path.isdir(folder):
        return []
    return [f'war-room/commander/{name}:1 · 정해진 파일이 아님 · 남길 내용은 정해진 문서·프로젝트 문서로 옮기고 지운다'
            for name in sorted(os.listdir(folder))
            if name not in COMMANDER_ALLOWED and not name.startswith('.')]


def read_lines(path):
    with open(path, 'rb') as f:
        return visible_lines(f.read().decode('utf-8'))


def role_files(wr):
    folder = os.path.join(wr, 'roles')
    if not os.path.isdir(folder):
        return []
    return [(f'roles/{name}', os.path.join(folder, name))
            for name in sorted(os.listdir(folder)) if name.endswith('.md')]


def check_roles(wr):
    """롤 `# 장소` 줄. 옛 형식 줄은 롤 파일에서 상한을 본 적이 없어 세기만 한다."""
    limit = next(spec[3] for spec in DOCS if spec[2] == 'places')
    found = []
    for rel, path in role_files(wr):
        rows = [(n, l) for n, l in role_place_rows(read_lines(path)) if not is_old_place(l)]
        found += [f'war-room/{rel}:{n} · {what} · {todo}' for n, what, todo in over_places(rows, limit)]
    return found


def old_place_count(root):
    wr = os.path.join(root, 'war-room')
    path = os.path.join(wr, 'PLACES.md')
    rows = place_rows(read_lines(path)) if os.path.isfile(path) else []
    for _, role in role_files(wr):
        rows += role_place_rows(read_lines(role))
    return sum(is_old_place(l) for _, l in rows)


def run(root, today):
    wr = os.path.join(root, 'war-room')
    if not os.path.isdir(wr):
        raise OSError(f'{wr} 폴더가 없음')
    found = [line for spec in DOCS for line in check_file(wr, spec, today)]
    return found + check_roles(wr) + check_commander(wr)


def report(found, old_places=0):
    notes = [f'정보: 옛 형식 장소 줄 {old_places}개 (그대로 유효, 고칠 때 새 형식으로)'] if old_places else []
    room = MAX_OUTPUT - len(notes)
    if len(found) <= room:
        return (found or ['통과']) + notes
    shown = room - 1
    return found[:shown] + [f'… 외 {len(found) - shown}건'] + notes


def main(argv):
    if len(argv) != 2:
        print('사용: python3 check_docs.py <프로젝트 루트>', file=sys.stderr)
        return 2
    try:
        found = run(argv[1], datetime.date.today())
        old_places = old_place_count(argv[1])
    except (OSError, UnicodeDecodeError) as error:
        print(f'실행 오류: {error}', file=sys.stderr)
        return 2
    print('\n'.join(report(found, old_places)))
    return 1 if found else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
