# 풀 문제 (S2) — 확정

> 갱신: 2026-12-15 · 근거 커밋 e6ce35a(legacy-start) · 출처 `notes/gap.md`
> 고른 기준: `notes/gap.md`에서 **올리기를 막는 줄**과 **`notes/keep.md`의 기능을 깨뜨릴 수 있는 줄**만 문제로 올렸다. 나머지는 맨 아래 「올리지 않은 줄」에 이유와 함께 모았다.
> **확정 2026-12-15**(사용자 — `notes/decisions.md`). 🔶 = 갈림길이 있던 문제, ✅ = 고른 길.

## 요약

| 문제 | 종류 | 묶인 gap 줄 | 함께 풀어야 하는 문제 |
|---|---|---|---|
| PR-01 판 묶음 풀기 | 막음 | G-01 · G-02 · G-03 · G-05 · G-06 | 전부(한 번에 올리기의 바탕) |
| PR-02 지워진 import 경로 · 패널 바꾸기 | 막음 | G-10 · G-11 | PR-01 |
| PR-03 검색 — Query 이동 · 검색 엔진 교체 · 색인 | 막음 + 깨짐 위험(높음) | G-12 · G-14 · G-42 | PR-01 · PR-02 · PR-07 |
| PR-04 🔶 modeladmin 제거 대응 → ✅ (a) `wagtail-modeladmin` | 막음 | G-13 | PR-01 |
| PR-05 🔶 FontAwesome 바꾸기 → ✅ (a) `wagtail-font-awesome-svg` | 막음 + 깨짐 위험(높음) | G-04 · G-21 · G-31 | PR-01 |
| PR-06 🔶 양쪽 판에서 도는 테스트 데이터 → ✅ (a) 실제 DB 복사본 | 막음(S5) | G-40 · G-51 | S3 · S5 · PR-07 |
| PR-07 실제 DB 이관 | 깨짐 위험(높음) | G-41 · G-42 · G-43 | PR-01 ~ PR-03 |
| PR-08 문의 메일 | 깨짐 위험(중) | G-19 | PR-01 |
| PR-09 v2 API 장래 지원 중단 | 위험 기록 | G-44 | — |
| PR-10 알려진 취약점 | 보안 | G-08 · G-03 | PR-01 |
| PR-11 🔶 지원 끝난 프런트(jQuery · bootstrap.js) → ✅ (a) 범위에서 뺌 · 위험만 기록 | 선택 — 올리기를 막지 않음 | G-30 | — |

---

## PR-01 판 묶음 풀기
- **문제**: Wagtail 2.16.3이 `Django<4.1` · `Pillow<10`을, Wagtail 8.1이 `Django>=5.2` · Python `>=3.11`을 요구해 하나만 올릴 수 없다. `django-debug-toolbar<4`도 Django 6.0과 맞지 않는다.
- **근거**: G-01(`requirements/base.txt:1,3`, wagtail 2.16.3 METADATA) · G-02(W-81, D-60) · G-03 · G-05(`requirements/base.txt:5`)
- **완료 상태**: `.venv312`(Python 3.12)에 `wagtail` 8.1.x · `Django` 6.0.x가 설치되고, `pip check`가 충돌 없음을 알린다. 원본 `.venv`는 그대로다.
- **확인 방법**: `.\.venv312\Scripts\python.exe --version` → 3.12 · `.\.venv312\Scripts\python.exe -m pip show wagtail django` · `.\.venv312\Scripts\python.exe -m pip check` · `py -3.12 ..\setup\kituv.py pip list -p .venv`가 S2 때와 같다
- **얽힘**: 모든 문제의 바탕이다. `requirements/` 수정은 매번 묻는다(AGENTS.md §3.2).

## PR-02 지워진 import 경로 · 패널 바꾸기
- **문제**: `wagtail.core` · `wagtail.admin.edit_handlers` · `StreamFieldPanel` · `ImageChooserPanel` · `SnippetChooserPanel`이 Wagtail 5.0에서 지워져 앱이 뜨지 않는다. 앱 파일 10개와 마이그레이션 8개가 이 경로를 쓴다.
- **근거**: G-10 · G-11(`settings/base.py:60` · `urls.py:9` · 각 앱 `models.py`) · W-REL 3.0 · 5.0
- **완료 상태**: 옛 경로가 0건이고 `manage.py check`가 문제없이 끝난다.
- **확인 방법**: `git grep -n "wagtail.core\|edit_handlers\|StreamFieldPanel\|ImageChooserPanel\|SnippetChooserPanel" -- "*.py"` → 0건 · `.\.venv312\Scripts\python.exe manage.py check` → `System check identified no issues`
- **얽힘**: PR-01. codemod `wagtail updatemodulepaths`가 8.1에도 있는지는 **추측** — 없으면 손으로 바꾼다(기계적 치환).

## PR-03 검색 — Query 이동 · 검색 엔진 교체 · 색인
- **문제**: 검색 화면이 지워진 `wagtail.search.models.Query`를 import해 뜨지 않는다. 또 7.2부터 검색이 modelsearch로 바뀌고 7.4부터 SQLite 순위가 생겨, 맞는 결과가 달라질 수 있다. 이관 뒤 색인을 다시 만들어야 한다.
- **근거**: G-12(`search/views.py:6,38-42`) · G-14(`search/views.py:23-34`, W-REL 7.2 · 7.4) · G-42
- **완료 상태**: F-SEARCH-001 · 002 · 003의 기대값(`bread` → 6건, `sourdough` · `Hofn` · `yeast` → 1건씩, 안내 문구 둘, 머리글 검색창 301)이 목표 판에서 그대로 나온다.
- **확인 방법**: 검색 테스트(S5에서 만듦) 통과 · 새 서버에서 `/search/?q=bread` 화면의 결과 6건과 순서를 S1 기록과 비교
- **얽힘**: PR-01 · PR-02(import), PR-07(실제 DB의 검색 기록 테이블 이동 · `update_index`). 결과가 달라지면 C-03대로 멈추고 원본을 재현할지 사용자가 정한다.

## PR-04 🔶 modeladmin 제거 대응
- **문제**: `wagtail.contrib.modeladmin`이 Wagtail 6.0에서 지워져 앱이 로드되지 않는다. 쓰는 곳은 관리 화면의 빵 재료 · 종류 · 나라 · 사람 · 푸터 글 메뉴뿐이다(C-12 범위 밖 화면).
- **근거**: G-13(`settings/base.py:57` · `base/wagtail_hooks.py:1-2,71-72`) · W-REL 5.1 · 6.0 · PyPI `wagtail-modeladmin` 2.5.0(Wagtail 7 · 8, Django 6.0 선언)
- **갈림길(사용자 판단)**:
  - ✅ **(a) 외부 패키지 `wagtail-modeladmin` 2.5.0으로 바꾼다** (2026-12-15 확정) — 코드 변경 최소, 유지 보수 모드 패키지에 기댄다
  - (b) Wagtail 기본 기능 snippets(`SnippetViewSet`)로 옮긴다 — 공식 권장 방향, 고칠 코드가 조금 더 많다
  - (c) 관리 메뉴 등록을 뺀다 — 범위 밖 화면이라 가장 작지만 관리 기능이 줄어든다
- **완료 상태**: 고른 방식으로 앱이 뜨고(`manage.py check` 통과) 유저 화면 테스트 전부 통과
- **확인 방법**: `manage.py check` · 전체 테스트 · `git grep -n "wagtail.contrib.modeladmin"` 0건(또는 (a)의 새 패키지 경로)

## PR-05 🔶 FontAwesome 바꾸기
- **문제**: `wagtailfontawesome`(마지막 릴리스 2020)이 `pkg_resources`에 기대는데 Python 3.12 가상환경에는 setuptools가 없다. 템플릿이 `{% load wagtailfontawesome %}`를 쓰므로 이것이 실패하면 **모든 화면이 에러**가 된다. 푸터 아이콘 셋이 이 CSS로 그려진다.
- **근거**: G-04(`requirements/base.txt:4` · `settings/base.py:65`) · G-21(`templates/includes/head.html:30-31` · `footer.html:9-27`) · P-312 「setuptools no longer pre-installed」
- **갈림길(사용자 판단)**:
  - ✅ **(a) `wagtail-font-awesome-svg` 2.0으로 바꾼다** (2026-12-15 확정) — 공식 bakerydemo가 쓰는 쪽. 다만 Django 6.0 지원 선언이 없다(**추측**: 동작은 할 것)
  - (b) Font Awesome CSS · 글꼴을 `static/`에 직접 두고 패키지를 뺀다 — 의존성이 하나 줄지만 정적 파일을 관리해야 한다
  - (c) `.venv312`에 setuptools를 함께 깔아 옛 패키지를 그대로 쓴다 — 가장 작지만 Wagtail 3 이상을 지원하지 않는 패키지라 다른 곳에서 깨질 위험이 남는다
- **완료 상태**: F-COMMON-004(푸터 글 · 아이콘 링크 셋 · 아이콘이 보임)와 전 화면 테스트 통과, 브라우저 콘솔 에러 0
- **확인 방법**: 테스트 · Playwright MCP로 푸터 아이콘 셋이 보이는지(넓은 창 · 좁은 창)

## PR-06 🔶 양쪽 판에서 도는 테스트 데이터
- **문제**: 특성 테스트는 원본(2.16)에서 기대값을 뽑고 목표(8.1)에서 같은 데이터로 돌아야 한다. 그런데 예제 fixture `bakerydemo.json`은 페이지에 `locale`이 없고(7.3부터 기본값으로 채워 주지 않음) 지워진 `wagtailsearch.query` 모델 데이터를 담고 있어, 목표 판에서 그대로 읽히지 않을 가능성이 높다.
- **근거**: G-40(fixture 252건, `wagtailcore.locale` 0건, `wagtailsearch.query` 3건 · W-REL 7.3 · 6.0) · G-51
- **갈림길(S3에서 사용자 판단)**:
  - ✅ **(a) 테스트가 실제 DB의 복사본을 쓴다** (2026-12-15 확정) — 원본은 지금 DB 복사본, 목표는 이관한 DB 복사본. 데이터가 같다는 것을 F-DATA-001로 확인한다
  - (b) fixture를 양쪽 판에서 읽히도록 **테스트용으로 보강한 사본**을 `tests/`에 둔다(locale 채움, search query 제외). 원본 fixture는 건드리지 않는다
  - (c) 테스트가 필요한 페이지를 코드로 직접 만든다 — 데이터가 작고 판에 덜 기대지만, 원본 화면과 같은 데이터라는 보장이 약하다
- **완료 상태**: 같은 테스트 코드가 `.venv`(2.16)에서 전부 통과하고, `.venv312`(8.1)에서도 같은 데이터로 실행된다
- **확인 방법**: `.\.venv\Scripts\python.exe manage.py test` 통과 · `.\.venv312\Scripts\python.exe manage.py test`가 데이터 적재 단계에서 실패하지 않는다
- **얽힘**: S3(테스트 기준) · S5(테스트 구축) · PR-07

## PR-07 실제 DB 이관
- **문제**: 2.16 → 8.1 마이그레이션을 한 번에 적용한다. StreamField 7개가 TextField에서 JSONField로 바뀌고, 검색 기록 테이블이 옮겨지고, 코어 마이그레이션이 많이 쌓여 있다. 되돌리기는 DB 복사본으로만 할 수 있다.
- **근거**: G-41(`base/models.py:124,174,306,350` · `blog/models.py:70` · `breads/models.py:101` · `locations/models.py:142`, 저장값은 이미 JSON 글자) · G-42 · G-43
- **완료 상태**: 이관한 DB에서 페이지 31(종류별 수 같음) · 이미지 37 · 문서 0, API `total_count` 30, 사이트맵 `<url>` 30, 검색 결과가 S1 기록과 같다
- **확인 방법**: 백업 `..\bakerydemodb.before` 뒤 `migrate` · `update_index` → F-DATA-001 · F-API-001 · F-COMMON-001 · F-SEARCH 테스트, 수 비교 표(S9)
- **얽힘**: PR-01 ~ PR-03. DB 마이그레이션은 매번 묻는다(C-05).

## PR-08 문의 메일
- **문제**: Django 6.0이 메일 내부를 Python 최신 email API로 바꿨다. 문의 저장 · 메일 결과가 달라질 수 있다.
- **근거**: G-19(`base/models.py:342` · D-60 「Adoption of Python's modern email API」)
- **완료 상태**: F-CONTACT-003 — 문의 저장 +1, 메일 1통(받는 이 `us@example.com`, 제목 `Contact message from Wagtail Demo site`, 본문 다섯 줄)이 그대로다
- **확인 방법**: 문의 테스트(메일은 테스트용 메일 상자로 확인)
- **얽힘**: PR-01. 실패하지 않으면 고칠 것이 없다(확인용 문제).

## PR-09 v2 API 장래 지원 중단
- **문제**: Wagtail 8.1은 v2 API를 「변경 없이 지원」하지만 8.2부터 경고, 9.0에서 Wagtail 밖으로 분리된다. 사용자 결정에 따라 8.1에서 돌면 그대로 두고 위험으로만 기록한다.
- **근거**: G-44 · W-81 「Upcoming deprecation of the v2 API」 · `notes/decisions.md`
- **완료 상태**: F-API-001 · 002가 8.1에서 통과하고, 지원 중단 일정이 S9 보고(`notes/report.md`)에 남는다
- **확인 방법**: API 테스트 · `.\.venv312\Scripts\python.exe -Wa manage.py test`에 v2 API 경고가 없는지(8.1에는 없어야 한다)

## PR-10 알려진 취약점
- **문제**: 원본 판에 알려진 취약점이 최대 160건 걸려 있다(Pillow 87 · Wagtail 38 · Django 20 · DRF 9 · setuptools 3 · soupsieve 3).
- **근거**: G-08(OSV 조회 2026-12-15 — **매핑 밖**, pip-audit과 같은 출처)
- **완료 상태**: `.venv312`의 패키지에 대한 같은 조회에서 남은 취약점이 0건이거나, 남은 것마다 까닭이 `notes/decisions.md`에 있다
- **확인 방법**: OSV 조회 다시 실행, 또는 pip-audit 설치를 승인받아 `.venv312`에 실행(AGENTS.md §5 S8)
- **얽힘**: PR-01을 풀면 대부분 풀린다.

## PR-11 🔶 지원 끝난 프런트(jQuery 1.12.4 · bootstrap.js 3.3.7)
- **문제**: 정적 파일이라 판 올리기를 **막지는 않는다**. 하지만 지원이 끝난 JS이고 ☰ 메뉴(F-NAV-002)가 여기에 기댄다.
- **근거**: G-30(`templates/base.html:42-43` · `head.html:46-47`) · S1 Playwright 확인
- **갈림길(사용자 판단)**:
  - ✅ **(a) 이번 범위에서 뺀다** (2026-12-15 확정) — 완료 조건(판 · 기능 · API · 커밋)에 프런트 교체가 없다. 위험만 기록한다
  - (b) 이번에 바꾼다 — F-NAV-002를 판정 기준으로 ☰ 동작을 JS 없이 또는 새 라이브러리로 다시 만든다. 범위와 위험이 커진다
- **완료 상태**: (a) 위험이 `notes/decisions.md`에 기록됨 · (b) F-NAV-002 통과(767px에서 펼침 · 접힘, 콘솔 에러 0)
- **확인 방법**: Playwright MCP로 F-NAV-002 다시 확인

---

## 올리지 않은 줄

| gap 줄 | 이유 |
|---|---|
| G-07 운영용 의존성 | 범위 밖(C-12) — 개발 환경에 설치되지 않고 유저 기능과 무관 |
| G-15 `USE_L10N` | 제거된 설정은 무시되고 지역화는 늘 켜져 있어 표기가 같을 것으로 본다 — 날짜 표기는 F-BLOG-004 테스트가 잡는다. 정리하고 싶으면 PR-02 때 함께 지운다 |
| G-16 `is_open()` 시각 판정 | 판 변경과 무관한 원본 동작 — F-LOCATION-002가 그대로 지킨다 |
| G-17 템플릿 상대 경로 | 원본 동작 — 테스트 · 서버를 저장소 맨 위에서 실행하면 된다(S3 규칙에 적는다) |
| G-18 정규식 `@route` | 8.1에서도 계속 동작, 제거 계획 없음 |
| G-20 `DEFAULT_AUTO_FIELD` | 이미 명시되어 영향 없음 |
| G-22 `{% wagtailuserbar %}` | 로그인한 편집자에게만 보임 — 유저 기능 아님 |
| G-23 썸네일 품질 · 이름 | 그림은 뜨고, 테스트는 200과 개수로 확인한다 |
| G-24 블록 CSS 클래스 추가 | 보이는 글자가 같다 |
| G-25 폼 HTML 속성 추가 | 보이는 글자가 같다 |
| G-26 `get_template` · `ajax_template` | 이 저장소는 쓰지 않는다 |
| G-31 Bootstrap 3 CSS | 정적 파일, 판과 무관 — 아이콘 부분은 PR-05에서 다룬다 |
| G-43 사이트맵 locale | locale이 `en` 하나뿐이라 결과가 같을 것으로 본다 — PR-07 확인 방법(사이트맵 30)에 포함 |
| G-45 API 비공개 컬렉션 수정 | 비공개 컬렉션 제한이 0건이라 영향 없음 |
| G-50 SQLite JSON1 | 키트 Python 3.12에서 사용 가능함을 확인 |
