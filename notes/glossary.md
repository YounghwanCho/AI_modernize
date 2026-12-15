# 용어 사전 · 테스트 기준 (S3)

> 갱신: 2026-12-15 · 근거 커밋 e6ce35a · 승인: 사용자 2026-12-15(`notes/decisions.md`)
> ID 형식 · 붙이는 곳 · 검사 규칙은 AGENTS.md §3.3 · §3.5, 테스트 표준 여덟 가지는 §2.4가 단일 출처다. 이 문서는 DOMAIN · TYPE 사전과 S3에서 정한 실행 기준만 담는다.

## 1. DOMAIN — 기능 ID · 테스트 ID의 업무 영역

| DOMAIN | 범위 | keep.md 기능 |
|---|---|---|
| `NAV` | 홈 · 위 메뉴 · ☰ 모바일 메뉴 · 화면 열림 | F-NAV-001 · 002 · 003 |
| `BLOG` | 블로그 목록 순서 · 태그 · 글 · 저자 | F-BLOG-001 ~ 005 |
| `BREAD` | 빵 목록 · 원산지 · 종류 · 재료 | F-BREAD-001 |
| `LOCATION` | 매장 · 영업시간 · 영업 상태 문구 · 지도 | F-LOCATION-001 ~ 003 |
| `SEARCH` | 사이트 검색 | F-SEARCH-001 ~ 003 |
| `CONTACT` | 문의 폼 · 감사 화면 · 제출 저장 | F-CONTACT-001 ~ 003 |
| `GALLERY` | 갤러리 화면 · 이미지 | F-GALLERY-001 |
| `API` | `/api/v2/pages/` (· images · documents) 응답 | F-API-001 · 002 |
| `DATA` | DB의 페이지 · 이미지 수와 내용 | F-DATA-001 |
| `COMMON` | 업무 영역이 없는 공통(404 · 사이트맵 · 그림 · 푸터 등) | F-COMMON-001 ~ 004 |

## 2. TYPE — 테스트 ID의 종류

| TYPE | 뜻 |
|---|---|
| `FUNC` | 기능 중심(특성) 테스트 — 지킬 기능 한 줄 |
| `INT` | 한 동작이 다른 영역의 결과에 걸치는 연계(검색이 글 · 빵 · 매장을 함께 찾음, 문의 전송 → 저장 + 감사 화면) |
| `REG` | 원본 버그 · 차이 분석(`notes/gap.md`)에서 찾은 위험을 재현해 고정 |
| `PERF` | 측정(응답 시간 · 쿼리 수) — 필요할 때만 |

사전에 없는 DOMAIN · TYPE가 필요하면 만들지 않고 사용자에게 묻는다(AGENTS.md §3.4).

## 3. 실행 기준 (S3 결정)

| 항목 | 기준 | 근거 |
|---|---|---|
| 테스트 데이터 | 고정 백업 `..\bakerydemodb.before`(SHA256 `f44facd6…e013`, 2026-12-15)를 임시 파일로 **복사**하고 그 복사본에 `migrate`를 돌린 뒤 테스트한다. 원본 판에서는 할 일이 없고, 목표 판에서는 같은 복사본이 8.1 형식으로 바뀌어 이관 결과까지 함께 확인된다. 백업과 실제 DB는 읽기만 한다. 다른 파일을 쓰려면 환경 변수 `BAKERY_TEST_SOURCE_DB` | `notes/problems.md` PR-06 (a) · `notes/decisions.md`(S5 ①-가) |
| 격리 | 테스트마다 Django `TestCase` 트랜잭션 안에서 돌고 끝나면 되돌린다(검색 기록 · 문의 저장이 남지 않음) | D-TEST `TestCase` |
| 러너 | `tests/support/runner.py`의 `DbCopyRunner`. 실행은 **명령 옵션** `--testrunner tests.support.runner.DbCopyRunner`으로만 한다(settings는 고치지 않음) | 사용자 결정 2026-12-15 · AGENTS.md §4.2 |
| 실행 위치 | 저장소 맨 위에서 실행한다 — 템플릿 경로가 상대 경로다 | `notes/gap.md` G-17 |
| 도구 | `TestCase` · `Client` · `subTest` · `unittest.mock.patch`(시각 고정)만. 새 패키지 설치 없음 | AGENTS.md §2.4-5 · §5 S3 |
| 기대값 기준 시점 | S5에서 기대값을 뽑는 시점의 `bakerydemodb` 상태. 그 뒤 서버에서 문의 · 검색을 하면 DB가 바뀌어 기대값과 어긋날 수 있다 — 기준점 전에 `..\bakerydemodb.before` 백업을 권한다(승인 필요) | AGENTS.md §0 DB 줄 |
| ☰ 메뉴(F-NAV-002) | Django 테스트로 고정하지 않는다(§4 목록). 단계 끝마다 Playwright MCP로 확인하고 결과를 기록한다(창 폭 767px에서 단추가 보이고, 누르면 6개 링크가 펼쳐졌다 접히며, 콘솔 에러 0) | 사용자 결정 2026-12-15 · AGENTS.md §5 S5 |

## 4. 테스트로 고정하지 않는 기능
`harness/check_ids.py`는 이 표의 기능 ID만 「테스트 없는 기능」에서 뺀다. 매핑(`notes/FEATURE_MAP.md`)에는 그대로 적는다. 줄을 더하려면 사용자 결정이 필요하다.

| 기능 ID | 대신 확인하는 방법 | 결정 |
|---|---|---|
| `F-NAV-002` | Playwright MCP — 단계 끝마다 확인하고 결과를 기록한다(§3) | `notes/decisions.md` 2026-12-15 |
