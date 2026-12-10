#!/usr/bin/env python3
"""
공통 원칙(common/) + 장르 프로필(profiles/) + 선택 활용 모듈(modules/)을
조합해 다른 AI에 바로 붙여 넣을 수 있는 보조 프롬프트를 생성합니다.

- 장르 목록은 benchmarks/korean_register_stats.json을 단일 진실 원천으로 읽습니다.
- 모듈 목록은 modules/ 폴더에서 자동 탐색하며, 중복 지정된 모듈은 순서를 유지해 제거합니다.

사용법:
  python3 scripts/compose_prompt.py --genre sports-blog --modules source-attribution scoped-editing
  python3 scripts/compose_prompt.py --genre sports-blog --no-common --modules source-attribution scoped-editing
"""

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BENCH_PATH = ROOT / "benchmarks" / "korean_register_stats.json"
COMMON_FILES = ["fact-integrity.md", "anti-ai-core.md", "korean-rhythm.md"]


def load_available_genres() -> list[str]:
    """benchmarks/korean_register_stats.json에서 지원 장르 목록을 로드합니다."""
    data = json.loads(BENCH_PATH.read_text(encoding="utf-8-sig"))
    return list(data["genres"].keys())


def load_available_modules() -> list[str]:
    """modules/ 디렉터리에서 사용 가능한 모듈 이름 목록을 로드합니다."""
    mod_dir = ROOT / "modules"
    return sorted(p.stem for p in mod_dir.glob("*.md"))


def read_required_file(path: Path, parser: argparse.ArgumentParser | None = None) -> str:
    """필수 파일을 UTF-8(BOM 제거)로 읽고, 없으면 깔끔한 에러를 반환합니다."""
    if not path.exists():
        msg = f"필수 파일을 찾을 수 없습니다: {path}"
        if parser is not None:
            parser.error(msg)
        raise FileNotFoundError(msg)
    return path.read_text(encoding="utf-8-sig").strip()


def build_prompt(
    genre: str,
    modules: list[str],
    skip_common: bool = False,
    parser: argparse.ArgumentParser | None = None,
) -> str:
    """선택한 공통 원칙·장르 프로필·활용 모듈을 순서대로 결합합니다."""
    unique_modules = list(dict.fromkeys(modules))
    sections = [f"[한국어 작성·윤문 보조 지침 — 장르: {genre}]"]

    if not skip_common:
        for fn in COMMON_FILES:
            sections.append(read_required_file(ROOT / "common" / fn, parser))

    sections.append(read_required_file(ROOT / "profiles" / f"{genre}.md", parser))

    for mod in unique_modules:
        sections.append(read_required_file(ROOT / "modules" / f"{mod}.md", parser))

    sections.append(
        "위 기준을 보조 지침으로 삼아 확인되지 않은 사실을 추가하지 않는다. "
        "출력 형식은 기존 프로젝트 규칙과 사용자 요청을 따르며, 검수 과정은 발행용 본문에 넣지 않는다."
    )
    return "\n\n".join(sections) + "\n"


def main():
    genres = load_available_genres()
    available_modules = load_available_modules()

    parser = argparse.ArgumentParser(
        description="공통·모듈·장르 조합형 한국어 AI 보조 프롬프트 조립기"
    )
    parser.add_argument(
        "--genre",
        choices=genres,
        required=True,
        help="대상 장르 프로필 1개 선택 (benchmarks JSON 기준)",
    )
    parser.add_argument(
        "--modules",
        nargs="*",
        choices=available_modules,
        default=[],
        help="추가할 활용 모듈 선택 (중복 입력 시 자동 제거)",
    )
    parser.add_argument(
        "--no-common",
        action="store_true",
        help="공통 원칙(common/) 제외 (기존 블로그 규칙과 중복 방지)",
    )
    parser.add_argument("--output", help="저장할 파일 경로 (생략 시 표준 출력)")
    args = parser.parse_args()

    prompt = build_prompt(
        args.genre,
        args.modules,
        skip_common=args.no_common,
        parser=parser,
    )
    if args.output:
        Path(args.output).write_text(prompt, encoding="utf-8")
        print(f"저장 완료: {args.output}")
    else:
        print(prompt)


if __name__ == "__main__":
    main()
