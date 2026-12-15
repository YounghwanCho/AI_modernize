# AGENTS.md — bakerydemo 레거시 현대화 (Wagtail 2.16 → 8.1)

AI 에이전트(Claude Code 등)가 이 저장소에서 일할 때 대화마다 읽는 규칙이다. Claude Code는 `CLAUDE.md`가 이 파일을 불러 읽는다.

> 이 파일의 규칙과 사용자의 지시가 부딪히거나, 지시가 모호하면 **추측해서 진행하지 말고 사용자에게 되묻는다**(「4. 제약」 C-01).

---

## 0. 자원 맥락 — 실행 환경

| 항목 | 값 | 에이전트가 지킬 것 |
|---|---|---|
| OS | Windows 11 Pro 10.0.26300, 64비트 | 경로는 `\`, 명령은 Windows PowerShell 5.1 표기가 기본이다. Git Bash로 칠 때는 `/`와 `.venv/Scripts/python.exe` |
| CPU · 메모리 · 디스크 | Ryzen 7 9800X3D 8코어/16스레드 · RAM 61.7 GB · C: 여유 약 320 GB | 자원은 넉넉하다. 테스트 병렬(`--parallel`)은 SQLite 테스트 DB 때문에 쓰지 않는다 |
| 셸 | PowerShell 5.1(`&&` · `||` 없음 — `;`와 `if ($?)`) · Git Bash | 한 줄에 명령 하나. `cd … &&`를 앞에 붙이지 않는다(셸은 이미 이 폴더에 있다) |
| 원본 앱 Python | `.\.venv\Scripts\python.exe` = Python 3.10.22 · Wagtail 2.16.3 · Django 4.0.10 (`..\setup\lock-2022.txt` 38개) | 가상환경은 활성화하지 않고 경로로 부른다. **`.venv`는 바꾸지 않는다**(pip이 없다 — 판 목록은 `py -3.12 ..\setup\kituv.py pip list -p .venv`) |
| 목표 Python | 키트의 `..\.tools\python\cpython-3.12.16-*\python.exe` → 새 가상환경 `.venv312` | 목표 판은 `.venv312`에만 설치한다 |
| DB | `bakerydemodb`(SQLite, 예제 데이터, git 무시) | 실제 DB를 올리기 전에 `..\bakerydemodb.before`로 복사해 둔다. git은 DB와 가상환경을 되돌리지 않는다 |
| 그 밖의 도구 | git 2.54 · gh 2.106.1(YounghwanCho 로그인) · Node 26.13 · Chrome 설치됨 · Docker 없음 | Docker · Vagrant · Heroku 설정 파일은 이번 범위에서 실행하지 않는다 |
| MCP | Playwright MCP `@playwright/mcp@0.0.87`(판 고정) — 프로젝트 범위 `.mcp.json` | 화면 확인 · 전후 비교에 쓴다(§5). 판을 바꾸려면 사용자에게 묻는다 |
| 원격 저장소 | `origin` = https://github.com/YounghwanCho/AI_modernize.git (**공개**) | push는 사용자가 한다. 비밀값을 새로 커밋하지 않는다 |
| 언어 | 답 · 보고 · `notes/` 문서는 한국어 | 코드 · 식별자 · 커밋 메시지 접두어는 영어 |

---

## 1. 현황 · 문제 · 목표

### 1.1 현황
- Wagtail 공식 예제 빵집 사이트 bakerydemo `64a1021`(2022-04-11) 원본 그대로다. 커밋 하나(`e6ce35a`), 태그 `legacy-start`.
- 앱 코드는 안쪽 `bakerydemo/`: `base`(홈 · 메뉴 · 갤러리 · 문의 폼) · `blog` · `breads` · `locations` · `search` · `api.py`(`/api/v2/`) · `settings/` · `templates/` · `static/`.
- 화면 JS: jQuery 1.12.4 · bootstrap.js 3.3.7 · html5shiv · respond, 아이콘은 FontAwesome 글꼴.
- 테스트 0개, CLAUDE.md · 권한 파일 · 스킬 없음.

### 1.2 문제 (넷은 이어져 있다)
| 문제 | 왜 문제인가 |
|---|---|
| 보안 | 설치된 판에 알려진 취약점 100건 이상(절반이 Pillow) — 판을 올려야만 막힌다 |
| 묶인 의존성 | Wagtail 2.16이 Pillow를 <10으로 묶고, Pillow 9.5는 Python 3.12용 설치 파일이 없다 — 하나만 올릴 수 없다 ⚠️ **전제 오류(S2 확인)**: Pillow 9.5.0에도 cp312 Windows wheel이 있다. 묶음의 실제 원인은 Wagtail 2.16의 `Pillow<10` · `Django<4.1` 제약이다 — 작업에는 영향 없음(`notes/gap.md` G-03 · `notes/decisions.md`) |
| 지원 끝난 프런트 | 모바일 메뉴(☰) 접기가 jQuery 1.12.4 · bootstrap.js 3.3.7에 기댄다 |
| 테스트 0개 | 올리다 깨져도 무엇이 깨졌는지 알 수 없다 |
| (참고) 하드코딩 값 | `settings/base.py`의 `SECRET_KEY` · Google Maps API 키 — 원본 공개값. 바꿀지는 사용자가 정한다 |

### 1.3 목표와 완료 조건
목표: **Wagtail 8.1 · Django 6.0 · Python 3.12**(`wagtail>=8.1,<8.2` · `Django>=6.0,<6.1`)로 한 번에 올리되 유저가 쓰는 기능과 외부 연동 API는 그대로 둔다. 관리 화면(`/admin/`)은 범위 밖이다.

| 완료 조건 | 확인 방법 |
|---|---|
| 목표 판으로 돈다 | `.\.venv312\Scripts\python.exe -m pip show wagtail django` · `--version` |
| 유저 기능이 그대로다 | 기능 중심 테스트 전부 통과(수가 고정 때보다 줄지 않음) · 화면이 원본과 같다 |
| API 응답 · DB 데이터가 그대로다 | 같은 테스트 · 페이지와 이미지 수가 올리기 전과 같다 |
| 기준점과 결과가 커밋되어 있다 | `git log --oneline` · `git status` |

### 1.4 설계 — 진행 순서
단계 ID(S0~S9)는 보고 · 기록 · 참조 매핑(§5)에서 단계를 가리키는 이름이다. 단계를 시작하면 §5에서 그 단계의 참조부터 읽는다.

| ID | 단계 | 하는 일 | 남는 것 | 에이전트 쓰기 범위 |
|---|---|---|---|---|
| S0 | 참조 선정 | 단계마다 쓸 공식 문서 · MCP를 탐색해 근거와 함께 추천 → 사용자 판단 → 승인분만 §5에 매핑 | `notes/references.md` · §5 | `notes/`만. §5 · MCP 설치는 승인 후 |
| S1 | 체크리스트 설계 | 지킬 기능을 화면 · API에서 찾아 기능 ID와 함께 적기 | `notes/keep.md` | `notes/`만 |
| S2 | 차이 분석 · 문제 선정 | 올리기를 막는 것과 깨질 위험을 근거와 함께 찾기 | `notes/gap.md` · `notes/problems.md` | `notes/`만 |
| S3 | 테스트 기준 설계 | 테스트 표준(§2.4) · 용어 사전(§3.4) 확정 | `notes/glossary.md` | 사용자 승인 후 |
| S4 | 하네스 구축 | 규칙 · 권한 · 스킬 · 검증 기준 · ID 검사 | `CLAUDE.md` · `.claude/` · `harness/` | 사용자 확인 후 |
| S5 | 테스트 구축 | 원본 출력으로 특성 테스트 작성 → 뮤테이션으로 FAIL 확인 | `tests/` · `tests/expected/` · 기준점 태그(사용자) | `tests/` (기준점 전까지만) |
| S6 | 기능-코드-테스트 매핑 | 기능 ID ↔ 소스 파일 ↔ 테스트 ID 매핑, ID 검사 통과 | `notes/FEATURE_MAP.md` · `notes/id-registry.md` | `notes/`만 |
| S7 | 단계별 수정(이관) | `.venv312`에 목표 판 → 마이그레이션 → 코드 · 템플릿 · 프런트 수정 → 테스트 전부 통과 | 올린 커밋(사용자) | 앱 코드 · `requirements/` (계획 승인 후) |
| S8 | 코드 리뷰 | 바뀐 파일을 범위 · 지원 중단 API · 보안 · 테스트 우회 기준으로 리뷰 | `notes/review.md` | `notes/`만 |
| S9 | 실제 DB · 전후 비교 | DB 백업 → 마이그레이션 → 검색 색인 재생성 → 수 비교 | `notes/report.md` | `notes/`만 |

---

## 2. 단계적 진행 · 보고 · 문서 · 테스트 체계

### 2.1 단계적 진행
모든 작업은 **묻는다 → 계획을 보인다 → 승인 → 실행 → 확인 → 보고** 순서다.
- 「아직 고치지 마」「파일은 만들지 마」가 있으면 읽기 · 분석만 하고 답으로 보인다.
- 파일 3개 이상을 고치거나 판 · 의존성을 바꾸는 일은 계획(설치할 것 · 고칠 파일 · 순서 · 되돌리는 법)을 먼저 보이고 승인을 받는다.
- 긴 작업은 단계가 끝날 때마다 한 줄로 진행 상황을 알린다(무엇을 끝냈고 다음은 무엇인지).

### 2.2 보고 형식 (모든 답의 공통 꼴)
1. **결론 — 두괄식 3줄.** 1줄: 결과, 2줄: 핵심 근거, 3줄: 다음 할 일 또는 남은 위험.
2. **근거 표** — `구분 | 항목 | 결과 | 근거(파일:줄 또는 실행한 명령과 출력)`
3. **반드시 파악할 것** — 사용자가 놓치면 안 되는 사항을 항목마다 「무엇 — 왜 중요한가 — 어디서 확인하나」로 설명한다(되돌릴 수 없는 변경, 기대값과 달라진 출력, 보안, 범위 밖으로 나간 변경, 추측으로 남은 것).
4. **사용자가 판단할 것** — 1~3줄, 그리고 마음에 들지 않을 때 다시 요청할 말 한 줄.

- 직접 실행 · 확인하지 못한 것은 「추측」이라고 쓴다. 테스트 결과는 명령 출력의 요약 줄을 그대로 옮긴다.
- 기능은 번호만이 아니라 기능 ID와 사람 말 이름을 함께 쓴다(예: `F-BLOG-002 태그 필터`).

### 2.3 md 문서 체계 (`notes/`)
| 파일 | 내용 | 쓰는 이 |
|---|---|---|
| `notes/request.md` | 요청 — 목표와 유지할 기능 여덟 줄 | 사용자 |
| `notes/keep.md` | 지킬 기능 체크리스트 — 줄 앞에 기능 ID, 줄 아래 정답 데이터셋(`입력 → 원본 출력`) | 사용자(에이전트는 초안) |
| `notes/gap.md` | 차이 분석 표 — 패키지 · 코드 · 템플릿 · 프런트 · 데이터, 줄마다 근거 | 에이전트 |
| `notes/problems.md` | 풀 문제 — 문제 · 근거 · 완료 상태 · 확인 방법, 「올리지 않은 줄」과 이유 | 에이전트 초안 → 사용자 확정 |
| `notes/FEATURE_MAP.md` | 기능 ID ↔ 소스 파일 ↔ 테스트 ID ↔ 테스트 라벨 (다대다), 「공용 코드」 절 | 메인 대화만 |
| `notes/id-registry.md` | 발급한 ID와 폐기한 ID(재사용 금지 목록) | 메인 대화만 |
| `notes/glossary.md` | 승인된 DOMAIN · TYPE 용어 사전(「3.4」) | 사용자 승인 후 |
| `notes/references.md` | 참조 선정 보고서(S0) — 단계마다 추천 공식 문서 · MCP와 근거 3줄 이내. 적용 여부는 사용자가 판단 | 에이전트 |
| `notes/review.md` | 코드 리뷰(S8) — 지적마다 파일:줄 · 근거 · 심각도 | 에이전트 |
| `notes/decisions.md` | 사용자의 판단 — `날짜 · 판단 · 까닭` 한 줄씩 | 사용자(에이전트는 받아 적기) |
| `notes/report.md` | 전후 비교 보고 | 에이전트 |

문서 꼴: 첫 줄 `# 제목`, 둘째 줄 `> 갱신: YYYY-MM-DD · 근거 커밋 <hash>`. 표는 근거 칸을 비우지 않는다. 한 사실은 한 파일에만 쓰고 다른 곳은 가리킨다.

### 2.4 테스트 체계 — 표준 (기능 중심 · 특성 테스트)
1. **기능 명세 → ID.** `notes/keep.md`의 한 줄이 기능 하나이고 기능 ID 하나다(「3.3」). 테스트는 이 줄에서만 나온다.
2. **Given–When–Then.** 본문을 `# Given`(데이터 · 시각) → `# When`(유저처럼 URL 요청 · 폼 전송) → `# Then`(보이는 결과)로 나눈다.
3. **외부 관측만 확인한다.** 유저가 보는 글자 · 순서 · 링크 · HTTP 상태 · 저장된 수 · API JSON의 항목 이름과 값. HTML 세부 구조 · CSS 클래스 · 함수 이름 · 쿼리 모양은 확인하지 않는다(판을 올리면 바뀌는 부품이다).
4. **기대값 = 원본이 실제로 낸 출력.** `legacy-start` + `.venv`에서 한 번 뽑아 `tests/expected/`에 쓴다. 원본의 버그도 그대로 지키고 `# 원본 동작(버그 의심)` 주석으로 표시만 한다. 업무 규칙으로 계산하거나 손으로 고친 값을 쓰지 않는다.
5. **공통화.** 데이터 적재(예제 fixture) · 시각 고정(`unittest.mock.patch` — 새 패키지 설치 없이) · 화면 글자 추출 · 기대값 읽기는 `tests/support/`에 한 번만 둔다. 같은 일을 하는 도우미를 새로 만들지 않는다.
6. **확장 = 데이터 한 줄.** 같은 기능의 사례는 `subTest` 매개변수화로 쓴다. 정답 데이터셋 한 줄 = `subTest` 한 행이고, 늘릴 때는 입력과 기대값 줄만 더한다(줄 수 = 행 수).
7. **선별 실행 → 전체 회귀.** 고칠 때마다 `git diff --name-only <기준점 태그>`의 파일을 `notes/FEATURE_MAP.md`에서 찾아 그 기능의 테스트 라벨만 먼저 돌린다. 매핑에 없는 파일이나 「공용 코드」(settings · base 템플릿 · `base` 앱 · `requirements/`)가 바뀌면 전부 돌린다. 단계를 끝내기 전과 최종 통합에는 **늘 전체**를 돌린다.
8. **테스트가 버그를 잡는지 본다.** 기능 고정 뒤 줄마다 앱 코드에 버그 하나를 넣고(한 번에 하나, `git restore`로 되돌림) FAIL하는지 표로 보인다.

예시 —

```python
class BlogTagFilterTest(BakeryTestCase):  # tests/support/ 의 공통 기반: 예제 데이터 · 시각 고정
    # 기능: 블로그에서 태그를 누르면 그 태그의 글만 남는다 · F-BLOG-002 · T-BLOG-002-FUNC-001
    def test_f_blog_002_tag_filter(self):
        for tag, titles in expected("blog_tag_filter"):  # 정답 데이터셋 한 줄 = subTest 한 행
            with self.subTest(tag=tag):
                # Given: 예제 데이터(공통 기반이 적재)
                # When: 유저가 태그 단추를 누른다
                page = self.client.get(f"/blog/tags/{tag}/")  # bakerydemo/blog/models.py:181 의 route
                # Then: 그 태그의 글 제목만, 원본 순서대로 보인다
                self.assertEqual(visible_titles(page), titles)
```

---

## 3. 프로젝트 구조 · 이름 · ID 규칙

### 3.1 구조도 (목표 형태 — 만들 때 이 자리에 둔다)
```
bakerydemo/                    ← 저장소 맨 위 (git)
├── AGENTS.md                  ← 이 파일 — 공통 규칙의 단일 출처
├── CLAUDE.md                  ← @AGENTS.md 를 불러 읽는 한 줄 + Claude 전용 보충
├── .claude/
│   ├── settings.json          ← 공유 권한 (allow · ask · deny)
│   ├── settings.local.json    ← 이 PC 전용 (git 무시)
├── .mcp.json                  ← 프로젝트 MCP (Playwright, 판 고정)
│   └── skills/<이름>/SKILL.md  ← 되풀이할 절차
├── harness/
│   ├── CONTRACT.md            ← 검증 기준 한 장 (목표 · 유지할 기능 · 완료 기준 · 변경 범위)
│   └── check_ids.py           ← ID · 매핑 자동 검사 (「3.5」)
├── notes/                     ← 기록 (「2.3」)
├── tests/
│   ├── __init__.py
│   ├── support/               ← 공통 기반 · 도우미 (fixture 적재 · 시각 고정 · 글자 추출 · 기대값 읽기)
│   ├── expected/              ← 원본 출력 기대값 (JSON) — 기준점 뒤 수정 금지
│   ├── test_<domain>.py       ← 기능 중심 테스트 (도메인마다 한 파일, 예: test_blog.py)
│   └── test_ids.py            ← ID 규칙 검사 테스트
├── bakerydemo/                ← 앱 코드 (base · blog · breads · locations · search · settings · templates · static)
├── requirements/ · requirements.txt
├── manage.py
├── .venv/                     ← 원본 가상환경 (git 무시 · 수정 금지)
├── .venv312/                  ← 목표 가상환경 (git 무시 — .gitignore의 .venv*/ )
└── bakerydemodb               ← 예제 DB (git 무시)
```

### 3.2 폴더 권한
| 경로 | 역할 | 에이전트 권한 |
|---|---|---|
| `notes/` | 기록 | 묻지 않고 쓴다 (`decisions.md` · `request.md`는 사용자 말만 받아 적는다) |
| `tests/expected/` | 원본 기대값 | 기능 고정 단계에서 원본 출력으로 한 번 쓴다. **기준점 태그 뒤에는 고치지 않는다** |
| `tests/` (그 밖) | 테스트 · 공통 기반 | 기능 고정 단계에서 쓴다. 기준점 뒤에는 고치지 않는다(ID 검사 테스트는 예외 — 사용자에게 묻고) |
| `bakerydemo/` 앱 코드 · 템플릿 · static | 앱 | 승인된 계획의 파일만 고친다. 고칠 때마다 묻는다 |
| `requirements/` · `requirements.txt` · `.claude/` · `AGENTS.md` · `CLAUDE.md` | 의존성 · 하네스 | 고칠 때마다 묻는다 |
| `harness/` | 검증 기준 · 검사 도구 | 만들 때만 쓰고, 기준점 뒤 검사 도구는 고치지 않는다 |
| `.venv/` · `bakerydemodb` · `..\setup\` · `..\.tools\` | 원본 환경 · 키트 | **바꾸지 않는다** (DB는 백업 뒤 승인받고 올린다) |
| 저장소 밖 | — | 파일을 만들지 않는다. 예외: 승인받은 DB 백업 `..\bakerydemodb.before` |

### 3.3 ID 규칙
1. **형식** — 기능 ID `F-{DOMAIN}-{NNN}`, 테스트 ID `T-{DOMAIN}-{NNN}-{TYPE}-{NNN}`. 영문 대문자와 세 자리 숫자(001~999)만 쓴다.
   - 정규식: 기능 `^F-[A-Z]+-\d{3}$`, 테스트 `^T-[A-Z]+-\d{3}-(FUNC|INT|REG|PERF)-\d{3}$`
   - 테스트 ID의 앞 `{DOMAIN}-{NNN}`은 그 테스트가 주로 지키는 기능 ID와 같고, 뒤 NNN은 그 기능 · 그 TYPE 안의 일련번호다.
2. **고유 · 불변** — 저장소 안에서 고유하다. 리팩터링 · 파일 이동 · 함수 이름 변경에도 그대로 둔다. 지운 ID는 `notes/id-registry.md`의 폐기 목록에 남기고 다시 쓰지 않는다.
3. **붙이는 곳 셋** — `notes/keep.md` 줄 앞 · 테스트 바로 위 주석 끝 · `notes/FEATURE_MAP.md`.
   - 체크리스트: `- F-BLOG-002 블로그에서 태그를 누르면 그 태그의 글만 남는다`
   - 테스트 주석: `# 기능: <keep.md 문장 그대로> · F-BLOG-002 · T-BLOG-002-FUNC-001`
4. **다대다** — 한 테스트가 여러 기능을 지키면 주석에 기능 ID를 모두 적고(`· F-SEARCH-001 · F-BREAD-001 · T-SEARCH-001-INT-001`), `FEATURE_MAP.md`의 「다대다 매핑」 표에 한 줄씩 기록한다.
5. **이름** — 테스트 메서드는 `test_f_<domain>_<nnn>_<짧은 설명>`, 파일은 `tests/test_<domain>.py`.

### 3.4 용어 사전 (확정 2026-12-15 — 단일 출처는 `notes/glossary.md`, 아래는 같은 내용의 요약)
| DOMAIN | 범위 | | TYPE | 뜻 |
|---|---|---|---|---|
| `NAV` | 홈 · 위 메뉴 · ☰ 모바일 메뉴 · 화면 열림 | | `FUNC` | 기능 중심(특성) 테스트 — 지킬 기능 한 줄 |
| `BLOG` | 블로그 목록 순서 · 태그 · 글 · 저자 | | `INT` | 한 동작이 다른 영역의 결과에 걸치는 연계(검색이 글 · 빵 · 매장을 함께 찾음, 문의 전송 → 저장 + 감사 화면) |
| `BREAD` | 빵 목록 · 원산지 · 종류 · 재료 | | `REG` | 원본 버그 · 차이 분석에서 찾은 위험을 재현해 고정 |
| `LOCATION` | 매장 · 영업시간 · 영업 상태 문구 · 지도 | | `PERF` | 측정(응답 시간 · 쿼리 수) — 필요할 때만 |
| `SEARCH` | 사이트 검색 | | | |
| `CONTACT` | 문의 폼 · 감사 화면 · 제출 저장 | | | |
| `GALLERY` | 갤러리 화면 · 이미지 | | | |
| `API` | `/api/v2/pages/` (· images · documents) 응답 | | | |
| `DATA` | DB의 페이지 · 이미지 수와 내용 | | | |
| `COMMON` | 업무 영역이 없는 공통(404 · 사이트맵 등) | | | |

사전에 없는 DOMAIN · TYPE가 필요하면 만들지 말고 사용자에게 묻는다.
`notes/request.md` 여덟 줄의 ID 초안: 메뉴 `F-NAV-001` · 블로그 순서 `F-BLOG-001` · 태그 `F-BLOG-002` · 빵 `F-BREAD-001` · 매장 `F-LOCATION-001` · 검색 `F-SEARCH-001` · 문의 `F-CONTACT-001` · API `F-API-001` · 데이터 `F-DATA-001` (keep.md를 확정할 때 사용자가 정한다).

### 3.5 ID · 매핑 자동 검사 (하네스)
`harness/check_ids.py`(와 같은 내용을 부르는 `tests/test_ids.py`)가 다음을 검사하고, 위반마다 `파일:줄 — 위반 종류 — ID`를 출력한다. 위반이 하나라도 있으면 종료 코드 1.
- 형식 위반(정규식) · 저장소 안 ID 중복 · 폐기된 ID 재사용
- 누락: 테스트 없는 기능 ID, 기능 ID가 없는 테스트, 주석이 없는 테스트 메서드
- 끊어진 참조: 테스트 · 매핑이 가리키는 기능 ID가 `keep.md`에 없음, 매핑의 소스 파일 · 테스트 라벨이 실제로 없음
- 동기화: `keep.md` · 테스트 주석 · `FEATURE_MAP.md` 세 곳의 ID 집합이 같은지

기능 · 테스트를 추가 · 변경 · 삭제하면 같은 작업 안에서 세 곳을 함께 고치고 이 검사를 돌린다.

---

## 4. 제약과 공통 기준

### 4.1 반드시 지킬 것
| ID | 규칙 |
|---|---|
| C-01 | **모호하거나 지시가 서로 부딪히면 멈추고 사용자에게 되묻는다.** 무엇과 무엇이 부딪히는지, 고를 수 있는 길과 추천을 함께 보인다. 추측으로 메우지 않는다 |
| C-02 | 우선순위: 사용자의 이번 지시 > 이 파일 > 스킬. 단 C-03 · C-04 · C-05를 풀려면 사용자의 명시적 확인이 필요하다 |
| C-03 | **테스트와 기대값은 기준점 뒤 고치지 않는다.** 테스트가 실패하면 고치지 말고 멈춰 원인부터 보고한다. 새 판이 원본 버그를 고쳐 결과가 달라지면 원본을 재현할지 기대값을 바꿀지 사용자가 정한다(`notes/decisions.md`) |
| C-04 | **`git commit` · `git tag` · `git push` · `git reset --hard` · `git clean`은 하지 않는다.** 커밋 · 태그 · push는 사용자가 한다. 사용자가 명시적으로 맡긴 그 한 번만 예외 |
| C-05 | 원본 가상환경 `.venv` · 태그 `legacy-start` · 키트(`..\setup\` · `..\.tools\`)는 바꾸지 않는다. 패키지 설치 · 가상환경 만들기 · 실제 DB 마이그레이션은 매번 묻는다 |
| C-06 | 목표 판으로 **한 번에** 올린다(Wagtail 8.1 · Django 6.0 · Python 3.12). Wagtail 공식 문서의 「한 판씩」 절차는 따르지 않는다. 실패가 많아 원인을 가릴 수 없을 때만, 사용자 승인 뒤 기준점으로 돌아가 Wagtail 지원 표 순서로 나눠 올린다 |
| C-07 | 고칠 때는 원인에 직접 관련된 코드만, 어떤 입력에도 맞는 일반적인 코드로 고친다. 테스트 데이터에 맞춘 분기 · 상수는 테스트를 속이는 것이다 |
| C-08 | 근거 없는 주장은 하지 않는다. 판 · 지원 범위는 Wagtail 「Upgrading Wagtail」 지원 표와 릴리스 노트, 코드는 파일:줄, 동작은 명령 출력으로 댄다. 확인 못 한 것은 「추측」 |
| C-09 | 비밀값(키 · 토큰 · 비밀번호)을 새로 코드에 쓰거나 커밋 대상에 넣지 않는다. 원격 저장소는 공개다. `.env` · `settings/local.py` · DB · 가상환경이 커밋에 끼지 않는지 `git status`로 확인해 보고한다 |
| C-10 | 파일은 편집 도구로만 고친다. 셸 · 스크립트로 저장소 파일을 쓰지 않는다(기대값 파일을 명령으로 쓰는 길도 포함 — 기능 고정 단계의 기대값 추출만 예외, 사용자 승인 후) |
| C-11 | 서버를 켠 채로 그 가상환경에 설치하지 않는다(Windows는 쓰는 파일이 잠긴다). 서버는 `runserver 8040`, 끄는 것은 사용자가 Ctrl+C |
| C-12 | 범위: 유저 화면과 외부 연동 API만. `/admin/`, Docker · Vagrant · Heroku · Travis 설정은 사용자가 넣으라 하기 전까지 다루지 않는다 |
| C-13 | **판단의 기준은 §5에 매핑된 참조다.** 단계마다 그 단계의 참조를 먼저 읽고 근거로 댄다. 매핑된 참조로 답이 안 나올 때만 새로 탐색하고, 그 출처를 「매핑 밖」으로 표시해 보고하며 §5 추가 후보로 올린다. 매핑과 다른 출처가 부딪히면 매핑을 따르고 사용자에게 알린다 |
| C-14 | MCP 서버 설치 · 설정 변경과 §5 수정은 사용자가 `notes/references.md`를 읽고 적용을 지시한 뒤에만 한다. 추천과 적용을 한 번에 하지 않는다 |
| C-15 | **공식 bakerydemo main(Wagtail 8.1 판)은 막혔을 때 비교용으로만 본다.** 먼저 막힌 지점과 해 본 것을 보고하고, 사용자 승인 뒤 그 지점에 해당하는 파일만 비교한다. 코드를 통째로 옮기지 않으며, 참고한 곳은 `wagtail/bakerydemo@main 파일:줄`로 근거에 적는다 |
| C-16 | 키트의 `upgrade-wagtail` 스킬은 설치 · 사용하지 않는다(단계마다 커밋 · 테스트 수정 지시가 C-03 · C-04와 부딪힌다). 키트의 다른 스킬도 사용자가 고르기 전에는 쓰지 않는다 |

### 4.2 명령 (Windows PowerShell, 이 폴더에서)
| 하는 일 | 명령 | 권한 |
|---|---|---|
| 서버 | `.\.venv\Scripts\python.exe manage.py runserver 8040` → http://127.0.0.1:8040/ | 사용자가 친다 |
| 테스트 전체 | `.\.venv\Scripts\python.exe manage.py test --testrunner tests.support.runner.DbCopyRunner` | 묻지 않음 |
| 테스트 일부 | `.\.venv\Scripts\python.exe manage.py test tests.test_blog --testrunner tests.support.runner.DbCopyRunner` | 묻지 않음 |
| 경고까지 | `.\.venv\Scripts\python.exe -Wa manage.py test --testrunner tests.support.runner.DbCopyRunner` | 묻지 않음 |
| Django 점검 · 빠진 마이그레이션 | `manage.py check` · `manage.py makemigrations --check --dry-run` | 묻지 않음 |
| ID 검사 | `.\.venv\Scripts\python.exe harness\check_ids.py` | 묻지 않음 |
| git 조회 | `git status` · `diff` · `log` · `show` · `tag -l` | 묻지 않음 |
| 판 목록(원본) | `py -3.12 ..\setup\kituv.py pip list -p .venv` | 묻지 않음 |
| 새 가상환경 | `& (Get-ChildItem ..\.tools\python\cpython-3.12.16-*\python.exe).FullName -m venv .venv312` | 묻는다 |
| 설치 | `.\.venv312\Scripts\python.exe -m pip install …` | 묻는다 |
| DB 백업 · 되돌리기 | `Copy-Item bakerydemodb ..\bakerydemodb.before` · `Copy-Item ..\bakerydemodb.before bakerydemodb -Force` | 묻는다 |
| 커밋 · 태그 · push | — | 사용자만 |

`.venv312`로 옮긴 뒤에는 위 명령의 `.venv`를 `.venv312`로 바꿔 친다(이 표도 그때 고친다 — 사용자에게 묻고).

---

## 5. 단계별 참조 — 공식 문서 · MCP

참조를 미리 정해 두는 까닭: 정하지 않으면 단계마다 다시 탐색하게 되고, 그 탐색 결과가 대화에 노이즈로 쌓이며, 실행마다 다른 출처에 기대게 된다. 이 절이 단계마다의 **단일 기준**이다(C-13).

**채우는 절차 (S0)**
1. 추천: 에이전트가 단계(S1~S9)마다 쓸 공식 문서 · MCP를 탐색해 `notes/references.md` 한 장에 쓴다. 이때 에이전트는 분석과 근거 있는 추천만 하고, 설치나 이 절의 수정은 하지 않는다.
   - 꼴: `S<n> <단계> 참조: A, B, C` 다음 줄에 참조마다 「왜 쓰는가」를 3줄 이내로 쓴다. 근거는 문서의 절 이름이나 URL로 댄다.
   - 출처 우선순위: 공식 문서(Wagtail · Django · Python · 패키지 저장소) > 공식 릴리스 노트 · 업그레이드 가이드 > 공식 MCP > 그 밖. 판 번호가 붙은 URL(예: `docs.wagtail.org/en/v8.1/`)을 쓴다.
2. 판단: 사용자가 보고서를 읽고 적용할 항목을 고른다.
3. 적용: 지시를 받으면 고른 MCP만 설치하고(C-14), 아래 표에 URL과 핵심을 매핑한다. 매핑한 날짜와 근거 커밋을 표 위에 적는다.

**매핑 표** — 확정 2026-12-15 · 근거 `notes/references.md` · 결정 `notes/decisions.md`

공통 기준 문서(모든 단계 — 판 고정 URL만 쓴다. `stable` · `latest` · `/en/8.1/` 꼴은 쓰지 않는다)

| 키 | 문서 | URL |
|---|---|---|
| W-UPG | Wagtail 판 호환 표 · 올리는 절차 | https://docs.wagtail.org/en/v8.1/releases/upgrading.html |
| W-REL | Wagtail 릴리스 노트 목록(2.16 → 8.1 「Upgrade considerations」) | https://docs.wagtail.org/en/v8.1/releases/index.html |
| W-81 | Wagtail 8.1 릴리스 노트 | https://docs.wagtail.org/en/v8.1/releases/8.1.html |
| W-LLM | Wagtail 문서 색인(쪽마다 `.html.md` 원문) — 쪽을 찾을 때 검색 대신 쓴다 | https://docs.wagtail.org/en/v8.1/llms.txt |
| D-60 | Django 6.0 릴리스 노트 | https://docs.djangoproject.com/en/6.0/releases/6.0/ |
| D-DEP | Django 지원 중단 일정 | https://docs.djangoproject.com/en/6.0/internals/deprecation/ |
| P-312 | Python 3.12 What's New | https://docs.python.org/3.12/whatsnew/3.12.html |

| 단계 | 참조(공식 문서 URL · MCP) | 이 단계에서 쓰는 핵심 |
|---|---|---|
| S1 체크리스트 설계 | **Playwright MCP** · W-API https://docs.wagtail.org/en/v8.1/advanced_topics/api/v2/usage.html · 로컬 코드(`urls.py` · `api.py` · 앱 `models.py`) | 화면은 접근성 트리(글자 · 링크 · 단추)로 확인, ☰ 메뉴는 좁은 창 폭으로 확인. API 줄은 「항목 이름과 값」 단위로 쪼갠다 |
| S2 차이 분석 · 문제 선정 | W-UPG · W-REL · W-81 · D-60 · D-DEP · P-312 · pip-audit https://github.com/pypa/pip-audit | 판별 「Upgrade considerations」가 막는 것의 공식 목록(3.0 import 경로 · StreamField JSON · 8.1 Python 3.10 제거). **8.1 「Upcoming deprecation of the v2 API」는 위험 줄로 올린다 — 8.1에서 돌면 그대로 둔다.** 취약점 수는 pip-audit 출력으로 댄다(설치는 C-05대로 묻는다) |
| S3 테스트 기준 설계 | D-TEST https://docs.djangoproject.com/en/6.0/topics/testing/tools/ · PY-UT https://docs.python.org/3.12/library/unittest.html · https://docs.python.org/3.12/library/unittest.mock.html · W-TEST https://docs.wagtail.org/en/v8.1/advanced_topics/testing.html | `TestCase` · `Client` · `subTest` · `mock.patch`(시각 고정)만으로 §2.4를 채운다. Wagtail 도우미는 원본(2.16)과 목표(8.1) 양쪽에 있는 것만 쓴다. fixture는 treebeard 필드(`path` · `depth` · `numchild`)를 채운다 |
| S4 하네스 구축 | CC-MEM https://docs.claude.com/en/docs/claude-code/memory · CC-PERM https://docs.claude.com/en/docs/claude-code/settings · https://docs.claude.com/en/docs/claude-code/iam | `CLAUDE.md`의 `@AGENTS.md` 불러 읽기, `.claude/settings.json` allow · ask · deny로 C-03 · C-04를 실제로 막는다. `upgrade-wagtail` 스킬은 쓰지 않는다(C-16) |
| S5 테스트 구축 | D-TEST · W-TEST · PY-UT · **Playwright MCP** | 기대값은 원본에서 `Client`로 받은 HTML · JSON. ☰ 메뉴처럼 JS가 필요한 기능은 Playwright MCP로 확인하고, 테스트로 고정할지는 사용자에게 묻는다 |
| S6 기능-코드-테스트 매핑 | 외부 문서 없음 — D-TEST의 테스트 라벨 규칙만 | 근거는 `git diff --name-only` · `manage.py test <라벨>` 출력 · 파일:줄. 이 단계에서는 탐색하지 않는다 |
| S7 단계별 수정(이관) | W-UPG · W-REL · D-60 · P-312 · django-upgrade https://github.com/adamchainz/django-upgrade(선택 — 설치는 묻는다) · 공식 bakerydemo https://github.com/wagtail/bakerydemo (C-15: 막혔을 때 비교용만) | 목표 판: `wagtail>=8.1,<8.2` · `Django>=6.0,<6.1` · Python 3.12. 한 번에 올린다(C-06). 프런트(jQuery · bootstrap.js)는 공식 문서 범위 밖 — S1에서 고정한 기능으로 판정한다 |
| S8 코드 리뷰 | D-DEP · W-81 · D-SEC https://docs.djangoproject.com/en/6.0/howto/deployment/checklist/ · pip-audit | 지원 중단 API를 새로 쓰지 않았나(`-Wa` 출력과 대조), `check --deploy` 항목(`SECRET_KEY` · `DEBUG` · `ALLOWED_HOSTS`), 남은 취약점 0건 |
| S9 실제 DB · 전후 비교 | W-UPG(백업 → migrate) · W-SEARCH https://docs.wagtail.org/en/v8.1/topics/search/backends.html · D-MIG https://docs.djangoproject.com/en/6.0/topics/migrations/ · **Playwright MCP** | DB 백업 뒤 `migrate`, `update_index`로 검색 색인 재생성, 원본(8040)과 목표 서버의 같은 화면을 같은 절차로 읽어 비교 |

채택하지 않은 MCP: Chrome DevTools MCP(Playwright와 겹침) · Context7(커뮤니티 색인 — 단일 기준을 흐림) · GitHub MCP(`gh`로 충분). 필요해지면 C-14 절차로 다시 정한다.
