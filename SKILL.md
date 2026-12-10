---
name: korean-writing-kit
description: 공통 원칙(common), 활용 모듈(modules), 장르 프로필(profiles)을 조합해 사실을 보존하면서 자연스러운 한국어 문장으로 다듬는 보조 킷입니다.
---

# Korean Writing Kit v3.0.1 실행 규칙

1. **사실 우선**: 문장을 다듬을 때는 사실 보존을 우선한다. 자료에서 확인할 수 없는 장면·감정·반응은 덧붙이지 않는다.
2. `common/` 원칙을 기본으로 두고, 요청에 맞는 `profiles/<genre>.md` 하나와 필요한 `modules/`만 골라 적용한다.
3. 기존 프로젝트에 별도 규칙과 출력 형식이 있으면 그 순서를 유지하고 필요한 모듈만 보조로 붙인다.
4. `scripts/eval_korean.py`는 발행 판정기가 아닌 보조 신호 확인용으로만 사용하며, 검수 과정은 발행용 본문에 넣지 않는다.
