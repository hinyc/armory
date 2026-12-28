#!/usr/bin/env python3
"""upgrade.py의 DECISIONS 머리말(3행) 교체 테스트. 실행: python3 -m unittest skills/war-room/scripts/test_upgrade.py

`claude plugin test .`는 mod(hooks) 테스트만 돌리고 파일·프로세스를 쓸 수 없어서 이 테스트는 따로 돌린다.
옛 문구는 템플릿 13판까지의 3행이다 (8판 이하, 9판, 11판, 12판, 13판). 새 문구는 현재 템플릿에서 읽는다.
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
OLD_MANAGER_13 = (
    '> 되돌리기 어렵거나 나중에 "왜 이렇게 했지?"가 나올 결정만 적는다. 지금 상태를 보는 문서다. 이 프로젝트에 실제로 관련 있거나 영향을 주는 내용만 적고, 같은 내용은 최신 것만 남긴다. 이력은 git log와 archive에서 본다 (war-room 스킬 references/state-docs.md 0절). 새 항목은 위에 추가한다. 쓰기 전에 같은 주제 항목을 제목으로 1차 비교하고, 걸린 후보만 haiku 에이전트로 내용을 비교한다 (war-room 스킬 `references/state-docs.md` 6절). 전부 뒤집힌 항목은 지우고, 일부만 바뀌면 지금 유효한 규칙 전체를 새 항목으로 써서 옛 항목을 지우고, 조건이 달라 둘 다 맞는 항목은 `- 상황: <조건> → <결정>` 줄로 나눠 한 항목에 적고, 같은 주제로 이어진 항목은 하나로 합친다. 남은 항목에 과거 결정·대체 이력을 쓰지 않고, 옛 내용은 `git log -p`로 찾는다. 지운 항목을 가리키는 문장은 고친다. `점검할 결정`에 걸린 항목은 점검이 끝날 때까지 지우지 않는다.')
OLD_COMMANDER_13 = (
    '> 감독 쪽 결정(사용자 결정, 위임받은 권한, 감독이 정한 되돌릴 수 있는 결정과 결정 ID)의 원본이다. 감독 롤 pm(`commander/roles/pm.md`)만 쓴다. 지금 상태를 보는 문서다. 이 프로젝트에 실제로 관련 있거나 영향을 주는 내용만 적고, 같은 내용은 최신 것만 남긴다. 이력은 git log와 archive에서 본다 (war-room 스킬 references/state-docs.md 0절). 새 항목은 위에 추가한다. 쓰기 전에 같은 주제 항목을 제목으로 1차 비교하고, 걸린 후보는 감독이 haiku 에이전트로 내용을 비교해 판정한다 (war-room 스킬 `references/state-docs.md` 6절). 전부 뒤집힌 항목은 지우고, 일부만 바뀌면 지금 유효한 규칙 전체를 새 항목으로 써서 옛 항목을 지우고, 조건이 달라 둘 다 맞는 항목은 `- 상황: <조건> → <결정>` 줄로 나눠 한 항목에 적고, 같은 주제로 이어진 항목은 하나로 합친다. 남은 항목에 과거 결정·대체 이력을 쓰지 않고, 옛 내용은 `git log -p`로 찾는다. 지운 항목을 가리키는 문장은 고친다. 점검이 남은 결정(결정 ID가 `war-room/COMMAND.md` `## 점검할 결정`에 걸린 항목)은 점검이 끝날 때까지 지우지 않는다. 보드 `## 점검할 결정`에는 `결정 ID · 제목 · 대상 지시 ID` 한 줄만 건다 (원문은 이 파일). 작업 세션 매니저의 `war-room/DECISIONS.md`와 다른 파일이다. 크기 정리는 `war-room-commander` 스킬 6절.')
OLD_LESSONS_13 = (
    '> 지금 상태를 보는 문서다. 이 프로젝트에 실제로 관련 있거나 영향을 주는 내용만 적고, 같은 내용은 최신 것만 남긴다. 이력은 git log와 archive에서 본다 (war-room 스킬 references/state-docs.md 0절). 작업하다 막힌 것, 다음에 같은 실수를 안 하려면 알아야 할 것을 적는다. 롤 문서에 반영했거나 더는 맞지 않으면 archive/로 옮긴다. 계속 알아야 할 이유가 남은 항목은 반영한 뒤에도 둔다.')
OLD_PLACES_STATE_13 = (
    '* 지금 상태를 보는 문서다. 이 프로젝트에 실제로 관련 있거나 영향을 주는 내용만 적고, 같은 내용은 최신 것만 남긴다. 이력은 git log와 archive에서 본다 (war-room 스킬 references/state-docs.md 0절).')
OLD_STATUS_13 = (
    '> 지금 상태를 보는 문서다. 이 프로젝트에 실제로 관련 있거나 영향을 주는 내용만 적고, 같은 내용은 최신 것만 남긴다. 이력은 git log와 archive에서 본다 (war-room 스킬 references/state-docs.md 0절). 진행도·문제·막힌 이유·하고 있는 일을 적고 끝난 일은 지운다. 매니저가 작업이 끝날 때마다 바뀐 절만 고친다. 통째로 다시 쓰지 않는다.')
ROW = '- 주문 명세(명세서) · 문서 · 주소=https://example.com/order, 도구=웹 · 주문을 바꿀 때 · 2026-01-05'


def old_places_template(*rows, before_rules=(), extra_rules=()):
    """템플릿 14·15판의 PLACES.md(규칙 본문 + `---` + 장소 줄). git 이력의 마지막 규칙 본문 판을 쓴다."""
    repo = os.path.dirname(SKILLS)
    rel = 'skills/war-room/template/PLACES.md'
    shown = subprocess.run(['git', '-C', repo, 'show', f'cf30eda:{rel}'], capture_output=True, text=True, check=True)
    lines = shown.stdout.split('\n')
    lines[2:2] = list(before_rules)
    end = lines.index('---')
    lines[end:end] = list(extra_rules)
    text = '\n'.join(lines)
    return text.replace('## 파일·폴더\n\n* 없음', '## 파일·폴더\n\n' + '\n'.join(rows)) if rows else text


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
NEW_LESSONS = new_head('war-room', 'template', 'LESSONS.md')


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


OLD_RULES_HEAD = '여기에 이 프로젝트에서 매니저가 지킬 규칙을 적는다. 예:'
OLD_RULES_TEST = '- 모든 작업은 끝나기 전에 `pnpm test`를 돌린다'
OLD_RULES_COMMITS = ('- 커밋 메시지는 `feat:`·`fix:` 형식으로 쓴다', '- 커밋은 사용자가 요청할 때만 한다')


def old_manager(*rules):
    return '\n'.join(['---', 'name: manager', '---', '', '# 역할', '', '메인 세션이 맡는다. 서브에이전트로 띄우지 않는다.', '',
                      '# 프로젝트별 규칙', '', *rules, ''])


class ManagerRulesTest(ScriptCase):
    def apply(self, text):
        wr = self.project({'config.json': '{"templateVersion": 15, "roles": {}}\n', 'roles/manager.md': text})
        check = self.run_script('check', wr)
        self.assertEqual(self.text(wr, 'roles/manager.md'), text)
        result = self.run_script('apply', wr)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return check.stdout, self.text(wr, 'roles/manager.md')

    def test_untouched_example_is_replaced_by_new_section(self):
        with open(os.path.join(SKILLS, 'war-room', 'template', 'roles', 'manager.md'), encoding='utf-8') as f:
            template = f.read()
        for commit in OLD_RULES_COMMITS:
            out, after = self.apply(old_manager(OLD_RULES_HEAD, '', OLD_RULES_TEST, commit))
            self.assertIn('예시만 있는', out)
            self.assertEqual(after.rstrip('\n'), template.rstrip('\n'))

    def test_user_rules_are_kept_once(self):
        rules = (OLD_RULES_HEAD, '', OLD_RULES_TEST, OLD_RULES_COMMITS[0], '- 배포는 금요일에 하지 않는다')
        out, after = self.apply(old_manager(*rules))
        self.assertNotIn('예시만 있는', out)
        self.assertEqual(after.split('# 프로젝트별 규칙\n\n')[-1], '\n'.join(rules) + '\n')
        self.assertNotIn('## 프로젝트 한눈에', after)

    def test_moved_line_goes_after_new_section(self):
        text = old_manager(OLD_RULES_HEAD, '', OLD_RULES_TEST, OLD_RULES_COMMITS[1]).replace(
            '띄우지 않는다.', '띄우지 않는다.\n직접 더한 윗줄 규칙')
        _, after = self.apply(text)
        self.assertNotIn(OLD_RULES_TEST, after)
        self.assertTrue(after.endswith('- (템플릿 반영 때 옮김) 직접 더한 윗줄 규칙\n'))
        self.assertEqual(after.count('## 지킬 것'), 1)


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


class Upgrade13To14Test(ScriptCase):
    """템플릿 13 → 14: archive 폐지 머리말·maxAttempts 기본값 1 → 2. 사용자 글과 archive/ 폴더는 건드리지 않는다."""

    CFG = '{"templateVersion": 13, "maxAttempts": %s, "roles": {"manager": true, "evaluator": true}}\n'
    ENTRY = '\n## 2026-01-01 · [war-room] 사용자 항목\n- 결정: 우리 팀 결정\n'
    LESSONS_BODY = '\n## 2026-01-02 · manager · 사용자 교훈\n- 겪은 일·해결: 우리 팀 교훈\n'

    def v13_project(self, attempts=1, extra=None):
        files = {
            'config.json': self.CFG % attempts,
            'DECISIONS.md': decisions('# 결정 로그', OLD_MANAGER_13) + self.ENTRY,
            'commander/DECISIONS.md': decisions('# 감독 결정 로그', OLD_COMMANDER_13),
            'LESSONS.md': '# 시행착오\n\n' + OLD_LESSONS_13 + '\n' + self.LESSONS_BODY,
            'STATUS.md': '# 현재 상황\n\n' + OLD_STATUS_13 + '\n\n갱신: -\n\n## 진행 중\n\n- 없음\n',
        }
        return self.project({**files, **(extra or {})})

    def tree(self, wr):
        out = {}
        for base, _, names in os.walk(wr):
            for name in names:
                path = os.path.join(base, name)
                with open(path, 'rb') as f:
                    out[os.path.relpath(path, wr)] = f.read()
        return out

    def test_template_has_no_manager_archive(self):
        template = os.path.join(SKILLS, 'war-room', 'template')
        self.assertFalse(os.path.exists(os.path.join(template, 'archive')))
        for rel in ('DECISIONS.md', 'LESSONS.md', 'STATUS.md', 'PLACES.md'):
            with open(os.path.join(template, rel), encoding='utf-8') as f:
                self.assertNotIn('archive/', f.read().split('\n## ')[0], rel)

    def test_v13_manager_head_is_swapped_and_entries_kept(self):
        self.assertNotEqual(NEW_MANAGER, OLD_MANAGER_13)
        wr = self.v13_project()
        applied = self.run_script('apply', wr)
        self.assertEqual(applied.returncode, 0, applied.stdout)
        self.assertIn('✓ DECISIONS.md 머리말 3행만 바뀜', applied.stdout)
        self.assertEqual(self.text(wr, 'DECISIONS.md'),
                         decisions('# 결정 로그', NEW_MANAGER) + self.ENTRY)
        self.assertNotIn('archive', NEW_MANAGER)

    def test_v13_commander_head_follows_the_commander_template(self):
        wr = self.v13_project()
        applied = self.run_script('apply', wr)
        self.assertEqual(applied.returncode, 0, applied.stdout)
        self.assertEqual(self.text(wr, 'commander/DECISIONS.md'), decisions('# 감독 결정 로그', NEW_COMMANDER))

    def test_v13_lessons_head_is_swapped_and_entries_kept(self):
        wr = self.v13_project()
        applied = self.run_script('apply', wr)
        self.assertIn('✓ LESSONS.md 머리말 3행만 바뀜', applied.stdout)
        text = self.text(wr, 'LESSONS.md')
        self.assertEqual(text, '# 시행착오\n\n' + NEW_LESSONS + '\n' + self.LESSONS_BODY)
        self.assertNotEqual(NEW_LESSONS, OLD_LESSONS_13)

    def test_v13_status_head_loses_archive(self):
        wr = self.v13_project()
        self.run_script('apply', wr)
        text = self.text(wr, 'STATUS.md')
        self.assertNotIn('archive', text)
        self.assertIn('## 진행 중', text)

    def test_max_attempts_1_moves_to_2_and_is_reported(self):
        wr = self.v13_project(attempts=1)
        checked = self.run_script('check', wr)
        self.assertIn('config.json: maxAttempts 1 → 2', checked.stdout)
        self.assertIn('"maxAttempts": 1', self.text(wr, 'config.json'))
        applied = self.run_script('apply', wr)
        self.assertIn('config.json: maxAttempts 1 → 2', applied.stdout)
        cfg = json.loads(self.text(wr, 'config.json'))
        self.assertEqual((cfg['templateVersion'], cfg['maxAttempts']), (TEMPLATE_VERSION, 2))
        self.assertEqual(cfg['roles'], {'manager': True, 'evaluator': True})

    def test_max_attempts_other_values_are_the_users(self):
        for value in (2, 3, 5):
            wr = self.v13_project(attempts=value)
            applied = self.run_script('apply', wr)
            self.assertNotIn('maxAttempts', applied.stdout)
            self.assertEqual(json.loads(self.text(wr, 'config.json'))['maxAttempts'], value)

    def test_max_attempts_1_on_v14_is_the_users(self):
        wr = self.project({'config.json': '{"templateVersion": 14, "maxAttempts": 1, "roles": {}}\n'})
        applied = self.run_script('apply', wr)
        self.assertNotIn('maxAttempts 1 → 2', applied.stdout)
        self.assertEqual(json.loads(self.text(wr, 'config.json'))['maxAttempts'], 1)

    def test_old_v3_value_3_still_moves_to_the_template_default(self):
        wr = self.project({'config.json': '{"templateVersion": 3, "maxAttempts": 3, "roles": {}}\n'})
        self.run_script('apply', wr)
        self.assertEqual(json.loads(self.text(wr, 'config.json'))['maxAttempts'], 2)

    def test_edited_heads_are_kept(self):
        wr = self.v13_project(extra={
            'DECISIONS.md': decisions('# 결정 로그', OLD_MANAGER_13 + ' 우리 팀 규칙.'),
            'LESSONS.md': '# 시행착오\n\n' + OLD_LESSONS_13 + ' 우리 팀 규칙.\n'})
        applied = self.run_script('apply', wr)
        self.assertIn('DECISIONS.md: 머리말 그대로 둠', applied.stdout)
        self.assertIn('LESSONS.md: 머리말 그대로 둠', applied.stdout)
        self.assertEqual(self.text(wr, 'DECISIONS.md'), decisions('# 결정 로그', OLD_MANAGER_13 + ' 우리 팀 규칙.'))

    def test_existing_archive_folder_is_kept_with_notice(self):
        wr = self.v13_project(extra={'archive/2026-01.md': '# 옛 기록\n', 'archive/.gitkeep': ''})
        applied = self.run_script('apply', wr)
        self.assertEqual(applied.returncode, 0, applied.stdout)
        self.assertIn('archive/: 그대로 둠', applied.stdout)
        self.assertIn('지워도 된다', applied.stdout)
        self.assertEqual(self.text(wr, 'archive/2026-01.md'), '# 옛 기록\n')
        self.assertTrue(os.path.exists(os.path.join(wr, 'archive', '.gitkeep')))

    def test_no_archive_notice_without_archive_folder(self):
        wr = self.v13_project()
        self.assertNotIn('archive/', self.run_script('check', wr).stdout)

    def test_commander_archive_is_not_touched(self):
        wr = self.v13_project(extra={'commander/archive/2026-01.md': '# 감독 옛 기록\n'})
        applied = self.run_script('apply', wr)
        self.assertNotIn('archive/: 그대로 둠', applied.stdout)
        self.assertEqual(self.text(wr, 'commander/archive/2026-01.md'), '# 감독 옛 기록\n')

    def test_second_run_changes_nothing(self):
        wr = self.v13_project(extra={'PLACES.md': old_places_template(ROW), 'archive/2026-01.md': '# 옛 기록\n'})
        self.run_script('apply', wr)
        after_first = self.tree(wr)
        second = self.run_script('apply', wr)
        self.assertEqual(second.returncode, 0, second.stdout)
        self.assertNotIn('maxAttempts', second.stdout)
        self.assertNotIn('머리말 3행만 바뀜', second.stdout)
        self.assertEqual(self.tree(wr), after_first)
        self.assertEqual(self.run_script('check', wr).returncode, 1)


class Upgrade14To15Test(ScriptCase):
    def test_pm_approval_rule_is_replaced_and_project_rules_are_kept(self):
        pm_path = 'commander/roles/pm.md'
        old_rule = '- 승인 줄 없이 `commander/commander.md`·`commander/roles/*.md` 고치기, 승인된 문장 밖으로 넓혀 고치기'
        project_rules = '# 프로젝트별 규칙\n\n- 담당자가 보고를 확인한다.\n'
        old_pm = f'---\nname: pm\nmodel: haiku\n---\n\n# 하지 않는 일\n\n{old_rule}\n\n{project_rules}'
        wr = self.project({
            'config.json': '{"templateVersion": 14, "roles": {"commander": true}}\n',
            pm_path: old_pm,
        })

        checked = self.run_script('check', wr)
        self.assertEqual(checked.returncode, 0, checked.stdout)
        self.assertNotIn('옮길 사용자 문장', checked.stdout)
        self.assertEqual(self.text(wr, pm_path), old_pm)

        applied = self.run_script('apply', wr)
        self.assertEqual(applied.returncode, 0, applied.stdout)
        self.assertEqual(json.loads(self.text(wr, 'config.json'))['templateVersion'], TEMPLATE_VERSION)
        new_pm = self.text(wr, pm_path)
        self.assertNotIn(old_rule, new_pm)
        self.assertIn('references/records.md', new_pm)
        self.assertIn('model: standard', new_pm)
        self.assertTrue(new_pm.endswith(project_rules))


class ModelTier18Test(ScriptCase):
    def test_only_old_defaults_change(self):
        roles = {'roles/evaluator.md': ('haiku', 'advanced'),
                 'commander/roles/pm.md': ('haiku', 'standard'),
                 'commander/roles/po.md': ('sonnet', 'advanced'),
                 'commander/roles/tpm.md': ('sonnet', 'standard')}
        files = {'config.json': '{"templateVersion": 17, "roles": {}}', 'roles/custom.md': 'model: haiku'}
        for path, (old, _) in roles.items():
            files[path] = f'---\nmodel: {old}\n---\n# 프로젝트별 규칙\n- 사용자 규칙\n'
        tally = 'commander/TALLY.md'
        with open(os.path.join(SKILLS, 'war-room-commander', 'template', tally), encoding='utf-8') as f:
            rule = next(line for line in f if line.startswith('> - 제안 기준'))
        old_rule = rule.replace('po에 롤', 'po(sonnet)에 롤')
        files[tally] = old_rule + old_rule.rstrip() + ' 사용자 추가\n'
        wr = self.project(files)
        check = self.run_script('check', wr)
        self.assertEqual(check.returncode, 0, check.stderr)
        for path in files:
            self.assertEqual(self.text(wr, path), files[path])
        result = self.run_script('apply', wr)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        for path, (old, tier) in roles.items():
            self.assertIn(f'model: {old} → model: {tier}', check.stdout)
            self.assertIn(f'model: {tier}\n', self.text(wr, path))
            self.assertTrue(self.text(wr, path).endswith('- 사용자 규칙\n'))
        self.assertEqual(self.text(wr, 'roles/custom.md'), files['roles/custom.md'])
        self.assertEqual(self.text(wr, tally), rule + old_rule.rstrip() + ' 사용자 추가\n')

    def test_explicit_model_kept(self):
        for version, model in ((17, 'custom-model'), (17, 'advanced'), (18, 'haiku')):
            path = 'commander/roles/pm.md'
            wr = self.project({'config.json': json.dumps({'templateVersion': version, 'roles': {}}),
                               path: f'---\nmodel: {model}\n---\n# 프로젝트별 규칙\n'})
            result = self.run_script('apply', wr)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn(f'model: {model}\n', self.text(wr, path))


class ExplicitEvaluator19Test(ScriptCase):
    def test_template_version_is_19(self):
        self.assertEqual(TEMPLATE_VERSION, 19)

    def test_commander_17_replaces_blanket_ban_with_requested_evaluator_exception(self):
        path = 'commander/commander.md'
        ban = '- `war-room/roles/`의 롤(manager 포함) 쓰기: 감독 세션에서는 쓰지 않는다. 감독 쪽에 매니저는 없다'
        project = '# 프로젝트별 규칙\n\n- 감독은 검토 결과를 요약한다.\n'
        old = f'# 하지 않는 일\n\n{ban}\n\n{project}'
        wr = self.project({'config.json': '{"templateVersion": 17, "roles": {}}', path: old})
        check = self.run_script('check', wr)
        self.assertEqual(check.returncode, 0, check.stdout)
        self.assertNotIn('옮길 사용자 문장', check.stdout)
        self.assertEqual(self.text(wr, path), old)
        result = self.run_script('apply', wr)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        updated = self.text(wr, path)
        self.assertNotIn(ban, updated)
        self.assertTrue(updated.endswith(project))
        self.assertTrue(any('roles/evaluator.md' in line and '명시적으로 요청' in line
                            for line in updated.splitlines()))

    def test_replace_18_rules_without_reviving_automatic_checks(self):
        manager = 'roles/manager.md'
        evaluator = 'roles/evaluator.md'
        project = '# 프로젝트별 규칙\n\n- 결과는 한국어로 쓴다.\n'
        old = {
            manager: ('---\nname: manager\n---\n# 역할\n'
                      '요청마다 맡을 곳을 정하고, 결과를 확인하고, 상태를 정리한다. 메인 세션에서 하며 서브에이전트로 띄우지 않는다.\n'),
            evaluator: ('---\nname: evaluator\nmodel: standard\n---\n# 띄우는 때\n'
                        '- (a) 기능 점검이 실패해 2번째 시도로 들어갈 때 (자동이든 사용자가 골랐든)\n'
                        '- (b) 구현 보고의 `모호했던 것`이 요청을 둘 이상으로 읽은 것이고, 되돌리기 어려워 매니저가 고를 수 없을 때만 '
                        '(되돌릴 수 있으면 매니저가 고르고 `정한 것:`으로 알린다. 범위 밖 수정은 조건이 아니다)\n'
                        '- (d) 사용자가 "의도 확인해줘" 또는 "중간 점검해줘"라고 할 때\n'),
        }
        cfg = {'templateVersion': 18, 'roles': {'manager': True, 'evaluator': True}}
        wr = self.project({'config.json': json.dumps(cfg), **{path: text + project for path, text in old.items()}})
        check = self.run_script('check', wr)
        self.assertEqual(check.returncode, 0, check.stdout)
        self.assertNotIn('옮길 사용자 문장', check.stdout)
        self.assertIn('명시적으로 요청할 때만 중간 점검', check.stdout)
        for path, text in old.items():
            self.assertEqual(self.text(wr, path), text + project)
        result = self.run_script('apply', wr)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        for path in old:
            with open(os.path.join(SKILLS, 'war-room', 'template', path), encoding='utf-8') as f:
                upper = f.read().split('\n# 프로젝트별 규칙\n')[0].replace('model: advanced', 'model: standard')
            self.assertEqual(self.text(wr, path), upper + '\n' + project)
        self.assertNotIn('기능 점검이 실패해 2번째 시도로', self.text(wr, evaluator))
        self.assertEqual(self.run_script('check', wr).returncode, 1)


class PlacesMergeTest(ScriptCase):
    def test_only_a_verifiably_newer_commander_row_replaces_current(self):
        for current, incoming, replace in (
            ('미확인', '2025-01-01', False),
            ('2025-01-01', '미확인', False),
            ('2025-01-01', '2025-02-29', False),
            ('2025-01-01', '2025-01-01', False),
            ('2025-01-01', '2025-01-02', True),
        ):
            with self.subTest(current=current, incoming=incoming):
                local = f'- 가이드 · 문서 · 주소=LOCAL, 도구=웹 · 팀 공유 · {current}'
                old = f'- 가이드 · 문서 · 주소=OLD, 도구=웹 · 팀 공유 · {incoming}'
                wr = self.project({'PLACES.md': f'## 문서 URL\n{local}\n',
                                   'commander/PLACES.md': f'## 문서 URL\n{old}\n'})
                result = self.run_script('places', wr)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                rows = self.text(wr, 'PLACES.md').splitlines()
                self.assertIn(old if replace else local, rows)
                self.assertNotIn(local if replace else old, rows)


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


class PlacesBodyTest(ScriptCase):
    """템플릿 16: PLACES.md의 규칙 본문을 새 머리말로 바꾼다. 장소 줄과 사용자 줄은 남긴다."""
    CFG = '{"templateVersion": 15, "roles": {}}\n'
    USER = ('* 우리 팀은 배포 문서를 위키에만 둔다.',
            '| 종류 | 지우는 경우 | 확인 방법 |', '|---|---|---|', '| 배포 문서 | 분기가 끝남 | 위키 확인 |')

    def upgrade(self, places):
        wr = self.project({'config.json': self.CFG, 'PLACES.md': places})
        checked = self.run_script('check', wr)
        self.assertEqual(self.text(wr, 'PLACES.md'), places)
        applied = self.run_script('apply', wr)
        self.assertEqual(applied.returncode, 0, applied.stdout + applied.stderr)
        self.assertNotIn('✗', applied.stdout)
        return wr, checked.stdout, applied.stdout

    def template(self):
        with open(os.path.join(SKILLS, 'war-room', 'template', 'PLACES.md'), encoding='utf-8') as f:
            return f.read()

    def test_template_is_short_and_current(self):
        self.assertLessEqual(len(self.template().encode('utf-8')), 1536)
        wr = self.project({'config.json': self.CFG, 'PLACES.md': self.template()})
        self.assertIn('PLACES.md: 그대로', self.run_script('check', wr).stdout)

    def test_untouched_rules_body_is_removed_and_rows_kept(self):
        wr, checked, applied = self.upgrade(old_places_template(ROW))
        self.assertIn('규칙 본문', checked)
        self.assertEqual(self.text(wr, 'PLACES.md'), self.template().replace(
            '## 파일·폴더\n\n* 없음', '## 파일·폴더\n\n' + ROW))
        self.assertIn('통과', applied)

    def test_user_lines_and_rows_survive(self):
        places = old_places_template(ROW, before_rules=self.USER[:1], extra_rules=('## 우리 팀 규칙', '') + self.USER[1:])
        wr, checked, _ = self.upgrade(places)
        after = self.text(wr, 'PLACES.md').split('\n')
        for line in self.USER + (ROW, '## 우리 팀 규칙'):
            self.assertIn(line, after)
        self.assertNotIn('## 운영 규칙', after)
        self.assertNotIn('## 종류별 위치 규격', after)
        self.assertIn(self.USER[0], checked)
        self.assertLess(after.index(self.USER[0]), after.index('---'))
        again = self.run_script('apply', wr)
        self.assertEqual(again.returncode, 0, again.stdout)
        self.assertEqual(self.text(wr, 'PLACES.md').split('\n'), after)

    def test_edited_rule_keeps_its_section_heading(self):
        places = old_places_template(ROW).replace('* 사용자가 확인한 값만 적는다.', '* 사용자가 확인한 값만 적는다. 팀장 확인도 받는다.')
        wr, _, _ = self.upgrade(places)
        after = self.text(wr, 'PLACES.md')
        self.assertIn('## 운영 규칙\n\n* 사용자가 확인한 값만 적는다. 팀장 확인도 받는다.', after)
        self.assertNotIn('## 줄 형식', after)

    def test_user_level_one_heading_survives(self):
        places = old_places_template(ROW, before_rules=('# 우리 팀 메모', ''))
        wr, _, _ = self.upgrade(places)
        after = self.text(wr, 'PLACES.md').split('\n')
        self.assertIn('# 우리 팀 메모', after)
        self.assertEqual(after.count('# 장소 목록'), 1)

    def test_apply_shows_over_limit_documents(self):
        long = '# 시행착오\n\n## 2000-01-01 · manager · 옛 교훈\n- 겪은 일: x\n'
        wr = self.project({'config.json': self.CFG, 'LESSONS.md': long})
        applied = self.run_script('apply', wr)
        self.assertEqual(applied.returncode, 0, applied.stdout)
        self.assertIn('war-room/LESSONS.md:3 · ', applied.stdout)
        self.assertIn('옛 교훈', self.text(wr, 'LESSONS.md'))


class PlacesFormat17Test(ScriptCase):
    """템플릿 17: 장소 줄이 `이름 · 위치 · 용도 · 꼭 알 것`이다. 옛 형식 줄은 그대로 두고 사용자 줄을 잃지 않는다."""
    ROWS = (ROW,
            '- 주문 저장소(백엔드) · 원격=https://example.com/shop, 기준브랜치=main · 서버를 고칠 때   ',
            '- 테스트 실행(테스트) · `npm test · <경로>` · 코드를 고친 뒤 · 릴리즈 전에는 전체',
            '- 가이드 · docs/guide.md · 화면 작업 전')

    def template_16(self):
        repo = os.path.dirname(SKILLS)
        shown = subprocess.run(['git', '-C', repo, 'show', '9eeec71:skills/war-room/template/PLACES.md'],
                               capture_output=True, text=True, check=True)
        return shown.stdout.replace('## 파일·폴더\n\n* 없음', '## 파일·폴더\n\n' + '\n'.join(self.ROWS))

    def raw(self, wr):
        with open(os.path.join(wr, 'PLACES.md'), 'rb') as f:
            return f.read()

    def test_14_and_16_upgrades_keep_user_rows_byte_for_byte(self):
        sources = {14: old_places_template(*self.ROWS), 16: self.template_16()}
        for version, places in sources.items():
            for eol in ('\n', '\r\n'):
                with self.subTest(version=version, eol=repr(eol)):
                    wr = self.project({'config.json': f'{{"templateVersion": {version}, "roles": {{}}}}\n',
                                       'PLACES.md': places.replace('\n', eol)})
                    applied = self.run_script('apply', wr)
                    self.assertEqual(applied.returncode, 0, applied.stdout + applied.stderr)
                    self.assertNotIn('✗', applied.stdout)
                    after = self.raw(wr)
                    for row in self.ROWS:
                        self.assertEqual(after.count((row + eol).encode('utf-8')), 1, row)
                    self.assertIn('- 이름(부르는 말) · 위치 · 용도 · 꼭 알 것'.encode('utf-8'), after)
                    self.assertNotIn('확인한 날'.encode('utf-8'), after.split(b'## ')[0])
                    self.assertEqual(after.count(b'\r\n'), after.count(b'\n') if eol == '\r\n' else 0)

    def listed(self, rows):
        places = '## 파일·폴더\n\n' + '\n'.join(rows) + '\n'
        wr = self.project({'config.json': '{"templateVersion": 16, "roles": {}}\n', 'PLACES.md': places})
        return self.run_script('check', wr).stdout

    def test_new_format_rows_are_not_listed(self):
        self.assertNotIn('새 형식으로 고칠 줄', self.listed(self.ROWS[1:]))

    def test_old_format_rows_are_listed_as_optional(self):
        out = self.listed(self.ROWS)
        self.assertIn('새 형식으로 고칠 줄 1개 (안 고쳐도 됨', out)
        self.assertIn(ROW, out)

    def test_rows_of_neither_format_are_listed(self):
        bad = ('- 옛 저장소 · 깃 저장소 · https://example.com/a · 때 · 2026-01-05', '- 이름만 · 위치')
        self.assertIn('새 형식으로 고칠 줄 2개', self.listed(bad + self.ROWS[1:]))


class StatusHeadUserLinesTest(ScriptCase):
    """STATUS 머리말은 옛 템플릿 문구인 `>` 줄만 새 머리말로 바꾸고 사용자 `>` 줄은 남긴다."""
    CFG = '{"templateVersion": 13, "roles": {}}\n'
    USER = ('> 우리 팀: 배포 전에는 QA 확인을 받는다.', '> 갱신 담당은 당번이 맡는다.')

    def test_user_quote_lines_survive_and_second_run_changes_nothing(self):
        status = '\n'.join(['# 현재 상황', '', self.USER[0], OLD_STATUS_13, self.USER[1], '',
                            '## 진행 중', '', '- 없음', ''])
        wr = self.project({'config.json': self.CFG, 'STATUS.md': status})
        applied = self.run_script('apply', wr)
        self.assertEqual(applied.returncode, 0, applied.stdout + applied.stderr)
        head = self.text(wr, 'STATUS.md').split('\n## ')[0].split('\n')
        with open(os.path.join(SKILLS, 'war-room', 'template', 'STATUS.md'), encoding='utf-8') as f:
            new = [l for l in f.read().split('\n## ')[0].split('\n') if l.startswith('>')]
        self.assertEqual([l for l in head if l.startswith('>')], [self.USER[0], *new, self.USER[1]])
        first = self.text(wr, 'STATUS.md')
        again = self.run_script('apply', wr)
        self.assertNotIn('머리말 설명 갱신', again.stdout)
        self.assertEqual(self.text(wr, 'STATUS.md'), first)


class PlacesUserDividerTest(ScriptCase):
    """장소 줄 아래에 사용자가 둔 `---`는 구분선이 아니다."""
    CFG = '{"templateVersion": 15, "roles": {}}\n'

    def test_divider_below_rows_keeps_rows_in_their_section(self):
        places = old_places_template(ROW).replace('\n---\n', '\n', 1).rstrip('\n') + '\n\n---\n\n* 우리 팀 메모\n'
        wr = self.project({'config.json': self.CFG, 'PLACES.md': places})
        checked = self.run_script('check', wr)
        self.assertNotIn('남긴 줄', checked.stdout)
        applied = self.run_script('apply', wr)
        self.assertEqual(applied.returncode, 0, applied.stdout + applied.stderr)
        after = self.text(wr, 'PLACES.md')
        self.assertIn('## 파일·폴더\n\n' + ROW, after)
        self.assertNotIn('## 운영 규칙', after)
        self.assertIn('* 우리 팀 메모', after)
        self.run_script('apply', wr)
        self.assertEqual(self.text(wr, 'PLACES.md'), after)

    def test_rows_above_user_divider_still_count_when_merging(self):
        with open(os.path.join(SKILLS, 'war-room', 'template', 'PLACES.md'), encoding='utf-8') as f:
            places = f.read().replace('## 파일·폴더\n\n* 없음', '## 파일·폴더\n\n' + ROW) + '\n---\n'
        wr = self.project({'config.json': self.CFG, 'PLACES.md': places,
                           'commander/PLACES.md': '# 감독 장소 목록\n\n## 파일·폴더\n\n' + ROW + '\n'})
        applied = self.run_script('apply', wr)
        self.assertEqual(applied.returncode, 0, applied.stdout + applied.stderr)
        self.assertEqual(self.text(wr, 'PLACES.md').count(ROW), 1)


if __name__ == '__main__':
    unittest.main()
