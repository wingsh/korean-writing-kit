#!/usr/bin/env python3
"""korean-writing-kit 핵심 스크립트 회귀 테스트 스위트."""

import io
import subprocess
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import eval_korean
import compose_prompt


class TestEvalKorean(unittest.TestCase):
    def _run_analyze(self, text: str, genre: str = "sports-blog") -> dict:
        buf = io.StringIO()
        with redirect_stdout(buf):
            return eval_korean.analyze(text, genre)

    def test_no_space_periods_and_decimals(self):
        """B1: 공백 없는 마침표는 분리하고, 소수점(8.5)과 말줄임표(...)는 보존한다."""
        text = "평점 8.5점을 넣었다.경기는 2대 1로 끝났다.팬들은 열광했다."
        res = self._run_analyze(text, "sports-blog")
        self.assertEqual(res["unit_count"], 3)

    def test_ellipsis_not_over_split(self):
        """B1 보완: 말줄임표(...)가 마침표 3개로 쪼개지지 않는다."""
        text = "그 순간 정적이 흘렀다...관중석이 조용해졌다."
        res = self._run_analyze(text, "sports-blog")
        self.assertEqual(res["unit_count"], 2)

    def test_preview_phrases_detected(self):
        """G1: 예고문('본 글에서는', '살펴보자')이 탐지된다."""
        text = "본 글에서는 핵심 원인을 살펴보자. 실제 기록은 다음과 같다."
        res = self._run_analyze(text, "blog")
        hits = res["pattern_hits"]["예고문·안내틀 (본 글에서는/살펴보자 등)"]
        self.assertGreaterEqual(hits, 3)

    def test_consecutive_negative_contrast(self):
        """B7: 'A도 아니었다. B도 아니었다.' 연속 부정 대조가 탐지된다."""
        text = "행운이 아니었다. 우연이 아니었다. 철저한 준비의 결과였다."
        res = self._run_analyze(text, "sports-blog")
        self.assertEqual(res["neg_contrast_pairs"], 1)

    def test_geot_gata_ratio_alert(self):
        """G2: '~것 같다' 비중이 15%를 넘으면 경고가 출력된다."""
        text = (
            "컨디션이 좋은 것 같다. 수비가 안정적인 것 같다. "
            "오늘 경기는 유리한 것 같다. 벤치 분위기도 괜찮다. "
            "전반전은 무난하게 끝났다."
        )
        res = self._run_analyze(text, "sports-blog")
        self.assertEqual(res["geot_gata_count"], 3)
        self.assertTrue(any("~것 같다" in n for n in res["notes"]))

    def test_nominalization_detected(self):
        """G8: 사물 주어·명사화 표현이 탐지된다."""
        text = "이 시스템은 빠른 검증을 가능하게 한다. 팀은 추가 검토를 진행한다."
        res = self._run_analyze(text, "blog")
        hits = res["pattern_hits"]["사물 주어·명사화 틀 (가능하게 하/진행한다 등)"]
        self.assertEqual(hits, 2)

    def test_ai_demonstratives_detected(self):
        """G4: 문두 '이는/이러한/이에'가 별도로 집계된다."""
        text = "이는 중요한 변화다. 이러한 흐름은 계속된다. 이에 구단도 움직였다."
        res = self._run_analyze(text, "sports-blog")
        self.assertEqual(res["ai_demo_count"], 3)

    def test_inline_links_counted_before_markdown_strip(self):
        """B6 & G7: 마크다운 링크는 정제 전에 집계되고, 본문 길이에서는 URL이 제거된다."""
        text = "자세한 내용은 [원문 기사](https://example.com/very-long-url-path)에서 확인했다."
        res = self._run_analyze(text, "sports-blog")
        self.assertEqual(res["inline_link_count"], 1)
        self.assertLess(res["body_chars"], 35)

    def test_header_excluded_from_both_counts_and_patterns(self):
        """헤더(#)에 들어 있는 AI 어휘는 본문 검사에서 제외된다."""
        text = "# 팀 승리를 견인한 경기\n김 선수는 4쿼터에 집중력을 유지했다."
        res = self._run_analyze(text, "sports-blog")
        self.assertEqual(res["unit_count"], 1)
        self.assertEqual(res["pattern_hits"]["과잉 한자 동사 (견인·도모·제고 등)"], 0)

    def test_missing_file_clean_cli_error(self):
        """B2: 없는 파일 경로를 주면 traceback 없이 깔끔한 CLI 에러로 종료한다."""
        proc = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "eval_korean.py"), "nope_does_not_exist.md"],
            capture_output=True,
            text=True,
        )
        self.assertNotEqual(proc.returncode, 0)
        self.assertNotIn("Traceback", proc.stderr)
        self.assertIn("파일을 찾을 수 없습니다", proc.stderr)

    def test_compose_prompt_deduplicates_modules(self):
        """B4: 중복 모듈을 넘겨도 한 번만 포함된다."""
        prompt = compose_prompt.build_prompt(
            "sports-blog",
            ["hook-openings", "hook-openings"],
            skip_common=True,
        )
        self.assertEqual(prompt.count("# 활용 모듈: 도입부 참고안"), 1)

    def test_sns_line_split_mode(self):
        """SNS 모드에서는 마침표 없는 줄바꿈 3줄이 3단위로 집계되고 단문 경고가 안 뜬다."""
        text = "오늘 카페 갔다옴\n커피가 생각보다 괜찮네\n내일 또 갈 예정"
        res = self._run_analyze(text, "sns")
        self.assertEqual(res["unit_count"], 3)
        self.assertFalse(any("단문 비중" in n for n in res["notes"]))


    def test_quoted_sentence_boundary(self):
        """인용문 닫는 따옴표 뒤의 문장 경계를 정확히 분리한다."""
        text_curly = "“첫 세트가 어려웠다.”\n다음 날 훈련이 재개됐다."
        res_curly = self._run_analyze(text_curly, "sports-blog")
        self.assertEqual(res_curly["unit_count"], 2)

        text_ascii = '"첫 세트가 어려웠다." 다음 날 훈련이 재개됐다.'
        res_ascii = self._run_analyze(text_ascii, "sports-blog")
        self.assertEqual(res_ascii["unit_count"], 2)


if __name__ == "__main__":
    unittest.main()
