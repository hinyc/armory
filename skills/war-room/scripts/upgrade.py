#!/usr/bin/env python3
"""war-room 템플릿 업데이트를 프로젝트에 비교·반영한다 (references/upgrade.md).

사용:
  python3 upgrade.py check <프로젝트 war-room 폴더>
  python3 upgrade.py apply <프로젝트 war-room 폴더> [--drop 1,3]
  python3 upgrade.py places <프로젝트 war-room 폴더>

check는 아무것도 쓰지 않고 요약만 출력한다. apply는 반영하고 기계 검사 결과를 출력한다.
--drop은 check가 번호를 붙인 "옮길 사용자 문장" 중 버릴 번호다.
places는 버전과 상관없이 장소 목록만 옮긴다: war-room/PLACES.md가 없으면 만들고, 옛 commander/PLACES.md 줄을
합친 뒤 지우고, 감독 파일의 옛 경로 글자를 바꾼다 (감독 지정·이어받기 때. apply도 같은 일을 한다).
옛 파일에 형식 밖 줄(`* ` 불릿, 이어지는 줄, 절 밖 메모)이 있으면 옛 파일을 지우지 않고 그 줄을 보이고 ✗로 끝난다
(apply는 다른 반영은 그대로 한다).
war-room/PLACES.md의 옛 머리말(첫 `## ` 앞의 `>` 줄과 `<!-- -->` 주석)이 모두 옛 템플릿 문구면 새 템플릿의 규칙 부분으로
바꾸고, 사용자가 고친 줄이 섞여 있으면 바꾸지 않고 그 줄을 보인다. 데이터 줄은 그대로 두고 옛 `- 없음`만 `* 없음`으로 바꾼다.
옛 형식 데이터 줄(위치 칸에 `키=`가 없거나 종류가 새 종류 이름이 아닌 줄)은 고치지 않고 "새 형식으로 고칠 줄"로 보인다
(고치는 것은 매니저다. 종료 코드에 영향 없음).
프로젝트 templateVersion이 11 미만이고 사용자 롤 파일(manager·evaluator 밖)과 PLACES.md 데이터 줄이 있으면 check·apply가
"롤로 옮길지 볼 PLACES 줄 n개" 알림 한 줄만 보인다 (어느 줄을 어느 롤 `# 장소`로 옮길지는 스크립트가 판단하지 않는다.
매니저가 사용자 확인을 받고 옮긴다. references/upgrade.md 3절 4번).
war-room/DECISIONS.md·commander/DECISIONS.md의 3행(머리말)이 옛 템플릿 문구와 글자 그대로 같으면 새 템플릿 3행으로 그 줄만 바꾼다.
이미 새 문구면 그대로 두고, 다르면(사용자가 고침) 바꾸지 않고 "그대로 둠"으로 보이고, 파일이 없으면 건너뛴다. 결정 항목은 건드리지 않는다.
war-room/LESSONS.md의 3행(머리말)과 war-room/PLACES.md의 `* 지금 상태를 보는 문서다.` 줄도 같은 방식으로(옛 문구와 글자 그대로 같을 때만) 바꾼다.
config.json의 maxAttempts가 옛 기본값(4판 미만 3, 14판 미만 1)과 같으면 새 기본값으로 옮기고 반영 요약에 보인다 (다른 값은 사용자 값이다).
manager.md `# 프로젝트별 규칙` 절이 옛 템플릿 예시 그대로면 새 템플릿의 절로 바꾼다 (한 줄이라도 다르면 그대로 둔다).
war-room/archive/ 폴더는 14판부터 쓰지 않는다. 있으면 지우지 않고 지워도 된다는 안내만 낸다.
종료 코드: 0 정상, 1 반영할 것 없음(버전 같음, places는 옮길 것 없음), 2 프로젝트가 더 새 버전,
3 멈춤(미커밋 변경·형식 오류) 또는 검사 ✗(옛 장소 목록에 옮기지 못한 줄이 남음 등).
"""
import datetime
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMPLATE = os.path.join(SKILL, 'template')
HISTORY = os.path.join(SKILL, 'template-history')
MARK = '# 프로젝트별 규칙'
ROLES = ('manager', 'evaluator')
# 15판까지 manager.md `# 프로젝트별 규칙` 절에 들어 있던 예시 (빈 줄 제외, 마지막 줄은 판마다 다름).
# 절이 이 중 하나와 같으면 사용자가 채운 적이 없는 것이라 새 템플릿의 절로 바꾼다.
OLD_MANAGER_RULES = tuple(
    (MARK, '여기에 이 프로젝트에서 매니저가 지킬 규칙을 적는다. 예:', '- 모든 작업은 끝나기 전에 `pnpm test`를 돌린다', last)
    for last in ('- 커밋 메시지는 `feat:`·`fix:` 형식으로 쓴다', '- 커밋은 사용자가 요청할 때만 한다'))
# 감독 템플릿은 war-room-commander 스킬에 있다 (PLACES_REFS와 같은 SKILL 기준 해석). (프로젝트 war-room 기준 경로, 대조 목록 이름)
COMMANDER_TEMPLATE = os.path.join(os.path.dirname(SKILL), 'war-room-commander', 'template', 'commander')
COMMANDER_FILES = (
    (os.path.join('commander', 'commander.md'), 'commander'),
    (os.path.join('commander', 'roles', 'po.md'), 'po'),
    (os.path.join('commander', 'roles', 'pm.md'), 'pm'),
    (os.path.join('commander', 'roles', 'tpm.md'), 'tpm'),
)
# maxAttempts 기본값이 바뀐 판: (이 판 미만 프로젝트, 옛 기본값). 4판에서 3 → 1, 14판에서 1 → 2 (references/upgrade.md 4절).
# 옛 기본값과 같은 값만 새 기본값으로 옮긴다. 다른 값은 사용자가 정한 값이다.
ATTEMPTS_RESETS = ((4, 3), (14, 1))
# 14판부터 archive/ 폴더를 쓰지 않는다 (지우지 않고 안내만 한다)
ARCHIVE = 'archive'


def read(path):
    with open(path, encoding='utf-8') as f:
        return f.read()


def write(path, text):
    with open(path, 'w', encoding='utf-8') as f:
        f.write(text)


def read_raw(path):
    """줄 끝(\\r\\n)을 바꾸지 않고 읽는다. DECISIONS 머리말처럼 한 줄만 바꾸는 곳에서만 쓴다."""
    with open(path, encoding='utf-8', newline='') as f:
        return f.read()


def write_raw(path, text):
    with open(path, 'w', encoding='utf-8', newline='') as f:
        f.write(text)


def split_role(text):
    """(템플릿 몫, 프로젝트 몫). 프로젝트 몫은 MARK 줄부터 끝까지. MARK가 없으면 None."""
    lines = text.split('\n')
    for i, line in enumerate(lines):
        if line.strip() == MARK:
            return '\n'.join(lines[:i]), '\n'.join(lines[i:])
    return None


def example_only(role, proj):
    """manager.md의 프로젝트 몫이 옛 템플릿 예시 그대로인지."""
    return role == 'manager' and tuple(l.strip() for l in proj.split('\n') if l.strip()) in OLD_MANAGER_RULES


def counted(line):
    s = line.strip()
    return s if s and not s.startswith('#') and s != '---' else None


def frontmatter_model(text):
    m = re.match(r'^---\n(.*?)\n---', text, re.S)
    if not m:
        return None
    for line in m.group(1).split('\n'):
        if line.startswith('model:'):
            return line
    return None


def frontmatter_lines(text):
    m = re.match(r'^---\n(.*?)\n---', text, re.S)
    return [l.strip() for l in m.group(1).split('\n') if l.strip()] if m else []


def dropped_frontmatter(upper, tupper, history, keep_model):
    """새 템플릿으로 가면서 사라지는 프로젝트 frontmatter 줄의 키 목록.
    새 템플릿에 같은 줄이 있거나, 옛 템플릿 줄(history)이거나, 지키는 model 줄이면 세지 않는다."""
    current = set(frontmatter_lines(tupper))
    out = []
    for l in frontmatter_lines(upper):
        if l in current or l in history or (keep_model and l.startswith('model:')):
            continue
        out.append(l.split(':')[0].strip() if ':' in l else l)
    return out


def dropped_note(keys):
    return f", 머리말 줄 {len(keys)}개 버림({', '.join(keys)})" if keys else ''


def set_model(text, model_line):
    m = re.match(r'^---\n(.*?)\n---', text, re.S)
    if not m or model_line is None:
        return text
    body = m.group(1).split('\n')
    body = [l for l in body if not l.startswith('model:')]
    body.append(model_line)
    return '---\n' + '\n'.join(body) + '\n---' + text[m.end():]


def sections(text):
    """STATUS의 `## ` 절: [(제목 키, 제목 줄)]"""
    out = []
    for line in text.split('\n'):
        if line.startswith('## '):
            out.append((line[3:].split(' (')[0].strip(), line))
    return out


def header(text):
    """STATUS 첫 `## ` 절 앞의 `>` 설명 줄들."""
    head = text.split('\n## ', 1)[0]
    return [l for l in head.split('\n') if l.startswith('>')]


PLACES = 'PLACES.md'
OLD_PLACES = os.path.join('commander', 'PLACES.md')
# 장소 목록 경로를 가리키는 감독 파일 (옛 경로 글자를 새 경로로 바꾼다)
PLACES_REFS = ('COMMAND.md', os.path.join('commander', 'commander.md'),
               os.path.join('commander', 'roles', 'po.md'), os.path.join('commander', 'roles', 'pm.md'),
               os.path.join('commander', 'roles', 'tpm.md'))
# 예전 판 감독 템플릿 commander/PLACES.md에만 있던 고정 문구 (현재 템플릿 PLACES.md와 다른 줄)
OLD_PLACES_TEMPLATE = (
    '# 감독 장소 목록',
    '> 이 프로젝트에서 반복해 쓰는 위치(파일·폴더 경로, 깃 저장소·이슈, 지라 사이트·프로젝트 키·보드, 문서 URL, '
    '자주 쓰는 명령)의 원본이다. 감독이 "그 파일 옮겨", "그 깃 이슈 가져와", "지라 업데이트해"처럼 위치가 빠진 요청을 받으면, '
    'po가 요청 속 표현으로 이 파일을 grep해 걸린 줄만 읽고 실제 위치로 바꾼다. 감독은 이 파일을 읽지 않고, 찾은 실제 위치를 '
    '`[감독 지시]`·위임 프롬프트에 넣는다. 작업 세션과 작업을 맡은 하위 에이전트는 이 파일을 읽지 않는다 '
    '(읽는 것은 감독 롤 po·pm·tpm뿐이고 범위는 `war-room-commander` 스킬 6절).',
    '> - 쓰기: 감독 롤 pm(`commander/roles/pm.md`)만 쓴다. 사용자가 확인한 위치만 적는다. 추측한 값은 적지 않는다.',
    '> - 못 찾거나 여러 줄이 걸리면 감독이 사용자에게 묻고, 답을 받으면 pm이 적는다.',
    '> - 낡은 위치(경로 없음·접근 실패)는 tpm이나 작업 보고로 알게 되면 감독이 사용자에게 확인하고, '
    '확인받은 뒤 pm이 고친다. 고친 줄은 `확인한 날`을 바꾼다.',
)


# 옛 판(`> ` 블록쿼트 머리말) war-room/PLACES.md 템플릿의 첫 문장과 형식 예시 주석. 줄 규칙 문구(`> - ...`)는
# template-history/places.txt가 담는다 (build.py가 git 이력에서 모은다).
OLD_PLACES_HEAD = (
    '>',
    '> 이 프로젝트에서 반복해 쓰는 위치(파일·폴더 경로, 깃 저장소·이슈, 지라 사이트·프로젝트 키·보드, 문서 URL, '
    '자주 쓰는 명령)의 원본이다. "그 파일 옮겨", "그 깃 이슈 가져와", "지라 업데이트해"처럼 위치가 빠진 요청을 받으면 '
    '요청 속 표현으로 이 파일을 grep해 걸린 줄만 읽고, 찾은 실제 위치를 위임 프롬프트·`[감독 지시]`에 넣는다. '
    '작업 세션은 매니저가 찾고, 롤 에이전트도 일에 필요하면 grep해 읽는다. 감독 세션은 po가 찾는다 '
    '(감독 세션 자신은 읽지 않는다).',
    '<!-- 형식 예시 (가짜 값. 실제 줄은 아래 절에 적는다)',
    '- 주문 API 명세(API 문서, 명세서) · 파일 · docs/api/order.md · 주문 API를 바꿀 때 기준 문서 · 2026-01-05',
    '- 쇼핑몰 지라(지라, 티켓) · 지라 · example.atlassian.net, 프로젝트 키 SHOP, 보드 "SHOP 스프린트" · '
    '작업 상태를 옮길 때 · 2026-01-05',
    '-->',
)
PLACES_TITLES = ('# 장소 목록', '# 감독 장소 목록')
# 새 형식 줄의 종류 이름 (PLACES.md `## 줄 형식`·`## 종류별 위치 규격`)
PLACES_KINDS = ('파일', '폴더', '저장소', '이슈', 'PR', '지라', '지라티켓', '문서', '명령')
PLACES_NONE = ('- 없음', '* 없음')
# 롤 파일 `# 장소` 절이 생긴 템플릿 판. 이보다 낮은 프로젝트만 "롤로 옮길지 볼 줄" 알림을 받는다
PLACES_ROLE_SINCE = 11


def place_plain(lines):
    """코드블록(```)과 `<!-- -->` 주석 밖의 줄: [(줄 번호, 줄)]."""
    out, fence, comment = [], False, False
    for i, line in enumerate(lines):
        t = line.strip()
        if comment:
            comment = '-->' not in t
            continue
        if t.startswith('```'):
            fence = not fence
            continue
        if fence:
            continue
        if t.startswith('<!--'):
            comment = '-->' not in t
            continue
        out.append((i, line))
    return out


def place_scan(text):
    """데이터 영역의 줄: [(줄 번호, 절 제목, 줄)]. 코드블록·주석 밖만 센다.
    데이터 영역은 첫 `---` 줄 뒤(새 형식), `---`가 없으면 파일 처음부터(옛 형식). 절 제목은 `## `만 센다 (`### `는 아님)."""
    plain = place_plain(text.split('\n'))
    start = next((n + 1 for n, (_, l) in enumerate(plain) if l.rstrip() == '---'), 0)
    out, sec = [], None
    for i, line in plain[start:]:
        if line.startswith('## '):
            sec = line[3:].strip()
        out.append((i, sec, line))
    return out


def places_old_head():
    """옛 머리말 문구: 첫 문장·형식 예시 주석 상수 + 감독 옛 템플릿 + template-history/places.txt (앞뒤 공백 뺌)."""
    hist_path = os.path.join(HISTORY, 'places.txt')
    history = {l.strip() for l in read(hist_path).split('\n')} if os.path.exists(hist_path) else set()
    return {l.strip() for l in OLD_PLACES_HEAD + OLD_PLACES_TEMPLATE} | history - {''}


def places_rules():
    """새 템플릿의 규칙 부분: `# 장소 목록` 제목 다음부터 첫 `---` 줄까지 (앞의 빈 줄 뺌)."""
    lines = read(os.path.join(TEMPLATE, PLACES)).split('\n')
    body = lines[1:lines.index('---') + 1]
    while body and not body[0].strip():
        body = body[1:]
    return body


def places_head_swaps(text):
    """프로젝트 PLACES.md 옛 머리말 점검. 옛 머리말 = 첫 `## ` 절 앞의 `>` 줄과 `<!-- -->` 주석 블록 줄 전부.
    새 형식(첫 절이 `## 운영 규칙`)이거나 옛 머리말 줄이 없으면 None.
    아니면 {'swap': 전부 옛 템플릿 문구라 바꿀 수 있음, 'count': 옛 머리말 줄 수, 'custom': 옛 문구가 아닌 줄}.
    옛 문구가 아닌 줄(사용자가 고친 줄·머리말 밖 메모)이 하나라도 있으면 swap이 False다."""
    lines = text.split('\n')
    first = next((i for i, l in enumerate(lines) if l.startswith('## ')), len(lines))
    if first < len(lines) and lines[first][3:].strip() == '운영 규칙':
        return None
    old, head, comment = places_old_head(), [], False
    for l in lines[:first]:
        t = l.strip()
        if comment or t.startswith('<!--') or t.startswith('>'):
            head.append(t)
            comment = (comment or t.startswith('<!--')) and '-->' not in t
        elif t and not t.startswith('# '):
            head.append(t)
    if not head:
        return None
    custom = [t for t in head if t not in old]
    return {'swap': not custom, 'count': len(head), 'custom': custom}


def places_head_apply(text):
    """옛 머리말(첫 `## ` 앞의 제목 밖 줄 전부)을 새 템플릿 규칙 부분으로 바꾼다. 데이터 절은 그대로."""
    lines = text.split('\n')
    first = next((i for i, l in enumerate(lines) if l.startswith('## ')), len(lines))
    title = next((l for l in lines[:first] if l.startswith('# ') and l.strip() not in PLACES_TITLES[1:]), PLACES_TITLES[0])
    return '\n'.join([title, ''] + places_rules() + [''] + lines[first:])


def place_template_lines():
    """템플릿 고정 문구: 현재 템플릿 PLACES.md, 예전 판 템플릿(옛 머리말·감독 옛 템플릿)의 줄 (앞뒤 공백 뺌)."""
    lines = {l.strip() for l in read(os.path.join(TEMPLATE, PLACES)).split('\n')}
    return lines | places_old_head() | set(PLACES_NONE) | set(OLD_PLACES_STATE_LINES)


def place_stray(text):
    """옮길 수 없는 의미 있는 줄: 데이터 줄·빈 줄·주석·`## ` 절 제목·템플릿 고정 문구가 아닌 줄.
    `* ` 불릿, 데이터 줄 아래 이어지는 줄, 절 밖 메모가 여기 걸린다. 걸리면 옛 파일을 지우지 않는다."""
    rows = {l for _, l in place_rows(text)}
    fixed = place_template_lines()
    text = re.sub(r'<!--.*?-->', '', text, flags=re.S)
    return [l.rstrip() for l in text.split('\n')
            if l.strip() and not l.startswith('## ') and l.rstrip() not in rows and l.strip() not in fixed]


def place_rows(text):
    """장소 목록의 데이터 줄: [(절 제목, 줄)]. 데이터 영역(`place_scan`)의 `- ` 줄. `- 없음`은 뺀다.
    코드블록 안의 형식 줄, 주석, 규칙 부분의 `* ` 설명은 세지 않는다."""
    return [(sec, line.rstrip()) for _, sec, line in place_scan(text)
            if sec and line.startswith('- ') and line.strip() not in PLACES_NONE]


def place_none_old(text):
    """데이터 절의 옛 `- 없음` 줄 번호 (새 형식은 `* 없음`)."""
    return [i for i, sec, line in place_scan(text) if sec and line.strip() == '- 없음']


def place_row_old(line):
    """옛 형식 데이터 줄인가: 칸이 5개 아니거나, 종류가 새 종류 이름이 아니거나, 위치 칸에 `키=` 쌍이 없다."""
    parts = [p.strip() for p in line[2:].split(' · ')]
    if len(parts) < 5 or parts[1] not in PLACES_KINDS:
        return True
    return not re.search(r'(?:^|, )[A-Za-z가-힣]+=', parts[2])


def place_key(line):
    return line[2:].split(' · ')[0].strip()


def place_date(line):
    last = line.split(' · ')[-1].strip()
    if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', last):
        return None
    try:
        return datetime.date.fromisoformat(last)
    except ValueError:
        return None


def places_role_hint(wr, pv):
    """(롤로 옮길지 볼 PLACES 데이터 줄 수, 사용자 롤 파일 수) 또는 None. 세기만 한다 (판단·이동은 매니저)."""
    path = os.path.join(wr, PLACES)
    roles_dir = os.path.join(wr, 'roles')
    if pv >= PLACES_ROLE_SINCE or not os.path.exists(path) or not os.path.isdir(roles_dir):
        return None
    users = [f for f in os.listdir(roles_dir)
             if f.endswith('.md') and os.path.splitext(f)[0] not in ROLES]
    rows = place_rows(read(path))
    return (len(rows), len(users)) if rows and users else None


def places_plan(wr):
    """장소 목록 이전 계획. 파일을 쓰지 않는다.
    head: 옛 머리말 점검 결과(places_head_swaps) 또는 None, none: 데이터 절의 옛 `- 없음` 줄 수,
    legacy: 옛 형식 데이터 줄 (고친 뒤 파일 기준. 자동 변환하지 않고 알린다)."""
    new, old = os.path.join(wr, PLACES), os.path.join(wr, OLD_PLACES)
    q = {'create': not os.path.exists(new), 'merge': os.path.exists(old), 'add': [], 'replace': [], 'keep': [],
         'dup': [], 'refs': [], 'stray': [], 'head': None, 'none': 0, 'legacy': []}
    base = read(new) if os.path.exists(new) else read(os.path.join(TEMPLATE, PLACES))
    if os.path.exists(new):
        q['head'] = places_head_swaps(base)
        q['none'] = len(place_none_old(base))
    final = {place_key(l): l for _, l in place_rows(base)}
    order = [l for _, l in place_rows(base)]
    if q['merge']:
        have = dict(final)
        q['stray'] = place_stray(read(old))
        for sec, line in place_rows(read(old)):
            cur = have.get(place_key(line))
            if cur is None:
                q['add'].append((sec, line))
            elif cur != line:
                # 같은 부르는 말(한 대상은 한 줄): 확인한 날이 더 늦은 줄을 남긴다. 같거나 모르면 war-room/PLACES.md 줄을 남긴다
                incoming, current = place_date(line), place_date(cur)
                if incoming is None or current is None or incoming <= current:
                    q['keep'].append((cur, line))
                    continue
                if any(c == cur for _, c in q['add']):
                    # 옛 파일 안에서 같은 부르는 말이 두 번 나옴: 먼저 옮기려던 줄을 늦은 줄로 바꾼다
                    q['add'] = [(sc, line if c == cur else c) for sc, c in q['add']]
                    q['dup'].append(cur)
                elif any(n == cur for _, n in q['replace']):
                    q['replace'] = [(c, line if n == cur else n) for c, n in q['replace']]
                    q['dup'].append(cur)
                else:
                    q['replace'].append((cur, line))
            else:
                continue
            have[place_key(line)] = line
        order = [l for _, l in place_rows(base)]
        order = [dict(q['replace']).get(l, l) for l in order] + [l for _, l in q['add']]
    q['legacy'] = [l for l in order if place_row_old(l)]
    for rel in PLACES_REFS:
        path = os.path.join(wr, rel)
        if os.path.exists(path) and 'commander/PLACES.md' in read(path):
            q['refs'].append(rel)
    return q


def places_work(q):
    """스크립트가 고칠 것이 있는가 (알리기만 하는 머리말 사용자 줄·옛 형식 줄은 세지 않는다)."""
    return bool(q['create'] or q['merge'] or q['refs'] or q['none'] or (q['head'] and q['head']['swap']))


def places_report(q):
    if not places_work(q):
        print('PLACES.md: 그대로')
    else:
        parts = ['새로 만듦'] if q['create'] else []
        if q['head'] and q['head']['swap']:
            parts.append(f"옛 머리말 {q['head']['count']}줄을 새 규칙 부분으로 바꿈")
        if q['none']:
            parts.append(f"데이터 절 `- 없음` {q['none']}줄을 `* 없음`으로")
        if q['merge']:
            parts.append(f"commander/PLACES.md에서 줄 {len(q['add'])}개 옮김, 같은 부르는 말 {len(q['replace'])}개 새 줄로 바꿈"
                         f", {len(q['keep'])}개는 PLACES.md 줄 유지, 옛 파일 안 같은 부르는 말 {len(q['dup'])}개는 늦은 줄만 옮김, "
                         + (f"옮기지 못한 줄 {len(q['stray'])}개라 commander/PLACES.md 남김" if q['stray']
                            else 'commander/PLACES.md 지움'))
        if q['refs']:
            parts.append('감독 파일의 옛 경로 글자 바꿈: ' + ', '.join(q['refs']))
        print('PLACES.md: ' + '; '.join(parts))
    for cur, line in q['replace']:
        print(f'  바꿈: {cur}  →  {line}')
    for cur, line in q['keep']:
        print(f'  버림 (확인한 날이 같거나 이르다): {line}  (남긴 줄: {cur})')
    for line in q['dup']:
        print(f'  버림 (옛 파일 안에서 같은 부르는 말의 더 늦은 줄이 있다): {line}')
    for line in q['stray']:
        print(f'  옮기지 못함 (형식 밖 줄. 손으로 war-room/PLACES.md에 옮긴 뒤 commander/PLACES.md를 지운다): {line}')
    if q['head'] and q['head']['custom']:
        print(f"  머리말을 바꾸지 않음 (옛 템플릿 문구가 아닌 줄 {len(q['head']['custom'])}개. 사용자가 고친 줄이면 "
              '새 규칙 부분으로 직접 바꾼다):')
        for line in q['head']['custom']:
            print(f'    {line}')
    if q['legacy']:
        print(f"  새 형식으로 고칠 줄 {len(q['legacy'])}개 (자동 변환하지 않는다. 매니저가 사용자 확인값으로 "
              '`PLACES.md` 줄 형식대로 고치고 모르는 필수 키는 `미확인`으로 적는다):')
        for line in q['legacy']:
            print(f'    {line}')


def places_apply(wr, q):
    """장소 목록을 war-room/PLACES.md로 만들고 옛 commander/PLACES.md를 합친다. (이름, 통과) 검사를 돌려준다."""
    new, old = os.path.join(wr, PLACES), os.path.join(wr, OLD_PLACES)
    if q['create']:
        shutil.copyfile(os.path.join(TEMPLATE, PLACES), new)
    checks = []
    if q['head'] and q['head']['swap']:
        write(new, places_head_apply(read(new)))
        left = places_head_swaps(read(new))
        checks.append(('PLACES.md 옛 머리말이 새 규칙 부분으로 바뀜 (데이터 절은 그대로)', not left))
    if q['none']:
        lines = read(new).split('\n')
        for i in place_none_old(read(new)):
            lines[i] = '* 없음'
        write(new, '\n'.join(lines))
        checks.append(('PLACES.md 데이터 절의 `- 없음`이 `* 없음`으로 바뀜', not place_none_old(read(new))))
    if q['merge']:
        text = read(new)
        swap = dict(q['replace'])
        text = '\n'.join(swap.pop(l.rstrip(), l) for l in text.split('\n'))
        for sec, line in q['add']:
            lines = text.split('\n')
            head = next((i for i, l in enumerate(lines) if l.startswith('## ') and l[3:].strip() == sec), None)
            if head is None:
                text = text.rstrip('\n') + f'\n\n## {sec}\n\n{line}\n'
                continue
            end = next((i for i in range(head + 1, len(lines)) if lines[i].startswith('## ')), len(lines))
            rows = [i for i in range(head + 1, end) if lines[i].startswith('- ') and lines[i].strip() not in PLACES_NONE]
            holder = [i for i in range(head + 1, end) if lines[i].strip() in PLACES_NONE]
            if not rows and holder:
                lines[holder[0]] = line
            elif rows:
                lines.insert(rows[-1] + 1, line)
            else:
                lines.insert(head + 1, '\n' + line)
            text = '\n'.join(lines)
        write(new, text)
        merged = {l for _, l in place_rows(read(new))}
        dropped = {n for _, n in q['keep']} | set(q['dup'])
        lost = [l for _, l in place_rows(read(old)) if l not in merged and l not in dropped]
        checks.append(('commander/PLACES.md 줄이 PLACES.md에 다 있음 (버린 줄 제외)', not lost))
        stray = place_stray(read(old))
        if stray:
            checks.append((f'commander/PLACES.md에 옮기지 못한 줄 없음 ({len(stray)}개 있어 옛 파일을 남김. '
                           '위 "옮기지 못함" 줄을 손으로 옮긴 뒤 옛 파일을 지운다)', False))
        if not lost and not stray:
            os.remove(old)
    for rel in q['refs']:
        path = os.path.join(wr, rel)
        write(path, read(path).replace('war-room/commander/PLACES.md', 'war-room/PLACES.md')
              .replace('commander/PLACES.md', 'war-room/PLACES.md'))
    return checks


DECISIONS = 'DECISIONS.md'
LESSONS = 'LESSONS.md'
DECISIONS_HEAD_LINE = 2  # 3행 (0부터 센다)
# DECISIONS.md·LESSONS.md 3행(머리말) 옛 템플릿 문구 (템플릿 13판까지). 새 문구는 실행 때 현재 템플릿에서 읽는다.
# 옛 문구는 판마다 하나씩 모은다 (8판 이하, 9판, 10·11판, 12판, 13판). 머리말 문구를 바꾸면 바꾸기 전 3행을 이 목록에 더한다.
# (프로젝트 war-room 기준 경로, 옛 3행들, 새 템플릿 파일)
DECISIONS_HEADS = (
    (DECISIONS,
     (
         '> 되돌리기 어렵거나 나중에 "왜 이렇게 했지?"가 나올 결정만 적는다. 새 항목은 위에 추가한다. '
         '지난 항목은 고치지 않고, 바뀌면 새 항목으로 뒤집는다.',
         '> 되돌리기 어렵거나 나중에 "왜 이렇게 했지?"가 나올 결정만 적는다. '
         '지금 유효한 결정만 둔다. '
         '새 항목은 위에 추가하고, 쓰기 전에 같은 주제 항목을 검색한다. '
         '전부 뒤집힌 항목은 지우고, 일부만 바뀌면 지금 유효한 규칙 전체를 새 항목으로 써서 옛 항목을 지우고, 같은 주제로 이어진 항목은 하나로 합친다. '
         '새 항목 이유에 대체한 항목을 `YYYY-MM-DD · 제목` 한 줄로 적고, 옛 내용은 `git log -p`로 찾는다. '
         '지운 항목을 가리키는 문장은 고친다. '
         '`점검할 결정`에 걸린 항목은 점검이 끝날 때까지 지우지 않는다.',
         '> 되돌리기 어렵거나 나중에 "왜 이렇게 했지?"가 나올 결정만 적는다. '
         '지금 유효한 결정만 둔다. '
         '새 항목은 위에 추가한다. '
         '쓰기 전에 같은 주제 항목을 제목으로 1차 비교하고, 걸린 후보만 haiku 에이전트로 내용을 비교한다 (war-room 스킬 `references/state-docs.md` 6절). '
         '전부 뒤집힌 항목은 지우고, 일부만 바뀌면 지금 유효한 규칙 전체를 새 항목으로 써서 옛 항목을 지우고, 같은 주제로 이어진 항목은 하나로 합친다. '
         '새 항목 이유에 대체한 항목을 `YYYY-MM-DD · 제목` 한 줄로 적고, 옛 내용은 `git log -p`로 찾는다. '
         '지운 항목을 가리키는 문장은 고친다. '
         '`점검할 결정`에 걸린 항목은 점검이 끝날 때까지 지우지 않는다.',
         # 12판
         '> 되돌리기 어렵거나 나중에 "왜 이렇게 했지?"가 나올 결정만 적는다. 지금 유효한 결정만 둔다. 새 항목은 위에 추가한다. 쓰기 전에 같은 주제 항목을 제목으로 1차 비교하고, 걸린 후보만 haiku 에이전트로 내용을 비교한다 (war-room 스킬 `references/state-docs.md` 6절). 전부 뒤집힌 항목은 지우고, 일부만 바뀌면 지금 유효한 규칙 전체를 새 항목으로 써서 옛 항목을 지우고, 조건이 달라 둘 다 맞는 항목은 `- 상황: <조건> → <결정>` 줄로 나눠 한 항목에 적고, 같은 주제로 이어진 항목은 하나로 합친다. 남은 항목에 과거 결정·대체 이력을 쓰지 않고, 옛 내용은 `git log -p`로 찾는다. 지운 항목을 가리키는 문장은 고친다. `점검할 결정`에 걸린 항목은 점검이 끝날 때까지 지우지 않는다.',
         # 13판
         '> 되돌리기 어렵거나 나중에 "왜 이렇게 했지?"가 나올 결정만 적는다. 지금 상태를 보는 문서다. 이 프로젝트에 실제로 관련 있거나 영향을 주는 내용만 적고, 같은 내용은 최신 것만 남긴다. 이력은 git log와 archive에서 본다 (war-room 스킬 references/state-docs.md 0절). 새 항목은 위에 추가한다. 쓰기 전에 같은 주제 항목을 제목으로 1차 비교하고, 걸린 후보만 haiku 에이전트로 내용을 비교한다 (war-room 스킬 `references/state-docs.md` 6절). 전부 뒤집힌 항목은 지우고, 일부만 바뀌면 지금 유효한 규칙 전체를 새 항목으로 써서 옛 항목을 지우고, 조건이 달라 둘 다 맞는 항목은 `- 상황: <조건> → <결정>` 줄로 나눠 한 항목에 적고, 같은 주제로 이어진 항목은 하나로 합친다. 남은 항목에 과거 결정·대체 이력을 쓰지 않고, 옛 내용은 `git log -p`로 찾는다. 지운 항목을 가리키는 문장은 고친다. `점검할 결정`에 걸린 항목은 점검이 끝날 때까지 지우지 않는다.',
     ),
     os.path.join(TEMPLATE, DECISIONS)),
    (LESSONS,
     (
         '> 작업하다 막힌 것, 다음에 같은 실수를 안 하려면 알아야 할 것. 롤 문서에 반영했거나 더 쓸모없으면 지우고 archive/로 옮긴다.',
         '> 작업하다 막힌 것, 다음에 같은 실수를 안 하려면 알아야 할 것. 롤 문서에 반영했거나 더는 맞지 않으면 archive/로 옮긴다. 계속 알아야 할 이유가 남은 항목은 반영한 뒤에도 둔다.',
         '> 지금 상태를 보는 문서다. 이 프로젝트에 실제로 관련 있거나 영향을 주는 내용만 적고, 같은 내용은 최신 것만 남긴다. 이력은 git log와 archive에서 본다 (war-room 스킬 references/state-docs.md 0절). 작업하다 막힌 것, 다음에 같은 실수를 안 하려면 알아야 할 것을 적는다. 롤 문서에 반영했거나 더는 맞지 않으면 archive/로 옮긴다. 계속 알아야 할 이유가 남은 항목은 반영한 뒤에도 둔다.',
     ),
     os.path.join(TEMPLATE, LESSONS)),
    (os.path.join('commander', DECISIONS),
     (
         '> 감독 쪽 결정(사용자 결정, 위임받은 권한, 감독이 정한 되돌릴 수 있는 결정과 결정 ID)의 원본이다. '
         '감독 롤 pm(`commander/roles/pm.md`)만 쓴다. 새 항목은 위에 추가한다. '
         '지난 항목은 고치지 않고, 바뀌면 "YYYY-MM-DD 결정을 뒤집음"이라고 새 항목을 쓴다. '
         '점검이 남은 결정은 `war-room/COMMAND.md` `## 점검할 결정`에는 `결정 ID · 제목 · 대상 지시 ID` 한 줄만 건다 (원문은 이 파일). '
         '작업 세션 매니저의 `war-room/DECISIONS.md`와 다른 파일이다. 크기 정리는 `war-room-commander` 스킬 6절.',
         '> 감독 쪽 결정(사용자 결정, 위임받은 권한, 감독이 정한 되돌릴 수 있는 결정과 결정 ID)의 원본이다. '
         '감독 롤 pm(`commander/roles/pm.md`)만 쓴다. '
         '지금 유효한 결정만 둔다. '
         '새 항목은 위에 추가하고, 쓰기 전에 같은 주제 항목을 검색한다. '
         '전부 뒤집힌 항목은 지우고, 일부만 바뀌면 지금 유효한 규칙 전체를 새 항목으로 써서 옛 항목을 지우고, 같은 주제로 이어진 항목은 하나로 합친다. '
         '새 항목 이유에 대체한 항목을 `YYYY-MM-DD · 결정 ID · 제목` 한 줄로 적고, 옛 내용은 `git log -p`로 찾는다. '
         '지운 항목을 가리키는 문장은 고친다. '
         '점검이 남은 결정(결정 ID가 `war-room/COMMAND.md` `## 점검할 결정`에 걸린 항목)은 점검이 끝날 때까지 지우지 않는다. '
         '보드 `## 점검할 결정`에는 `결정 ID · 제목 · 대상 지시 ID` 한 줄만 건다 (원문은 이 파일). '
         '작업 세션 매니저의 `war-room/DECISIONS.md`와 다른 파일이다. '
         '크기 정리는 `war-room-commander` 스킬 6절.',
         '> 감독 쪽 결정(사용자 결정, 위임받은 권한, 감독이 정한 되돌릴 수 있는 결정과 결정 ID)의 원본이다. '
         '감독 롤 pm(`commander/roles/pm.md`)만 쓴다. '
         '지금 유효한 결정만 둔다. '
         '새 항목은 위에 추가한다. '
         '쓰기 전에 같은 주제 항목을 제목으로 1차 비교하고, 걸린 후보는 감독이 haiku 에이전트로 내용을 비교해 판정한다 (war-room 스킬 `references/state-docs.md` 6절). '
         '전부 뒤집힌 항목은 지우고, 일부만 바뀌면 지금 유효한 규칙 전체를 새 항목으로 써서 옛 항목을 지우고, 같은 주제로 이어진 항목은 하나로 합친다. '
         '새 항목 이유에 대체한 항목을 `YYYY-MM-DD · 결정 ID · 제목` 한 줄로 적고, 옛 내용은 `git log -p`로 찾는다. '
         '지운 항목을 가리키는 문장은 고친다. '
         '점검이 남은 결정(결정 ID가 `war-room/COMMAND.md` `## 점검할 결정`에 걸린 항목)은 점검이 끝날 때까지 지우지 않는다. '
         '보드 `## 점검할 결정`에는 `결정 ID · 제목 · 대상 지시 ID` 한 줄만 건다 (원문은 이 파일). '
         '작업 세션 매니저의 `war-room/DECISIONS.md`와 다른 파일이다. '
         '크기 정리는 `war-room-commander` 스킬 6절.',
         # 12판
         '> 감독 쪽 결정(사용자 결정, 위임받은 권한, 감독이 정한 되돌릴 수 있는 결정과 결정 ID)의 원본이다. 감독 롤 pm(`commander/roles/pm.md`)만 쓴다. 지금 유효한 결정만 둔다. 새 항목은 위에 추가한다. 쓰기 전에 같은 주제 항목을 제목으로 1차 비교하고, 걸린 후보는 감독이 haiku 에이전트로 내용을 비교해 판정한다 (war-room 스킬 `references/state-docs.md` 6절). 전부 뒤집힌 항목은 지우고, 일부만 바뀌면 지금 유효한 규칙 전체를 새 항목으로 써서 옛 항목을 지우고, 조건이 달라 둘 다 맞는 항목은 `- 상황: <조건> → <결정>` 줄로 나눠 한 항목에 적고, 같은 주제로 이어진 항목은 하나로 합친다. 남은 항목에 과거 결정·대체 이력을 쓰지 않고, 옛 내용은 `git log -p`로 찾는다. 지운 항목을 가리키는 문장은 고친다. 점검이 남은 결정(결정 ID가 `war-room/COMMAND.md` `## 점검할 결정`에 걸린 항목)은 점검이 끝날 때까지 지우지 않는다. 보드 `## 점검할 결정`에는 `결정 ID · 제목 · 대상 지시 ID` 한 줄만 건다 (원문은 이 파일). 작업 세션 매니저의 `war-room/DECISIONS.md`와 다른 파일이다. 크기 정리는 `war-room-commander` 스킬 6절.',
         # 13판
         '> 감독 쪽 결정(사용자 결정, 위임받은 권한, 감독이 정한 되돌릴 수 있는 결정과 결정 ID)의 원본이다. 감독 롤 pm(`commander/roles/pm.md`)만 쓴다. 지금 상태를 보는 문서다. 이 프로젝트에 실제로 관련 있거나 영향을 주는 내용만 적고, 같은 내용은 최신 것만 남긴다. 이력은 git log와 archive에서 본다 (war-room 스킬 references/state-docs.md 0절). 새 항목은 위에 추가한다. 쓰기 전에 같은 주제 항목을 제목으로 1차 비교하고, 걸린 후보는 감독이 haiku 에이전트로 내용을 비교해 판정한다 (war-room 스킬 `references/state-docs.md` 6절). 전부 뒤집힌 항목은 지우고, 일부만 바뀌면 지금 유효한 규칙 전체를 새 항목으로 써서 옛 항목을 지우고, 조건이 달라 둘 다 맞는 항목은 `- 상황: <조건> → <결정>` 줄로 나눠 한 항목에 적고, 같은 주제로 이어진 항목은 하나로 합친다. 남은 항목에 과거 결정·대체 이력을 쓰지 않고, 옛 내용은 `git log -p`로 찾는다. 지운 항목을 가리키는 문장은 고친다. 점검이 남은 결정(결정 ID가 `war-room/COMMAND.md` `## 점검할 결정`에 걸린 항목)은 점검이 끝날 때까지 지우지 않는다. 보드 `## 점검할 결정`에는 `결정 ID · 제목 · 대상 지시 ID` 한 줄만 건다 (원문은 이 파일). 작업 세션 매니저의 `war-room/DECISIONS.md`와 다른 파일이다. 크기 정리는 `war-room-commander` 스킬 6절.',
     ),
     os.path.join(COMMANDER_TEMPLATE, DECISIONS)),
)


def decisions_plan(wr):
    """DECISIONS 머리말(3행) 점검. 파일을 쓰지 않는다. [(경로, 상태, 새 3행)].
    상태: 'swap' 옛 문구(DECISIONS_HEADS의 어느 판이든)와 글자 그대로 같아 바꿈, 'new' 이미 새 문구, 'custom' 그 밖(사용자가 고침), None 파일 없음."""
    out = []
    for rel, olds, tpath in DECISIONS_HEADS:
        path = os.path.join(wr, rel)
        new = read(tpath).split('\n')[DECISIONS_HEAD_LINE]
        if not os.path.exists(path):
            out.append((rel, None, new))
            continue
        lines = read_raw(path).split('\n')
        # 줄 끝의 \r은 내용이 아니다 (CRLF 파일도 같은 3행으로 본다)
        cur = lines[DECISIONS_HEAD_LINE].rstrip('\r') if len(lines) > DECISIONS_HEAD_LINE else None
        out.append((rel, 'new' if cur == new else 'swap' if cur in olds else 'custom', new))
    return out


# PLACES.md 머리말 중 `* 지금 상태를 보는 문서다.` 줄의 옛 문구 (템플릿 13판까지). 새 문구는 현재 템플릿에서 읽는다.
PLACES_STATE_PREFIX = '* 지금 상태를 보는 문서다.'
OLD_PLACES_STATE_LINES = (
    '* 지금 상태를 보는 문서다. 이 프로젝트에 실제로 관련 있거나 영향을 주는 내용만 적고, 같은 내용은 최신 것만 남긴다. 이력은 git log와 archive에서 본다 (war-room 스킬 references/state-docs.md 0절).',
)


def places_state_line(text):
    """템플릿의 `* 지금 상태를 보는 문서다.` 줄."""
    return next(l for l in text.split('\n') if l.startswith(PLACES_STATE_PREFIX))


def places_state_line_plan(wr):
    """war-room/PLACES.md에 그 줄의 옛 문구가 글자 그대로 있으면 True (사용자가 고친 줄은 건드리지 않는다)."""
    path = os.path.join(wr, PLACES)
    if not os.path.exists(path):
        return False
    lines = {l.rstrip('\r') for l in read_raw(path).split('\n')}
    return any(old in lines for old in OLD_PLACES_STATE_LINES)


def places_state_line_apply(wr, needed):
    """옛 문구인 줄만 새 문구로 바꾼다. 장소 목록 이전(places_apply) 뒤에 부른다. (이름, 통과) 검사를 돌려준다."""
    path = os.path.join(wr, PLACES)
    if not needed or not os.path.exists(path):
        return []
    new = places_state_line(read(os.path.join(TEMPLATE, PLACES)))
    before = read_raw(path).split('\n')
    after = [new + ('\r' if l.endswith('\r') else '') if l.rstrip('\r') in OLD_PLACES_STATE_LINES else l
             for l in before]
    write_raw(path, '\n'.join(after))
    changed = [(b, a) for b, a in zip(before, after) if b != a]
    return [('PLACES.md 머리말 한 줄만 바뀜 (다른 줄은 그대로)',
             len(after) == len(before) and all(a.rstrip('\r') == new for _, a in changed))]


def decisions_report(items):
    for rel, state, _ in items:
        if state is None:
            print(f'{rel}: 없음, 건너뜀')
        elif state == 'swap':
            print(f'{rel}: 머리말 3행을 새 템플릿 문구로 바꿈 (다른 줄은 그대로)')
        elif state == 'new':
            print(f'{rel}: 머리말 그대로 (이미 새 문구)')
        else:
            print(f'{rel}: 머리말 그대로 둠 (옛 템플릿 문구와 달라 사용자가 고친 것으로 봄. 새 문구로 바꾸려면 직접 바꾼다)')


def decisions_apply(wr, items):
    """옛 문구인 파일의 3행만 새 문구로 바꾼다. (이름, 통과) 검사를 돌려준다."""
    checks = []
    for rel, state, new in items:
        if state != 'swap':
            continue
        path = os.path.join(wr, rel)
        lines = read_raw(path).split('\n')
        eol = '\r' if lines[DECISIONS_HEAD_LINE].endswith('\r') else ''  # 그 줄의 줄 끝을 유지한다
        write_raw(path, '\n'.join(lines[:DECISIONS_HEAD_LINE] + [new + eol] + lines[DECISIONS_HEAD_LINE + 1:]))
        after = read_raw(path).split('\n')
        rest = lambda ls: ls[:DECISIONS_HEAD_LINE] + ls[DECISIONS_HEAD_LINE + 1:]
        checks.append((f'{rel} 머리말 3행만 바뀜 (다른 줄은 그대로)',
                       after[DECISIONS_HEAD_LINE] == new + eol and rest(after) == rest(lines)))
    return checks


def plan(wr):
    """비교 결과. 파일을 쓰지 않는다."""
    p = {'notes': [], 'moves': [], 'roles': {}, 'blocked': []}
    try:
        pc = json.loads(read(os.path.join(wr, 'config.json')))
    except (OSError, json.JSONDecodeError) as e:
        p['blocked'].append(f'config.json을 읽을 수 없음: {e}')
        return p
    tc = json.loads(read(os.path.join(TEMPLATE, 'config.json')))
    p['pv'], p['tv'] = pc.get('templateVersion', 1), tc['templateVersion']
    p['config_add'] = [k for k in tc if k not in pc]
    p['attempts_old'] = next((old for before, old in ATTEMPTS_RESETS
                              if p['pv'] < before and pc.get('maxAttempts') == old), None)
    p['attempts_reset'] = p['attempts_old'] is not None and 'maxAttempts' in tc
    p['attempts_new'] = tc.get('maxAttempts')

    for role in ROLES:
        path = os.path.join(wr, 'roles', f'{role}.md')
        if not os.path.exists(path):
            p['roles'][role] = None
            continue
        parts = split_role(read(path))
        if parts is None:
            p['blocked'].append(f'roles/{role}.md에 "{MARK}" 제목이 없음')
            continue
        tparts = split_role(read(os.path.join(TEMPLATE, 'roles', f'{role}.md')))
        current = {counted(l) for l in tparts[0].split('\n')} - {None}
        hist_path = os.path.join(HISTORY, f'{role}.txt')
        history = set(read(hist_path).split('\n')) if os.path.exists(hist_path) else set()
        old = 0
        # frontmatter는 템플릿 몫이다 (evaluator의 model 값은 apply에서 따로 지킨다)
        body = re.sub(r'^---\n.*?\n---\n?', '', parts[0], count=1, flags=re.S)
        for line in body.split('\n'):
            s = counted(line)
            if s is None or s in current:
                continue
            if s in history:
                old += 1
            else:
                p['moves'].append((role, s))
        target = set_model(tparts[0], frontmatter_model(parts[0])) if role == 'evaluator' else tparts[0]
        p['roles'][role] = {'changed': parts[0].strip() != target.strip(), 'old': old,
                            'example': example_only(role, parts[1]),
                            'fm': dropped_frontmatter(parts[0], tparts[0], history, role == 'evaluator')}

    p['commander'] = {}
    if os.path.isdir(os.path.join(wr, 'commander')):
        for rel, name in COMMANDER_FILES:
            path = os.path.join(wr, rel)
            if not os.path.exists(path):
                p['commander'][rel] = None
                continue
            text = read(path)
            # MARK가 없으면 파일 끝에 빈 절이 있는 것으로 보고 전부를 템플릿 부분으로 다룬다
            upper = (split_role(text) or (text, ''))[0]
            tupper = split_role(read(os.path.join(COMMANDER_TEMPLATE, *rel.split(os.sep)[1:])))[0]
            current = {counted(l) for l in tupper.split('\n')} - {None}
            hist_path = os.path.join(HISTORY, f'{name}.txt')
            history = set(read(hist_path).split('\n')) if os.path.exists(hist_path) else set()
            old = 0
            body = re.sub(r'^---\n.*?\n---\n?', '', upper, count=1, flags=re.S)
            for line in body.split('\n'):
                sl = counted(line)
                if sl is None or sl in current:
                    continue
                if sl in history:
                    old += 1
                else:
                    p['moves'].append((rel, sl))
            # frontmatter의 model 값은 프로젝트 것을 지킨다 (evaluator와 같다)
            target = set_model(tupper, frontmatter_model(upper))
            p['commander'][rel] = {'changed': upper.strip() != target.strip(), 'old': old,
                                   'fm': dropped_frontmatter(upper, tupper, history, True)}

    st = read(os.path.join(wr, 'STATUS.md')) if os.path.exists(os.path.join(wr, 'STATUS.md')) else ''
    tst = read(os.path.join(TEMPLATE, 'STATUS.md'))
    p['status_header'] = bool(st) and header(st) != header(tst)
    ps = sections(st)
    ts = sections(tst)
    pkeys = {k: l for k, l in ps}
    p['status_add'] = [l for k, l in ts if k not in pkeys]
    p['status_retitle'] = [(pkeys[k], l) for k, l in ts if k in pkeys and pkeys[k] != l]

    p['root'] = os.path.dirname(os.path.abspath(wr))
    p['places'] = places_plan(wr)
    p['places_role'] = places_role_hint(wr, p['pv'])
    p['decisions'] = decisions_plan(wr)
    p['places_line'] = places_state_line_plan(wr)
    p['archive'] = os.path.isdir(os.path.join(wr, ARCHIVE))
    return p


def report(p):
    print(f"templateVersion: 프로젝트 {p['pv']} → 템플릿 {p['tv']}")
    for role, r in p['roles'].items():
        if r is None:
            print(f'roles/{role}.md: 없음 (바꾸지 않음)')
        else:
            n = sum(1 for m in p['moves'] if m[0] == role)
            state = '템플릿 부분 교체' if r['changed'] else '템플릿 부분 같음'
            print(f"roles/{role}.md: {state}, 옛 템플릿 문장 {r['old']}줄 버림, 사용자 문장 {n}줄 옮김{dropped_note(r['fm'])}")
            if r['example']:
                print(f'roles/{role}.md: 예시만 있는 "{MARK}" 절을 새 소제목으로 바꿈')
    for rel, r in p['commander'].items():
        if r is None:
            print(f'{rel}: 없음, 건너뜀')
        else:
            n = sum(1 for m in p['moves'] if m[0] == rel)
            state = '템플릿 부분 교체' if r['changed'] else '템플릿 부분 같음'
            print(f"{rel}: {state}, 옛 템플릿 문장 {r['old']}줄 버림, 사용자 문장 {n}줄 옮김{dropped_note(r['fm'])}")
    print('config.json: ' + (('키 추가 ' + ', '.join(p['config_add'])) if p['config_add'] else '추가할 키 없음')
          + (', templateVersion 갱신' if p['pv'] != p['tv'] else ''))
    if p['attempts_reset']:
        print(f"config.json: maxAttempts {p['attempts_old']} → {p['attempts_new']} (옛 기본값 이전. "
              f"{p['attempts_old']}을 직접 정한 값이었다면 config.json에서 다시 바꾼다)")
    print(f"STATUS.md: 절 추가 {len(p['status_add'])}개, 절 제목 설명 갱신 {len(p['status_retitle'])}개"
          + (', 머리말 설명 갱신' if p['status_header'] else ''))
    places_report(p['places'])
    if p['places_role']:
        n, m = p['places_role']
        print(f'PLACES.md: 롤로 옮길지 볼 PLACES 줄 {n}개 (사용자 롤 {m}개. 스크립트는 옮기지 않는다. '
              '매니저가 사용자 확인을 받고 옮긴다: references/upgrade.md 3절 "장소 롤 이전")')
    decisions_report(p['decisions'])
    if p['places_line']:
        print('PLACES.md: 머리말 한 줄을 새 템플릿 문구로 바꿈 (다른 줄은 그대로)')
    if p['archive']:
        print('archive/: 그대로 둠 (14판부터 쓰지 않는다. 필요 없으면 지워도 된다. 이력은 git log에서 본다)')
    if p['moves']:
        print('옮길 사용자 문장 (--drop 번호로 뺄 수 있음):')
        for i, (role, s) in enumerate(p['moves'], 1):
            print(f'  {i}. ' + (role if role in p['commander'] else f'{role}.md') + f': {s}')


def git_dirty(root, wr):
    try:
        out = subprocess.run(['git', '-C', root, 'status', '--porcelain', '--', os.path.relpath(wr, root)],
                             capture_output=True, text=True)
    except OSError:
        return False
    return out.returncode == 0 and out.stdout.strip() != ''


def apply(wr, p, drop):
    root = p['root']
    if git_dirty(root, wr):
        print('멈춤: war-room/에 미커밋 변경이 있음')
        return 3
    backup = tempfile.mkdtemp(prefix='war-room-upgrade-')
    shutil.copytree(wr, os.path.join(backup, 'war-room'), ignore=shutil.ignore_patterns('.eval'))
    before_cfg = json.loads(read(os.path.join(wr, 'config.json')))
    keep = [m for i, m in enumerate(p['moves'], 1) if i not in drop]
    checks = []

    for role, r in p['roles'].items():
        if r is None:
            continue
        path = os.path.join(wr, 'roles', f'{role}.md')
        text = read(path)
        upper, proj = split_role(text)
        tupper, tproj = split_role(read(os.path.join(TEMPLATE, 'roles', f'{role}.md')))
        if r['example']:
            proj = tproj
        new_upper = set_model(tupper, frontmatter_model(text)) if role == 'evaluator' else tupper
        moved = [s for rl, s in keep if rl == role]
        new_proj = proj.rstrip('\n')
        if moved:
            new_proj += '\n' + '\n'.join('- (템플릿 반영 때 옮김) ' + re.sub(r'^[-*]\s+', '', s) for s in moved)
        write(path, new_upper + '\n' + new_proj + '\n')
        after = split_role(read(path))[1]
        checks.append((f'{role}.md 프로젝트별 규칙 보존', after.startswith(proj.rstrip('\n'))))

    for rel, r in p['commander'].items():
        if r is None:
            continue
        path = os.path.join(wr, rel)
        text = read(path)
        parts = split_role(text)
        proj = parts[1] if parts else MARK
        tupper, _ = split_role(read(os.path.join(COMMANDER_TEMPLATE, *rel.split(os.sep)[1:])))
        moved = [sl for rl, sl in keep if rl == rel]
        new_proj = proj.rstrip('\n')
        if moved:
            new_proj += '\n' + '\n'.join('- (템플릿 반영 때 옮김) ' + re.sub(r'^[-*]\s+', '', sl) for sl in moved)
        new_upper = set_model(tupper, frontmatter_model(text))
        write(path, new_upper + '\n' + new_proj + '\n')
        after = split_role(read(path))[1]
        checks.append((f'{rel} 프로젝트별 규칙 보존', after.startswith(proj.rstrip('\n'))))

    cfg_path = os.path.join(wr, 'config.json')
    cfg = json.loads(read(cfg_path))
    tc = json.loads(read(os.path.join(TEMPLATE, 'config.json')))
    merged = {}
    for k, v in tc.items():
        merged[k] = cfg[k] if k in cfg else v
    for k, v in cfg.items():
        if k not in merged:
            merged[k] = v
    if p['attempts_reset']:
        merged['maxAttempts'] = p['attempts_new']
    merged['templateVersion'] = tc['templateVersion']
    write(cfg_path, json.dumps(merged, ensure_ascii=False, indent=2) + '\n')
    after_cfg = json.loads(read(cfg_path))
    checks.append(('config.json 읽힘·roles 같음', after_cfg.get('roles') == before_cfg.get('roles')))

    st_path = os.path.join(wr, 'STATUS.md')
    if os.path.exists(st_path) and (p['status_add'] or p['status_retitle'] or p['status_header']):
        text = read(st_path)
        before_lines = len([l for l in text.split('\n') if l.strip() and not l.startswith('>')])
        if p['status_header']:
            head, rest = text.split('\n## ', 1) if '\n## ' in text else (text, None)
            kept = [l for l in head.split('\n') if not l.startswith('>')]
            new_head = header(read(os.path.join(TEMPLATE, 'STATUS.md')))
            out, placed = [], False
            for l in kept:
                out.append(l)
                if not placed and l.startswith('# '):
                    out += [''] + new_head
                    placed = True
            if not placed:
                out = new_head + out
            head = re.sub(r'\n{3,}', '\n\n', '\n'.join(out))
            text = head + ('\n## ' + rest if rest is not None else '')
        for old, new in p['status_retitle']:
            text = text.replace(old, new, 1)
        tkeys = [k for k, _ in sections(read(os.path.join(TEMPLATE, 'STATUS.md')))]
        for line in p['status_add']:
            key = line[3:].split(' (')[0].strip()
            later = tkeys[tkeys.index(key) + 1:]
            pos = None
            for k, l in sections(text):
                if k in later:
                    pos = text.index(l)
                    break
            block = line + '\n\n- 없음\n\n'
            text = text[:pos] + block + text[pos:] if pos is not None else text.rstrip('\n') + '\n\n' + block
        write(st_path, text)
        after_lines = len([l for l in read(st_path).split('\n') if l.strip() and not l.startswith('>')])
        checks.append(('STATUS.md 내용 줄 줄지 않음', after_lines >= before_lines))

    checks += places_apply(wr, p['places'])
    checks += decisions_apply(wr, p['decisions'])
    checks += places_state_line_apply(wr, p['places_line'])

    print(f"반영함: 템플릿 {p['pv']} → {p['tv']}, 사용자 문장 {len(keep)}줄 옮김, {len(p['moves']) - len(keep)}줄 버림")
    for name, ok in checks:
        print(('✓ ' if ok else '✗ ') + name)
    print(f'반영 전 사본: {backup}')
    return 0 if all(ok for _, ok in checks) else 3


def places_only(wr):
    """버전과 상관없이 장소 목록만 옮긴다 (감독 지정·이어받기 때)."""
    if not os.path.isdir(wr):
        print(f'멈춤: {wr} 폴더가 없음')
        return 3
    q = places_plan(wr)
    places_report(q)
    if not places_work(q):
        return 1
    backup = tempfile.mkdtemp(prefix='war-room-places-')
    for rel in (PLACES, OLD_PLACES) + PLACES_REFS:
        src = os.path.join(wr, rel)
        if os.path.exists(src):
            os.makedirs(os.path.dirname(os.path.join(backup, rel)), exist_ok=True)
            shutil.copyfile(src, os.path.join(backup, rel))
    checks = places_apply(wr, q)
    for name, ok in checks:
        print(('✓ ' if ok else '✗ ') + name)
    print(f'반영 전 사본: {backup}')
    return 0 if all(ok for _, ok in checks) else 3


def main():
    if len(sys.argv) < 3 or sys.argv[1] not in ('check', 'apply', 'places'):
        print(__doc__)
        return 3
    wr = os.path.abspath(sys.argv[2])
    if sys.argv[1] == 'places':
        return places_only(wr)
    p = plan(wr)
    if p['blocked']:
        for b in p['blocked']:
            print('멈춤: ' + b)
        return 3
    if p['pv'] > p['tv']:
        print(f"프로젝트 템플릿 {p['pv']}가 설치된 플러그인 템플릿 {p['tv']}보다 새 버전이다. 플러그인을 업데이트하세요.")
        return 2
    report(p)
    if sys.argv[1] == 'check':
        return 0 if p['pv'] < p['tv'] else 1
    drop = set()
    if '--drop' in sys.argv:
        drop = {int(x) for x in sys.argv[sys.argv.index('--drop') + 1].split(',') if x}
    return apply(wr, p, drop)


if __name__ == '__main__':
    sys.exit(main())
