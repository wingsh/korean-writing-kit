#!/usr/bin/env python3
"""
한국어 글의 기계적 AI 표현과 지나치게 단조로운 호흡을 훑어보는 보조 점검기.

주의 사항:
- 이 도구는 발행 가능 여부나 글의 재미·사실 여부를 판정하는 검수기가 아닙니다.
- 맞춤법 오류는 정규식으로 검사하지 않습니다. 맞춤법은 별도 한국어 맞춤법 검사기를
  먼저 사용하는 것을 권장합니다.
- 본문 문장 수 집계와 어휘 탐지는 모두 헤더(#)·코드블록·표를 제외한 동일 본문을 읽습니다.
- 끝맺음 비중은 형태소 분석이 아닌 문장 끝 2글자 문자열 기준의 간이 추정치입니다.

사용법:
  python3 scripts/eval_korean.py --genre sports-blog draft.md
  cat draft.md | python3 scripts/eval_korean.py --genre blog
"""

import argparse
import json
import re
import statistics
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BENCH_PATH = ROOT / "benchmarks" / "korean_register_stats.json"

# 긴 패턴을 앞에 배치해 alternation 중복·부분 매칭 왜곡을 줄임
PATTERNS = {
    "예고문·안내틀 (본 글에서는/살펴보자 등)": (
        r"(?:본\s*글에서는|이\s*글에서는|이번\s*글에서는"
        r"|(?:알아|살펴|짚어|풀어|들여다|확인해)\s*(?:보겠습니다|보려|본다|보자|볼|보려\s*한다)"
        r"|다음과\s*같다|아래와\s*같이)"
    ),
    "과잉 한자 동사 (견인·도모·제고 등)": r"견인|도모|제고|촉발|선사|시사하|구축하|가속화|부각되|직면하",
    "상투적 추상 총평": r"진가를\s*증명|존재감을\s*드러|강렬한\s*인상|의미를\s*더했|힘이\s*됐다|주목할\s*만하|시사하는\s*바가\s*크",
    "다중 완곡/방어 어미": r"수\s*있을\s*것으로\s*보인다|것으로\s*보인다|수\s*있을\s*것|라고\s*볼\s*수|필요가\s*있다|경향이\s*있다",
    "사물 주어·명사화 틀 (가능하게 하/진행한다 등)": (
        r"(?:을|를)\s*(?:가능하게|수\s*있게)\s*(?:한|하|했)"
        r"|(?:을|를)\s*(?:진행|실시|수행|추진)(?:한다|했다|하고|하며|할|하는)"
    ),
    "이중 피동/사물 존칭": r"되어지|되시겠|있으십니다|나오셨습니다",
    "억지 대조 틀 (단순한 A가 아니라 B)": r"단순한\s+.{1,40}(?:이|가)\s*아니라|단순히\s+.{1,40}뿐만\s*아니라",
}

# 일반 문두 접속사와 AI 특유의 지시어 문두를 분리 집계
GENERAL_CONN_RE = re.compile(
    r"^(또한|따라서|그러나|하지만|그런데|그래서|즉|결국|나아가|반면|한편|게다가|그러므로|결론적으로)\b"
)
AI_DEMONSTRATIVE_RE = re.compile(r"^(이는|이러한|이에|이를\s*통해|이처럼)\b")

# 본문 인라인 링크 탐지 (마크다운 링크 및 원시 URL)
INLINE_LINK_RE = re.compile(r"\[[^\]]+\]\(https?://[^)]+\)|https?://\S+")

# 종결 패턴
GEOT_GATA_RE = re.compile(r"것\s*같(?:다|아요|어요|습니다|네요|은데|음)[.!?\s\"']*$")
GEOTIDA_RE = re.compile(r"(?:것입니다|것이다|것이었다)[.!?\s\"']*$")
NEG_CONTRAST_END_RE = re.compile(r"(?:아니었다|아니야|아니다)[.!?\s\"']*$")


def load_benchmarks() -> dict:
    """benchmarks/korean_register_stats.json을 로드합니다."""
    return json.loads(BENCH_PATH.read_text(encoding="utf-8-sig"))


def strip_markdown_inline(line: str) -> str:
    """문장 길이·어미 통계 왜곡을 막기 위해 인라인 마크다운 문법을 정리합니다."""
    # 이미지 ![alt](url) 제거
    line = re.sub(r"!\[[^\]]*\]\([^)]+\)", "", line)
    # 링크 [텍스트](url) -> 텍스트
    line = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", line)
    # 인라인 코드 백틱 제거
    line = re.sub(r"`([^`]+)`", r"\1", line)
    # 굵게/기울임 기호 제거
    line = re.sub(r"(\*\*|__|\*|_)(.*?)\1", r"\2", line)
    return line.strip()


def split_sentences_ko(text: str) -> list[str]:
    """
    공백 없는 마침표('넣었다.경기는'), 말줄임표('...'/'…'), 소수점('8.5')을
    안전하게 고려해 한국어 문장을 분리합니다.
    """
    # 소수점(숫자.숫자)과 12.10 같은 숫자 점 보호
    protected = re.sub(r"(?<=\d)\.(?=\d)", "\uE000", text)
    # 말줄임표(...)를 단일 기호(…)로 정규화해 연속 마침표 쪼개짐 방지
    protected = re.sub(r"\.{2,}", "…", protected)
    # 닫는 따옴표 뒤 문장 경계("...다." 다음 문장)를 포함해 분리하되, 마침표와 닫는 따옴표 사이는 자르지 않음
    parts = re.split(
        r'(?<=[.!?…]["\'”’])(?:\s+|(?=[가-힣“‘"\']))|(?<=[.!?…])(?:\s+|(?=[가-힣“‘]))',
        protected,
    )
    return [p.replace("\uE000", ".").strip() for p in parts if p.strip()]


def extract_body(text: str, allow_line_split: bool) -> tuple[list[str], int]:
    """
    헤더(#)·코드블록(```)·표(|)를 제외한 순수 본문을 추출합니다.
    반환값: (문장/호흡 단위 리스트, 마크다운 정제 전 탐지된 인라인 링크 수)
    """
    raw_lines = []
    in_code = False
    for raw in text.splitlines():
        s = raw.strip()
        if s.startswith("```"):
            in_code = not in_code
            continue
        if in_code or not s or s.startswith("#") or s.startswith("|"):
            continue
        raw_lines.append(s)

    # 마크다운 링크를 텍스트로 치환하기 전에 인라인 URL·링크 수를 먼저 집계
    inline_link_count = sum(len(INLINE_LINK_RE.findall(l)) for l in raw_lines)

    cleaned_lines = []
    for s in raw_lines:
        # 인용구(>), 글머리 기호(-/*/+), 번호 목록(1. ) 제거
        s = re.sub(r"^>\s*", "", s)
        s = re.sub(r"^(?:[-*+]|\d+\.)\s+", "", s)
        s = strip_markdown_inline(s)
        if s:
            cleaned_lines.append(s)

    if allow_line_split:
        units = []
        for line in cleaned_lines:
            units.extend(p for p in split_sentences_ko(line) if len(p) >= 2)
        return units, inline_link_count

    joined = " ".join(cleaned_lines)
    units = [p for p in split_sentences_ko(joined) if len(p) >= 3]
    return units, inline_link_count


def count_consecutive_neg_contrasts(units: list[str]) -> int:
    """'A도 아니었다. B도 아니었다.'처럼 부정 종결이 2문장 이상 연달아 나오는 쌍을 셉니다."""
    pairs = 0
    streak = 0
    for u in units:
        if NEG_CONTRAST_END_RE.search(u):
            streak += 1
            if streak == 2:
                pairs += 1
        else:
            streak = 0
    return pairs


def analyze(text: str, genre: str) -> dict:
    """주어진 텍스트를 분석해 리포트를 출력하고, 테스트용 요약 딕셔너리를 반환합니다."""
    bench_all = load_benchmarks()
    bands = bench_all["meta"]["baseline_bands"]
    cfg = bench_all["genres"][genre]

    units, inline_link_count = extract_body(text, allow_line_split=cfg["allow_period_omission"])
    if not units:
        print("분석할 본문 문장이 없습니다.")
        return {"unit_count": 0}

    body_text = "\n".join(units)
    body_chars = sum(len(u) for u in units)

    lens = [len(u) for u in units]
    mean_len = statistics.mean(lens)
    std_len = statistics.stdev(lens) if len(lens) > 1 else 0.0
    short_ratio = sum(1 for l in lens if l < 25) / len(lens) * 100
    long100_ratio = sum(1 for l in lens if l >= 100) / len(lens) * 100
    no_punct_ratio = sum(1 for u in units if not re.search(r"[.!?…]$", u)) / len(units) * 100

    endings = Counter()
    general_conn = Counter()
    ai_demo_conn = Counter()
    geot_gata_count = 0
    geotida_count = 0

    for u in units:
        clean = re.sub(r'[.!?…"\'~ㅋㅎㅠㅜ\s]+$', "", u)
        if len(clean) >= 2:
            endings[clean[-2:]] += 1
        m_gen = GENERAL_CONN_RE.match(u)
        if m_gen:
            general_conn[m_gen.group(1)] += 1
        m_ai = AI_DEMONSTRATIVE_RE.match(u)
        if m_ai:
            ai_demo_conn[m_ai.group(1)] += 1
        if GEOT_GATA_RE.search(u):
            geot_gata_count += 1
        if GEOTIDA_RE.search(u):
            geotida_count += 1

    # 분모는 실제 끝맺음이 집계된 문장 수(sum(endings.values()))로 계산
    ending_denom = sum(endings.values())
    top3_end_ratio = (
        sum(v for _, v in endings.most_common(3)) / ending_denom * 100 if ending_denom else 0.0
    )
    gen_conn_ratio = sum(general_conn.values()) / len(units) * 100
    ai_demo_count = sum(ai_demo_conn.values())
    geot_gata_ratio = geot_gata_count / len(units) * 100
    geotida_ratio = geotida_count / len(units) * 100
    neg_contrast_pairs = count_consecutive_neg_contrasts(units)

    # "~에 대한/에 대해", "~적인" 빈도 (2,000자 이상일 때만 만자당 밀도 경보 적용)
    e_daehan_hits = len(re.findall(r"에\s*대한|에\s*대해", body_text))
    jeogin_hits = len(re.findall(r"적인", body_text))
    min_chars = bands["min_chars_for_per_10k_density"]
    e_daehan_per_10k = (e_daehan_hits / body_chars * 10000) if body_chars >= min_chars else None

    pattern_hits = {}
    total_flags = 0
    for label, pat in PATTERNS.items():
        hits = re.findall(pat, body_text)
        pattern_hits[label] = hits
        total_flags += len(hits)

    print(f"=== 보조 점검 신호 [{genre}: {cfg['label']}] ===")
    print(f"참고 출처   : {cfg['sample_source']}")
    print(f"참고 메모   : {cfg['reference_note']}")
    print(f"본문 규모   : {len(units)}문장 / {body_chars}자 (헤더·코드블록·표 제외)")
    print(f"길이 분포   : 평균 {mean_len:.1f}자 / 표준편차 {std_len:.1f}자 (참고용·목표치 아님)")
    print(f"단문/장문   : 25자 미만 {short_ratio:.1f}% / 100자 이상 {long100_ratio:.1f}%")
    if len(units) >= 5 and ending_denom >= 5:
        print(f"상위 3개 끝맺음(끝 2글자 간이 추정) 비중: {top3_end_ratio:.1f}% {endings.most_common(3)}")
    else:
        print("상위 3개 끝맺음(끝 2글자 간이 추정) 비중: 5문장 미만이라 산출 생략")
    print(f"문두 접속사 : 일반 {gen_conn_ratio:.1f}% {general_conn.most_common(5)} | AI 지시어(이는/이러한 등) {ai_demo_count}회 {ai_demo_conn.most_common(5)}")
    print(f"특정 종결   : '~것 같다' {geot_gata_count}회({geot_gata_ratio:.1f}%) | '~것이다/것입니다' {geotida_count}회({geotida_ratio:.1f}%)")
    if e_daehan_per_10k is not None:
        print(f"보고서 어휘 : '에 대한/대해' {e_daehan_hits}회(만자당 {e_daehan_per_10k:.1f}회) | '~적인' {jeogin_hits}회")
    else:
        print(f"보고서 어휘 : '에 대한/대해' {e_daehan_hits}회 | '~적인' {jeogin_hits}회 (2,000자 미만은 단순 횟수만 표시)")
    if cfg["allow_period_omission"]:
        print(f"마침표 생략 : {no_punct_ratio:.1f}%")
    if cfg["check_inline_links"] and inline_link_count > 0:
        print(f"본문 링크   : 인라인 URL/링크 {inline_link_count}건 탐지")

    print("\n[기계적 표현 탐지 (동일 본문 대상 · 문맥상 필요한 표현은 유지)]")
    for label, hits in pattern_hits.items():
        mark = "확인" if hits else "없음"
        print(f"  - [{mark}] {label}: {len(hits)}회" + (f" -> {hits[:5]}" if hits else ""))
    if neg_contrast_pairs > 0:
        print(f"  - [확인] 연속 부정 대조 ('~아니었다. ~아니었다.'): {neg_contrast_pairs}쌍")

    print("\n[보조 점검 메모]")
    notes = []
    if len(units) >= 5 and std_len < cfg["monotone_std_alert"]:
        notes.append("- 문장 길이 편차가 작은 편입니다. 글이 단조롭게 읽히는지 한 번 확인해 보세요.")
    if cfg["check_short_sentence"] and len(units) >= 5 and cfg["short_sentence_alert_pct"] and short_ratio > cfg["short_sentence_alert_pct"]:
        notes.append(f"- 25자 미만 단문 비중({short_ratio:.1f}%)이 높습니다. 짧은 문장만 연달아 끊어 쓴 느낌인지 살펴보세요.")
    if cfg["check_bureaucratic"] and len(units) >= 5:
        if mean_len > bands["bureaucratic_mean_len_alert"] or long100_ratio > bands["bureaucratic_long100_ratio_alert_pct"]:
            notes.append("- 문장이 길어 보고서체처럼 무겁게 읽힐 수 있습니다. 100자 넘는 문장을 나눠 볼 여지가 있는지 확인하세요.")
    if len(units) >= 5 and ending_denom >= 5 and top3_end_ratio > cfg["ending_repeat_alert"]:
        notes.append("- 상위 3개 끝맺음(끝 2글자) 비중이 높습니다. 어미가 단조롭게 겹치지 않는지 살펴보세요.")
    if len(units) >= 5 and gen_conn_ratio > cfg["conn_ratio_alert"]:
        notes.append("- 문장 첫머리 접속사가 잦습니다. 문맥만으로 이어지는 접속사는 덜어내도 되는지 확인해 보세요.")
    if ai_demo_count >= 2:
        notes.append(f"- 문두 지시어('이는/이러한/이에/이처럼')가 {ai_demo_count}회 쓰였습니다. 주어를 구체적으로 쓰거나 앞 문장과 자연스럽게 이어 보세요.")
    if len(units) >= 5 and geot_gata_ratio > bands["geot_gata_sentence_ratio_alert_pct"]:
        notes.append(f"- '~것 같다' 종결 비중({geot_gata_ratio:.1f}%)이 높습니다. 확인된 사실은 분명하게 서술해 보세요.")
    if cfg["check_geotida"] and len(units) >= 5 and geotida_ratio > bands["geotida_sentence_ratio_alert_pct"]:
        notes.append(f"- '~것이다/것입니다' 설명체 종결 비중({geotida_ratio:.1f}%)이 높습니다.")
    if e_daehan_per_10k is not None and e_daehan_per_10k >= bands["e_daehan_per_10k_alert"]:
        notes.append(f"- '에 대한/에 대해' 밀도(만자당 {e_daehan_per_10k:.1f}회)가 보고서 수준에 가깝습니다.")
    if cfg["check_inline_links"] and inline_link_count > 0:
        notes.append(f"- 본문에 인라인 링크({inline_link_count}건)가 있습니다. 출처 링크는 원고 밖에 정리하는 규칙과 맞는지 확인하세요.")
    if total_flags > 0 or neg_contrast_pairs > 0:
        notes.append("- 탐지된 표현 중 문맥상 불필요한 예고문·한자 동사·완곡 어미·추상 총평·연속 부정 대조가 있는지 원문에서 확인해 보세요.")
    if not notes:
        notes.append("- 기계적으로 탐지된 주의 항목이 없습니다. 실제 자연스러움, 재미, 사실 여부, 맞춤법은 원문을 직접 읽고 판단하세요.")
    for n in notes:
        print(n)

    return {
        "unit_count": len(units),
        "body_chars": body_chars,
        "inline_link_count": inline_link_count,
        "ai_demo_count": ai_demo_count,
        "geot_gata_count": geot_gata_count,
        "geotida_count": geotida_count,
        "neg_contrast_pairs": neg_contrast_pairs,
        "pattern_hits": {k: len(v) for k, v in pattern_hits.items()},
        "notes": notes,
    }


def main():
    genres = list(load_benchmarks()["genres"].keys())
    parser = argparse.ArgumentParser(
        description="한국어 기계적 표현·단조로움 보조 점검기 (발행 판정기 및 맞춤법 검사기 아님)"
    )
    parser.add_argument(
        "--genre",
        choices=genres,
        default="blog",
        help="점검할 글의 장르 (기본값: blog, benchmarks JSON 기준)",
    )
    parser.add_argument("file", nargs="?", help="점검할 파일 경로 (생략 시 표준 입력)")
    args = parser.parse_args()

    if args.file:
        path = Path(args.file)
        if not path.exists():
            parser.error(f"파일을 찾을 수 없습니다: {path}")
        text = path.read_text(encoding="utf-8-sig")
    else:
        text = sys.stdin.read()
    analyze(text, args.genre)


if __name__ == "__main__":
    main()
