# AGENTS.md — AI 에이전트 실행 지침

이 저장소는 소재 선정·사실 확인·이야기 구성이 끝난 뒤, **문장을 자연스러운 한국어로 다듬는 보조 기준**으로 사용합니다.

1. **기존 규칙 우선**: 사용자 프로젝트에 이미 블로그별 고유 규칙과 출력 형식이 있다면 이 킷을 통째로 덮어쓰지 말고 필요한 모듈만 선택해 적용합니다.
2. **공통 계층 (`common/`)**: `fact-integrity.md`, `anti-ai-core.md`, `korean-rhythm.md`를 기본으로 둡니다. 문장을 다듬을 때는 사실 보존을 최우선으로 삼습니다.
3. **장르 프로필 1개 선택 (`profiles/`)**:
   - `benchmarks/korean_register_stats.json`에 정의된 장르(`blog`, `sports-blog`, `sns`, `empathy`, `summary`, `business`, `youtube-script`) 중 하나만 고릅니다.
   - 문장 길이 수치를 맞추려고 억지로 문장을 늘리거나 끊지 않습니다.
4. **필요한 활용 모듈만 추가 (`modules/`)**:
   - 도입부가 밋밋할 때 → `hook-openings.md`
   - 확인된 1차 자료(영상·인터뷰·현장 취재)가 있는데 문장이 건조할 때 → `scene-restoration.md`
   - 기사·기록·인터뷰를 다룰 때 → `source-attribution.md`
   - 기존 글의 일부만 고칠 때 → `scoped-editing.md`
5. **보조 점검 (선택)**: `python3 scripts/eval_korean.py --genre <genre> <file>`은 단조로움과 기계적 표현을 찾는 보조 신호로만 쓰며, 최종 판단은 원문을 직접 읽어 내립니다.
