# Korean Voice Kit v3.0.1

**공통 원칙(`common/`) · 선택 활용 모듈(`modules/`) · 장르 프로필(`profiles/`)**을 조합해, AI가 한국어 문장을 다듬을 때 사실은 그대로 지키면서 기계적인 문체만 덜어내도록 돕는 오픈소스 보조 킷입니다.

Claude Code, Codex CLI, Gemini, ChatGPT 등 어떤 AI 도구에서든 저장소를 읽고 필요한 조각만 골라 적용할 수 있습니다.

## 사용 전 원칙
- 이 킷은 **"흥미로운 소재·각도 선정 → 사실 확인 → 이야기 구성"**을 대신하지 않습니다. 이미 확보한 사실과 구성을 자연스러운 한국어로 다듬는 **마지막 단계의 보조 기준**입니다.
- 기존 프로젝트에 블로그별 고유 규칙이 있다면 통째로 덮어쓰지 말고, `--no-common` 옵션이나 필요한 모듈(`source-attribution`, `scoped-editing` 등)만 골라 붙이세요.
- `eval_korean.py`는 발행 가능 여부나 맞춤법·재미·사실 여부를 판정하지 않습니다. 맞춤법은 별도 한국어 맞춤법 검사기를 먼저 돌리고, 이 스크립트는 기계적 표현과 단조로운 호흡을 훑어보는 보조 신호로만 사용하세요.

## 폴더 구성
```text
korean-voice-kit/
├── README.md
├── CHANGELOG.md
├── LICENSE                             # MIT License
├── AGENTS.md                           # AI 에이전트용 실행 진입 지침
├── SKILL.md                            # 스킬 호환 진입점
├── common/                             # 모든 글에 공통 적용하는 핵심 원칙
│   ├── fact-integrity.md               # 사실·날짜·수치·범위 보존 (최우선)
│   ├── anti-ai-core.md                 # 예고문·한자 동사·빈 총평·완곡 어미 차단
│   └── korean-rhythm.md                # 생략·조사·호흡 원리
├── modules/                            # 필요할 때만 골라 끼우는 활용 모듈
│   ├── hook-openings.md                # 확인 가능한 사실 기반 도입부 참고안
│   ├── scene-restoration.md            # 1차 자료가 있을 때만 쓰는 장면 복원 5원리
│   ├── source-attribution.md           # 보도·인터뷰 출처 및 귀속 처리
│   └── scoped-editing.md               # 부분 수정 범위 준수 & 과윤문 방지
├── profiles/                           # 장르별 전용 프로필 (1개만 선택)
│   ├── blog.md
│   ├── sports-blog.md
│   ├── sns.md
│   ├── empathy.md
│   ├── summary.md
│   ├── business.md
│   └── youtube-script.md
├── benchmarks/
│   └── korean_register_stats.json      # 장르 목록 단일 원천 & 보조 경고 임계값
├── examples/
│   └── before-after-by-genre.md        # 순수 윤문 예시 vs 확인된 자료 기반 예시
├── scripts/
│   ├── compose_prompt.py               # common + profile + modules 프롬프트 조립기
│   └── eval_korean.py                  # 기계적 패턴·단조로움 보조 점검기
└── tests/
    └── test_eval_korean.py             # 문장 분리·패턴 탐지·CLI 에러 자동 테스트
```

## 빠른 시작 (Python 3 표준 라이브러리만 사용)

### 1) 원하는 조합으로 AI 보조 프롬프트 조립하기
```bash
# 스포츠 블로그 + 출처·부분수정 모듈 결합
python3 scripts/compose_prompt.py --genre sports-blog --modules source-attribution scoped-editing

# 기존 블로그 규칙이 따로 있다면 공통(common)을 빼고 필요한 모듈만 출력
python3 scripts/compose_prompt.py --genre sports-blog --no-common --modules source-attribution scoped-editing
```

### 2) 초안의 기계적 표현·호흡 보조 점검하기
```bash
python3 scripts/eval_korean.py --genre sports-blog draft.md
cat draft.md | python3 scripts/eval_korean.py --genre blog
```

### 3) 테스트 실행
```bash
python3 -m unittest discover -s tests -v
```

## GitHub에 올리기
```bash
git init
git add .
git commit -m "init: korean-voice-kit v3.0"
git branch -M main
git remote add origin https://github.com/<your-id>/<your-repo>.git
git push -u origin main
```
