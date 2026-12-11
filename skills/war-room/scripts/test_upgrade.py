#!/usr/bin/env python3
"""upgrade.py의 DECISIONS 머리말(3행) 교체 테스트. 실행: python3 -m unittest skills/war-room/scripts/test_upgrade.py

`claude plugin test .`는 mod(hooks) 테스트만 돌리고 파일·프로세스를 쓸 수 없어서 이 테스트는 따로 돌린다.
옛 문구는 템플릿 9판까지의 3행이다 (8판 이하, 9판). 새 문구는 현재 템플릿에서 읽는다.
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, 'upgrade.py')
SKILLS = os.path.dirname(os.path.dirname(HERE))
OLD_MANAGER_9 = (
    '> 되돌리기 어렵거나 나중에 "왜 이렇게 했지?"가 나올 결정만 적는다. 지금 유효한 결정만 둔다. '
    '새 항목은 위에 추가하고, 쓰기 전에 같은 주제 항목을 검색한다. '
    '전부 뒤집힌 항목은 지우고, 일부만 바뀌면 지금 유효한 규칙 전체를 새 항목으로 써서 옛 항목을 지우고, '
    '같은 주제로 이어진 항목은 하나로 합친다. '
    '새 항목 이유에 대체한 항목을 `YYYY-MM-DD · 제목` 한 줄로 적고, 옛 내용은 `git log -p`로 찾는다. '
    '지운 항목을 가리키는 문장은 고친다. `점검할 결정`에 걸린 항목은 점검이 끝날 때까지 지우지 않는다.')
OLD_COMMANDER_9 = (
    '> 감독 쪽 결정(사용자 결정, 위임받은 권한, 감독이 정한 되돌릴 수 있는 결정과 결정 ID)의 원본이다. '
    '감독 롤 pm(`commander/roles/pm.md`)만 쓴다. 지금 유효한 결정만 둔다. '
    '새 항목은 위에 추가하고, 쓰기 전에 같은 주제 항목을 검색한다. '
    '전부 뒤집힌 항목은 지우고, 일부만 바뀌면 지금 유효한 규칙 전체를 새 항목으로 써서 옛 항목을 지우고, '
    '같은 주제로 이어진 항목은 하나로 합친다. '
    '새 항목 이유에 대체한 항목을 `YYYY-MM-DD · 결정 ID · 제목` 한 줄로 적고, 옛 내용은 `git log -p`로 찾는다. '
    '지운 항목을 가리키는 문장은 고친다. '
    '점검이 남은 결정(결정 ID가 `war-room/COMMAND.md` `## 점검할 결정`에 걸린 항목)은 점검이 끝날 때까지 지우지 않는다. '
    '보드 `## 점검할 결정`에는 `결정 ID · 제목 · 대상 지시 ID` 한 줄만 건다 (원문은 이 파일). '
    '작업 세션 매니저의 `war-room/DECISIONS.md`와 다른 파일이다. 크기 정리는 `war-room-commander` 스킬 6절.')
OLD_MANAGER_11 = (
    '> 되돌리기 어렵거나 나중에 "왜 이렇게 했지?"가 나올 결정만 적는다. 지금 유효한 결정만 둔다. 새 항목은 위에 추가한다. 쓰기 전에 같은 주제 항목을 제목으로 1차 비교하고, 걸린 후보만 haiku 에이전트로 내용을 비교한다 (war-room 스킬 `references/state-docs.md` 6절). 전부 뒤집힌 항목은 지우고, 일부만 바뀌면 지금 유효한 규칙 전체를 새 항목으로 써서 옛 항목을 지우고, 같은 주제로 이어진 항목은 하나로 합친다. 새 항목 이유에 대체한 항목을 `YYYY-MM-DD · 제목` 한 줄로 적고, 옛 내용은 `git log -p`로 찾는다. 지운 항목을 가리키는 문장은 고친다. `점검할 결정`에 걸린 항목은 점검이 끝날 때까지 지우지 않는다.')
OLD_COMMANDER_11 = (
    '> 감독 쪽 결정(사용자 결정, 위임받은 권한, 감독이 정한 되돌릴 수 있는 결정과 결정 ID)의 원본이다. 감독 롤 pm(`commander/roles/pm.md`)만 쓴다. 지금 유효한 결정만 둔다. 새 항목은 위에 추가한다. 쓰기 전에 같은 주제 항목을 제목으로 1차 비교하고, 걸린 후보는 감독이 haiku 에이전트로 내용을 비교해 판정한다 (war-room 스킬 `references/state-docs.md` 6절). 전부 뒤집힌 항목은 지우고, 일부만 바뀌면 지금 유효한 규칙 전체를 새 항목으로 써서 옛 항목을 지우고, 같은 주제로 이어진 항목은 하나로 합친다. 새 항목 이유에 대체한 항목을 `YYYY-MM-DD · 결정 ID · 제목` 한 줄로 적고, 옛 내용은 `git log -p`로 찾는다. 지운 항목을 가리키는 문장은 고친다. 점검이 남은 결정(결정 ID가 `war-room/COMMAND.md` `## 점검할 결정`에 걸린 항목)은 점검이 끝날 때까지 지우지 않는다. 보드 `## 점검할 결정`에는 `결정 ID · 제목 · 대상 지시 ID` 한 줄만 건다 (원문은 이 파일). 작업 세션 매니저의 `war-room/DECISIONS.md`와 다른 파일이다. 크기 정리는 `war-room-commander` 스킬 6절.')
OLD_MANAGER_12 = (
    '> 되돌리기 어렵거나 나중에 "왜 이렇게 했지?"가 나올 결정만 적는다. 지금 유효한 결정만 둔다. 새 항목은 위에 추가한다. 쓰기 전에 같은 주제 항목을 제목으로 1차 비교하고, 걸린 후보만 haiku 에이전트로 내용을 비교한다 (war-room 스킬 `references/state-docs.md` 6절). 전부 뒤집힌 항목은 지우고, 일부만 바뀌면 지금 유효한 규칙 전체를 새 항목으로 써서 옛 항목을 지우고, 조건이 달라 둘 다 맞는 항목은 `- 상황: <조건> → <결정>` 줄로 나눠 한 항목에 적고, 같은 주제로 이어진 항목은 하나로 합친다. 남은 항목에 과거 결정·대체 이력을 쓰지 않고, 옛 내용은 `git log -p`로 찾는다. 지운 항목을 가리키는 문장은 고친다. `점검할 결정`에 걸린 항목은 점검이 끝날 때까지 지우지 않는다.')
OLD_COMMANDER_12 = (
    '> 감독 쪽 결정(사용자 결정, 위임받은 권한, 감독이 정한 되돌릴 수 있는 결정과 결정 ID)의 원본이다. 감독 롤 pm(`commander/roles/pm.md`)만 쓴다. 지금 유효한 결정만 둔다. 새 항목은 위에 추가한다. 쓰기 전에 같은 주제 항목을 제목으로 1차 비교하고, 걸린 후보는 감독이 haiku 에이전트로 내용을 비교해 판정한다 (war-room 스킬 `references/state-docs.md` 6절). 전부 뒤집힌 항목은 지우고, 일부만 바뀌면 지금 유효한 규칙 전체를 새 항목으로 써서 옛 항목을 지우고, 조건이 달라 둘 다 맞는 항목은 `- 상황: <조건> → <결정>` 줄로 나눠 한 항목에 적고, 같은 주제로 이어진 항목은 하나로 합친다. 남은 항목에 과거 결정·대체 이력을 쓰지 않고, 옛 내용은 `git log -p`로 찾는다. 지운 항목을 가리키는 문장은 고친다. 점검이 남은 결정(결정 ID가 `war-room/COMMAND.md` `## 점검할 결정`에 걸린 항목)은 점검이 끝날 때까지 지우지 않는다. 보드 `## 점검할 결정`에는 `결정 ID · 제목 · 대상 지시 ID` 한 줄만 건다 (원문은 이 파일). 작업 세션 매니저의 `war-room/DECISIONS.md`와 다른 파일이다. 크기 정리는 `war-room-commander` 스킬 6절.')
OLD_MANAGER = ('> 되돌리기 어렵거나 나중에 "왜 이렇게 했지?"가 나올 결정만 적는다. 새 항목은 위에 추가한다. '
               '지난 항목은 고치지 않고, 바뀌면 새 항목으로 뒤집는다.')
OLD_COMMANDER = ('> 감독 쪽 결정(사용자 결정, 위임받은 권한, 감독이 정한 되돌릴 수 있는 결정과 결정 ID)의 원본이다. '
                 '감독 롤 pm(`commander/roles/pm.md`)만 쓴다. 새 항목은 위에 추가한다. '
                 '지난 항목은 고치지 않고, 바뀌면 "YYYY-MM-DD 결정을 뒤집음"이라고 새 항목을 쓴다. '
                 '점검이 남은 결정은 `war-room/COMMAND.md` `## 점검할 결정`에는 `결정 ID · 제목 · 대상 지시 ID` 한 줄만 건다 '
                 '(원문은 이 파일). 작업 세션 매니저의 `war-room/DECISIONS.md`와 다른 파일이다. '
                 '크기 정리는 `war-room-commander` 스킬 6절.')
BODY = ['', '<!-- 형식', '## YYYY-MM-DD · 결정 제목', '-->', '', '## 2026-01-01 · 예시 결정', '', '- 결정: 항목 A', '']


def new_head(*template):
    with open(os.path.join(SKILLS, *template), encoding='utf-8') as f:
        return f.read().split('\n')[2]


def template_version():
    with open(os.path.join(SKILLS, 'war-room', 'template', 'config.json'), encoding='utf-8') as f:
        return json.load(f)['templateVersion']


TEMPLATE_VERSION = template_version()
NEW_MANAGER = new_head('war-room', 'template', 'DECISIONS.md')
NEW_COMMANDER = new_head('war-room-commander', 'template', 'commander', 'DECISIONS.md')


def decisions(title, head):
    return '\n'.join([title, '', head] + BODY)


class ScriptCase(unittest.TestCase):
    def project(self, files):
        root = tempfile.TemporaryDirectory()
        self.addCleanup(root.cleanup)
        wr = os.path.join(root.name, 'war-room')
        os.makedirs(wr)
        files = {'config.json': '{"templateVersion": 8, "roles": {}}\n', **files}
        for rel, text in files.items():
            path = os.path.join(wr, rel)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, 'w', encoding='utf-8') as f:
                f.write(text)
        return wr

    def run_script(self, mode, wr):
        return subprocess.run([sys.executable, '-I', SCRIPT, mode, wr], capture_output=True, text=True)

    def text(self, wr, rel):
        with open(os.path.join(wr, rel), encoding='utf-8') as f:
            return f.read()


class DecisionsHeadTest(ScriptCase):
    def test_old_head_is_swapped_by_apply_not_check(self):
        files = {'DECISIONS.md': decisions('# 결정 로그', OLD_MANAGER),
                 'commander/DECISIONS.md': decisions('# 감독 결정 로그', OLD_COMMANDER)}
        wr = self.project(files)
        checked = self.run_script('check', wr)
        self.assertIn('DECISIONS.md: 머리말 3행을 새 템플릿 문구로 바꿈', checked.stdout)
        self.assertIn('commander/DECISIONS.md: 머리말 3행을 새 템플릿 문구로 바꿈', checked.stdout)
        self.assertEqual(self.text(wr, 'DECISIONS.md'), files['DECISIONS.md'])
        self.assertEqual(self.text(wr, 'commander/DECISIONS.md'), files['commander/DECISIONS.md'])
        applied = self.run_script('apply', wr)
        self.assertEqual(applied.returncode, 0, applied.stdout)
        self.assertIn('✓ DECISIONS.md 머리말 3행만 바뀜', applied.stdout)
        self.assertIn('✓ commander/DECISIONS.md 머리말 3행만 바뀜', applied.stdout)
        self.assertEqual(self.text(wr, 'DECISIONS.md'), decisions('# 결정 로그', NEW_MANAGER))
        self.assertEqual(self.text(wr, 'commander/DECISIONS.md'), decisions('# 감독 결정 로그', NEW_COMMANDER))

    def test_new_head_is_left_alone(self):
        files = {'DECISIONS.md': decisions('# 결정 로그', NEW_MANAGER)}
        wr = self.project(files)
        applied = self.run_script('apply', wr)
        self.assertIn('DECISIONS.md: 머리말 그대로 (이미 새 문구)', applied.stdout)
        self.assertNotIn('DECISIONS.md 머리말 3행만 바뀜', applied.stdout)
        self.assertEqual(self.text(wr, 'DECISIONS.md'), files['DECISIONS.md'])

    def test_edited_head_is_kept_and_reported(self):
        files = {'DECISIONS.md': decisions('# 결정 로그', OLD_MANAGER + ' 우리 팀 규칙.'),
                 'commander/DECISIONS.md': decisions('# 감독 결정 로그', OLD_COMMANDER.replace('pm', 'PM'))}
        wr = self.project(files)
        applied = self.run_script('apply', wr)
        self.assertIn('DECISIONS.md: 머리말 그대로 둠', applied.stdout)
        self.assertIn('commander/DECISIONS.md: 머리말 그대로 둠', applied.stdout)
        self.assertEqual(self.text(wr, 'DECISIONS.md'), files['DECISIONS.md'])
        self.assertEqual(self.text(wr, 'commander/DECISIONS.md'), files['commander/DECISIONS.md'])

    def test_missing_files_are_skipped(self):
        wr = self.project({})
        applied = self.run_script('apply', wr)
        self.assertEqual(applied.returncode, 0, applied.stdout)
        self.assertIn('DECISIONS.md: 없음, 건너뜀', applied.stdout)
        self.assertIn('commander/DECISIONS.md: 없음, 건너뜀', applied.stdout)
        self.assertFalse(os.path.exists(os.path.join(wr, 'DECISIONS.md')))
        self.assertFalse(os.path.exists(os.path.join(wr, 'commander', 'DECISIONS.md')))

    def test_commander_only_old_head(self):
        files = {'DECISIONS.md': decisions('# 결정 로그', NEW_MANAGER),
                 'commander/DECISIONS.md': decisions('# 감독 결정 로그', OLD_COMMANDER)}
        wr = self.project(files)
        self.run_script('apply', wr)
        self.assertEqual(self.text(wr, 'DECISIONS.md'), files['DECISIONS.md'])
        self.assertEqual(self.text(wr, 'commander/DECISIONS.md'), decisions('# 감독 결정 로그', NEW_COMMANDER))

    def raw_project(self, rel, data):
        """줄 끝을 바꾸지 않고(바이트 그대로) 파일을 쓴 프로젝트."""
        wr = self.project({})
        path = os.path.join(wr, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'wb') as f:
            f.write(data)
        return wr

    def raw(self, wr, rel):
        with open(os.path.join(wr, rel), 'rb') as f:
            return f.read()

    def assert_only_head_changed(self, before, after, new_head):
        """3행(index 2)만 바뀌고 나머지 줄은 바이트까지 같다. 3행은 원래 줄 끝을 유지한다."""
        b, a = before.split(b'\n'), after.split(b'\n')
        self.assertEqual(len(a), len(b))
        self.assertEqual(a[:2] + a[3:], b[:2] + b[3:])
        eol = b'\r' if b[2].endswith(b'\r') else b''
        self.assertEqual(a[2], new_head.encode('utf-8') + eol)

    def test_crlf_file_swaps_head_only_and_keeps_line_endings(self):
        before = decisions('# 결정 로그', OLD_MANAGER).replace('\n', '\r\n').encode('utf-8')
        wr = self.raw_project('DECISIONS.md', before)
        checked = self.run_script('check', wr)
        self.assertIn('DECISIONS.md: 머리말 3행을 새 템플릿 문구로 바꿈', checked.stdout)
        self.assertEqual(self.raw(wr, 'DECISIONS.md'), before)
        applied = self.run_script('apply', wr)
        self.assertEqual(applied.returncode, 0, applied.stdout)
        self.assertIn('✓ DECISIONS.md 머리말 3행만 바뀜', applied.stdout)
        after = self.raw(wr, 'DECISIONS.md')
        self.assert_only_head_changed(before, after, NEW_MANAGER)
        self.assertEqual(after.count(b'\r'), before.count(b'\r'))
        self.assertEqual(after.count(b'\r\n'), after.count(b'\n'))

    def test_crlf_commander_file_keeps_line_endings(self):
        before = decisions('# 감독 결정 로그', OLD_COMMANDER).replace('\n', '\r\n').encode('utf-8')
        wr = self.raw_project('commander/DECISIONS.md', before)
        applied = self.run_script('apply', wr)
        self.assertIn('✓ commander/DECISIONS.md 머리말 3행만 바뀜', applied.stdout)
        after = self.raw(wr, 'commander/DECISIONS.md')
        self.assert_only_head_changed(before, after, NEW_COMMANDER)
        self.assertEqual(after.count(b'\r'), before.count(b'\r'))

    def test_crlf_new_head_is_left_alone_byte_for_byte(self):
        before = decisions('# 결정 로그', NEW_MANAGER).replace('\n', '\r\n').encode('utf-8')
        wr = self.raw_project('DECISIONS.md', before)
        applied = self.run_script('apply', wr)
        self.assertIn('DECISIONS.md: 머리말 그대로 (이미 새 문구)', applied.stdout)
        self.assertEqual(self.raw(wr, 'DECISIONS.md'), before)

    def test_crlf_edited_head_is_left_alone_byte_for_byte(self):
        before = decisions('# 결정 로그', OLD_MANAGER + ' 우리 팀 규칙.').replace('\n', '\r\n').encode('utf-8')
        wr = self.raw_project('DECISIONS.md', before)
        applied = self.run_script('apply', wr)
        self.assertIn('DECISIONS.md: 머리말 그대로 둠', applied.stdout)
        self.assertEqual(self.raw(wr, 'DECISIONS.md'), before)

    def test_mixed_line_endings_only_head_line_changes(self):
        # 3행만 CRLF이고 나머지는 LF: 3행은 CRLF를 유지하고 다른 줄은 그대로
        lines = decisions('# 결정 로그', OLD_MANAGER).split('\n')
        lines[2] += '\r'
        before = '\n'.join(lines).encode('utf-8')
        wr = self.raw_project('DECISIONS.md', before)
        self.run_script('apply', wr)
        self.assert_only_head_changed(before, self.raw(wr, 'DECISIONS.md'), NEW_MANAGER)

    def test_lf_file_is_byte_identical_except_head(self):
        before = decisions('# 결정 로그', OLD_MANAGER).encode('utf-8')
        wr = self.raw_project('DECISIONS.md', before)
        self.run_script('apply', wr)
        after = self.raw(wr, 'DECISIONS.md')
        self.assert_only_head_changed(before, after, NEW_MANAGER)
        self.assertNotIn(b'\r', after)

    def test_empty_and_short_files_are_untouched(self):
        for text in ('', '# 결정 로그\n', '# 결정 로그\r\n\r\n', '# 결정 로그\n\n'):
            data = text.encode('utf-8')
            wr = self.raw_project('DECISIONS.md', data)
            applied = self.run_script('apply', wr)
            self.assertNotIn('DECISIONS.md 머리말 3행만 바뀜', applied.stdout)
            self.assertEqual(self.raw(wr, 'DECISIONS.md'), data)


class Upgrade9To10Test(ScriptCase):
    """템플릿 9 → 10: 9판 머리말 교체, evaluator model 줄 보존, .gitignore를 건드리지 않음."""

    EVALUATOR_9 = '\n'.join([
        '---', 'name: evaluator',
        'description: 일이 잘 안 풀리거나 오래 걸릴 때 중간에 한 번, 지금 하는 것이 처음 의도와 다르지 않은지만 확인한다 '
        '(완료 판정·테스트 확인은 하지 않는다)',
        'model: sonnet', '---', '', '# 역할', '',
        '- (a) 기능 점검이 실패해 재시도로 넘어갈 때', '', '# 프로젝트별 규칙', '', '- 우리 팀 평가 규칙', ''])

    def v9_project(self):
        return self.project({
            'config.json': '{"templateVersion": 9, "maxAttempts": 1, "roles": {"manager": true, "evaluator": true}}\n',
            'roles/evaluator.md': self.EVALUATOR_9,
            'DECISIONS.md': decisions('# 결정 로그', OLD_MANAGER_9),
            'commander/DECISIONS.md': decisions('# 감독 결정 로그', OLD_COMMANDER_9)})

    def test_v9_heads_are_swapped_to_v10(self):
        self.assertNotEqual(NEW_MANAGER, OLD_MANAGER_9)
        self.assertNotEqual(NEW_COMMANDER, OLD_COMMANDER_9)
        wr = self.v9_project()
        applied = self.run_script('apply', wr)
        self.assertEqual(applied.returncode, 0, applied.stdout)
        self.assertIn('✓ DECISIONS.md 머리말 3행만 바뀜', applied.stdout)
        self.assertIn('✓ commander/DECISIONS.md 머리말 3행만 바뀜', applied.stdout)
        self.assertEqual(self.text(wr, 'DECISIONS.md'), decisions('# 결정 로그', NEW_MANAGER))
        self.assertEqual(self.text(wr, 'commander/DECISIONS.md'), decisions('# 감독 결정 로그', NEW_COMMANDER))

    def test_evaluator_model_kept_and_old_lines_dropped(self):
        wr = self.v9_project()
        checked = self.run_script('check', wr)
        self.assertIn(f'templateVersion: 프로젝트 9 → 템플릿 {TEMPLATE_VERSION}', checked.stdout)
        line = next(l for l in checked.stdout.split('\n') if l.startswith('roles/evaluator.md:'))
        self.assertIn('템플릿 부분 교체', line)
        self.assertIn('사용자 문장 0줄 옮김', line)
        applied = self.run_script('apply', wr)
        self.assertEqual(applied.returncode, 0, applied.stdout)
        text = self.text(wr, 'roles/evaluator.md')
        self.assertIn('model: sonnet', text)
        self.assertNotIn('model: haiku', text)
        self.assertNotIn('일이 잘 안 풀리거나 오래 걸릴 때 중간에 한 번', text)
        self.assertNotIn('(a) 기능 점검이 실패해 재시도로 넘어갈 때', text)
        self.assertTrue(text.rstrip().endswith('- 우리 팀 평가 규칙'))
        self.assertNotIn('템플릿 반영 때 옮김', text)
        self.assertIn(f'"templateVersion": {TEMPLATE_VERSION}', self.text(wr, 'config.json'))

    def test_apply_does_not_touch_gitignore(self):
        wr = self.v9_project()
        gi = os.path.join(os.path.dirname(wr), '.gitignore')
        applied = self.run_script('apply', wr)
        self.assertNotIn('.gitignore', applied.stdout)
        self.assertFalse(os.path.exists(gi))
        with open(gi, 'w', encoding='utf-8') as f:
            f.write('node_modules/\n')
        self.run_script('apply', wr)
        with open(gi, encoding='utf-8') as f:
            self.assertEqual(f.read(), 'node_modules/\n')


class Upgrade11To12Test(ScriptCase):
    """템플릿 11 → 12: 11판(10·11판 공통) 머리말이 새 머리말(상황별 결정, 대체 이력 없음)로 바뀐다."""

    def test_v11_heads_are_swapped_to_v12(self):
        self.assertNotEqual(NEW_MANAGER, OLD_MANAGER_11)
        self.assertNotEqual(NEW_COMMANDER, OLD_COMMANDER_11)
        wr = self.project({
            'config.json': '{"templateVersion": 11, "maxAttempts": 1, "roles": {"manager": true, "evaluator": true}}\n',
            'DECISIONS.md': decisions('# 결정 로그', OLD_MANAGER_11),
            'commander/DECISIONS.md': decisions('# 감독 결정 로그', OLD_COMMANDER_11)})
        checked = self.run_script('check', wr)
        self.assertIn('DECISIONS.md: 머리말 3행을 새 템플릿 문구로 바꿈', checked.stdout)
        self.assertIn('commander/DECISIONS.md: 머리말 3행을 새 템플릿 문구로 바꿈', checked.stdout)
        applied = self.run_script('apply', wr)
        self.assertEqual(applied.returncode, 0, applied.stdout)
        self.assertIn('✓ DECISIONS.md 머리말 3행만 바뀜', applied.stdout)
        self.assertIn('✓ commander/DECISIONS.md 머리말 3행만 바뀜', applied.stdout)
        self.assertEqual(self.text(wr, 'DECISIONS.md'), decisions('# 결정 로그', NEW_MANAGER))
        self.assertEqual(self.text(wr, 'commander/DECISIONS.md'), decisions('# 감독 결정 로그', NEW_COMMANDER))
        self.assertIn(f'"templateVersion": {TEMPLATE_VERSION}', self.text(wr, 'config.json'))


class Upgrade12To13Test(ScriptCase):
    """템플릿 12 → 13: 12판 머리말이 상태 문서 원칙 문장(state-docs.md 0절)이 든 새 머리말로 바뀐다. STATUS 머리말도 바뀐다."""

    def test_v12_heads_are_swapped_to_v13(self):
        self.assertNotEqual(NEW_MANAGER, OLD_MANAGER_12)
        self.assertNotEqual(NEW_COMMANDER, OLD_COMMANDER_12)
        self.assertIn('state-docs.md 0절', NEW_MANAGER)
        self.assertIn('state-docs.md 0절', NEW_COMMANDER)
        wr = self.project({
            'config.json': '{"templateVersion": 12, "maxAttempts": 1, "roles": {"manager": true, "evaluator": true}}\n',
            'STATUS.md': '# 현재 상황\n\n> 지금 상태만 적는다.\n\n## 진행 중\n\n- 없음\n',
            'DECISIONS.md': decisions('# 결정 로그', OLD_MANAGER_12),
            'commander/DECISIONS.md': decisions('# 감독 결정 로그', OLD_COMMANDER_12)})
        applied = self.run_script('apply', wr)
        self.assertEqual(applied.returncode, 0, applied.stdout)
        self.assertIn('✓ DECISIONS.md 머리말 3행만 바뀜', applied.stdout)
        self.assertIn('✓ commander/DECISIONS.md 머리말 3행만 바뀜', applied.stdout)
        self.assertEqual(self.text(wr, 'DECISIONS.md'), decisions('# 결정 로그', NEW_MANAGER))
        self.assertEqual(self.text(wr, 'commander/DECISIONS.md'), decisions('# 감독 결정 로그', NEW_COMMANDER))
        self.assertIn('state-docs.md 0절', self.text(wr, 'STATUS.md'))
        self.assertIn(f'"templateVersion": {TEMPLATE_VERSION}', self.text(wr, 'config.json'))


class PlacesRoleHintTest(ScriptCase):
    """템플릿 11: 롤 파일 `# 장소`로 옮길지 볼 PLACES 줄 알림 (세기만 한다. 줄도 롤 파일도 옮기지 않는다)."""
    ROW_A = '- 디자인 가이드(가이드, 디자인 문서) · 문서 · 주소=https://example.com/guide, 도구=웹 · 화면 작업 전 · 2026-01-05'
    ROW_B = '- 테스트 실행(테스트, 테스트 돌려) · 명령 · 실행=`npm test`, 실행위치=프로젝트 루트 · 코드를 고친 뒤 · 2026-01-05'
    FRONTEND = '---\nname: frontend\ndescription: 화면을 맡는다\n---\n\n# 역할\n\n화면\n'

    def places(self, *rows):
        with open(os.path.join(SKILLS, 'war-room', 'template', 'PLACES.md'), encoding='utf-8') as f:
            text = f.read()
        marker = '## 파일·폴더\n\n* 없음'
        self.assertIn(marker, text)
        return text.replace(marker, '## 파일·폴더\n\n' + '\n'.join(rows)) if rows else text

    def project_at(self, version, files):
        cfg = f'{{"templateVersion": {version}, "maxAttempts": 1, "roles": {{"manager": true, "evaluator": true}}}}\n'
        return self.project({'config.json': cfg, **files})

    def hint(self, out):
        return [l for l in out.split('\n') if '롤로 옮길지 볼 PLACES 줄' in l]

    def test_check_and_apply_report_count_of_rows_and_user_roles(self):
        wr = self.project_at(10, {'PLACES.md': self.places(self.ROW_A, self.ROW_B),
                                  'roles/frontend.md': self.FRONTEND})
        checked = self.run_script('check', wr)
        self.assertEqual(len(self.hint(checked.stdout)), 1, checked.stdout)
        self.assertIn('롤로 옮길지 볼 PLACES 줄 2개 (사용자 롤 1개', checked.stdout)
        applied = self.run_script('apply', wr)
        self.assertEqual(applied.returncode, 0, applied.stdout)
        self.assertIn('롤로 옮길지 볼 PLACES 줄 2개 (사용자 롤 1개', applied.stdout)

    def test_script_does_not_move_rows_or_touch_user_role(self):
        wr = self.project_at(10, {'PLACES.md': self.places(self.ROW_A), 'roles/frontend.md': self.FRONTEND})
        self.run_script('apply', wr)
        self.assertEqual(self.text(wr, 'roles/frontend.md'), self.FRONTEND)
        self.assertIn(self.ROW_A, self.text(wr, 'PLACES.md').split('\n'))

    def test_no_hint_without_user_role(self):
        wr = self.project_at(10, {'PLACES.md': self.places(self.ROW_A)})
        self.assertEqual(self.hint(self.run_script('check', wr).stdout), [])

    def test_manager_and_evaluator_files_are_not_user_roles(self):
        wr = self.project_at(10, {'PLACES.md': self.places(self.ROW_A),
                                  'roles/manager.md': '---\nname: manager\n---\n\n# 프로젝트별 규칙\n',
                                  'roles/evaluator.md': '---\nname: evaluator\n---\n\n# 프로젝트별 규칙\n'})
        self.assertEqual(self.hint(self.run_script('check', wr).stdout), [])

    def test_no_hint_without_data_rows(self):
        wr = self.project_at(10, {'PLACES.md': self.places(), 'roles/frontend.md': self.FRONTEND})
        self.assertEqual(self.hint(self.run_script('check', wr).stdout), [])

    def test_no_hint_when_project_already_at_template_version(self):
        wr = self.project_at(TEMPLATE_VERSION, {'PLACES.md': self.places(self.ROW_A),
                                                'roles/frontend.md': self.FRONTEND})
        checked = self.run_script('check', wr)
        self.assertEqual(checked.returncode, 1, checked.stdout)
        self.assertEqual(self.hint(checked.stdout), [])


if __name__ == '__main__':
    unittest.main()
