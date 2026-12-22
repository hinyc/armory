"""docs.py build: 허브·INDEX.md·문서 HTML 생성, 외부 자원 없음, 상태 라벨, 확인 목록."""
import os
import re
import subprocess
import sys
import unittest

import testkit
from testkit import TempDocsCase, template_doc, write


def with_tldr(text: str, risk: str) -> str:
    return re.sub(r"  리스크: .*", f"  리스크: {risk}", text)


class BuildTest(TempDocsCase):
    def build(self):
        result = self.cli("build")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return result

    def test_build_creates_hub_index_and_doc_pages(self):
        testkit.make_three_kinds(self.docs)
        self.build()
        for rel in ("index.html", "INDEX.md", "design/주문_취소_설계.html",
                    "decisions/핵심_결정.html", "tests/결제_테스트.html"):
            self.assertTrue((self.docs / rel).is_file(), rel)

    def test_build_removes_old_output_after_rename_and_delete(self):
        original = write(self.docs, "design/하위/이전.md", template_doc("design.md", "설계"))
        self.build()

        renamed = original.rename(original.with_name("이후.md"))
        result = self.build()
        self.assertIn("지움: design/하위/이전.html", result.stdout)
        self.assertFalse(original.with_suffix(".html").exists())
        self.assertTrue(renamed.with_suffix(".html").exists())
        self.assertIn("design/", self.read("index.html"))

        renamed.unlink()
        self.build()
        self.assertFalse(renamed.with_suffix(".html").exists())
        self.assertNotIn("설계", self.read("INDEX.md"))

    def test_build_removes_legacy_output_and_preserves_unrelated_html(self):
        original = write(self.docs, "design/이전.md", template_doc("design.md", "설계"))
        self.build()
        generated = self.read("design/이전.html")
        legacy = re.sub(r"(?m)^<!-- doc-keeper generated from .* -->\n", "", generated)
        original.with_suffix(".html").write_text(legacy, encoding="utf-8")
        original.unlink()

        unrelated = {
            "design/직접작성.html": "<!DOCTYPE html>\n<p>직접 작성했다.</p>\n",
            "design/이전_참조.html": legacy,
            "design/복사본.html": generated,
            "raw/이전.html": generated,
        }
        for rel, content in unrelated.items():
            write(self.docs, rel, content)

        self.build()
        self.assertFalse(original.with_suffix(".html").exists())
        for rel, content in unrelated.items():
            self.assertEqual(self.read(rel), content)

    def test_build_preserves_generated_html_reached_through_symlinks(self):
        original = write(self.docs, "design/원본.md", template_doc("design.md", "설계"))
        self.build()
        original.unlink()
        generated = original.with_suffix(".html")
        target = generated.rename(self.docs.parent / "원본.html")
        generated.symlink_to(target)

        self.build()
        self.assertTrue(generated.is_symlink())
        self.assertTrue(target.is_file())

    def test_build_refuses_to_overwrite_manual_html_at_document_path(self):
        write(self.docs, "design/설계.md", template_doc("design.md", "설계"))
        write(self.docs, "design/설계.html", "<p>직접 작성했다.</p>")

        result = self.cli("build")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("design/설계.html", result.stdout)
        self.assertEqual(self.read("design/설계.html"), "<p>직접 작성했다.</p>")
        self.assertFalse((self.docs / "index.html").exists())

    def test_build_refuses_symlink_outputs_before_writing(self):
        write(self.docs, "design/설계.md", template_doc("design.md", "설계"))
        target = write(self.docs.parent, "outside", "{}")
        for rel in ("index.html", "INDEX.md", ".doc-keeper.json", "raw/.gitignore"):
            with self.subTest(rel=rel):
                link = self.docs / rel
                link.parent.mkdir(exist_ok=True)
                link.symlink_to(target)
                result = self.cli("build")
                self.assertEqual(result.returncode, 1, result.stdout)
                self.assertIn(rel, result.stdout)
                self.assertEqual(target.read_text(), "{}")
                self.assertFalse((self.docs / "design/설계.html").exists())
                link.unlink()

    def test_build_preserves_other_hard_links(self):
        target = write(self.docs.parent, "outside", "original")
        os.link(target, self.docs / "index.html")
        self.build()
        self.assertEqual(target.read_text(), "original")
        self.assertNotEqual(self.read("index.html"), "original")

    def test_build_after_case_only_rename(self):
        original = write(self.docs, "design/abc.md", template_doc("design.md", "설계"))
        self.build()
        original.rename(original.with_name("ABC.md"))
        self.build()
        self.assertIn("generated from design/ABC.md", self.read("design/ABC.html"))
        self.assertEqual(sorted(p.name for p in original.parent.glob("*.html")), ["ABC.html"])

    def test_build_scaffolds_config_and_raw_gitignore(self):
        self.build()
        self.assertEqual(self.read("raw/.gitignore"), "*\n!.gitignore\n")
        self.assertIn('"raw_retention_days": 14', self.read(".doc-keeper.json"))

    def test_build_in_empty_project_creates_docs_folder(self):
        target = self.docs.parent / "새프로젝트" / "docs"
        result = testkit.run_cli("build", str(target))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("확인할 것이 없다", (target / "index.html").read_text(encoding="utf-8"))

    def test_build_keeps_existing_config_and_gitignore(self):
        write(self.docs, ".doc-keeper.json", '{"raw_retention_days": 3}')
        write(self.docs, "raw/.gitignore", "직접\n")
        self.build()
        self.assertEqual(self.read(".doc-keeper.json"), '{"raw_retention_days": 3}')
        self.assertEqual(self.read("raw/.gitignore"), "직접\n")

    def test_generated_html_has_no_fetch_or_external_urls(self):
        testkit.make_three_kinds(self.docs)
        self.build()
        for path in self.docs.rglob("*.html"):
            text = path.read_text(encoding="utf-8")
            self.assertIsNone(re.search(r"fetch\(|https?://", text), path.name)
            self.assertNotIn("{{", text, path.name)
            self.assertNotIn("<link", text)
            self.assertNotRegex(text, r"<script[^>]+src=")

    def test_hub_shows_underscore_titles_and_status_labels(self):
        testkit.make_three_kinds(self.docs)
        write(self.docs, "architecture/검토_구조.md", template_doc("architecture.md", "검토_구조", **{"status: draft ": "status: reviewed "}))
        self.build()
        hub = self.read("index.html")
        for needle in ("주문_취소_설계", "핵심_결정", "[AI-DRAFT]", "[REVIEWED]", "[FINAL]"):
            self.assertIn(needle, hub)

    def test_doc_page_links_back_to_hub_and_shows_tldr(self):
        write(self.docs, "design/주문_취소_설계.md", template_doc("design.md", "주문_취소_설계"))
        self.build()
        page = self.read("design/주문_취소_설계.html")
        self.assertIn('href="../index.html"', page)
        self.assertIn("결론을 적었다", page)
        self.assertNotIn("type: design", page)

    def test_unconfirmed_on_final_goes_to_attention_list(self):
        text = template_doc("decision.md", "핵심_결정", **{"status: draft ": "status: final "})
        text = with_tldr(text, "없음").replace('unconfirmed: ""', "unconfirmed: 결정 3번 문구를 AI가 고침")
        write(self.docs, "decisions/핵심_결정.md", text)
        self.build()
        hub = self.read("index.html")
        self.assertIn("확인할 것 (1)", hub)
        self.assertIn("문서 변경 확인", hub)
        self.assertIn("결정 3번 문구를 AI가 고침", hub)
        self.assertIn("결정 3번 문구를 AI가 고침", self.read("decisions/핵심_결정.html"))
        self.assertIn("확인 필요(unconfirmed)", self.read("INDEX.md"))

    def test_unconfirmed_on_non_final_is_ignored(self):
        text = with_tldr(template_doc("design.md", "a"), "없음").replace('unconfirmed: ""', "unconfirmed: 무시")
        write(self.docs, "design/a.md", text)
        self.build()
        self.assertIn("확인할 것 (0)", self.read("index.html"))
        self.assertNotIn("확인 필요(unconfirmed)", self.read("INDEX.md"))

    def reviewed_with(self, name, unconfirmed, status="reviewed", folder="design", doc="design.md"):
        text = template_doc(doc, name, **{"status: draft ": f"status: {status} "})
        write(self.docs, f"{folder}/{name}.md", text.replace('unconfirmed: ""', f"unconfirmed: {unconfirmed}"))

    def test_unconfirmed_on_reviewed_goes_to_attention_list_and_index(self):
        self.reviewed_with("검토본", "2절 표를 AI가 고침")
        self.build()
        hub = self.read("index.html")
        self.assertIn("확인할 것 (1)", hub)
        self.assertIn("문서 변경 확인", hub)
        self.assertIn("2절 표를 AI가 고침", hub)
        self.assertIn("[REVIEWED]", hub)
        self.assertIn("확인 필요(unconfirmed): 2절 표를 AI가 고침", self.read("INDEX.md"))
        self.assertIn("2절 표를 AI가 고침", self.read("design/검토본.html"))

    def test_unconfirmed_on_draft_and_archived_is_not_listed(self):
        self.reviewed_with("초안", "무시", status="draft")
        self.reviewed_with("보관", "무시", status="archived")
        self.build()
        self.assertIn("확인할 것 (0)", self.read("index.html"))
        self.assertNotIn("확인 필요(unconfirmed)", self.read("INDEX.md"))
        self.assertNotIn("확인 필요", self.read("design/초안.html").split("<main")[1])

    def test_reviewed_with_empty_unconfirmed_is_not_listed(self):
        self.reviewed_with("검토본", '""')
        self.build()
        self.assertIn("확인할 것 (0)", self.read("index.html"))
        self.assertNotIn("확인 필요(unconfirmed)", self.read("INDEX.md"))

    def test_reviewed_and_final_unconfirmed_both_listed(self):
        self.reviewed_with("검토본", "검토본 수정")
        self.reviewed_with("확정본", "확정본 수정", status="final")
        self.build()
        hub = self.read("index.html")
        self.assertIn("확인할 것 (2)", hub)
        self.assertIn("확정본 수정", hub)
        self.assertIn("검토본 수정", hub)
        self.assertEqual(self.read("INDEX.md").count("확인 필요(unconfirmed)"), 2)

    def test_hub_text_does_not_call_reviewed_change_final_only(self):
        self.reviewed_with("검토본", "수정")
        self.build()
        self.assertNotIn("확정 문서 변경", self.read("index.html"))

    def test_final_without_unconfirmed_and_no_risk_is_not_listed(self):
        text = with_tldr(template_doc("decision.md", "핵심_결정", **{"status: draft ": "status: final "}), "없음")
        write(self.docs, "decisions/핵심_결정.md", text)
        self.build()
        self.assertIn("확인할 것 (0)", self.read("index.html"))

    def test_draft_risk_is_listed_and_no_risk_is_not(self):
        write(self.docs, "design/위험.md", with_tldr(template_doc("design.md", "위험"), "결제 연동 미확인"))
        write(self.docs, "design/안전.md", with_tldr(template_doc("design.md", "안전"), "없음"))
        self.build()
        hub = self.read("index.html")
        self.assertIn("확인할 것 (1)", hub)
        self.assertIn("결제 연동 미확인", hub)

    def test_test_counts_in_hub_and_index_and_failures_listed(self):
        rows = "| ID | 항목 | 결과 | 비고 |\n|---|---|---|---|\n| T1 | a | 통과 | |\n| T2 | b | 통과 | |\n| T3 | c | 실패 | |\n| T4 | d | 미실행 | |\n"
        text = template_doc("test-items.md", "결제_테스트").split("| ID")[0] + rows
        write(self.docs, "tests/결제_테스트.md", with_tldr(text, "없음"))
        self.build()
        hub = self.read("index.html")
        self.assertIn('<td class="num ok-t">2</td><td class="num bad-t">1</td>', hub)
        self.assertIn("테스트 실패", hub)
        self.assertIn("통과 2 · 실패 1 · 보류 0 · 미실행 1", self.read("INDEX.md"))
        self.assertIn('<span class="badge bad">실패</span>', self.read("tests/결제_테스트.html"))

    def test_memo_has_no_html_but_appears_in_hub_and_index(self):
        write(self.docs, "memo/테스트_진행.md", template_doc("memo.md", "테스트_진행"))
        self.build()
        self.assertFalse((self.docs / "memo/테스트_진행.html").exists())
        self.assertIn("테스트_진행", self.read("index.html"))
        self.assertIn("memo (AI 작업 메모)", self.read("INDEX.md"))

    def test_links_from_config_appear_in_hub(self):
        write(self.docs, ".doc-keeper.json", '{"links": [{"title": "화면설계서", "path": "../screen-spec/index.html"}]}')
        self.build()
        self.assertIn('href="../screen-spec/index.html"', self.read("index.html"))

    def test_raw_files_are_counted_but_not_read(self):
        write(self.docs, "raw/로그.txt", "<script>x</script>")
        self.build()
        self.assertIn("raw 파일 1", self.read("index.html"))
        self.assertNotIn("<script>x", self.read("index.html"))

    def test_body_html_is_escaped_in_page(self):
        text = template_doc("design.md", "a") + "\n<script>alert(1)</script>\n"
        write(self.docs, "design/a.md", text)
        self.build()
        self.assertNotIn("<script>alert", self.read("design/a.html"))

    def test_build_refuses_when_check_fails_and_writes_nothing(self):
        write(self.docs, "design/공백 이름.md", template_doc("design.md", "a"))
        result = self.cli("build")
        self.assertEqual(result.returncode, 1)
        self.assertIn("공백 이름.md", result.stdout)
        self.assertFalse((self.docs / "index.html").exists())

    def test_missing_template_dir_is_error(self):
        result = testkit.run_cli("build", str(self.docs), "--template-dir", str(self.docs / "없음"))
        self.assertEqual(result.returncode, 2)

    def test_hub_and_page_templates_match_base_css(self):
        result = subprocess.run(
            [sys.executable, str(testkit.SYNC_BASE), "--check",
             str(testkit.TEMPLATE / "hub.html"), str(testkit.TEMPLATE / "doc.html")],
            capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == "__main__":
    unittest.main()
