# Korean Writing Kit

한국어 글을 AI로 작성하거나 다듬을 때 쓸 수 있는 **문체 지침과 보조 점검 도구**입니다. 장르별 지침을 골라 프롬프트로 조합하고, 완성한 글에서 반복적인 표현과 단조로운 문장 흐름을 확인할 수 있습니다.

이 저장소의 핵심은 **사실을 지키면서 문장을 다듬는 것**입니다. 확인되지 않은 장면이나 감정을 보태지 않고, 원문의 날짜·수치·시제·의미 범위를 유지합니다. 기존에 쓰는 글쓰기 규칙이 있다면 필요한 지침만 골라 함께 사용하세요.

현재 배포본은 **v3.0.1**입니다. 일부 내부 파일에는 이전 이름인 *Korean Voice Kit*이 남아 있습니다.

## 이런 때 사용하세요

- 스포츠 블로그 원고에서 기록 나열이나 추상적인 총평을 다듬을 때
- 긴 블로그 글의 도입, 문장 흐름, 출처 표현을 점검할 때
- SNS 글이나 영상 대본의 말투를 장르에 맞게 조절할 때
- 기존 원고의 일부만 고치면서 필요한 배경과 사실은 지키고 싶을 때

이 도구는 소재 선정, 취재, 사실 확인, 맞춤법 검사, 발행 여부 판단을 자동으로 끝내주지 않습니다. 점검기가 표시한 항목은 **원문을 다시 읽을 위치를 찾는 단서**로 사용하세요.

## 시작하기

Python 3가 필요합니다. 추가 Python 패키지 설치 없이 실행할 수 있습니다.

```bash
git clone https://github.com/wingsh/korean-writing-kit.git
cd korean-writing-kit
python3 scripts/compose_prompt.py --genre sports-blog --modules source-attribution scoped-editing --output sports-prompt.md
```

생성된 `sports-prompt.md`를 열어 기존 글쓰기 지침 뒤에 붙여 사용하세요. 파일로 저장하지 않으려면 `--output sports-prompt.md`를 빼면 터미널에 내용이 출력됩니다. 이 저장소를 읽는 AI 도구에는 `AGENTS.md`나 `SKILL.md`에서 출발해 필요한 파일을 읽도록 요청할 수도 있습니다. 도구마다 자동으로 인식하거나 설치하는 방식은 다릅니다.

이미 충분한 공통 규칙이 있다면 `--no-common`으로 중복을 줄일 수 있습니다.

```bash
python3 scripts/compose_prompt.py --genre sports-blog --no-common --modules source-attribution scoped-editing --output sports-extra.md
```

`--no-common`은 공통 지침만 제외합니다. 장르 프로필과 선택한 모듈은 계속 포함됩니다.

## 장르와 모듈 고르기

`--genre`에는 아래 값 중 **하나**를 지정합니다.

| 값 | 글의 종류 |
| --- | --- |
| `blog` | 블로그·칼럼·교양 글 |
| `sports-blog` | 경기 리뷰·선수 이야기·스포츠 분석 |
| `sns` | SNS·짧은 일상 글 |
| `empathy` | 공감·에세이·커뮤니티 글 |
| `summary` | 요약·브리핑·뉴스레터 |
| `business` | 업무 안내·고객 응대 |
| `youtube-script` | 영상 대본·내레이션 |

필요할 때만 `--modules` 뒤에 모듈 이름을 추가합니다. 여러 개를 공백으로 구분할 수 있습니다.

| 모듈 | 쓰는 상황 |
| --- | --- |
| `hook-openings` | 확인된 사실에서 글의 도입을 찾을 때 |
| `scene-restoration` | 영상·인터뷰·기록 등 확인 가능한 자료로 장면을 구체화할 때 |
| `source-attribution` | 보도·인터뷰·주장의 주체를 정확히 구분할 때 |
| `scoped-editing` | 지정된 부분만 고치고 나머지 맥락을 유지할 때 |

예를 들어 `scene-restoration`은 자료에 없는 표정, 벤치 반응, 현장 분위기를 만들어 쓰라는 지침이 아닙니다. 자료가 보여주는 범위 안에서만 구체화합니다.

## 원고 점검하기

검토할 글을 UTF-8 텍스트 파일로 저장한 다음 실행합니다. 확장자는 `.md`나 `.txt`를 사용할 수 있습니다.

```bash
python3 scripts/eval_korean.py --genre sports-blog draft.md
```

파일 대신 표준 입력을 사용할 수도 있습니다.

```bash
python3 scripts/eval_korean.py --genre blog < draft.md
```

점검기는 문장 길이의 분포, 자주 반복되는 끝맺음, 문두 접속사와 일부 상투 표현을 표시합니다. 긴 글에서는 짧은 문장의 비중이나 보고서식 표현도 참고 신호로 보여줍니다. Markdown 헤더·코드 블록·표는 본문 집계에서 제외합니다.

**점검 결과를 읽을 때 주의할 점**

- 표시된 표현은 문맥상 필요할 수 있습니다. 인용문과 전문 용어를 기계적으로 고치지 마세요.
- 문장 끝 두 글자 집계는 형태소 분석이 아닙니다. 문장 길이와 반복 비율도 좋은 글의 목표 수치가 아닙니다.
- 인용문 뒤에 서술이 이어지는 문장 등에서는 분리 결과가 부정확할 수 있습니다.
- 이 스크립트는 사실 여부, 맞춤법, 독자의 흥미, 검색 노출을 판정하지 않습니다.
- 참고 통계와 경고 기준의 설명은 [`benchmarks/korean_register_stats.json`](benchmarks/korean_register_stats.json)에 있습니다. 스포츠 블로그 장르에는 별도 실측 표본이 없으며 경고 기준은 경험적으로 정한 참고치입니다.

## 파일 안내

- [`common/`](common/)에는 사실 보존, 상투 표현 정리, 한국어 문장 흐름에 관한 기본 원칙이 있습니다.
- [`profiles/`](profiles/)에는 7개 장르의 문체 지침이 있습니다.
- [`modules/`](modules/)에는 상황별로 추가하는 지침이 있습니다.
- [`examples/before-after-by-genre.md`](examples/before-after-by-genre.md)에는 원문 사실만 유지한 윤문과 확인된 자료를 바탕으로 구체화한 예시를 나눠 놓았습니다.
- [`AGENTS.md`](AGENTS.md)와 [`SKILL.md`](SKILL.md)는 AI 에이전트가 파일을 선택해 읽을 때 참고하는 진입점입니다.
- [`scripts/compose_prompt.py`](scripts/compose_prompt.py)는 선택한 지침을 하나의 프롬프트로 조합합니다.
- [`scripts/eval_korean.py`](scripts/eval_korean.py)는 원고에서 기계적인 표현과 문장 흐름을 점검합니다.

## 개발 및 테스트

```bash
python3 -m unittest discover -s tests -v
```

현재 배포본에는 문장 분리, 표현 탐지, 입력 오류, 프롬프트 조합을 확인하는 테스트 13개가 있습니다. 변경 내역은 [`CHANGELOG.md`](CHANGELOG.md)를 참고하세요.

## 기여와 라이선스

오탐 사례, 자연스러운 한국어 예시, 장르별 개선 제안은 GitHub Issue나 Pull Request로 보내주세요. 탐지 규칙을 바꾼다면 기존에 자연스러웠던 문장이 불필요하게 걸리지 않는지도 함께 확인해 주세요.

이 프로젝트는 [MIT 라이선스](LICENSE)로 배포합니다.
