#!/usr/bin/env python3
"""upgrade.py의 DECISIONS 머리말(3행) 교체 테스트. 실행: python3 -m unittest skills/war-room/scripts/test_upgrade.py

`claude plugin test .`는 mod(hooks) 테스트만 돌리고 파일·프로세스를 쓸 수 없어서 이 테스트는 따로 돌린다.
옛 문구는 템플릿 8판까지의 3행이다. 새 문구는 현재 템플릿에서 읽는다.
"""
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, 'upgrade.py')
SKILLS = os.path.dirname(os.path.dirname(HERE))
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


NEW_MANAGER = new_head('war-room', 'template', 'DECISIONS.md')
NEW_COMMANDER = new_head('war-room-commander', 'template', 'commander', 'DECISIONS.md')


def decisions(title, head):
    return '\n'.join([title, '', head] + BODY)


class DecisionsHeadTest(unittest.TestCase):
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


if __name__ == '__main__':
    unittest.main()
